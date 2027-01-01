"""page2.html: section S4, It's Symmetric 2 (run: ../.venv/bin/python page2.py)."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
h = open("../solvers/walkthrough2.html").read()
D = json.JSONDecoder().raw_decode(h, h.index("const D = ") + len("const D = "))[0]
sol = json.load(open("../solvers/solution2.json"))[0]["shaded"]
state = {(r, c): v for s in D["steps"] for r, c, v in s["new"]}
assert {k for k, v in state.items() if v} == {tuple(x) for x in sol}, "steps do not end on the solution"

PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: page 2</title>
<style>body{margin:0;background:#2b2b30;font-family:system-ui}svg{display:block;width:100vw;height:100vh}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<script src="solve.js"></script>
<script>
const D=/*DATA*/;
const {board,S,note}=layout({page:2,name:'It’s Symmetric 2',date:'Jul 2021',colour:'#1f9e6e',concept:'Counting clues',n:D.n});
const key=(r,c)=>r*D.n+c, cell=(g,r,c,a)=>el(g,'rect',{x:c*S,y:r*S,width:S,height:S,...a});
const fills=el(board,'g',{}), dots=el(board,'g',{}), squares=[], outs=[];
for(let r=0;r<D.n;r++)for(let c=0;c<D.n;c++){
  squares[key(r,c)]=cell(fills,r,c,{fill:SHADE,opacity:0});
  outs[key(r,c)]=el(dots,'circle',{cx:(c+.5)*S,cy:(r+.5)*S,r:6,fill:'#b5b5bd',opacity:0});
}
for(let i=0;i<=D.n;i++){const w=i%D.n?1.5:5,st=i%D.n?'#9a9a9a':'#111';
  el(board,'line',{x1:0,x2:1000,y1:i*S,y2:i*S,stroke:st,'stroke-width':w});el(board,'line',{y1:0,y2:1000,x1:i*S,x2:i*S,stroke:st,'stroke-width':w})}
const numbers=D.numbers.map(([r,c,v])=>({k:key(r,c),t:text(board,(c+.5)*S,(r+.5)*S+13,36,'#111',v,700)}));

// the 21: row 0, column 5, sees 3 to the left and 7 to the right
const LEFT=[4,3,2], RIGHT=[6,7,8,9,10,11,12];
const sight=el(board,'g',{}), ring=cell(sight,0,5,{fill:'none',stroke:'#ff9a3c','stroke-width':10});
const ray=dir=>el(sight,'line',{y1:S*.86,y2:S*.86,x1:(5.5+dir*.5)*S,x2:(5.5+dir*.5)*S,stroke:'#ff9a3c','stroke-width':10,'stroke-linecap':'round'});
const rays=[ray(-1),ray(1)];
const counts=[...LEFT,...RIGHT].map((c,i)=>text(sight,(c+.5)*S,S/2-14,30,'#ffd43b',i<3?i+1:i-2,700));

// half turn: an outline copy of what is shaded so far swings onto the other side of the shape
const [cr,cc]=D.centre, pivot={x:(cc)*S,y:(cr)*S};
const known=new Set([...D.numbers.map(([r,c])=>key(r,c)),...LEFT.map(c=>key(0,c)),...RIGHT.map(c=>key(0,c))]);
const ghost=el(board,'g',{});
for(const k of known)el(ghost,'rect',{x:(k%D.n)*S+6,y:Math.floor(k/D.n)*S+6,width:S-12,height:S-12,fill:'none',stroke:'#1c7ed6','stroke-width':6});
const dot=el(board,'circle',{cx:pivot.x,cy:pivot.y,r:13,fill:'#1c7ed6',stroke:'#fff','stroke-width':4});

// the rest, in the solver's own order
const shown=new Set([...known,key(0,1),key(1,5)]), rest=[];
for(const s of D.steps)for(const[r,c,v]of s.new)if(!shown.has(key(r,c)))rest.push([key(r,c),v]);

function frame(t){
  const val=new Map(), at=new Map();
  D.numbers.forEach(([r,c],i)=>{const a=clamp((t-1.5-i*.08)/.4);if(a){val.set(key(r,c),1);at.set(key(r,c),a)}});
  LEFT.forEach((c,i)=>{const a=clamp((t-8.4-i*.45)/.3);if(a){val.set(key(0,c),1);at.set(key(0,c),a)}});
  RIGHT.forEach((c,i)=>{const a=clamp((t-10.4-i*.35)/.3);if(a){val.set(key(0,c),1);at.set(key(0,c),a)}});
  if(t>=9.9)val.set(key(0,1),0);
  if(t>=13.4)val.set(key(1,5),0);
  const n=Math.floor(rest.length*clamp((t-20.2)/1.8));
  for(let i=0;i<n;i++){val.set(rest[i][0],rest[i][1]);at.set(rest[i][0],1)}
  squares.forEach((q,k)=>{q.setAttribute('opacity',val.get(k)?at.get(k):0);outs[k].setAttribute('opacity',val.get(k)===0?1-clamp((t-22)/.5):0)});
  for(const{k,t:x}of numbers)x.setAttribute('fill',(at.get(k)||0)>.5?'#fff':'#111');

  sight.setAttribute('opacity',clamp((t-5)/.4)*clamp((16.3-t)/.4));
  const L=3*clamp((t-8.4)/1.35), R=7*clamp((t-10.4)/2.4);
  rays[0].setAttribute('x2',(5-L)*S);rays[1].setAttribute('x2',(6+R)*S);
  rays.forEach(l=>l.setAttribute('opacity',t>=8.4?.9:0));rays[1].setAttribute('opacity',t>=10.4?.9:0);
  counts.forEach((x,i)=>x.setAttribute('opacity',(val.has(key(0,i<3?LEFT[i]:RIGHT[i-3]))&&t<16.3)?1:0));

  const turn=180*ease(clamp((t-16.8)/2.2));
  ghost.setAttribute('transform',`rotate(${turn} ${pivot.x} ${pivot.y})`);
  ghost.setAttribute('opacity',clamp((t-16.2)/.4)*clamp((20.2-t)/.4));
  dot.setAttribute('opacity',clamp((t-16.2)/.4)*clamp((20.2-t)/.4));

  if(t<1.5)note('One connected shape');
  else if(t<5)note('Numbers are shaded','One connected shape');
  else if(t<8)note('Count what it sees','Up, down, left, right');
  else if(t<10.4)note('3 to the left');
  else if(t<13.4)note('7 to the right','3 to the left');
  else if(t<16)note('3 × 7 = 21','Nothing above or below: skipped');
  else if(t<20.2)note('Half turn','The shape is symmetric');
  else if(t<22)note('Clue by clue',`${val.size} of ${D.n*D.n} cells decided`);
  else note('1 solution',`${[...val.values()].filter(v=>v).length} shaded cells`);
}
play(24);
</script>'''
open("page2.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(D, separators=(",", ":"))))
