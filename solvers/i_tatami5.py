"""Page 5 as a Tatamibari hybrid: cut into rectangles; '-' wider than tall, '|' taller than wide,
dot / black square = square. Numbers optionally = area of their rectangle."""
import itertools, json, random
from collections import Counter
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical153

G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
WALLS = {tuple(w) for w in G["walls"]}
N = 11

def solve(marks, n=N, walls=frozenset(), black="square", dot="square", numbers="area", share=False, corners=True, limit=2):
    """share=False: every rectangle holds exactly one clue. share=True: any number of agreeing marks."""
    shape, holes, nums = {}, set(), {}
    for g, s in marks.items():
        if s.isdigit(): 
            if numbers == "hole": holes.add(g)
            else: nums[g] = int(s)
        elif s == "black":
            if black == "hole": holes.add(g)
            elif black == "square": shape[g] = "sq"
        elif s in "-|" and len(s) == 1: shape[g] = s
        elif s == "dot" and dot == "square": shape[g] = "sq"
    rects = []
    for r, c in itertools.product(range(n), repeat=2):
        for h, w in itertools.product(range(1, n - r + 1), range(1, n - c + 1)):
            cells = [(y, x) for y in range(r, r + h) for x in range(c, c + w)]
            if holes & set(cells): continue
            if walls and any(("v", y, x) in walls and x > c for y, x in cells) or walls and any(("h", y, x) in walls and y > r for y, x in cells): continue
            kinds = [shape[g] for g in cells if g in shape]
            here = [nums[g] for g in cells if g in nums]
            if any(not {"-": w > h, "|": h > w, "sq": h == w}[k] for k in kinds): continue
            if len(here) > 1: continue
            if here and numbers == "area" and here[0] != h * w: continue
            if not share and len(kinds) + len(here) != 1: continue
            rects.append((r, c, h, w, cells))
    pool = IDPool(); v = [pool.id(i) for i in range(len(rects))]; cnf = []
    cover = {}
    for i, (*_, cells) in enumerate(rects):
        for g in cells: cover.setdefault(g, []).append(v[i])
    for g in itertools.product(range(n), repeat=2):
        if g in holes: continue
        if g not in cover: return 0
        cnf.append(cover[g]); cnf += CardEnc.atmost(cover[g], 1, vpool=pool, encoding=EncType.seqcounter).clauses
    if corners:  # no point where four rectangles meet
        cuts = {}
        for i, (r, c, h, w, _) in enumerate(rects):
            for p in ((r, c), (r, c + w), (r + h, c), (r + h, c + w)):
                if 0 < p[0] < n and 0 < p[1] < n: cuts.setdefault(p, []).append(v[i])
        for p, lits in cuts.items():
            have = set(lits); quad = []
            for q in ((p[0]-1, p[1]-1), (p[0]-1, p[1]), (p[0], p[1]-1), (p[0], p[1])):
                y = pool.id(("corner", p, q)); quad.append(-y)
                cnf += [[-l, y] for l in cover.get(q, []) if l in have]
            cnf.append(quad)
    found = 0
    with Cadical153(bootstrap_with=cnf) as sat:
        while found < limit and sat.solve():
            found += 1
            sat.add_clause([-l for l in sat.get_model() if 0 < l <= len(rects) and l in set(v)])
    return found

# control: a planted instance must be solvable
assert solve({(0,0): "-", (0,2): "|", (2,0): "dot"} | {(1,0): "4"}, n=3, numbers="hole", share=True) >= 1
assert solve({(0,0): "-", (1,0): "-"}, n=2) == 1
assert solve({(0,0): "|", (1,0): "|"}, n=2) == 0

count = Counter(s if not s.isdigit() else "number" for s in S.values())
print("symbols:", dict(count))
print("one clue per rectangle: line marks alone need >=", 2 * (count["-"] + count["|"]), "cells; numbers as areas add", sum(int(s) for s in S.values() if s.isdigit()), "; grid has 121")
tally = {}
for share, black, dot, numbers, corners, w in itertools.product([False, True], ["square", "hole", "ignore"], ["square", "ignore"],
                                                             ["area", "any", "hole"], [True, False], [False, True]):
    res = solve(S, walls=WALLS if w else frozenset(), black=black, dot=dot, numbers=numbers, share=share, corners=corners)
    tally.setdefault((share, res), []).append((black, dot, numbers, corners, w))
for (share, res), l in sorted(tally.items()):
    print(f"share={share} solutions={'2+' if res==2 else res}: {len(l)} variants")
    if res == 1:
        for x in l: print("    UNIQUE black=%s dot=%s numbers=%s corners=%s walls=%s" % x)
