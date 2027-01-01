"""hook.html: page 4's flat shape folds into a box and turns (run: ../.venv/bin/python hook.py)."""
import json, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
face = json.loads(re.search(r"const D\s*=\s*(\{.*\});", open("../solvers/walkthrough4.html").read()).group(1))["face"]

PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: hook</title>
<style>body{margin:0;background:#1d1d22;font-family:system-ui}svg{display:block;width:100vw;height:100vh}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<script src="solve.js"></script>
<script>
const FACE=/*DATA*/, COLORS=['#ffc9c9','#ffe066','#b2f2bb','#a5d8ff','#d0bfff','#ffd8a8'];
el(svg,'rect',{width:1920,height:1080,fill:'#1d1d22'});
const box=el(svg,'g',{});
const line=text(svg,960,1000,58,'#fff','',600);
const key=(r,c)=>r+','+c, cells=Object.keys(FACE).map(k=>k.split(',').map(Number)), lerp=(a,b,m)=>a+(b-a)*m;
// spanning tree of the cells; each edge that changes face is a 90 degree hinge
const parent=new Map([[key(...cells[0]),null]]), queue=[cells[0]];
while(queue.length){const[r,c]=queue.shift();
  for(const[dr,dc]of[[-1,0],[1,0],[0,-1],[0,1]]){const k=key(r+dr,c+dc);if(k in FACE&&!parent.has(k)){parent.set(k,{r,c,dr,dc});queue.push([r+dr,c+dc])}}}
function place(point,k,angle){let[x,y,z]=point;
  for(let e=parent.get(k);e;k=key(e.r,e.c),e=parent.get(k)){
    if(FACE[k]===FACE[key(e.r,e.c)])continue;
    const s=(x-e.c-.5-e.dc/2)*e.dc+(y-e.r-.5-e.dr/2)*e.dr, s2=s*Math.cos(angle)+z*Math.sin(angle);
    z=-s*Math.sin(angle)+z*Math.cos(angle);x+=(s2-s)*e.dc;y+=(s2-s)*e.dr;}
  return[x,y,z]}
// cells arrive in a diagonal sweep
const order=[...cells].sort((a,b)=>a[0]+a[1]-b[0]-b[1]).map(p=>key(...p)), LINES=[[3,7.6,'What if nobody told you the rules?'],[12.4,17,'There is a message hidden in this puzzle.']];

function frame(t){
  box.replaceChildren();
  const f=ease(clamp((t-5)/6.5)), angle=f*Math.PI/2, yaw=.6*f+Math.max(0,t-10)*.38, pitch=-.6*f, scale=lerp(52,128,f*f);
  const quads=cells.map(([r,c])=>{const k=key(r,c);return{k,pts:[[c,r],[c+1,r],[c+1,r+1],[c,r+1],[c+.5,r+.5]].map(([x,y])=>place([x,y,0],k,angle))}});
  const all=quads.flatMap(q=>q.pts);
  const centre=[0,1,2].map(i=>lerp([8,8,0][i],(Math.min(...all.map(p=>p[i]))+Math.max(...all.map(p=>p[i])))/2,f));
  for(const q of quads)q.v=q.pts.map(p=>{let[x,y,z]=p.map((v,i)=>v-centre[i]);
    [x,z]=[x*Math.cos(yaw)+z*Math.sin(yaw),-x*Math.sin(yaw)+z*Math.cos(yaw)];
    [y,z]=[y*Math.cos(pitch)-z*Math.sin(pitch),y*Math.sin(pitch)+z*Math.cos(pitch)];
    return[x*scale,y*scale,z]});
  const reach=Math.max(...quads.flatMap(q=>q.v.map(p=>Math.abs(p[1])))), fit=Math.min(1,440/reach);
  quads.sort((a,b)=>a.v[4][2]-b.v[4][2]);
  for(const q of quads){
    const[a,b,,d]=q.v, e=[0,1,2].map(i=>(b[i]-a[i])/(i<2?scale:1)), g=[0,1,2].map(i=>(d[i]-a[i])/(i<2?scale:1));
    const nx=e[1]*g[2]-e[2]*g[1], ny=e[2]*g[0]-e[0]*g[2], nz=e[0]*g[1]-e[1]*g[0];
    const light=Math.abs(-.3*nx-.6*ny+.74*nz)/Math.hypot(nx,ny,nz)||0;
    const pts=q.v.slice(0,4).map(([x,y])=>(960+x*fit)+','+(485+y*fit)).join(' ');
    const seen=clamp((t-.4-order.indexOf(q.k)/order.length*2.8)/.5);
    el(box,'polygon',{points:pts,fill:COLORS[FACE[q.k]],stroke:'#1d1d22','stroke-width':2,opacity:seen});
    el(box,'polygon',{points:pts,fill:'#000',opacity:.38*(1-light)*f});
  }
  const l=LINES.find(([a,b])=>t>=a&&t<b);
  line.textContent=l?l[2]:''; line.setAttribute('opacity',l?clamp((t-l[0])/.6)*clamp((l[1]-t)/.6):0);
}
play(17);
</script>'''
open("hook.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(face, separators=(",", ":"))))
