"""Planted-solution test of the k_regions solver, then tighter bridge rules (each -/| used as a bridge)."""
import random, itertools, json, time, threading
from multiprocessing import Pool
import k_regions as K
from pysat.formula import IDPool
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType

def plant(adj, seed):
    rng=random.Random(seed); N=K.graph(adj,False); real=dict(K.NUM)
    while True:
        roots=rng.sample(K.FREE,8); own={g:i for i,g in enumerate(roots)}
        while True:
            front=[(g,h) for g in own for h in N[g] if h not in own]
            if not front: break
            sizes=[list(own.values()).count(i) for i in range(8)]
            g,h=min(front,key=lambda e:(sizes[own[e[0]]],rng.random())); own[h]=own[g]
        if len(own)==76: break
    K.NUM.clear(); K.NUM.update({g:list(own.values()).count(i) for i,g in enumerate(roots)})
    # feasible() reads numbers per component, so the planted numbers must be the only ones
    how,sols=K.solve(adj,False,"none",60,1)
    K.NUM.clear(); K.NUM.update(real)
    return how,len(sols)

def bridges(adj):
    """mark -> the bridge edges (g,h) that pass over it"""
    N=K.graph(adj,False); out={}
    for g in K.FREE:
        for h in N[g]:
            if h<=g: continue
            dr,dc=h[0]-g[0],h[1]-g[1]
            if (dr==0 and abs(dc)>1) or (dc==0 and abs(dr)>1):
                n=max(abs(dr),abs(dc))
                for t in range(1,n): out.setdefault((g[0]+t*dr//n,g[1]+t*dc//n),[]).append((g,h))
    return out

def tight(args, limit=2, budget=90):
    adj,use,extra=args
    N=K.graph(adj,False)
    if not K.feasible(N): return args,"components",0,[]
    B=bridges(adj)
    marks=[g for g,s in K.S.items() if s in ("-","|")]
    if use!="atmost1" and any(m not in B for m in marks): return args,"unusable mark",0,[]
    # reuse K's encoding through a solver subclass that adds the bridge clauses
    class Extra(Cadical153):
        def __init__(self,bootstrap_with):
            super().__init__(bootstrap_with=bootstrap_with)
    pool_top=max(abs(l) for c in [[1]] for l in c)
    real=K.Cadical153; realpool=K.IDPool; holder={}
    def mkpool():
        holder["p"]=realpool(); return holder["p"]
    def mksat(bootstrap_with):
        p=holder["p"]; cnf=list(bootstrap_with)
        used={}
        for m,edges in B.items():
            for g,h in edges:
                if (g,h) not in used:
                    u=used[g,h]=p.id(("u",g,h)); both=[]
                    for i in range(len(K.NUM)):
                        a,b=p.obj2id.get(("x",i,g)),p.obj2id.get(("x",i,h))
                        if a and b:
                            y=p.id(("y",i,g,h)); both.append(y)
                            cnf.extend([[-y,a],[-y,b],[y,-a,-b]]); cnf.append([-y,u])
                    cnf.append([-u]+both)
        for m in marks:
            lits=[used[e] for e in B.get(m,[])]
            if use in ("atleast1","exactly1"): cnf.append(lits)
            if use in ("atmost1","exactly1") and len(lits)>1:
                cnf.extend(CardEnc.atmost(lits,1,vpool=p,encoding=EncType.seqcounter).clauses)
        return real(bootstrap_with=cnf)
    K.IDPool=mkpool; K.Cadical153=mksat
    try: how,sols=K.solve(adj,False,extra,budget,limit)
    finally: K.IDPool=realpool; K.Cadical153=real
    for s in sols:
        K.check(adj,False,s)
        for m in marks:
            n=sum(s[g]==s[h] for g,h in B.get(m,[]))
            assert (use!="atleast1" or n>=1) and (use!="atmost1" or n<=1) and (use!="exactly1" or n==1)
    return args,how,len(sols),[[[g[0],g[1],i] for g,i in s.items()] for s in sols]

if __name__=="__main__":
    for adj in ("orth","diag","bridge+dots","knight"):
        print("planted",adj,[plant(adj,s) for s in range(4)],flush=True)
    out=[]
    jobs=list(itertools.product(["bridge","bridge+dots","bridge-cross"],["atleast1","atmost1","exactly1"],["none","equal-apart","rect","paths"]))
    with Pool(4) as p:
        for a,how,n,s in p.imap_unordered(tight,jobs):
            print(a,how,n,flush=True); out.append({"v":a,"how":how,"n":n,"sol":s})
    json.dump(out,open("k_more.json","w"))
