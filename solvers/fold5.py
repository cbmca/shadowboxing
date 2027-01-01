import json
exec(open('explore5.py').read().split('# box faces')[0].split('for name')[0])
from solve4 import box, STEP
def test(name,cells):
    A=len(cells); hit=False
    for a in range(1,A):
      for b in range(a,A):
        num=A//2-a*b
        if num<=0: break
        if num%(a+b) or num//(a+b)<b: continue
        d=(a,b,num//(a+b)); states,move=box(d)
        start=min(cells); best=(0,0)
        for s0 in states:
            st={start:s0}; q=[start]; torn=0
            while q:
                g=q.pop()
                for w,(dr,dc) in STEP.items():
                    h=(g[0]+dr,g[1]+dc)
                    if h not in cells: continue
                    t=move(st[g],w)
                    if h not in st: st[h]=t; q.append(h)
                    elif st[h]!=t: torn+=1
            cov=len({s[0] for s in st.values()})
            if (cov,-torn)>(best[0],-best[1]): best=(cov,torn)
            if cov==A and not torn: hit=True
        print(name,d,'best cover',best[0],'/',A,'conflicts',best[1])
    print(name,'FOLDS' if hit else 'does not fold without cuts')
for n,s,size in (('p1',s1,17),('p2',s2,13),('p1empty',allc(17)-s1,17),('p4cut',allc(16)-k4,16)):
    if n in('p1','p2'): test(n,s)
