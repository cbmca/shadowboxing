import json
G=json.load(open('grids.json'))
s1={tuple(g) for g in json.load(open('solution1.json'))[0]['solutions'][0]}
s2={tuple(g) for g in json.load(open('solution2.json'))[0]['shaded']}
s4=json.load(open('solution4.json'))[0]
k4={tuple(g) for g in s4['kept']}
def comps(cells):
    left=set(cells); out=[]
    while left:
        g={left.pop()}; st=list(g)
        while st:
            r,c=st.pop()
            for h in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
                if h in left: left.remove(h); g.add(h); st.append(h)
        out.append(g)
    return sorted(out,key=len,reverse=True)
allc=lambda n:{(r,c) for r in range(n) for c in range(n)}
for name,sh,n in (('p1',s1,17),('p2',s2,13),('p4kept',k4,16)):
    print(name,len(sh),'shaded comps',[len(x) for x in comps(sh)],'empty',[len(x) for x in comps(allc(n)-sh)])
# box faces
N={(r,c):v for r,c,v in G['page4']['numbers']}
grey={(r,c):k for r,c,k in G['page4']['grey']}
a=s4['dims']
faces={}
for key,(p,u,v) in s4['place'].items():
    g=tuple(map(int,key.split(',')))
    ax=next(i for i in range(3) if p[i] in (0,2*a[i]))
    o=[i for i in range(3) if i!=ax]
    faces.setdefault((ax,p[ax]>0),{})[(p[o[0]]//2,p[o[1]]//2)]=g
for f,m in sorted(faces.items()):
    print('face',f)
    for i in range(max(k[0] for k in m)+1):
        print('  ',' '.join(f"{(str(N.get(m[i,j],'.'))+('o' if grey.get(m[i,j])=='circle' else '#' if grey.get(m[i,j])=='square' else '')):>3}" for j in range(max(k[1] for k in m)+1)))
sym={(r,c):s for r,c,s in G['page5']['symbols']}
d=[(k,int(v)) for k,v in sorted(sym.items()) if v.isdigit()]
print('A1Z26 of page5 numbers, reading order:',''.join(chr(64+v) for k,v in d))
