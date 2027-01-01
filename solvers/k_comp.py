import json
G=json.load(open("grids.json"))["page5"]
S={(r,c):s for r,c,s in G["symbols"]}
free={(r,c) for r in range(11) for c in range(11) if (r,c) not in S or S[r,c].isdigit()}
print("sum",sum(int(s) for s in S.values() if s.isdigit()),"free cells",len(free))
for name,D in (("orth",[(0,1),(1,0),(0,-1),(-1,0)]),("diag",[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b])):
    left=set(free); out=[]
    while left:
        st=[left.pop()]; g=set(st)
        while st:
            r,c=st.pop()
            for a,b in D:
                h=(r+a,c+b)
                if h in left: left.remove(h); g.add(h); st.append(h)
        out.append((len(g),sorted(int(S[x]) for x in g if x in S)))
    print(name,sorted(out,reverse=True))
