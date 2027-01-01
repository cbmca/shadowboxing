"""Fork M: numbers as geometric field of view / shadow size; rod projections across blocks."""
import json, random
G=json.load(open("grids.json"))["page5"]
S={(r,c):s for r,c,s in G["symbols"]}; N=11
NUM={g:int(s) for g,s in S.items() if s.isdigit()}
CELLS=[(r,c) for r in range(N) for c in range(N)]
def cross(p,q,a,b):
    o=lambda x,y,z:(y[0]-x[0])*(z[1]-x[1])-(y[1]-x[1])*(z[0]-x[0])
    return o(p,q,a)*o(p,q,b)<0 and o(a,b,p)*o(a,b,q)<0 or (o(p,q,a)==0 and o(a,b,p)*o(a,b,q)<0)
def segs(marks, L, numblock):
    out=[]
    for (r,c),s in marks.items():
        x,y=r+.5,c+.5
        if s=="-": out.append(((x,y-L),(x,y+L)))
        elif s=="|": out.append(((x-L,y),(x+L,y)))
        elif s=="black" or (numblock and s.isdigit()):
            q=[(r,c),(r,c+1),(r+1,c+1),(r+1,c)]
            out+=[(q[i],q[(i+1)%4]) for i in range(4)]+[((r,c),(r+1,c+1)),((r+1,c),(r,c+1))]
    return out
def visible(g,marks,L,nb):
    p=(g[0]+.5001,g[1]+.5002); sg=segs({k:v for k,v in marks.items() if k!=g},L,nb)
    return sum(1 for h in CELLS if h!=g and marks.get(h)!="black" and not any(cross(p,(h[0]+.5,h[1]+.5),a,b) for a,b in sg if (int(a[0]),int(a[1]))!=h or marks.get(h) not in("-","|")))
def score(marks):
    best=[]
    nums={g:int(s) for g,s in marks.items() if s.isdigit()}
    for L in (.3,.5):
        for nb in (False,True):
            vis={g:visible(g,marks,L,nb) for g in nums}
            for name,f in (("seen",lambda g:vis[g]),("seen+self",lambda g:vis[g]+1),("shadowed",lambda g:N*N-6-vis[g])):
                best.append((sum(f(g)==v for g,v in nums.items()),name,L,nb,[f(g) for g in nums]))
    return max(best)
real=score(S); print("\nfield of view: best",real, "targets",list(NUM.values()))
random.seed(1); fake=[]
for _ in range(100):
    fake.append(score(dict(zip(random.sample(CELLS,len(S)),S.values())))[0])
print("shuffled marks reaching that:",sum(f>=real[0] for f in fake),"of 100")

# rod views: a rod shows as '-', '|' or a dot. Blocks turned upright; adjacent views share rows (heights)
swap={"-":"|","|":"-"}
def turn(g): 
    return [[swap.get(x,x) for x in row] for row in map(list,zip(*g[::-1]))]
def blocks(marks):
    out=[]
    for r0,c0,h,w,k in ((0,0,6,5,0),(0,5,5,6,3),(5,6,6,5,2),(6,0,5,6,1)):
        g=[[marks.get((r,c)) for c in range(c0,c0+w)] for r in range(r0,r0+h)]
        for _ in range(k): g=turn(g)
        out.append(g)
    return out
def agree(marks):
    b=blocks(marks); j=lambda x:len(x[0]&x[1])/max(1,len(x[0]|x[1]))
    occ=lambda g,mir:{(r,(4-c) if mir else c) for r in range(6) for c in range(5) if g[r][c]}
    rows=lambda g:{r for r in range(6) if any(g[r])}
    opp=j((occ(b[0],0),occ(b[2],1)))+j((occ(b[1],0),occ(b[3],1)))
    adj=sum(j((rows(b[i]),rows(b[(i+1)%4]))) for i in range(4))
    return opp,adj
a=agree(S); random.seed(2); f=[agree(dict(zip(random.sample(CELLS,len(S)),S.values()))) for _ in range(2000)]
print(f"views: opposite-face mirror overlap {a[0]:.2f} (random >= in {sum(x[0]>=a[0] for x in f)/20:.0f}%), shared heights {a[1]:.2f} (random >= in {sum(x[1]>=a[1] for x in f)/20:.0f}%)")
for name,g in zip(("TL","TR","BR","BL"),blocks(S)):
    print(name); print("\n".join("".join("." if not x else {"black":"#","dot":"o","comma":",","short-":"~","small-dot":","}.get(x,x[0]) for x in row) for row in g))
