"""Does page 5 (minus punctuation) map onto page 4's 4x4x5 box?"""
import json, random, time
from collections import Counter
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical153
from solve4 import box, STEP, cross

G = json.load(open("grids.json"))
P5 = {(r, c): s for r, c, s in G["page5"]["symbols"]}
CELLS = [(r, c) for r in range(11) for c in range(11)]
PUNCT = sorted(g for g, s in P5.items() if s in ("dot", "comma", "short-", "small-dot"))
KEEP = [g for g in CELLS if g not in PUNCT]
print("punctuation cells:", len(PUNCT), [(r+1, c+1, P5[r, c]) for r, c in PUNCT], "-> left", len(KEEP))
states, move = box([4, 4, 5])
idx = {s: i for i, s in enumerate(states)}
MOVES = {d: [idx[move(s, d)] for s in states] for d in STEP}
SQ = {}
for i, s in enumerate(states): SQ.setdefault(s[0], []).append(i)

def parts(cells):
    left = set(cells)
    while left:
        st = [left.pop()]; g = set(st)
        while st:
            r, c = st.pop()
            for dr, dc in STEP.values():
                h = (r+dr, c+dc)
                if h in left: left.remove(h); g.add(h); st.append(h)
        yield g

def wrap(cells, cuts, budget):
    """Cover the box exactly once. cuts=False: every paper join is kept; True: joins may be slit, paper stays one piece."""
    cells = set(cells)
    if len(list(parts(cells))) > 1: return "shape splits into pieces"
    pool, cnf = IDPool(), []
    at = {g: [pool.id(("a", g, i)) for i in range(len(states))] for g in cells}
    for g in cells:
        cnf += CardEnc.equals(at[g], 1, vpool=pool, encoding=EncType.seqcounter).clauses
    for m in SQ.values():
        cnf += CardEnc.equals([at[g][i] for g in cells for i in m], 1, vpool=pool, encoding=EncType.seqcounter).clauses
    joins = {}
    for g in cells:
        for d in ("R", "D"):
            h = (g[0]+STEP[d][0], g[1]+STEP[d][1])
            if h not in cells: continue
            j = joins[g, h] = pool.id(("j", g, h))
            if not cuts: cnf.append([j])
            for i, k in enumerate(MOVES[d]):
                cnf += [[-j, -at[g][i], at[h][k]], [-j, -at[h][k], at[g][i]]]
    start = time.time()
    with Cadical153(bootstrap_with=cnf) as sat:
        while time.time() - start < budget:
            sat.conf_budget(200000)
            r = sat.solve_limited()
            if r is None: continue
            if not r: return "impossible"
            m = set(sat.get_model())
            on = [e for e, v in joins.items() if v in m]
            root = {g: g for g in cells}
            def find(g):
                while root[g] != g: root[g] = root[root[g]]; g = root[g]
                return g
            for g, h in on: root[find(g)] = find(h)
            comp = {}
            for g in cells: comp.setdefault(find(g), set()).add(g)
            if len(comp) == 1: return "fits"
            for part in comp.values():
                sat.add_clause([v for (g, h), v in joins.items() if (g in part) != (h in part)])
    return "timeout"

print("\n1. Fold page 5 minus punctuation onto the box")
for cuts in (False, True):
    t = time.time()
    print(f"   cuts allowed={cuts}: {wrap(KEEP, cuts, 90)} ({time.time()-t:.0f}s)", flush=True)
random.seed(2)
ctrl = Counter(); n = 0
while n < 8:
    cells = set(CELLS) - set(random.sample(CELLS, 9))
    if len(list(parts(cells))) > 1: continue
    n += 1
    ctrl[wrap(cells, True, 30)] += 1
print("   control, 9 random cells removed, cuts allowed:", dict(ctrl), flush=True)

# 2. reading order onto page 4's 112 kept cells
s4 = json.load(open("solution4.json"))[0]
kept = sorted(map(tuple, s4["kept"]))
def face(g):
    p, u, v = s4["place"][f"{g[0]},{g[1]}"]
    n = cross(v, u); a = next(i for i in range(3) if n[i])
    return "xyz"[a] + ("+" if n[a] > 0 else "-")
N4 = {(r, c): v for r, c, v in G["page4"]["numbers"]}
grey = {(r, c): k for r, c, k in G["page4"]["grey"]}
nums5 = {g: int(s) for g, s in P5.items() if s.isdigit()}
black = [g for g, s in P5.items() if s == "black"]
def stats(keep, target):
    mp = dict(zip(keep, target))
    fc = {}
    for g, v in nums5.items(): fc[face(mp[g])] = fc.get(face(mp[g]), 0) + v
    return (sum(mp[g] in N4 for g in nums5), sum(N4.get(mp[g]) == v for g, v in nums5.items()),
            sum(mp[g] in grey for g in black), sum(mp[g] in N4 for g in black), mp, fc)
labels = ["p5 numbers on p4 numbers", "with equal value", "black squares on grey cells", "black squares on p4 numbers"]
variants = {"reading order": (KEEP, kept), "column order": (sorted(KEEP, key=lambda g: g[::-1]), sorted(kept, key=lambda g: g[::-1])),
            "reversed": (KEEP, kept[::-1])}
print("\n2. Pour page 5's 112 cells into page 4's 112 kept cells")
for name, (a, b) in variants.items():
    real = stats(a, b)
    fake = []
    for _ in range(2000):
        t = b[:]; random.shuffle(t); fake.append(stats(a, t)[:4])
    print(f"   {name}: " + "; ".join(f"{l} {real[i]} (chance>= {sum(f[i] >= real[i] for f in fake)/20:.0f}%)" for i, l in enumerate(labels)))
    print("      p5 number totals per face:", real[5], "| p4 face sums 31,16,16,30,2,15")
mp = stats(KEEP, kept)[4]
show = {"-": "-", "|": "|", "black": "#"}
print("\n3. Reading-order pour, drawn face by face (face coordinates)")
faces = {}
for g5, g4 in mp.items():
    p = s4["place"][f"{g4[0]},{g4[1]}"][0]
    f = face(g4); a = "xyz".index(f[0])
    y, x = [p[i] for i in range(3) if i != a]
    s = P5.get(g5, ".")
    faces.setdefault(f, {})[(y//2, x//2)] = show.get(s, s)
for f, cells in sorted(faces.items()):
    print("  face", f)
    for y in range(max(k[0] for k in cells)+1):
        print("     " + " ".join(f"{cells.get((y, x), ' '):>2}" for x in range(max(k[1] for k in cells)+1)))

print("\n4. Pinwheel blocks vs faces")
blocks = {"top-left": (0, 0, 6, 5), "top-right": (0, 5, 5, 6), "bottom-right": (5, 6, 6, 5), "bottom-left": (6, 0, 5, 6)}
for name, (r0, c0, h, w) in blocks.items():
    print(f"   {name}: 30 cells, {sum(r0 <= r < r0+h and c0 <= c < c0+w for r, c in PUNCT)} punctuation")
