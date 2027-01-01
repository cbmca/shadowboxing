"""Try to read the 8 repeated-number pairs as a code, with random controls."""
import json, random
from PIL import Image, ImageDraw
pairs = [(8,(1,2),(1,4)),(16,(1,9),(4,11)),(4,(2,3),(2,6)),(7,(3,12),(6,12)),(4,(3,2),(4,1)),(20,(5,5),(7,3)),(8,(9,12),(12,11)),(7,(12,4),(12,6))]
G = json.load(open("grids.json"))
L = lambda n: chr(64 + (n - 1) % 26 + 1)
orders = {"reading": sorted(pairs, key=lambda p: p[1]), "value": sorted(pairs, key=lambda p: (p[0], p[1])),
          "columns": sorted(pairs, key=lambda p: (p[1][1], p[1][0]))}
for name, ps in orders.items():
    d = [(b[0]-a[0], b[1]-a[1]) for _, a, b in ps]
    print(f"{name}: values {''.join(L(v) for v,_,_ in ps)} | manhattan {''.join(L(abs(x)+abs(y)) for x,y in d)}"
          f" | manhattan+value {''.join(L(v+abs(x)+abs(y)) for (v,_,_),(x,y) in zip(ps,d))}"
          f" | row,col as letters {''.join(L(a[0])+L(a[1])+L(b[0])+L(b[1]) for _,a,b in ps)}"
          f" | cell index {''.join(L((a[0]-1)*12+a[1])+L((b[0]-1)*12+b[1]) for _,a,b in ps)}")
print("offsets:", [(b[0]-a[0], b[1]-a[1]) for _, a, b in pairs])

cells = [(c[0]-1, c[1]-1) for _, a, b in pairs for c in (a, b)]
marks = {(r, c): s for r, c, s in G["page5"]["symbols"]}
def onmarks(cs): return max(sum((r+i, c+j) in marks for r, c in cs) for i in (0,-1) for j in (0,-1))
random.seed(0)
every = [(r, c) for r in range(12) for c in range(12)]
real = onmarks(cells)
null = [onmarks(random.sample(every, 16)) for _ in range(2000)]
print("\npair cells laid on page 5 marks:", real, "of 16; random does as well", sum(n >= real for n in null)/2000)
print("  what they hit (offset 0):", [marks.get(c, "_") for c in cells])

# line drawing: the 8 segments on their own
im = Image.new("RGB", (13*40, 13*40), "white"); dr = ImageDraw.Draw(im)
for i in range(13):
    dr.line([(20+i*40, 20), (20+i*40, 500)], fill="#ddd"); dr.line([(20, 20+i*40), (500, 20+i*40)], fill="#ddd")
for _, a, b in pairs:
    dr.line([((a[1])*40, a[0]*40), (b[1]*40, b[0]*40)], fill="black", width=8)
im.save("f_segments.png")
