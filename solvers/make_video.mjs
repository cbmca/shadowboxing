// Record shadowboxing.mp4 by stepping the walkthrough pages in headless Chrome (run: node make_video.mjs).
import { spawn, execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';

const dir = mkdtempSync(tmpdir() + '/sbv-');
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--remote-debugging-port=0', `--user-data-dir=${dir}/profile`, 'about:blank']);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const portFile = `${dir}/profile/DevToolsActivePort`;
while (!existsSync(portFile)) await sleep(100);
await sleep(300);
const port = readFileSync(portFile, 'utf8').split('\n')[0];
const target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const waiting = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); waiting.get(m.id)?.(m); };
const send = (method, params = {}) => new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async expression => {
  const m = await send('Runtime.evaluate', { expression, returnByValue: true });
  if (m.result.exceptionDetails) throw new Error(expression.slice(0, 80) + ' -> ' + m.result.exceptionDetails.exception.description);
  return m.result.result.value;
};
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });

const frames = [];
async function shot(seconds) {
  const file = `${dir}/f${String(frames.length).padStart(5, '0')}.png`;
  writeFileSync(file, Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'));
  frames.push([file, seconds]);
}
async function open(page) {
  await send('Page.navigate', { url: `file://${process.cwd()}/${page}` });
  await sleep(900);
}
const readTime = text => Math.min(11, Math.max(3.5, text.length / 17));

async function card(kicker, title, lines, seconds) {
  await open('card.html');
  await js(`kicker.textContent=${JSON.stringify(kicker)};title.textContent=${JSON.stringify(title)};
    list.replaceChildren(...${JSON.stringify(lines)}.map(t=>Object.assign(document.createElement('li'),{textContent:t})))`);
  await shot(seconds ?? readTime(title + lines.join(' ')) + 1);
}

const BASE = `body{width:1920px;height:1080px;max-width:none;margin:0;padding:0;overflow:hidden;position:relative;background:#fafaf7}
h1{position:absolute;left:1100px;top:40px;margin:0;font-size:34px;color:#666}
.row{display:block}.side{position:absolute;left:1100px;top:130px;width:760px;min-width:0}
button,input,h2:not(#name):not(#title),h1~p,#count+p+p,table,body>p,#spin,#result{display:none!important}
#grid{position:absolute;left:40px;top:40px;width:1000px;height:1000px;max-width:none}
#title,#name{display:block!important;font-size:44px;margin:0 0 24px}
#why{font-size:36px!important;line-height:1.45;min-height:0}#count{font-size:28px;color:#555}
.key{display:block!important;font-size:24px;margin-top:40px}.key span{width:24px;height:24px}
#box{position:absolute;left:60px;top:80px;width:1000px;height:875px;max-width:none;display:none;border:0}
#code{font-size:80px!important}#letter{font-size:96px!important}#msg{font-size:44px!important}`;
const restyle = () => js(`document.head.appendChild(Object.assign(document.createElement('style'),{textContent:${JSON.stringify(BASE)}}))`);

async function solve(n) {
  await open(`walkthrough${n}.html`);
  await restyle();
  const steps = await js('D.steps.map(s=>({kind:s.kind,why:s.why}))');
  const seen = new Set();
  for (let i = 0; i < steps.length; i++) {
    const { kind, why } = steps[i];
    await js(`go(${i})`);
    const slow = !seen.has(kind) || i === steps.length - 1;
    seen.add(kind);
    await shot(slow ? readTime(why) : 0.8);
  }
  console.log('page', n, steps.length, 'steps');
}

writeFileSync('card.html', `<!doctype html><meta charset=utf-8><style>
body{margin:0;width:1920px;height:1080px;background:#f08c3a;font-family:system-ui;display:flex;flex-direction:column;justify-content:center;padding:0 160px;box-sizing:border-box;color:#1d1d1b}
h3{font-size:34px;margin:0 0 10px;font-weight:600}h1{font-size:84px;margin:0 0 40px}ul{font-size:44px;line-height:1.5;margin:0;padding-left:44px}li{margin-bottom:18px}</style>
<h3 id=kicker></h3><h1 id=title></h1><ul id=list></ul>`);

await card('Jane Street · December 2026', 'Shadowboxing', ['Five grids. Pages 1 to 4 are each an older Jane Street puzzle.',
  'We solve them step by step, then use them to unlock page 5.', 'Spoiler: this video shows the answer.']);

await card('Page 1 · Spiral Region (2018)', 'The rules', ['Shade one connected shape.',
  'Turn it a quarter turn and it looks the same.', 'Every outlined region gets the same number of shaded cells.',
  'Red outline = cells decided in this step.']);
await solve(1);
await card("Page 2 · It's Symmetric 2 (2021)", 'The rules', ['Shade one connected shape.', 'Turn it half a turn and it looks the same.',
  'Each number is shaded. Look up, down, left and right from it, count the shaded cells it sees, and multiply the counts (skip zeros).']);
await solve(2);
await card('Page 3 · Choco Banana (2023)', 'The rules', ['Every connected shaded group is a rectangle.',
  'No connected unshaded group is a rectangle.', 'A number is the size of the group it sits in.']);
await solve(3);

await card('Page 4 · Shut the Box (2025)', 'The rules', ['Cut cells away so that what is left folds into a box.',
  'A numbered cell stays. Its number counts the staying cells in the 3×3 block around it.',
  'An arrow cell is cut. It points to the nearest staying cell.',
  'On the box, grey circles sit on opposite faces, and each grey square touches another on its face.']);
await solve(4);
await js(`document.getElementById('grid').style.display='none';document.getElementById('box').style.display='block';
  title.textContent='Now fold it';why.textContent='The kept shape closes into a 4 × 4 × 5 box. Each colour is one face.';count.textContent=''`);
for (let v = 0; v <= 100; v += 2) { await js(`fold.value=${v};turnWithFold()`); await shot(0.1); }
for (let a = 0; a <= 60; a++) { await js(`yaw=0.6+${a}*0.105;drawBox()`); await shot(0.08); }

await card('Page 5', 'No rules of its own', ['The four solved grids are laid on top of it, one corner each, and cast a “shadow”.',
  'What stays visible is read as Morse code, one letter per row, then one per column.',
  'A mark’s width counts across a row, its height down a column.',
  'We did not work out this step ourselves: the placement came from publicly posted write-ups.']);
await open('morse.html');
await restyle();
await js(`window.full=new Map(shade)`);
const corners = ['', 'page 1 (its bottom-left corner) covers the top right', 'page 2 (its bottom-right corner) covers the top left',
  'page 3 (its top-right corner) covers the bottom left', 'page 4 (its top-left corner) covers the bottom right'];
for (let p = 1; p <= 4; p++) {
  await js(`shade.clear();for(const[k,v]of full)if(v<=${p})shade.set(k,v);i=0;shown=0;draw();
    for(const e of [...svg.children])if(e.getAttribute('fill')==='#ffd43b')e.remove();
    document.getElementById('name').textContent='Casting the shadow';code.textContent='';letter.textContent='';msg.textContent='';
    why.textContent=${JSON.stringify('Solved ' + corners[p] + '.')}`);
  await shot(3.5);
}
const lines = await js('D.lines.map(l=>({n:l.parts.length,why:l.why}))');
for (let i = 0; i < lines.length; i++) {
  for (let k = 0; k <= lines[i].n; k++) {
    await js(`i=${i};shown=${k};draw()`);
    await shot(k < lines[i].n ? 0.45 : i === lines.length - 1 ? 9 : 1.6);
  }
}
await card('The answer', 'GOOD-BYE, LEADERBOARD!', ['Four grids solved with solver code and AI help.',
  'Page 5 placement from others’ write-ups. Jane Street has not yet published its solution.'], 8);

ws.close(); chrome.kill();
writeFileSync(`${dir}/list.txt`, frames.map(([f, s]) => `file '${f}'\nduration ${s}`).join('\n') + `\nfile '${frames.at(-1)[0]}'\n`);
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', `${dir}/list.txt`,
  '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-movflags', '+faststart', 'shadowboxing.mp4']);
console.log('frames', frames.length, 'seconds', Math.round(frames.reduce((a, f) => a + f[1], 0)));
await sleep(500);
rmSync(dir, { recursive: true, force: true });
rmSync('card.html');
