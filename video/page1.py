"""page1.html: S3, Spiral Region (run: ../.venv/bin/python page1.py)."""
import json, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open("../solvers/walkthrough1.html").read()
D = json.JSONDecoder().raw_decode(s[re.search(r"const D\s*=\s*", s).end():])[0]
sols = json.load(open("../solvers/solution1.json"))[0]["solutions"]
shaded = {tuple(c) for c in sols[0]}
assert len(sols) == 1 and shaded == {tuple(c) for c in D["shaded"]}
assert all(sum(tuple(c) in shaded for c in region) == 6 for region in D["regions"])
assert {(c, D["n"] - 1 - r) for r, c in shaded} == shaded, "not quarter-turn symmetric"
steps = [(r, c) for st in D["steps"] for r, c, v in st["new"] if v == 1]
assert set(steps) == shaded and len(steps) == len(shaded)

PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: page 1</title>
<style>body{margin:0;background:#2b2b30;font-family:system-ui}svg{display:block;width:100vw;height:100vh}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<script src="solve.js"></script>
<script>
const D=/*DATA*/, svg=document.getElementById('svg'), n=D.n;
const L=layout({page:1,name:'Spiral Region',date:'Sep 2018',colour:'#4f68b0',concept:'Symmetry',n}), S=L.S, g=L.board;
const turnCell=([r,c])=>[c,n-1-r];
const orbit=p=>{const o=[p];for(let i=0;i<3;i++)o.push(turnCell(o[i]));return o};
const rect=(p,[r,c],fill,extra={})=>el(p,'rect',{x:c*S,y:r*S,width:S,height:S,fill,...extra});

const solved=new Map(D.shaded.map(p=>[String(p),rect(g,p,SHADE)]));
// an example connected shape, not the answer
const demo=[[5,3],[5,4],[5,5],[6,5],[7,5],[7,6],[7,7],[8,7],[9,7],[9,8],[9,9],[9,10],[10,10],[11,10]].map(p=>rect(g,p,'#4f68b0'));
const tint=el(g,'g',{});
for(const i of D.tinted)for(const p of D.regions[i])rect(tint,p,'#ff9a3c',{'fill-opacity':.3});
for(let i=0;i<=n;i++)for(const a of[{x1:0,x2:1000,y1:i*S,y2:i*S},{y1:0,y2:1000,x1:i*S,x2:i*S}])el(g,'line',{...a,stroke:'#9a9a9a','stroke-width':1});
for(const[a,r,c]of D.walls)el(g,'line',{x1:c*S,y1:r*S,x2:(a==='v'?c:c+1)*S,y2:(a==='v'?r+1:r)*S,stroke:'#111','stroke-width':5,'stroke-linecap':'square'});
el(g,'rect',{width:1000,height:1000,fill:'none',stroke:'#111','stroke-width':6});
const ring=el(g,'g',{fill:'none',stroke:'#ffd43b','stroke-width':6});
const corners=orbit([0,0]);
const rings=corners.map(([r,c])=>el(ring,'rect',{x:c*S+3,y:r*S+3,width:S-6,height:S-6}));

// one cell, then its three copies (4 to 9); the rest of the first region (10.5 to 14); the race (17 to 22)
const at=new Map();
corners.forEach((p,i)=>at.set(String(p),4.4+i*.9));
const first=D.regions[D.tinted[0]].filter(p=>solved.has(String(p))&&!at.has(String(p)));
first.forEach((p,i)=>{for(const q of orbit(p))if(!at.has(String(q)))at.set(String(q),10.4+i*.6)});
const rest=D.order.filter(p=>!at.has(String(p)));
rest.forEach((p,i)=>at.set(String(p),17+5*(i+1)/rest.length));
const counted=D.regions[D.tinted[0]].filter(p=>solved.has(String(p))).map(p=>at.get(String(p))).sort((a,b)=>a-b);

function frame(t){
  for(const[k,e]of solved)e.setAttribute('opacity',clamp((t-at.get(k))/.2));
  demo.forEach((e,i)=>e.setAttribute('opacity',clamp((t-.5-i*.15)/.2)*clamp((3.9-t)/.4)));
  rings.forEach((e,i)=>e.setAttribute('opacity',t>=4.4+i*.9&&t<8.9?1:0));
  tint.setAttribute('opacity',clamp((t-9)/.4)*clamp((17-t)/.4));
  const k=counted.filter(a=>t>=a).length;
  if(t<4)L.note('One connected shape','(an example)');
  else if(t<9)L.note('Quarter turn','it looks the same');
  else if(t<14)L.note('Every region','shaded cells: '+k);
  else if(t<17)L.note('6 per region','in all 24 regions');
  else if(t<22)L.note('');
  else L.note('1 solution');
}
play(24);
</script>'''
# tint only the first region; order = the solver's deduction order, each step grouped by rotation
tinted = [D["steps"][1]["region"]]
data = dict(n=D["n"], walls=D["walls"], regions=D["regions"], shaded=sorted(shaded), order=steps, tinted=tinted)
open("page1.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(data)))
print("wrote page1.html; shaded", len(shaded), "regions", len(D["regions"]))
