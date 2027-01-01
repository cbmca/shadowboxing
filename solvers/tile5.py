exec(open('explore5.py').read().split('# box faces')[0].split('for name')[0])
from pysat.solvers import Cadical153
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
def norm(s):
    r0=min(r for r,c in s); c0=min(c for r,c in s); return frozenset((r-r0,c-c0) for r,c in s)
def orients(p,flip):
    out=set()
    for f in ([1,-1] if flip else [1]):
        q={(r,c*f) for r,c in p}
        for _ in range(4):
            q={(c,-r) for r,c in q}; out.add(norm(q))
    return out
def tile(pieces,H,W,flip):
    pool=IDPool(); cover={}; cnf=[]
    for i,p in enumerate(pieces):
        lits=[]
        for o in orients(p,flip):
            h=max(r for r,c in o)+1; w=max(c for r,c in o)+1
            for dr in range(H-h+1):
                for dc in range(W-w+1):
                    v=pool.id((i,dr,dc,tuple(sorted(o)))); lits.append(v)
                    for r,c in o: cover.setdefault((r+dr,c+dc),[]).append(v)
        if not lits: return None
        cnf+=CardEnc.equals(lits,1,vpool=pool,encoding=EncType.seqcounter).clauses
    for cell in ((r,c) for r in range(H) for c in range(W)):
        if cell not in cover: return None
        cnf+=CardEnc.equals(cover[cell],1,vpool=pool,encoding=EncType.seqcounter).clauses
    with Cadical153(bootstrap_with=cnf) as s:
        if not s.solve(): return None
        m=set(s.get_model()); g=[['.']*W for _ in range(H)]
        for (i,dr,dc,o),v in pool.obj2id.items() if False else ((k,v) for k,v in pool.obj2id.items() if isinstance(k,tuple) and len(k)==4):
            if v in m:
                for r,c in o: g[r+dr][c+dc]='ABCDEFGHIJ'[i]
        return '\n'.join(''.join(x) for x in g)
pieces=comps(allc(16)-k4)
for flip in (False,True):
    for H,W in ((12,12),(9,16),(8,18),(6,24)):
        t=tile(pieces,H,W,flip); print('flip',flip,H,W,'NO' if t is None else 'YES'); 
        if t: print(t)
for i,p in enumerate(pieces):
    q=norm(p); print('ABCDEFGHIJ'[i],len(p),'box',max(r for r,c in q)+1,'x',max(c for r,c in q)+1)
