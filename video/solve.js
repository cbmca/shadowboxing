// Shared look for the four solving sections (page1-4.html load this with <script src="solve.js">).
// Grid area: 1000x1000 at (40,40). Side panel: x 1100..1880. Shaded cells use SHADE, as in slide.html.
const NS='http://www.w3.org/2000/svg', SHADE='#3d3d4c';
function el(p,tag,a,t){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(t!==undefined)e.textContent=t;p.appendChild(e);return e}
const clamp=x=>Math.max(0,Math.min(1,x)), ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const text=(g,x,y,size,fill,t,weight=600,anchor='middle')=>el(g,'text',{x,y,'text-anchor':anchor,'font-size':size,'font-weight':weight,fill},t);

// n = cells per side. Returns {board, S, note(main, sub)}: draw the grid inside board, in pixels 0..1000.
function layout({page,name,date,colour,concept,n}){
  el(svg,'rect',{width:1920,height:1080,fill:'#2b2b30'});
  el(svg,'rect',{x:24,y:24,width:1032,height:1032,fill:colour});
  el(svg,'rect',{x:40,y:40,width:1000,height:1000,fill:'#fff'});
  const board=el(svg,'g',{transform:'translate(40,40)'});
  text(svg,1100,130,44,'#c9c9d1',`Page ${page}`,400,'start');
  text(svg,1100,220,76,'#fff',name,700,'start');
  text(svg,1100,280,40,'#c9c9d1',date,400,'start');
  el(svg,'rect',{x:1100,y:340,width:concept.length*22+70,height:72,rx:10,fill:'#ff9a3c'});
  text(svg,1135,389,38,'#1d1d22',concept,700,'start');
  const main=text(svg,1100,620,54,'#ffd43b','',700,'start'), sub=text(svg,1100,700,40,'#fff','',400,'start');
  return {board,S:1000/n,note(a,b=''){main.textContent=a;sub.textContent=b}};
}
// Call last: sets DURATION for the renderer and plays live in a normal browser.
function play(END){
  window.DURATION=END; frame(0);
  if(!navigator.webdriver&&!location.hash){let t0=performance.now();const tick=now=>{frame(Math.min(END,(now-t0)/1000));requestAnimationFrame(tick)};requestAnimationFrame(tick);
    onclick=()=>t0=performance.now()}
}
