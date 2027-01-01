"""intro.html: title card on the puzzle photo, then who Jane Street is (run: ../.venv/bin/python intro.py)."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: opening</title>
<style>body{margin:0;background:#2b2b30;font-family:system-ui}svg{display:block;width:100vw;height:100vh}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<script>
const NS='http://www.w3.org/2000/svg', END=28;
function el(p,tag,a,t){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(t!==undefined)e.textContent=t;p.appendChild(e);return e}
const clamp=x=>Math.max(0,Math.min(1,x)), ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const text=(g,x,y,size,fill,t,weight=600)=>el(g,'text',{x,y,'text-anchor':'middle','font-size':size,'font-weight':weight,fill},t);
el(svg,'rect',{width:1920,height:1080,fill:'#2b2b30'});
const lines=el(svg,'g',{stroke:'#46464f','stroke-width':2});
const grid=[];
for(let x=0;x<=1920;x+=120)grid.push(el(lines,'line',{x1:x,x2:x,y1:0,y2:1080}));
for(let y=60;y<=1080;y+=120)grid.push(el(lines,'line',{x1:0,x2:1920,y1:y,y2:y}));

// who they are
const who=el(svg,'g',{});
el(who,'rect',{x:260,y:330,width:1400,height:420,rx:18,fill:'#2b2b30'});
text(who,960,500,130,'#fff','Jane Street',700);
text(who,960,600,48,'#ff9a3c','Quantitative trading firm · founded 2000');
text(who,960,680,34,'#c9c9d1','One of the world’s largest market makers',400);

// their own words: each line is [text, highlighted]
function quote(rows){
  const g=el(svg,'g',{});
  el(g,'rect',{x:150,y:230,width:1620,height:620,rx:18,fill:'#2b2b30'});
  const marks=[];
  rows.forEach((row,i)=>{const y=410+i*100, t=el(g,'text',{x:960,y,'text-anchor':'middle','font-size':58,fill:'#fff'});
    for(const[s,hot]of row){const span=el(t,'tspan',{},s);if(hot)marks.push(span)}});
  text(g,960,790,32,'#c9c9d1','janestreet.com/puzzles, “Why Puzzles”',400);
  return {g,marks};
}
const q1=quote([[['“The act of solving puzzles, though that might']],[['seem abstract, '],['is intrinsic to the work we do',1]],[['at Jane Street.”']]]);
const q2=quote([[['“… puzzles with and without '],['clear answers',1],[',']],[['puzzles with and without']],[['clearly defined rules',1],[' …”']]]);

// the photo and its title card
const photo=el(svg,'g',{});
el(photo,'rect',{width:1920,height:1080,fill:'#111'});
const pic=el(photo,'image',{href:'puzzle-photo.jpg',width:1920,height:1081});
const credit=el(photo,'g',{});
el(credit,'rect',{x:1500,y:1036,width:420,height:44,fill:'#000','fill-opacity':.65});
text(credit,1710,1066,24,'#fff','Puzzle and photo: Jane Street',400);
const card=el(photo,'g',{});
el(card,'rect',{x:360,y:640,width:1200,height:340,rx:16,fill:'#1d1d22','fill-opacity':.94});
el(card,'rect',{x:360,y:640,width:1200,height:12,fill:'#ff9a3c'});
text(card,960,800,140,'#fff','Shadowboxing',700);
const hooks=['Five grids.','Two handwritten notes.'];
const hook=el(card,'text',{x:960,y:875,'text-anchor':'middle','font-size':46,fill:'#ff9a3c','font-weight':600});
const spans=hooks.map(h=>el(hook,'tspan',{},h+' '));
const sub=text(card,960,945,36,'#c9c9d1','A puzzle from December 2026',400);

const fade=(t,a,b,d=.5)=>clamp((t-a)/d)*clamp((b-t)/d);
function frame(t){
  // photo: opening 0-8, then again to close 26-28
  photo.setAttribute('opacity',t<14?clamp((8.5-t)/.5):clamp((t-25.5)/.5));
  const k=1+.04*clamp(t/8);
  pic.setAttribute('transform',`translate(960,540) scale(${t<14?k:1}) translate(-960,-540)`);
  card.setAttribute('opacity',t<14?1:0); credit.setAttribute('opacity',t<14?0:1);
  spans.forEach((s,i)=>s.setAttribute('fill-opacity',t<.2?1:t<1?0:clamp((t-1-i*1.3)/.3)));
  sub.textContent=t>=6?'Let’s take a closer look.':t>=4.6?'Together, they spell a short phrase.':'A puzzle from December 2026';
  grid.forEach((l,i)=>{const m=ease(clamp((t-8.3-(i%9)*.12)/1.6)), n=l.getTotalLength();l.setAttribute('stroke-dasharray',n);l.setAttribute('stroke-dashoffset',n*(1-m))});
  who.setAttribute('opacity',fade(t,8.4,13.2));
  q1.g.setAttribute('opacity',fade(t,13.2,19.2)); q2.g.setAttribute('opacity',fade(t,19.2,26));
  q1.marks.forEach(s=>s.setAttribute('fill',t>=15.5?'#ffd43b':'#fff'));
  q2.marks.forEach((s,i)=>s.setAttribute('fill',t>=21+i*2?'#ffd43b':'#fff'));
}
window.DURATION=END; frame(0);
if(!navigator.webdriver&&!location.hash){let t0=performance.now();const tick=now=>{frame(Math.min(END,(now-t0)/1000));requestAnimationFrame(tick)};requestAnimationFrame(tick);
  onclick=()=>t0=performance.now()}
</script>'''
open("intro.html", "w").write(PAGE)
