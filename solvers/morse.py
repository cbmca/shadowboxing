"""morse.html: animate page 5's shadowed grid being read as Morse, rows then columns."""
import json
P5 = {(r, c): s for r, c, s in json.load(open("grids.json"))["page5"]["symbols"]}
p3 = """......#....#
..####.#...#
##.....#...#
##.....#...#
..#####.##.#
..#####.##.#
..#####.##.#
..#####...#.
.#.....##.#.
#.####.##.#.
#.####...#..
#.....###...""".split()
s1 = {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}
s2 = {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}
s3 = {(r, c) for r, row in enumerate(p3) for c, ch in enumerate(row) if ch == "#"}
s4 = {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}
# (sheet, first page-5 row, col, height, width, first sheet row, col, page number)
blocks = [(s1, 0, 5, 5, 6, 12, 0, 1), (s2, 0, 0, 6, 5, 7, 8, 2), (s3, 6, 0, 5, 6, 0, 6, 3), (s4, 5, 6, 6, 5, 0, 0, 4)]
shadow = {(r0 + i, c0 + j): page for sheet, r0, c0, h, w, sr, sc, page in blocks
          for i in range(h) for j in range(w) if (sr + i, sc + j) in sheet}

LETTERS = dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(), "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
PUNCT = {"short-": "-", "comma": ",", "small-dot": "."}

def read(cells, across):
    seen = [(g, P5[g]) for g in cells if g in P5 and g not in shadow]
    assert not any(s.isdigit() for _, s in seen), "a number is showing"
    if len(seen) == 1 and seen[0][1] in PUNCT:
        return [], PUNCT[seen[0][1]], "Only a punctuation mark is showing, so it is read as itself."
    if not seen:
        return [], " ", "Nothing is showing, so this is a space."
    wide = "-" if across else "."
    parts = []
    for g, s in seen:
        sym = {"-": wide, "|": "." if across else "-", "black": "-"}.get(s, ".")
        parts.append([g[0], g[1], sym])
    code = "".join(p[2] for p in parts)
    return parts, LETTERS[code], f"{code} is {LETTERS[code]} in Morse."

lines = []
for across in (True, False):
    for i in range(11):
        cells = [(i, j) if across else (j, i) for j in range(11)]
        parts, out, why = read(cells, across)
        lines.append({"name": f"{'Row' if across else 'Column'} {i + 1}", "cells": cells, "parts": parts, "out": out, "why": why})
lines[-1]["why"] = ("Read as Morse, the bar (dash) and period (dot) give N. But the word is already complete, and a bar above a dot "
                    "is a picture of an exclamation mark, so this column is read by its shape: !")
lines[-1]["out"] = "!"
text = "".join(l["out"] for l in lines)
print(text)
data = {"marks": [[r, c, s] for (r, c), s in P5.items()], "shadow": [[r, c, p] for (r, c), p in shadow.items()],
        "lines": lines, "walls": json.load(open("grids.json"))["page5"]["walls"]}

PAGE = r'''<!doctype html><meta charset=utf-8><title>Shadowboxing: reading the Morse</title>
<style>body{font-family:system-ui;margin:24px auto;max-width:1040px;padding:0 16px;background:#fafaf7}
.row{display:flex;gap:28px;flex-wrap:wrap;align-items:flex-start}.side{flex:1;min-width:300px}
button{font-size:15px;padding:6px 14px;margin-right:6px;cursor:pointer}
#code{font:700 56px ui-monospace,monospace;letter-spacing:10px;min-height:66px;margin:8px 0}
#letter{font-size:64px;font-weight:700;color:#c92a2a;min-height:76px}
#msg{font:700 26px ui-monospace,monospace;white-space:pre-wrap}
table{border-collapse:collapse;font-size:14px}td,th{border:1px solid #ccc;padding:3px 8px;text-align:left}</style>
<h1>Reading the Morse</h1>
<div class=row><svg id=grid width=594 height=594 viewBox="0 0 594 594"></svg><div class=side>
<p><button id=back>← Back</button><button id=next>Next →</button><button id=play>Play</button></p>
<h2 id=name></h2><div id=code></div><div id=letter></div><p id=why></p><p>Message so far:</p><div id=msg></div></div></div>
<h2>Every line</h2><table id=all><tr><th>Line<th>Morse<th>Reads as</table>
<script>
const D=/*DATA*/, S=54, svg=document.getElementById('grid'), key=(r,c)=>r+','+c;
const marks=new Map(D.marks.map(([r,c,s])=>[key(r,c),s])), shade=new Map(D.shadow.map(([r,c,p])=>[key(r,c),p]));
let i=0, shown=0, timer=null, anim=[];
function el(tag,a,t){const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const k in a)e.setAttribute(k,a[k]);if(t!==undefined)e.textContent=t;svg.appendChild(e);return e}
function draw(){
  const L=D.lines[i], hot=new Set(L.cells.map(([r,c])=>key(r,c))), used=L.parts.slice(0,shown);
  svg.replaceChildren();
  for(let r=0;r<11;r++)for(let c=0;c<11;c++){
    const k=key(r,c),x=c*S,y=r*S,mx=x+S/2,my=y+S/2,dark=shade.has(k),s=marks.get(k),ink=dark?'#777':'#000';
    el('rect',{x,y,width:S,height:S,fill:dark?'#4a4a58':'#fff',stroke:'#999'});
    if(hot.has(k))el('rect',{x,y,width:S,height:S,fill:'#ffd43b','fill-opacity':dark?.25:.55});
    if(s==='-')el('rect',{x:mx-17,y:my-3,width:34,height:6,fill:ink});
    else if(s==='|')el('rect',{x:mx-3,y:my-17,width:6,height:34,fill:ink});
    else if(s==='black')el('rect',{x:mx-18,y:my-18,width:36,height:36,fill:dark?'#222':'#000'});
    else if(s==='dot')el('circle',{cx:mx,cy:my,r:5,fill:ink});
    else if(s==='short-')el('rect',{x:mx-7,y:my+2,width:14,height:4,fill:ink});
    else if(s==='comma')el('text',{x:mx,y:my+12,'text-anchor':'middle','font-size':34,fill:ink},',');
    else if(s==='small-dot')el('circle',{cx:mx,cy:my+14,r:4,fill:ink});
    else if(s)el('text',{x:mx,y:my+8,'text-anchor':'middle','font-size':22,fill:ink},s);
  }
  for(const [r,c,sym] of used){el('rect',{x:c*S+3,y:r*S+3,width:S-6,height:S-6,fill:'none',stroke:'#c92a2a','stroke-width':4});
    el('text',{x:c*S+S-9,y:r*S+19,'text-anchor':'middle','font-size':22,'font-weight':700,fill:'#c92a2a'},sym==='-'?'−':'•')}
  for(const [a,r,c] of D.walls)el('line',{x1:c*S,y1:r*S,x2:(a==='v'?c:c+1)*S,y2:(a==='v'?r+1:r)*S,stroke:'#000','stroke-width':4});
  const done=shown>=L.parts.length;
  document.getElementById('name').textContent=`${L.name}  (${i+1} of ${D.lines.length})`;
  code.textContent=used.map(p=>p[2]==='-'?'−':'•').join('');
  letter.textContent=done?(L.out===' '?'(space)':i===21?'! (Morse: N)':L.out):'';
  why.textContent=done?L.why:'';
  msg.textContent=D.lines.slice(0,i+(done?1:0)).map(l=>l.out).join('');
}
function go(n){anim.forEach(clearTimeout);anim=[];i=Math.max(0,Math.min(D.lines.length-1,n));shown=0;draw();
  D.lines[i].parts.forEach((_,k)=>anim.push(setTimeout(()=>{shown=k+1;draw()},450*(k+1))))}
back.onclick=()=>go(i-1); next.onclick=()=>go(i+1);
play.onclick=()=>{if(timer){clearInterval(timer);timer=null;play.textContent='Play';return}
  play.textContent='Pause';if(i===D.lines.length-1)go(0);
  timer=setInterval(()=>i<D.lines.length-1?go(i+1):play.click(),2600)};
document.onkeydown=e=>{if(e.key==='ArrowRight')go(i+1);if(e.key==='ArrowLeft')go(i-1)};
for(const l of D.lines){const tr=document.getElementById('all').insertRow();
  for(const v of [l.name,l.parts.map(p=>p[2]==='-'?'−':'•').join(' ')||(l.out===' '?'(nothing showing)':'(punctuation alone)'),l.out===' '?'(space)':l.out])tr.insertCell().textContent=v}
go(0);
</script>'''
open("morse.html", "w").write(PAGE.replace("/*DATA*/", json.dumps(data)))
