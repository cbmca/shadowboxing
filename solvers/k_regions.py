"""Page 5 as region partition: blank+number cells split into 8 regions, size = number (sum 76 matches)."""
import json, itertools, time, threading, sys
from multiprocessing import Pool
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical153
G=json.load(open("grids.json"))["page5"]
S={(r,c):s for r,c,s in G["symbols"]}
W={tuple(w) for w in G["walls"]}
NUM={k:int(v) for k,v in S.items() if v.isdigit()}
FREE=[(r,c) for r in range(11) for c in range(11) if (r,c) not in S or (r,c) in NUM]
DOTS={"dot","comma","short-","small-dot"}
ORTH=[(0,1),(1,0),(0,-1),(-1,0)]
def crosses(a,b):
    (r,c),(y,z)=sorted([a,b])
    return (("h",y,z) if c==z else ("v",y,z)) in W
def graph(adj,walls):
    fs=set(FREE); N={g:set() for g in FREE}
    for g in FREE:
        r,c=g
        steps=list(ORTH)
        if adj=="diag": steps+=[(1,1),(1,-1),(-1,1),(-1,-1)]
        if adj=="knight": steps=[(a,b) for a in(-2,-1,1,2) for b in(-2,-1,1,2) if abs(a)!=abs(b)]
        for a,b in steps:
            h=(r+a,c+b)
            if h in fs:
                if walls and abs(a)+abs(b)==1 and crosses(g,h): continue
                N[g].add(h)
        if adj.startswith("bridge"):
            # walk straight over marks that point the way you travel (dots too in bridge+dots)
            for a,b in ORTH:
                prev,h,n=g,(r+a,c+b),0
                while h in S and h not in NUM and (S[h]==("|" if a else "-") or (adj=="bridge+dots" and S[h] in DOTS)
                                                   or (adj=="bridge-cross" and S[h]==("-" if a else "|"))):
                    if walls and crosses(prev,h): break
                    prev,h,n=h,(h[0]+a,h[1]+b),n+1
                if n and h in fs and not (walls and crosses(prev,h)): N[g].add(h); N[h].add(g)
    return N
def comps(cells,N):
    left=set(cells)
    while left:
        st=[left.pop()]; grp=set(st)
        while st:
            for h in N[st.pop()]:
                if h in left: left.remove(h); grp.add(h); st.append(h)
        yield grp
def feasible(N):
    """each component's size must be a sum of some of the numbers inside it"""
    return all(len(p)==sum(NUM.get(g,0) for g in p) for p in comps(FREE,N))
def solve(adj,walls,extra,budget=60,limit=2):
    N=graph(adj,walls)
    if not feasible(N): return "components",[]
    pool=IDPool(); cnf=[]; roots=sorted(NUM)
    home={}
    for p in comps(FREE,N):
        for g in p: home[g]=p
    reach={}
    for i,root in enumerate(roots):
        v=NUM[root]; dist={root:0}; fr=[root]
        while fr:
            nx=[]
            for g in fr:
                for h in N[g]:
                    if h not in dist and h not in NUM and dist[g]+1<v: dist[h]=dist[g]+1; nx.append(h)
            fr=nx
        reach[i]=dist
    x={(i,g):pool.id(("x",i,g)) for i in reach for g in reach[i]}
    for g in FREE:
        lits=[x[i,g] for i in reach if g in reach[i]]
        if not lits: return "uncoverable",[]
        cnf+=CardEnc.equals(lits,1,vpool=pool,encoding=EncType.seqcounter).clauses
    for i,root in enumerate(roots):
        v=NUM[root]; dist=reach[i]
        cnf.append([x[i,root]])
        cnf+=CardEnc.equals([x[i,g] for g in dist],v,vpool=pool,encoding=EncType.seqcounter).clauses
        prev={root:x[i,root]}
        for d in range(1,v):
            cur={}
            for g in dist:
                if dist[g]>d: continue
                m=pool.id(("L",i,g,d)); cur[g]=m
                cnf.append([-m,x[i,g]]); cnf.append([-m]+[prev[h] for h in N[g]|{g} if h in prev])
            prev=cur
        for g in dist:
            cnf.append([-x[i,g]]+([prev[g]] if g in prev else []))
    def pairs():
        for g in FREE:
            for a,b in ORTH[:2]:
                h=(g[0]+a,g[1]+b)
                if h in N: yield g,h
    if extra=="equal-apart":   # regions of the same size never share an edge
        for i,j in itertools.combinations(range(len(roots)),2):
            if NUM[roots[i]]==NUM[roots[j]]:
                for g,h in pairs():
                    for p,q in ((g,h),(h,g)):
                        if (i,p) in x and (j,q) in x: cnf.append([-x[i,p],-x[j,q]])
    if extra=="no-two-apart":  # nurikabe-like: no two regions share an edge
        for i,j in itertools.permutations(range(len(roots)),2):
            for g,h in pairs():
                for p,q in ((g,h),(h,g)):
                    if (i,p) in x and (j,q) in x: cnf.append([-x[i,p],-x[j,q]])
    if extra in ("paths","straight2"):  # region is a snake with the number at one end
        for i,root in enumerate(roots):
            dist=reach[i]
            for g in dist:
                nb=[x[i,h] for h in N[g] if h in dist]
                k=1 if g==root else 2
                if len(nb)>k:
                    for c in itertools.combinations(nb,k+1): cnf.append([-x[i,g]]+[-l for l in c])
    if extra=="rect":
        for i in reach:
            for r in range(10):
                for c in range(10):
                    q=[(r,c),(r+1,c),(r,c+1),(r+1,c+1)]
                    ls=[x.get((i,g)) for g in q]
                    for k in range(4):
                        o=[ls[j] for j in range(4) if j!=k]
                        if all(o): cnf.append([-l for l in o]+([ls[k]] if ls[k] else []))
    sols=[]; start=time.time()
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(sols)<limit:
            t=threading.Timer(max(.1,budget-(time.time()-start)),sat.interrupt); t.start()
            ok=sat.solve_limited(expect_interrupt=True); t.cancel()
            if ok is None: return "timeout",sols
            if not ok: return "done",sols
            m=set(sat.get_model())
            sol={g:i for (i,g),v in x.items() if v in m}
            sols.append(sol)
            sat.add_clause([-x[i,g] for g,i in sol.items()])
    return "limit",sols
def check(adj,walls,sol):
    N=graph(adj,walls); assert set(sol)==set(FREE)
    for i,root in enumerate(sorted(NUM)):
        cells={g for g,j in sol.items() if j==i}
        assert len(cells)==NUM[root] and root in cells and len(list(comps(cells,{g:N[g]&cells for g in cells})))==1
ADJ=["orth","diag","knight","bridge","bridge+dots","bridge-cross"]
EX=["none","equal-apart","no-two-apart","paths","rect"]
def job(a):
    how,sols=solve(*a)
    for s in sols: check(a[0],a[1],s)
    return a,how,len(sols),[[[g[0],g[1],i] for g,i in s.items()] for s in sols]
if __name__=="__main__":
    out=[]
    with Pool(4) as p:
        for a,how,n,s in p.imap_unordered(job,list(itertools.product(ADJ,[False,True],EX))):
            print(a,how,n,flush=True); out.append({"v":a,"how":how,"n":n,"sol":s})
    json.dump(out,open("k_regions.json","w"))
