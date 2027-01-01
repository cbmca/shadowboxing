"""wall.html: eighty past puzzles, then the four that match (run: ../.venv/bin/python wall.py)."""
import json, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
figs = re.findall(r'<figure class="(\w*)">.*?src="([^"]+)"', open("../solvers/gallery.html").read().split("Past puzzles")[1])
wall = ["../solvers/" + src for _, src in reversed(figs)]  # oldest first
assert len(wall) == 80
MATCHES = [("spiral-region", "Spiral Region", "Sep 2018", "#4f68b0"), ("it-s-symmetric-2", "It’s Symmetric 2", "Jul 2021", "#1f9e6e"),
           ("choco-banana", "Choco Banana", "Jul 2023", "#e8a09a"), ("shut-the-box", "Shut the Box", "Nov 2025", "#e8590c")]
data = {"wall": wall, "matches": []}
for page, (slug, name, date, colour) in enumerate(MATCHES, 1):
    i = next(i for i, src in enumerate(wall) if src.split("/")[-1].split(".")[0] == slug)
    data["matches"].append(dict(i=i, name=name, date=date, colour=colour, page=page, ours=f"../solvers/original_page{page}.png"))

PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: past puzzles</title>
<style>body{margin:0;background:#2b2b30;font-family:system-ui}svg{display:block;width:100vw;height:100vh}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<script>
const D=/*DATA*/, NS='http://www.w3.org/2000/svg', END=30;
function el(p,tag,a,t){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(t!==undefined)e.textContent=t;p.appendChild(e);return e}
const clamp=x=>Math.max(0,Math.min(1,x)), ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const fade=(t,a,b,d=.4)=>clamp((t-a)/d)*clamp((b-t)/d);
const text=(g,x,y,size,fill,t,weight=600)=>el(g,'text',{x,y,'text-anchor':'middle','font-size':size,'font-weight':weight,fill},t);
function card(g,href,x,y,w,h,colour,edge){el(g,'rect',{x,y,width:w,height:h,fill:'#fff',stroke:colour||'none','stroke-width':colour?edge:0});el(g,'image',{href,x:x+4,y:y+4,width:w-8,height:h-8})}
function pill(g,y,t,size=48,fill='#ffd43b'){const w=t.length*size*.56+90;el(g,'rect',{x:960-w/2,y,width:w,height:size*1.9,rx:14,fill:'#1d1d22','fill-opacity':.95});text(g,960,y+size*1.28,size,fill,t)}
el(svg,'rect',{width:1920,height:1080,fill:'#2b2b30'});

// the wall: 10 x 8, oldest first
const wall=el(svg,'g',{});
const tiles=D.wall.map((href,i)=>{const g=el(wall,'g',{});card(g,href,(i%10)*192+6,Math.floor(i/10)*135+6,180,123);return g});
const rings=D.matches.map(m=>el(wall,'rect',{x:(m.i%10)*192+4,y:Math.floor(m.i/10)*135+4,width:184,height:127,fill:'none',stroke:m.colour,'stroke-width':9}));
const count=el(svg,'g',{});pill(count,910,'80 past puzzles',54,'#fff');
const four=el(svg,'g',{});pill(four,910,'Four of them match',54);

// one match at a time
const singles=D.matches.map(m=>{const g=el(svg,'g',{});
  el(g,'rect',{width:1920,height:1080,fill:'#2b2b30','fill-opacity':.93});
  text(g,500,130,40,'#c9c9d1',`Page ${m.page}, December 2026`,400);text(g,1420,130,40,'#c9c9d1',m.date,600);
  card(g,m.ours,140,170,720,720,m.colour,14);card(g,D.wall[m.i],1060,170,720,720,m.colour,14);
  text(g,960,1000,76,'#fff',m.name,700);return g});

// all four in date order
const row=el(svg,'g',{});
el(row,'rect',{width:1920,height:1080,fill:'#2b2b30'});
const ticks=D.matches.map((m,i)=>{const x=75+i*455;
  card(row,m.ours,x+35,90,335,310,m.colour,10);card(row,D.wall[m.i],x+35,425,335,310,m.colour,10);
  text(row,x+202,795,38,'#fff',m.name);text(row,x+202,845,34,'#c9c9d1',m.date,400);
  return text(row,x+202,915,40,'#6ee7a8','✓ one answer')});
const notes=[[17.6,21,'Oldest to newest. Time marches on.'],[21,25.6,'A solver for each, built with AI and code'],[25.6,27.8,'Rules checked, exploring made faster'],[27.8,END+1,'That leaves page five.']]
  .map(([a,b,t])=>{const g=el(svg,'g',{});pill(g,955,t,44);return{a,b,g}});

function frame(t){
  // pull back from a 3 x 2 patch in the top left to the whole wall
  const k=1+2.33*(1-ease(clamp((t-.3)/2.7)));
  wall.setAttribute('transform',`scale(${k})`);
  const dim=clamp((t-3.2)/.5), hit=new Set(D.matches.map(m=>m.i));
  tiles.forEach((g,i)=>g.setAttribute('opacity',hit.has(i)?1:1-.75*dim));
  rings.forEach((r,i)=>r.setAttribute('opacity',clamp((t-3.4-i*.25)/.3)));
  count.setAttribute('opacity',fade(t,1.4,3.3,.3)); four.setAttribute('opacity',fade(t,3.4,5.5,.3));
  singles.forEach((g,i)=>g.setAttribute('opacity',clamp((t-5.5-i*3)/.35)*(t<(i<3?8.85+i*3:17.9)?1:0)));
  row.setAttribute('opacity',clamp((t-17.5)/.4));
  for(const{a,b,g}of notes)g.setAttribute('opacity',t>=a&&t<b?clamp((t-a)/.3):0);
  ticks.forEach((x,i)=>x.setAttribute('opacity',clamp((t-23-i*.3)/.3)));
}
window.DURATION=END; frame(0);
if(!navigator.webdriver&&!location.hash){let t0=performance.now();const tick=now=>{frame(Math.min(END,(now-t0)/1000));requestAnimationFrame(tick)};requestAnimationFrame(tick);
  onclick=()=>t0=performance.now()}
</script>'''
open("wall.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(data)))
