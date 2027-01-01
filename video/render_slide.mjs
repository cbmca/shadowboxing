// PAGE.html -> PAGE.mp4, one screenshot per frame (run: PAGE=intro node render_slide.mjs [t1,t2,... for stills only]).
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';

const NAME = process.env.PAGE ?? 'slide', here = import.meta.dirname, dir = mkdtempSync(tmpdir() + '/sbs-'), FPS = 30;
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank']);
const sleep = ms => new Promise(r => setTimeout(r, ms));
while (!existsSync(`${dir}/DevToolsActivePort`)) await sleep(100);
await sleep(300);
const port = readFileSync(`${dir}/DevToolsActivePort`, 'utf8').split('\n')[0];
const target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const waiting = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); waiting.get(m.id)?.(m); };
const send = (method, params = {}) => new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async expression => {
  const m = await send('Runtime.evaluate', { expression, returnByValue: true });
  if (m.result.exceptionDetails) throw new Error(m.result.exceptionDetails.exception.description);
  return m.result.result.value;
};
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `file://${here}/${NAME}.html#render` });
await sleep(900);
const end = await js('DURATION');
const grab = async t => { await js(`frame(${t})`); return Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'); };

if (process.argv[2]) {
  for (const t of process.argv[2].split(',')) writeFileSync(`${here}/still_${NAME}_${t}.png`, await grab(t));
} else {
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', `${FPS}`, '-i', '-',
    '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-movflags', '+faststart', `${here}/${NAME}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f <= end * FPS; f++) if (!ff.stdin.write(await grab(f / FPS))) await new Promise(r => ff.stdin.once('drain', r));
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log('seconds', end);
}
ws.close(); chrome.kill(); await sleep(500);
rmSync(dir, { recursive: true, force: true });
process.exit();
