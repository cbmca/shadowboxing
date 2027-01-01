"""Fork M: Akari-style light rules. '-' lit only sideways, '|' only vertically, no bulbs on marks."""
import json, itertools
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical153
G=json.load(open("grids.json"))["page5"]
S={(r,c):s for r,c,s in G["symbols"]}; WALL={tuple(w) for w in G["walls"]}
N=11; CELLS=[(r,c) for r in range(N) for c in range(N)]

def segments(blockers, thick, vertical):
    seg={}
    for a in range(N):
        cur=[]
        for b in range(N):
            g=(b,a) if vertical else (a,b)
            if thick and b and (("h",g[0],g[1]) if vertical else ("v",g[0],g[1])) in WALL: cur=[]
            if g in blockers: cur=[]; continue
            cur.append(g); seg[g]=cur
    return seg

def run(v, limit=2):
    num={g for g,s in S.items() if s.isdigit()}; blk={g for g,s in S.items() if s=="black"}
    block=(blk if v["black"] else set())|(num if v["numwall"] else set())
    H,V=segments(block,v["thick"],False),segments(block,v["thick"],True)
    p=IDPool(); b={g:p.id(g) for g in CELLS}; cnf=[]
    for g in CELLS:
        s=S.get(g)
        marked = s is not None and (v["onmark"]=="no" or s not in ("-","|")) and not (s in ("dot","comma","short-","small-dot") and v["punct"]=="free") and not(s=="black" and not v["black"])
        if marked and s=="dot" and v["punct"]=="bulb": cnf.append([b[g]])
        elif marked: cnf.append([-b[g]])
        if g in block: continue
        h=[b[x] for x in H[g]]; w=[b[x] for x in V[g]]
        if s=="-": cnf.append(h); cnf+= [[-x] for x in w] if v["only"] else []
        elif s=="|": cnf.append(w); cnf+= [[-x] for x in h] if v["only"] else []
        else: cnf.append(h+w)
    if v["see"]:
        for segs in (H,V):
            for seg in {id(x):x for x in segs.values()}.values():
                if len(seg)>1: cnf+=CardEnc.atmost([b[x] for x in seg],1,vpool=p,encoding=EncType.seqcounter).clauses
    out=[]
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(out)<limit and sat.solve():
            m=set(sat.get_model()); on={g for g in CELLS if b[g] in m}; out.append(on)
            sat.add_clause([-b[g] if g in on else b[g] for g in CELLS])
    return out,H,V

KEYS=["black","numwall","thick","punct","see","only","onmark"]
res={}
for c in itertools.product([True,False],[True,False],[False,True],["free","nobulb","bulb"],[True,False],[True,False],["no","yes"]):
    v=dict(zip(KEYS,c)); out,H,V=run(v,50)
    res.setdefault(len(out),[]).append((v,out,H,V))
for n in sorted(res): print("solutions",n,(">= " if n==50 else ""),"variants:",len(res[n]))
for n,l in sorted(res.items()):
    if 0<n<50:
        for v,out,H,V in l[:6]:
            print(n,v)
            on=out[0]
            print("\n".join("".join("*" if (r,c) in on else {"black":"#"}.get(S.get((r,c)),S.get((r,c),".") if len(S.get((r,c),"."))==1 else S.get((r,c))[0]) for c in range(N)) for r in range(N)))
            print("numbers vs lit lengths of adjacent bulbs / bulbs seen:")
            for g,s in S.items():
                if s.isdigit():
                    adj=[h for h in ((g[0]+1,g[1]),(g[0]-1,g[1]),(g[0],g[1]+1),(g[0],g[1]-1)) if h in on]
                    lit=set().union(*[set(H.get(h,[]))|set(V.get(h,[])) for h in adj]) if adj else set()
                    print("   ",s,len(lit),len(adj))
