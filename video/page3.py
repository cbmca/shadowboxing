"""page3.html: Choco Banana, the rules shown on the solution, then the solve (run: ../.venv/bin/python page3.py)."""
import json, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
walk = json.loads(re.search(r"const D = (.*?);\n", open("../solvers/walkthrough3.html").read()).group(1))
shaded = {tuple(x) for x in json.load(open("../solvers/solution3.json"))["shaded"]}
numbers = json.load(open("../solvers/grids.json"))["page3"]["numbers"]
num = {(r, c): v for r, c, v in numbers}

def near(r, c):
    return [(a, b) for a, b in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)) if 0 <= a < 12 and 0 <= b < 12]
def group(start):
    g, todo = {start}, [start]
    while todo:
        for n in near(*todo.pop()):
            if n not in g and (n in shaded) == (start in shaded):
                g.add(n); todo.append(n)
    return g
def rectangle(g):
    rows, cols = [r for r, _ in g], [c for _, c in g]
    return len(g) == (max(rows)-min(rows)+1) * (max(cols)-min(cols)+1)
# the whole solution obeys all three rules
for r in range(12):
    for c in range(12):
        g = group((r, c))
        assert rectangle(g) == ((r, c) in shaded) and all(num[p] == len(g) for p in g if p in num)

def border(g):  # the complete shaded groups touching an unshaded one, so no half rectangle is ever shown
    return sorted(set().union(*(group(n) for p in g for n in near(*p) if n in shaded)))
rect, never, counted = group((4, 4)), group((2, 3)), group((6, 0))
assert rect <= shaded and len(rect) == 20 and not rectangle(never) and len(counted) == 9 == num[6, 0]
race = [x for s in walk["steps"] for x in s["new"]]
assert {(r, c) for r, c, v in race if v} == shaded and len({(r, c) for r, c, _ in race}) == len(race)
data = dict(numbers=numbers, race=race, shaded=sorted(shaded), rect=sorted(rect), never=sorted(never),
            neverBorder=border(never), counted=sorted(counted), countedBorder=border(counted))

PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: page 3</title>
<style>body{margin:0;background:#2b2b30;font-family:system-ui}svg{display:block;width:100vw;height:100vh}</style>
<svg id=svg viewBox="0 0 1920 1080"></svg>
<script src="solve.js"></script>
<script>
const D=/*DATA*/;
const {board,S,note}=layout({page:3,name:'Choco Banana',date:'Jul 2023',colour:'#e8a09a',concept:'Forbidden shapes',n:12});
const key=(r,c)=>r+','+c;
const square=(g,r,c,fill,o=1)=>el(g,'rect',{x:c*S,y:r*S,width:S,height:S,fill,'fill-opacity':o});
const cells=el(board,'g',{}), demo=el(board,'g',{});
for(let i=0;i<=12;i++){const edge=!(i%12);for(const a of[{x1:0,y1:i*S,x2:1000,y2:i*S},{x1:i*S,y1:0,x2:i*S,y2:1000}])el(board,'line',{...a,stroke:edge?'#111':'#9a9a9a','stroke-width':edge?6:2})}
const marks=el(board,'g',{}), digits={};
for(const[r,c,v]of D.numbers)digits[key(r,c)]=text(board,c*S+S/2,r*S+S/2+14,40,'#111',v);

// outline of a set of cells: every side that faces a cell outside the set
function outline(g,list,colour){const has=new Set(list.map(([r,c])=>key(r,c)));let d='';
  for(const[r,c]of list){const x=c*S,y=r*S;
    if(!has.has(key(r-1,c)))d+=`M${x},${y}h${S}`;if(!has.has(key(r+1,c)))d+=`M${x},${y+S}h${S}`;
    if(!has.has(key(r,c-1)))d+=`M${x},${y}v${S}`;if(!has.has(key(r,c+1)))d+=`M${x+S},${y}v${S}`}
  el(g,'path',{d,fill:'none',stroke:colour,'stroke-width':10,'stroke-linecap':'square'})}
const group=()=>el(demo,'g',{});
const d1=group(), d2=group(), d3=group();
for(const[r,c]of D.rect)square(d1,r,c,SHADE);
outline(d1,D.rect,'#ffb000');
for(const[r,c]of D.neverBorder)square(d2,r,c,SHADE);
for(const[r,c]of D.never)square(d2,r,c,'#ffd9d4');
outline(d2,D.never,'#e03131');
for(const[r,c]of D.countedBorder)square(d3,r,c,SHADE);
const tally=D.counted.map(([r,c])=>square(d3,r,c,'#ffe27a'));
outline(d3,D.counted,'#ffb000');

// the past puzzle it comes from
const thumb=el(svg,'g',{});
el(thumb,'rect',{x:1100,y:750,width:300,height:300,fill:'#fff'});
el(thumb,'image',{href:'../solvers/archive/choco-banana.png',x:1108,y:758,width:284,height:284});

const RACE=19.3, SOLVED=21.8;
const fade=(t,a,b)=>clamp((t-a)/.3)*clamp((b-t)/.3);
function frame(t){
  thumb.setAttribute('opacity',clamp((t-6)/.4));
  d1.setAttribute('opacity',fade(t,8,11)); d2.setAttribute('opacity',fade(t,11,14)); d3.setAttribute('opacity',fade(t,14,19.2));
  const counted=Math.floor(clamp((t-14.6)/3)*tally.length+1e-9);
  tally.forEach((s,i)=>s.setAttribute('opacity',i<counted?1:0));

  cells.replaceChildren(); marks.replaceChildren();
  const done=Math.round(clamp((t-RACE)/(SOLVED-RACE))*D.race.length), dark=new Set();
  for(const[r,c,v]of D.race.slice(0,done)){
    if(v){square(cells,r,c,SHADE);dark.add(key(r,c))}
    else if(t<SOLVED&&!digits[key(r,c)])el(marks,'circle',{cx:c*S+S/2,cy:r*S+S/2,r:7,fill:'#9a9a9a'})}
  const demoDark=t>=8&&t<11?D.rect:t>=11&&t<14?D.neverBorder:t>=14&&t<19.2?D.countedBorder:[];
  for(const[r,c]of demoDark)dark.add(key(r,c));
  for(const k in digits)digits[k].setAttribute('fill',dark.has(k)?'#fff':'#111');

  if(t<6)note('What’s forbidden?');
  else if(t<8)note('Choco Banana','A past puzzle type');
  else if(t<11)note('Shaded groups:','always rectangles');
  else if(t<14)note('Unshaded groups:','never rectangles');
  else if(t<19.2)note('Number = group size',counted?`Count: ${counted}`:'');
  else if(t<SOLVED)note('Solving…');
  else note('1 solution');
}
play(24);
</script>'''
open("page3.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(data)))
print("wrote page3.html; shaded cells:", len(shaded), "race cells:", len(race))
