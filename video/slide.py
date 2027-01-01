"""slide.html: the four solved sheets, shown whole, slide onto page 5 (run: ../.venv/bin/python slide.py)."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/../solvers")
G = json.load(open("grids.json"))
cells = lambda x: [list(c) for c in x]
shaded = {
    1: json.load(open("solution1.json"))[0]["solutions"][0],
    2: json.load(open("solution2.json"))[0]["shaded"],
    3: json.load(open("solution3.json"))["shaded"],
    4: json.load(open("solution4.json"))[0]["kept"],
}
# final = sheet's top-left in page-5 cells; block = the part of page 5 it covers (row, col, height, width)
SHEETS = [
    dict(page=1, name="Spiral Region · 2018", colour="#4f68b0", final=[-12, 5], start=[-12.5, 19], block=[0, 5, 5, 6]),
    dict(page=2, name="It’s Symmetric 2 · 2021", colour="#1f9e6e", final=[-7, -8], start=[-9, -24], block=[0, 0, 6, 5]),
    dict(page=3, name="Choco Banana · 2023", colour="#e8a09a", final=[6, -6], start=[7, -23], block=[6, 0, 5, 6]),
    dict(page=4, name="Shut the Box · 2025", colour="#e8590c", final=[5, 6], start=[5.5, 20], block=[5, 6, 6, 5]),
]
covered = set()
for s in SHEETS:
    g = G[f"page{s['page']}"]
    s.update(n=g["size"], shaded=cells(shaded[s["page"]]), walls=g["walls"], numbers=g["numbers"], arrows=g["arrows"], grey=g["grey"])
    r0, c0, h, w = s["block"]
    for r, c in s["shaded"]:
        p = (r + s["final"][0], c + s["final"][1])
        if 0 <= p[0] < 11 and 0 <= p[1] < 11:
            assert r0 <= p[0] < r0 + h and c0 <= p[1] < c0 + w, "a sheet spills outside its block"
            covered.add(p)
assert covered == {tuple(x) for x in json.load(open("t_cover.json"))["covered"]}, "placement differs from the solved one"
data = {"sheets": SHEETS, "shadow": sorted(covered), "marks": G["page5"]["symbols"], "walls": G["page5"]["walls"]}

PAGE = r'''<!doctype html><meta charset=utf-8><title>Casting the shadow</title>
<style>body{margin:0;background:#2b2b30;font-family:system-ui}svg{display:block;width:100vw;height:100vh}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<script>
const D=/*DATA*/, S=29, NS='http://www.w3.org/2000/svg';
const HOLD=3, SLIDE=2.6, LAND=0.8, GAP=0.3, STEP=SLIDE+LAND+GAP, CLEAR=HOLD+4*STEP, END=CLEAR+11.2, PULSE=27;
const ALPHA=0.68;  // how solid a sheet is while it travels
const X=c=>960+(c-5.5)*S, Y=r=>569+(r-5.5)*S;
function el(p,tag,a,t){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(t!==undefined)e.textContent=t;p.appendChild(e);return e}
const clamp=x=>Math.max(0,Math.min(1,x)), ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
function walls(g,list,w){for(const[a,r,c]of list)el(g,'line',{x1:c*S,y1:r*S,x2:(a==='v'?c:c+1)*S,y2:(a==='v'?r+1:r)*S,stroke:'#111','stroke-width':w,'stroke-linecap':'square'})}
function grid(g,n){for(let i=0;i<=n;i++){const w=i%n?1:3.5;for(const a of[{x1:0,y1:i*S,x2:n*S,y2:i*S},{x1:i*S,y1:0,x2:i*S,y2:n*S}])el(g,'line',{...a,stroke:i%n?'#9a9a9a':'#111','stroke-width':w})}}

const bg=el(svg,'rect',{width:1920,height:1080,fill:'#2b2b30'});
const world=el(svg,'g',{});
// page 5
const five=el(world,'g',{transform:`translate(${X(0)},${Y(0)})`});
el(five,'rect',{x:-9,y:-9,width:11*S+18,height:11*S+18,fill:'#f2c230'});
el(five,'rect',{width:11*S,height:11*S,fill:'#fff'});
const shade=D.sheets.map(s=>{const g=el(five,'g',{}), [r0,c0,h,w]=s.block;
  for(const[r,c]of D.shadow)if(r>=r0&&r<r0+h&&c>=c0&&c<c0+w)el(g,'rect',{x:c*S,y:r*S,width:S,height:S,fill:'#3d3d4c'});return g});
grid(five,11); walls(five,D.walls,4);
const inShadow=new Set(D.shadow.map(String)), hidden=[];
const marks=el(world,'g',{transform:`translate(${X(0)},${Y(0)})`});
for(const[r,c,s]of D.marks){const g=el(marks,'g',{}),x=c*S+S/2,y=r*S+S/2,box=(dx,dy,w,h)=>el(g,'rect',{x:x+dx,y:y+dy,width:w,height:h,fill:'currentColor'});
  if(s==='-')box(-9,-2,18,4);else if(s==='|')box(-2,-9,4,18);else if(s==='black')box(-10,-10,20,20);
  else if(s==='dot')el(g,'circle',{cx:x,cy:y,r:3,fill:'currentColor'});else if(s==='short-')box(-4,1,8,2.5);
  else if(s==='comma')el(g,'text',{x,y:y+6,'text-anchor':'middle','font-size':19,fill:'currentColor'},',');
  else if(s==='small-dot')el(g,'circle',{cx:x,cy:y+7,r:2.3,fill:'currentColor'});
  else el(g,'text',{x,y:y+6,'text-anchor':'middle','font-size':17,fill:'currentColor'},s);
  if(inShadow.has(String([r,c])))hidden.push({g,number:/^\d+$/.test(s),block:D.sheets.findIndex(({block:[a,b,h,w]})=>r>=a&&r<a+h&&c>=b&&c<b+w)});}

// the four sheets
const sheets=D.sheets.map(s=>{const g=el(world,'g',{}), n=s.n, shaded=new Set(s.shaded.map(String));
  el(g,'rect',{x:-9,y:-9,width:n*S+18,height:n*S+18,fill:'none',stroke:s.colour,'stroke-width':12});
  el(g,'rect',{width:n*S,height:n*S,fill:'#fff'});
  for(const[r,c]of s.shaded)el(g,'rect',{x:c*S,y:r*S,width:S,height:S,fill:'#3d3d4c'});
  for(const[r,c,k]of s.grey)el(g,k==='circle'?'circle':'rect',k==='circle'?{cx:c*S+S/2,cy:r*S+S/2,r:S*.4,fill:'#bbb'}:{x:c*S+4,y:r*S+4,width:S-8,height:S-8,fill:'#bbb'});
  grid(g,n); walls(g,s.walls,3.5);
  const greyAt=new Set(s.grey.map(([r,c])=>String([r,c])));
  for(const[r,c,v]of s.numbers)el(g,'text',{x:c*S+S/2,y:r*S+S/2+6,'text-anchor':'middle','font-size':17,'font-weight':600,fill:shaded.has(String([r,c]))&&!greyAt.has(String([r,c]))?'#fff':'#111'},v);
  for(const[r,c,dirs]of s.arrows){const x=c*S+S/2,y=r*S+S/2,ink=shaded.has(String([r,c]))?'#fff':'#111';
    for(const d of dirs){const[dx,dy]={U:[0,-1],D:[0,1],L:[-1,0],R:[1,0]}[d];
      el(g,'line',{x1:x,y1:y,x2:x+dx*7,y2:y+dy*7,stroke:ink,'stroke-width':2});
      el(g,'path',{d:`M${x+dx*12},${y+dy*12}L${x+dx*6-dy*4},${y+dy*6+dx*4}L${x+dx*6+dy*4},${y+dy*6-dx*4}Z`,fill:ink})}}
  const label=el(g,'text',{x:n*S/2,y:s.final[0]<0?-24:n*S+40,'text-anchor':'middle','font-size':24,'font-weight':600,fill:'#fff'},`Page ${s.page} · ${s.name}`);
  return {g,label,s}});

const note=el(svg,'g',{});
[['What is still showing',44,'#fff',600],['is the message…',44,'#fff',600],['which still has',44,'#ffd43b',600],['to be solved!',44,'#ffd43b',600]]
  .forEach(([t,size,fill,weight],i)=>el(note,'text',{x:1420,y:[455,510,590,645][i],'font-size':size,fill,'font-weight':weight},t));

function frame(t){
  sheets.forEach(({g,label,s},i)=>{
    const t0=HOLD+i*STEP, m=ease(clamp((t-t0)/SLIDE)), landed=clamp((t-t0-SLIDE)/LAND);
    const r=s.start[0]+(s.final[0]-s.start[0])*m, c=s.start[1]+(s.final[1]-s.start[1])*m;
    g.setAttribute('transform',`translate(${X(c)},${Y(r)})`);
    // solid at rest, see-through in flight, then fades back so its shadow stays behind on page 5
    const fly=1-(1-ALPHA)*clamp((t-t0)/.4);
    g.setAttribute('opacity',(fly*(1-.78*landed))*(1-clamp((t-CLEAR)/1.2)));
    label.setAttribute('opacity',1-clamp((t-t0)/.5));
    shade[i].setAttribute('opacity',landed);
    if(t>=t0&&t<t0+SLIDE+LAND)world.appendChild(g);
  });
  for(const{g,block,number}of hidden){const k=clamp((t-(HOLD+block*STEP+SLIDE))/LAND);g.setAttribute('color',number&&t>=PULSE&&(t-PULSE)%1<.65?'#ffd43b':k>.5?'#77778a':'#000')}
  for(const g of marks.children)if(!g.hasAttribute('color'))g.setAttribute('color','#000');
  const z=ease(clamp((t-CLEAR-.6)/2.2)), k=1+1.6*z, cx=960, cy=Y(5.5);
  world.setAttribute('transform',`translate(${cx+(700-cx)*z},${cy+(540-cy)*z}) scale(${k}) translate(${-cx},${-cy})`);
  note.setAttribute('opacity',clamp((t-CLEAR-2.8)/.8));
}
window.DURATION=END; frame(0);
if(!navigator.webdriver&&!location.hash){let t0=performance.now();const tick=now=>{frame(Math.min(END,(now-t0)/1000));requestAnimationFrame(tick)};requestAnimationFrame(tick);
  onclick=()=>t0=performance.now()}
</script>'''
open("../video/slide.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(data)))
print("wrote video/slide.html; shadow cells:", len(covered))
