import json, random
sym={(r,c):s for r,c,s in json.load(open('grids.json'))['page5']['symbols']}
TL={(r,c) for r in range(6) for c in range(5)}
rot=lambda g,k: g if k==0 else rot((g[1],10-g[0]),k-1)   # clockwise quarter turn
swap={'-':'|','|':'-'}
layers=[]
for k,n in enumerate(('TL','TR','BR','BL')):
    lay={}
    for g in TL:
        h=rot(g,k)
        if h in sym:
            s=sym[h]; lay[g]=swap.get(s,s) if k%2 else s
    layers.append(lay)
    print(n,len(lay))
    for r in range(6): print('   ',' '.join(f"{lay.get((r,c),'.')[:5]:>5}" for c in range(5)))
occ={g:[l[g] for l in layers if g in l] for g in TL}
print('overlay'); 
for r in range(6): print('   ',' | '.join(f"{'+'.join(occ[r,c]) or '.':<12}" for c in range(5)))
tot=sum(map(len,occ.values())); cov=sum(bool(v) for v in occ.values())
print('marks',tot,'cells covered',cov,'of 30')
sim=[]
for _ in range(20000):
    u=set()
    for l in layers: u|=set(random.sample(sorted(TL),len(l)))
    sim.append(len(u))
print('random coverage mean',sum(sim)/len(sim),'P(>=observed)',sum(x>=cov for x in sim)/len(sim))
