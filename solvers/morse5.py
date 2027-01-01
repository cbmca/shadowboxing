import json, re
sym={(r,c):s for r,c,s in json.load(open('grids.json'))['page5']['symbols']}
M=dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(),"ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
ch={'-':'-','dot':'.','|':'|'}
orders={'rows':[[(r,c) for c in range(11)] for r in range(11)],'cols':[[(r,c) for r in range(11)] for c in range(11)]}
def dec(t): return M.get(t,'?')
for name,lines in orders.items():
    for blanks in ('skip','break'):
        for pipe in ('break','dash','dot'):
            out=[]
            for ln in lines:
                t=''.join(ch.get(sym.get(g,''),' ') if g in sym else ('' if blanks=='skip' else ' ') for g in ln)
                t=t.replace('|',{'break':' ','dash':'-','dot':'.'}[pipe])
                out.append(''.join(dec(x) for x in t.split()))
            s='/'.join(out); print(name,blanks,pipe,s,' unreadable',s.count('?'))
