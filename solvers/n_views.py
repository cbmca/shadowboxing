"""Render page 5 several ways: drawn marks vs typed characters, joined strokes, rotated blocks overlaid."""
import json, itertools
from PIL import Image, ImageDraw, ImageFont, ImageChops
S={(r,c):s for r,c,s in json.load(open("grids.json"))["page5"]["symbols"]}
F=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",18)
C=36
def cell(d,x,y,s,col="black"):
    mx,my=x+C/2,y+C/2
    if s=="-": d.line([(x+4,my),(x+C-4,my)],fill=col,width=4)
    elif s=="|": d.line([(mx,y+4),(mx,y+C-4)],fill=col,width=4)
    elif s=="dot": d.ellipse([mx-3,my-3,mx+3,my+3],fill=col)
    elif s=="black": d.rectangle([x+4,y+4,x+C-4,y+C-4],fill=col)
    elif s: d.text((mx,my),{"comma":",","short-":"~","small-dot":"."}.get(s,s),font=F,fill=col,anchor="mm")
def panel(h,w,marks,title):
    im=Image.new("RGB",(w*C+10,h*C+30),"white"); d=ImageDraw.Draw(im); d.text((5,2),title,font=F,fill="red")
    for r in range(h):
        for c in range(w):
            d.rectangle([5+c*C,24+r*C,5+(c+1)*C,24+(r+1)*C],outline="#ddd")
            for s in marks.get((r,c),[]): cell(d,5+c*C,24+r*C,s)
    return im
def sheet(ps,cols,name):
    W=max(p.width for p in ps); H=max(p.height for p in ps)
    im=Image.new("RGB",(W*cols,H*((len(ps)+cols-1)//cols)),(150,150,150))
    for i,p in enumerate(ps): im.paste(p,(i%cols*W,i//cols*H))
    im.save(name)
only=lambda ks:{g:[s] for g,s in S.items() if s in ks}
views=[panel(11,11,only({"-","|"}),"lines only"),panel(11,11,only({"dot","black"}),"dots+black"),
       panel(11,11,{g:[s] for g,s in S.items() if s.isdigit() or s in("comma","short-","small-dot")},"typed characters"),
       panel(11,11,{g:[{"-":"|","|":"-"}.get(s,s)] for g,s in S.items() if s in "-|"},"lines swapped")]
sheet(views,4,"n_layers.png")
# blocks turned to a common 6x5 frame
def block(r0,c0,h,w): return {(r-r0,c-c0):s for (r,c),s in S.items() if r0<=r<r0+h and c0<=c<c0+w},h,w
def rot(b): m,h,w=b; return {(c,h-1-r):{"-":"|","|":"-"}.get(s,s) for (r,c),s in m.items()},w,h
tl=block(0,0,6,5); tr=rot(rot(rot(block(0,5,5,6)))); br=rot(rot(block(5,6,6,5))); bl=rot(block(6,0,5,6))
B=[tl,tr,br,bl]; assert all((h,w)==(6,5) for _,h,w in B)
names=["TL","TR ccw","BR 180","BL cw"]
ps=[panel(6,5,{g:[s] for g,s in b[0].items()},n) for b,n in zip(B,names)]
def merge(ids,kinds=None):
    m={}
    for i in ids:
        for g,s in B[i][0].items():
            if (kinds is None and s in("-","|","dot")) or (kinds and s in kinds): m.setdefault(g,[]).append(s)
    return m
for k in (2,3,4):
    for ids in itertools.combinations(range(4),k):
        ps.append(panel(6,5,merge(ids),"+".join(str(i+1) for i in ids)))
sheet(ps,5,"n_blocks.png")
