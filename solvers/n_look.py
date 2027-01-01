"""Measure page 5's raster: mark positions relative to cell centres, sizes, line overshoot."""
from PIL import Image
im=Image.open("page5.png").convert("L"); W,H=im.size
print(im.size, Image.open("page5.png").mode)
dark=im.point(lambda v:255 if v<128 else 0)
def lines(n,f):
    hit=[i for i in range(n) if f(i)>0.55]; g=[]
    for i in hit:
        if g and i-g[-1][-1]<=2: g[-1].append(i)
        else: g.append([i])
    return g
ink=im.point(lambda v:255 if v<235 else 0); bb=ink.getbbox()
fr=lambda b: sum(1 for v in ink.crop(b).get_flattened_data() if v)/((b[2]-b[0])*(b[3]-b[1]))
xs=lines(W,lambda x:fr((x,bb[1],x+1,bb[3]))); ys=lines(H,lambda y:fr((bb[0],y,bb[2],y+1)))
print("bbox",bb)
print("x lines (centre,width)",[((g[0]+g[-1])/2,len(g)) for g in xs])
print("y lines (centre,width)",[((g[0]+g[-1])/2,len(g)) for g in ys])
X=[(g[0]+g[-1])/2 for g in xs]; Y=[(g[0]+g[-1])/2 for g in ys]
for r in range(11):
    for c in range(11):
        cw,ch=X[c+1]-X[c],Y[r+1]-Y[r]
        x0,y0=int(X[c]+cw*.12),int(Y[r]+ch*.12)
        crop=dark.crop((x0,y0,int(X[c+1]-cw*.12),int(Y[r+1]-ch*.12))); b=crop.getbbox()
        if b:
            cx=x0+(b[0]+b[2])/2-(X[c]+X[c+1])/2; cy=y0+(b[1]+b[3])/2-(Y[r]+Y[r+1])/2
            vals=[v for v in im.crop((x0+b[0],y0+b[1],x0+b[2],y0+b[3])).get_flattened_data()]
            print(f"({r+1},{c+1}) w{b[2]-b[0]} h{b[3]-b[1]} dx{cx:+.1f} dy{cy:+.1f} min{min(vals)}")
# faint ink anywhere (hidden grey marks)
hist=im.histogram(); print("grey levels used:",[(i,n) for i,n in enumerate(hist) if n>200])
