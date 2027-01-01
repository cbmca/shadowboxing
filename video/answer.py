"""answer.html: read the shadowed page 5 as Morse, then the end card (run: ../.venv/bin/python answer.py)."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
P5 = json.load(open("../solvers/grids.json"))["page5"]
marks = {(r, c): s for r, c, s in P5["symbols"]}
shadow = {tuple(x) for x in json.load(open("../solvers/t_cover.json"))["covered"]}
LETTERS = dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(), "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
PUNCT = {"short-": "-", "comma": ",", "small-dot": "."}

lines = []
for across in (True, False):
    for i in range(11):
        cells = [(i, j) if across else (j, i) for j in range(11)]
        seen = [(g, marks[g]) for g in cells if g in marks and g not in shadow]
        assert not any(s.isdigit() for _, s in seen), "a number is showing"
        parts, code = [], ""
        if len(seen) == 1 and seen[0][1] in PUNCT:
            out = PUNCT[seen[0][1]]
        elif not seen:
            out = " "
        else:
            # rows: a wide mark is a dash; columns: a tall mark is a dash; a black square is both
            wide = {"-": "-" if across else ".", "|": "." if across else "-", "black": "-"}
            parts = [[*g, wide.get(s, ".")] for g, s in seen]
            code = "".join(p[2] for p in parts)
            out = LETTERS[code]
        lines.append(dict(across=across, i=i, parts=parts, code=code, out=out))

rows, cols = ("".join(l["out"] for l in lines[a:a + 11]) for a in (0, 11))
assert (rows, cols) == ("GOOD-BYE, L", "EADERBOARDN"), (rows, cols)
last = lines[-1]
(r1, c1, _), (r2, c2, _) = last["parts"]
assert last["code"] == "-." and marks[r1, c1] == "|" and marks[r2, c2] == "small-dot" and r1 < r2, "last column is not a bar over a dot"
assert rows + cols[:-1] + "!" == "GOOD-BYE, LEADERBOARD!"
print("decoded:", rows + cols, "->", rows + cols[:-1] + "!")

data = {"marks": P5["symbols"], "walls": P5["walls"], "shadow": sorted(shadow), "lines": lines}
PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: the answer</title>
<style>body{margin:0;background:#2b2b30;font-family:system-ui;overflow:hidden}svg{display:block;width:100vw;height:100vh}
#replay{position:fixed;left:calc(320/19.2*1vw);top:calc(70/19.2*1vw);width:calc(1280/19.2*1vw);visibility:hidden}
#replay img{position:absolute;left:0;top:0;width:100%;visibility:hidden}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<div id=replay>/*IMGS*/</div>
<script>
const D=/*DATA*/, S=29, END=52, NS='http://www.w3.org/2000/svg';
function el(p,tag,a,t){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(t!==undefined)e.textContent=t;p.appendChild(e);return e}
const clamp=x=>Math.max(0,Math.min(1,x)), ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const fade=(t,a,b,d=.4)=>clamp((t-a)/d)*clamp((b-t)/d);
const text=(g,x,y,size,fill,t,weight=600,extra={})=>el(g,'text',{x,y,'text-anchor':'middle','font-size':size,'font-weight':weight,fill,...extra},t);
const show=(e,a)=>e.setAttribute('opacity',a);
el(svg,'rect',{width:1920,height:1080,fill:'#2b2b30'});

// page 5, drawn exactly as slide.html leaves it (cells 29 px, zoomed 2.6x, centred at 700,540)
const main=el(svg,'g',{});
const board=el(main,'g',{transform:'translate(285.3,125.3) scale(2.6)'});
el(board,'rect',{x:-9,y:-9,width:11*S+18,height:11*S+18,fill:'#f2c230'});
el(board,'rect',{width:11*S,height:11*S,fill:'#fff'});
for(const[r,c]of D.shadow)el(board,'rect',{x:c*S,y:r*S,width:S,height:S,fill:'#3d3d4c'});
const hi=el(board,'rect',{fill:'#ffd43b','fill-opacity':.38});
for(let i=0;i<=11;i++){const w=i%11?1:3.5;for(const a of[{x1:0,y1:i*S,x2:11*S,y2:i*S},{x1:i*S,y1:0,x2:i*S,y2:11*S}])el(board,'line',{...a,stroke:i%11?'#9a9a9a':'#111','stroke-width':w})}
for(const[a,r,c]of D.walls)el(board,'line',{x1:c*S,y1:r*S,x2:(a==='v'?c:c+1)*S,y2:(a==='v'?r+1:r)*S,stroke:'#111','stroke-width':4,'stroke-linecap':'square'});
const inShadow=new Set(D.shadow.map(String)), glow=el(board,'g',{});
function mark(g,s,x,y,ink){const box=(dx,dy,w,h)=>el(g,'rect',{x:x+dx,y:y+dy,width:w,height:h,fill:ink});
  if(s==='-')box(-9,-2,18,4);else if(s==='|')box(-2,-9,4,18);else if(s==='black')box(-10,-10,20,20);
  else if(s==='dot')el(g,'circle',{cx:x,cy:y,r:3,fill:ink});else if(s==='short-')box(-4,1,8,2.5);
  else if(s==='comma')el(g,'text',{x,y:y+6,'text-anchor':'middle','font-size':19,fill:ink},',');
  else if(s==='small-dot')el(g,'circle',{cx:x,cy:y+7,r:2.3,fill:ink});
  else el(g,'text',{x,y:y+6,'text-anchor':'middle','font-size':17,fill:ink},s)}
for(const[r,c,s]of D.marks){const dark=inShadow.has(String([r,c]));
  if(!dark)el(glow,'rect',{x:c*S+2,y:r*S+2,width:S-4,height:S-4,rx:4,fill:'#ffd43b'});
  mark(board,s,c*S+S/2,r*S+S/2,dark?'#77778a':'#000')}
const rings=el(board,'g',{});

// the caption the previous clip ends on
const note=el(svg,'g',{});
[['What is still showing','#fff'],['is the message…','#fff'],['which still has','#ffd43b'],['to be solved!','#ffd43b']]
  .forEach(([t,fill],i)=>el(note,'text',{x:1420,y:[455,510,590,645][i],'font-size':44,fill,'font-weight':600},t));

const tag=el(svg,'g',{});
el(tag,'rect',{x:1190,y:60,width:330,height:72,rx:10,fill:'#ff9a3c'});
text(tag,1355,109,38,'#1d1d22','Extraction',700);
const panel=el(svg,'g',{});
const title=text(panel,1540,220,64,'#fff','',700);
const legend=el(panel,'g',{});
const code=text(panel,1540,560,130,'#fff','',700), letter=text(panel,1540,730,150,'#ffd43b','',700);
const mono={'font-family':'ui-monospace,monospace'};
const msg1=text(panel,1540,890,72,'#fff','',700,mono), msg2=text(panel,1540,985,72,'#fff','',700,mono);
// legend: rows compare width, columns compare height (a black square is always a dash)
const key=(across)=>{const g=el(legend,'g',{}), item=(x,w,h,name)=>{el(g,'rect',{x:x-w/2,y:310-h/2,width:w,height:h,fill:'#fff'});text(g,x,405,34,'#c9c9d1',name,600)};
  if(across){item(1420,90,20,'wide = dash');item(1660,20,20,'narrow = dot')}
  else{item(1290,20,90,'tall = dash');item(1530,20,20,'short = dot');item(1785,80,80,'square = dash')}
  return g};
const keyRow=key(true), keyCol=key(false);

// when each line is read: [start, time of each mark, time the letter appears]
const T=D.lines.map((l,n)=>{
  let a,len;
  if(n===0)return{a:3,at:[8,9,10],done:10.8};
  if(n<11){a=12+(n-1)*.4;len=.4}
  else if(n===11){a=16;len=3}
  else if(n<21){a=19+(n-12)*(7/9);len=7/9}
  else return{a:26,at:[27,28],done:28.6};
  return{a,at:l.parts.map((_,k)=>a+len*.55*k/Math.max(1,l.parts.length)),done:a+len*.65}});

// the final "!": the bar and dot leave the grid, grow, and stand as punctuation
const bang=el(svg,'g',{}), bar=el(bang,'rect',{fill:'#ffd43b'}), dot=el(bang,'circle',{fill:'#ffd43b'});
const [barAt,dotAt]=D.lines[21].parts.map(([r,c])=>[285.3+(c*S+S/2)*2.6,125.3+(r*S+S/2)*2.6]);

const phrase=el(svg,'g',{});
el(phrase,'rect',{width:1920,height:1080,fill:'#2b2b30'});
const words=el(phrase,'g',{});
text(words,960,500,190,'#fff','GOOD-BYE,',800);
text(words,960,720,190,'#ffd43b','LEADERBOARD!',800);

const credits=el(svg,'g',{});
el(credits,'rect',{width:1920,height:1080,fill:'#2b2b30'});
text(credits,960,880,52,'#fff','Puzzle: Jane Street',700);
text(credits,960,955,40,'#ffd43b','Solvers and animation built with AI',600);
text(credits,960,1020,30,'#c9c9d1','A fan explainer, not affiliated with Jane Street',400);

const endCard=el(svg,'g',{});
el(endCard,'rect',{width:1920,height:1080,fill:'#2b2b30'});
el(endCard,'rect',{x:360,y:270,width:1200,height:12,fill:'#ff9a3c'});
text(endCard,960,440,66,'#fff','A new puzzle every month or two',700);
text(endCard,960,600,92,'#ffd43b','janestreet.com/puzzles',700);
text(endCard,960,850,40,'#c9c9d1','Puzzle: Jane Street',600);
text(endCard,960,915,30,'#c9c9d1','A fan explainer, not affiliated with Jane Street',400);

const replay=document.getElementById('replay'), shots=replay.querySelectorAll('img');
let shown=shots[0];
function frame(t){
  show(note,1-clamp((t-.4)/.5)); show(tag,clamp((t-.8)/.4));
  show(glow,t<3?.75*Math.sin(Math.PI*clamp((t-.8)/2.2)):0);
  let n=-1; T.forEach((x,i)=>{if(t>=x.a)n=i}); const line=D.lines[n], x=T[n];
  const across=t<16;
  title.textContent=t<1?'':t<3?'Morse':across?'Rows first':'Then columns';
  show(keyRow,t>=3&&across?1:0); show(keyCol,!across?1:0);
  rings.replaceChildren(); let seq='';
  if(line){
    hi.setAttribute('x',line.across?0:line.i*S); hi.setAttribute('y',line.across?line.i*S:0);
    hi.setAttribute('width',line.across?11*S:S); hi.setAttribute('height',line.across?S:11*S);
    line.parts.forEach(([r,c,sym],k)=>{if(t<x.at[k])return; seq+=(sym==='-'?'−':'•')+' ';
      el(rings,'rect',{x:c*S+1.5,y:r*S+1.5,width:S-3,height:S-3,fill:'none',stroke:'#e8590c','stroke-width':3})});
  }
  show(hi,line&&t<33?1:0);
  code.textContent=seq.trim();
  letter.textContent=!line||t<x.done?'':n===21?(t<30?'N':''):line.out===' '?'space':line.parts.length?line.out:'“'+line.out+'”';
  let all=''; D.lines.forEach((l,i)=>{if(t>=T[i].done)all+=i===21?(t>=31.6?'!':''):l.out});
  msg1.textContent=all.slice(0,9); msg2.textContent=all.slice(10);
  // bar over dot flies to the letter spot and becomes "!"
  const m=ease(clamp((t-30)/1.4)), lerp=(a,b)=>a+(b-a)*m;
  const bx=lerp(barAt[0],1540), by=lerp(barAt[1],650), w=lerp(10.4,34), h=lerp(46.8,120);
  bar.setAttribute('x',bx-w/2); bar.setAttribute('y',by-h/2); bar.setAttribute('width',w); bar.setAttribute('height',h); bar.setAttribute('rx',w*.2*m);
  dot.setAttribute('cx',lerp(dotAt[0],1540)); dot.setAttribute('cy',lerp(dotAt[1]+7*2.6,750)); dot.setAttribute('r',lerp(6,20));
  show(bang,t>=30&&t<33.4?1:0);
  if(t>=30&&t<33.4){code.textContent='';title.textContent='N, drawn as !'}

  show(phrase,clamp((t-33)/.4)); const k=.9+.1*ease(clamp((t-33)/.8));
  words.setAttribute('transform',`translate(960,540) scale(${k}) translate(-960,-570)`);
  show(credits,clamp((t-39.6)/.4)); show(endCard,clamp((t-46)/.5));

  // 6 s replay of the sheets sliding onto page 5, three times as fast
  const img=shots[Math.max(0,Math.min(shots.length-1,Math.floor((t-40)*30)))];
  if(!img.complete||!img.naturalWidth)throw new Error('replay frame not loaded: '+img.src);
  shown.style.visibility=''; shown=img; img.style.visibility='inherit';
  replay.style.visibility=t>=40&&t<46?'visible':'hidden';
}
window.DURATION=END; 
addEventListener('load',()=>frame(0));
if(!navigator.webdriver&&!location.hash){let t0;const tick=now=>{frame(Math.min(END,(now-t0)/1000));requestAnimationFrame(tick)};
  addEventListener('load',()=>{t0=performance.now();requestAnimationFrame(tick)});onclick=()=>t0=performance.now()}
</script>'''
imgs = "".join(f'<img decoding=sync src="replay/{i:03d}.jpg">' for i in range(1, 181))
open("answer.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(data)).replace("/*IMGS*/", imgs))
print("wrote answer.html")
