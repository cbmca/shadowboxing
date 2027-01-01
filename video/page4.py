"""page4.html: section S6, Shut the Box, then the fold (run: ../.venv/bin/python page4.py)."""
import json, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = json.loads(re.search(r"const D\s*=\s*(\{.*\});", open("../solvers/walkthrough4.html").read()).group(1))
kept = {tuple(map(int, k.split(","))) for k in D["face"]}
assert kept == {tuple(x) for x in json.load(open("../solvers/solution4.json"))[0]["kept"]}
NUM, ARROW = (6, 8), None
n = D["n"]
value = next(v for r, c, v in D["numbers"] if (r, c) == NUM)
assert value == sum((NUM[0] + i, NUM[1] + j) in kept for i in (-1, 0, 1) for j in (-1, 0, 1))
def distance(r, c, way):
    dr, dc = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}[way]
    for d in range(1, n):
        if (r + dr * d, c + dc * d) in kept: return d
    return 99
for r, c, ways in D["arrows"]:  # every arrow names exactly the nearest kept cells
    dist = {w: distance(r, c, w) for w in "UDLR"}
    assert (r, c) not in kept and set(ways) == {w for w in "UDLR" if dist[w] == min(dist.values())}
    d = dist[ways[0]]
    if len(ways) == 1 and d > 1 and 2 <= r <= 13 and 2 <= c <= 13 and (not ARROW or d > ARROW["d"]):
        ARROW = dict(r=r, c=c, way=ways, d=d)
assert ARROW
D.update(num=dict(r=NUM[0], c=NUM[1], v=value), arrow=ARROW,
         order=[x for s in D["steps"] for x in s["new"]])
del D["steps"]

PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: page 4</title>
<style>body{margin:0;background:#2b2b30;font-family:system-ui}svg{display:block;width:100vw;height:100vh}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<script src="solve.js"></script>
<script>
const D=/*DATA*/, COLORS=['#ffc9c9','#ffe066','#b2f2bb','#a5d8ff','#d0bfff','#ffd8a8'], CUT='#dcdce2';
const {board,S,note}=layout({page:4,name:'Shut the Box',date:'Nov 2025',colour:'#e8590c',concept:'Flat to solid',n:D.n});
const key=(r,c)=>r+','+c;
const grey=new Map(D.grey.map(([r,c,k])=>[key(r,c),k])), numbers=new Map(D.numbers.map(([r,c,v])=>[key(r,c),v]));

// the flat sheet
const flat=el(board,'g',{}), fills=new Map(), inks=new Map();
for(let r=0;r<D.n;r++)for(let c=0;c<D.n;c++)fills.set(key(r,c),el(flat,'rect',{x:c*S,y:r*S,width:S,height:S,fill:'#fff'}));
for(const[k,kind]of grey){const[r,c]=k.split(',').map(Number);el(flat,kind==='circle'?'circle':'rect',kind==='circle'?{cx:c*S+S/2,cy:r*S+S/2,r:S*.4,fill:'#bbb'}:{x:c*S+8,y:r*S+8,width:S-16,height:S-16,fill:'#bbb'})}
for(let i=0;i<=D.n;i++){const w=i%D.n?1.5:5,stroke=i%D.n?'#9a9a9a':'#111';el(flat,'line',{x1:0,x2:1000,y1:i*S,y2:i*S,stroke,'stroke-width':w});el(flat,'line',{y1:0,y2:1000,x1:i*S,x2:i*S,stroke,'stroke-width':w})}
for(const[k,v]of numbers){const[r,c]=k.split(',').map(Number);inks.set(k,[text(flat,c*S+S/2,r*S+S/2+12,34,'#111',v)])}
for(const[r,c,dirs]of D.arrows){const x=c*S+S/2,y=r*S+S/2,parts=[];
  for(const d of dirs){const[dx,dy]={U:[0,-1],D:[0,1],L:[-1,0],R:[1,0]}[d];
    parts.push(el(flat,'line',{x1:x,y1:y,x2:x+dx*15,y2:y+dy*15,stroke:'#111','stroke-width':4}),
      el(flat,'path',{d:`M${x+dx*25},${y+dy*25}L${x+dx*13-dy*8},${y+dy*13+dx*8}L${x+dx*13+dy*8},${y+dy*13-dx*8}Z`,fill:'#111'}))}
  inks.set(key(r,c),parts)}

// demo marks
const ring=(p,x,y,w,h,colour,sw=8)=>el(p,'rect',{x,y,width:w,height:h,fill:'none',stroke:colour,'stroke-width':sw,rx:6});
const cutCell=D.arrow, cutRing=ring(board,cutCell.c*S,cutCell.r*S,S,S,'#e8590c');
const block=ring(board,(D.num.c-1)*S,(D.num.r-1)*S,3*S,3*S,'#ff9a3c',10);
const step={U:[-1,0],D:[1,0],L:[0,-1],R:[0,1]}[D.arrow.way], target=[D.arrow.r+step[0]*D.arrow.d,D.arrow.c+step[1]*D.arrow.d];
const mid=(r,c)=>[c*S+S/2,r*S+S/2];
const pointer=el(board,'line',{stroke:'#e8590c','stroke-width':10,'stroke-linecap':'round'}), hit=ring(board,target[1]*S,target[0]*S,S,S,'#e8590c');
const marks=['circle','square'].map(kind=>{const g=el(board,'g',{});for(const[r,c,k]of D.grey)if(k===kind)ring(g,c*S,r*S,S,S,'#e8590c');return g});

// the 3x3 around the number, kept cells first
const around=[];for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)around.push([D.num.r+i,D.num.c+j]);
const inShape=([r,c])=>key(r,c) in D.face, counted=around.filter(inShape), dropped=around.filter(p=>!inShape(p));

// folding: a spanning tree of the kept cells; each tree edge that changes face is a 90 degree hinge
const cells=Object.keys(D.face).map(k=>k.split(',').map(Number)), parent=new Map([[key(...cells[0]),null]]), queue=[cells[0]];
while(queue.length){const[r,c]=queue.shift();
  for(const[dr,dc]of[[-1,0],[1,0],[0,-1],[0,1]]){const k=key(r+dr,c+dc);if(k in D.face&&!parent.has(k)){parent.set(k,{r,c,dr,dc});queue.push([r+dr,c+dc])}}}
function place(point,k,angle){let[x,y,z]=point;
  for(let e=parent.get(k);e;k=key(e.r,e.c),e=parent.get(k)){
    if(D.face[k]===D.face[key(e.r,e.c)])continue;
    const s=(x-e.c-.5-e.dc/2)*e.dc+(y-e.r-.5-e.dr/2)*e.dr, s2=s*Math.cos(angle)+z*Math.sin(angle);
    z=-s*Math.sin(angle)+z*Math.cos(angle);x+=(s2-s)*e.dc;y+=(s2-s)*e.dr;}
  return[x,y,z]}
const box=el(board,'g',{}), lerp=(a,b,m)=>a+(b-a)*m;
const mix=(a,b,m)=>'#'+[1,3,5].map(i=>Math.round(lerp(parseInt(a.slice(i,i+2),16),parseInt(b.slice(i,i+2),16),m)).toString(16).padStart(2,'0')).join('');
function drawBox(f,spin,tint){
  box.replaceChildren();
  const angle=f*Math.PI/2, yaw=.6*f+spin*2*Math.PI, pitch=-.6*f, scale=lerp(S,112,f*f*f);
  const quads=cells.map(([r,c])=>{const k=key(r,c);return{k,pts:[[c,r],[c+1,r],[c+1,r+1],[c,r+1],[c+.5,r+.5]].map(([x,y])=>place([x,y,0],k,angle))}});
  const all=quads.flatMap(q=>q.pts);
  // starts exactly on the sheet, drifts to the middle of the box as it folds
  const centre=[0,1,2].map(i=>lerp([D.n/2,D.n/2,0][i],(Math.min(...all.map(p=>p[i]))+Math.max(...all.map(p=>p[i])))/2,f));
  for(const q of quads)q.v=q.pts.map(p=>{let[x,y,z]=p.map((v,i)=>v-centre[i]);
    [x,z]=[x*Math.cos(yaw)+z*Math.sin(yaw),-x*Math.sin(yaw)+z*Math.cos(yaw)];
    [y,z]=[y*Math.cos(pitch)-z*Math.sin(pitch),y*Math.sin(pitch)+z*Math.cos(pitch)];
    return[500+x*scale,500+y*scale,z]});
  // never let a swinging flap leave the card
  const reach=Math.max(...quads.flatMap(q=>q.v.flatMap(p=>[Math.abs(p[0]-500),Math.abs(p[1]-500)]))), fit=Math.min(1,500/reach);
  for(const q of quads)for(const p of q.v){p[0]=500+(p[0]-500)*fit;p[1]=500+(p[1]-500)*fit}
  quads.sort((a,b)=>a.v[4][2]-b.v[4][2]);
  for(const q of quads){
    const[a,b,,d]=q.v, e=[0,1,2].map(i=>(b[i]-a[i])/(i<2?scale:1)), g=[0,1,2].map(i=>(d[i]-a[i])/(i<2?scale:1));
    const nx=e[1]*g[2]-e[2]*g[1], ny=e[2]*g[0]-e[0]*g[2], nz=e[0]*g[1]-e[1]*g[0];
    const light=Math.abs(-.3*nx-.6*ny+.74*nz)/Math.hypot(nx,ny,nz)||0;
    const pts=q.v.slice(0,4).map(([x,y])=>x+','+y).join(' ');
    el(box,'polygon',{points:pts,fill:mix('#3d3d4c',COLORS[D.face[q.k]],tint),stroke:'#333','stroke-width':1.5});
    el(box,'polygon',{points:pts,fill:'#000','fill-opacity':.35*(1-light)*tint});
    const[x,y]=q.v[4];
    // marks lie in the face, so they shear with it
    const m=el(box,'g',{transform:`matrix(${b[0]-a[0]},${b[1]-a[1]},${d[0]-a[0]},${d[1]-a[1]},${x},${y})`});
    if(grey.get(q.k)==='circle')el(m,'circle',{r:.38,fill:'#999'});
    if(grey.get(q.k)==='square')el(m,'rect',{x:-.3,y:-.3,width:.6,height:.6,fill:'#999'});
    if(numbers.has(q.k))text(m,0,.2,.56,mix('#ffffff','#111111',grey.has(q.k)?1:tint),numbers.get(q.k));
  }
}

function frame(t){
  // which cells are decided: the demos first, then the race through every solving step
  const state=new Map();
  if(t>=2.2)state.set(key(D.arrow.r,D.arrow.c),0);
  if(t>=5.4)state.set(key(D.num.r,D.num.c),1);
  const shown=Math.floor(Math.max(0,t-6.6)/.35);
  counted.slice(0,shown).forEach(p=>state.set(key(...p),1));
  if(t>=6.6+counted.length*.35+.2)dropped.forEach(p=>state.set(key(...p),0));
  if(t>=13.6)state.set(key(...target),1);
  const raced=Math.floor(D.order.length*clamp((t-22.1)/2.5));
  for(const[r,c,v]of D.order.slice(0,raced))state.set(key(r,c),v);
  for(const[k,rect]of fills){const v=state.get(k);rect.setAttribute('fill',v===1?'#3d3d4c':v===0?CUT:'#fff');
    const ink=v===1&&!grey.has(k)?'#fff':'#111';
    for(const p of inks.get(k)||[])p.setAttribute(p.tagName==='line'?'stroke':'fill',ink)}

  cutRing.setAttribute('opacity',t>=1.6&&t<4.8?1:t>=11&&t<16?1:0);
  block.setAttribute('opacity',t>=5.4&&t<10.8?1:0);
  const grow=ease(clamp((t-12.2)/1.2)), [x1,y1]=mid(D.arrow.r,D.arrow.c), [x2,y2]=mid(...target);
  for(const[k,v]of Object.entries({x1,y1,x2:x1+(x2-x1)*grow,y2:y1+(y2-y1)*grow}))pointer.setAttribute(k,v);
  pointer.setAttribute('opacity',t>=12.2&&t<16?1:0); hit.setAttribute('opacity',t>=13.6&&t<16?1:0);
  marks[0].setAttribute('opacity',t>=16&&t<19?1:0); marks[1].setAttribute('opacity',t>=19&&t<22?1:0);

  // fold: cut cells drop away, faces take their colours, one full turn
  const folding=t>=24.9, gone=clamp((t-24.6)/.3);
  flat.setAttribute('opacity',folding?0:1);
  for(const[k,rect]of fills)if(state.get(k)===0&&gone){rect.setAttribute('fill',mix(CUT,'#ffffff',gone));for(const p of inks.get(k)||[])p.setAttribute('opacity',1-gone)}else for(const p of inks.get(k)||[])p.setAttribute('opacity',1);
  if(folding)drawBox(ease(clamp((t-25.2)/2.4)),ease(clamp((t-27.6)/2.4)),clamp((t-24.9)/.6));else box.replaceChildren();

  if(t<5)note('Cut, then fold',t>=2.2?'Some cells are cut away':'');
  else if(t<11)note('Counts its 3 × 3',shown?`${Math.min(shown,counted.length)} of ${D.num.v} cells stay`:`This one says ${D.num.v}`);
  else if(t<16)note('Nearest kept cell','Arrow cells are cut');
  else if(t<19)note('Opposite faces','Grey circles');
  else if(t<22)note('Side by side, in pairs','Grey squares');
  else if(t<25.2)note('The flat shape','');
  else if(t<30)note(D.dims.join(' × ')+' box','');
  else note(D.dims.join(' × ')+' box','1 solution');
}
play(32);
</script>'''
open("page4.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(D, separators=(",", ":"))))
print("arrow", ARROW, "number", D["num"], "decided", len(D["order"]), "of", n * n)
