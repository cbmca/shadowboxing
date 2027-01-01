"""Page 5 as a line-extension puzzle: each number grows straight lines; they cover every empty cell once."""
import itertools, json
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical153

G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
WALLS = {tuple(w) for w in G["walls"]}
N = 11
NUMS = {k: int(v) for k, v in S.items() if v.isdigit()}
CELLS = [(r, c) for r in range(N) for c in range(N)]
EMPTY = [g for g in CELLS if g not in S]
WAYS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
PUNCT = {"dot", "comma", "short-", "small-dot"}

def can_enter(g, vertical, passing):
    s = S.get(g)
    if s is None: return True
    if s == "black" or s.isdigit(): return False
    if passing == "none": return False
    if s in ("-", "|"): return passing == "any" or (s == "|") == vertical
    return passing in ("matching+punct", "any")

def solve(passing, self_counts, marks_count, walls_block, cover, limit=3):
    pool, cnf, covering = IDPool(), [], {}
    for g, value in NUMS.items():
        rays = []
        for dr, dc in WAYS:
            ray, (r, c) = [], g
            while True:
                y, x = r + dr, c + dc
                wall = ("h", max(r, y), c) if dr else ("v", r, max(c, x))
                if not (0 <= y < N and 0 <= x < N) or (walls_block and wall in WALLS) or not can_enter((y, x), bool(dr), passing):
                    break
                ray.append((y, x)); r, c = y, x
            rays.append(ray)
        # a[d][i]: the line in direction d reaches cell i
        reach = [[pool.id(("a", g, d, i)) for i in range(len(ray))] for d, ray in enumerate(rays)]
        counted = []
        for d, ray in enumerate(rays):
            for i, h in enumerate(ray):
                if i: cnf.append([-reach[d][i], reach[d][i - 1]])
                covering.setdefault(h, []).append(reach[d][i])
                if h not in S or marks_count: counted.append(reach[d][i])
        need = value - self_counts
        if need < 0 or need > len(counted): return "impossible"
        cnf += CardEnc.equals(counted, need, vpool=pool, encoding=EncType.seqcounter).clauses
    for g in CELLS:
        if g in NUMS or S.get(g) == "black": continue
        lits = covering.get(g, [])
        must = g not in S or (cover == "lines too" and S[g] in "-|")
        if must and not lits: return "impossible"
        if lits: cnf += CardEnc.atmost(lits, 1, vpool=pool, encoding=EncType.seqcounter).clauses
        if must: cnf.append(lits)
    main = [v for k, v in pool.obj2id.items() if isinstance(k, tuple) and k[0] == "a"]
    found = []
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(found) < limit and sat.solve():
            model = set(sat.get_model())
            found.append(model)
            sat.add_clause([-v if v in model else v for v in main])
    return len(found)

if __name__ == "__main__":
    tally = {}
    for combo in itertools.product(["none", "matching", "matching+punct", "any"], [0, 1], [True, False], [False, True], ["empty only", "lines too"]):
        result = solve(*combo)
        tally.setdefault(result, []).append(combo)
    for result, combos in sorted(tally.items(), key=str):
        print(f"solutions={result}: {len(combos)} variants")
        if result not in ("impossible", 0):
            for c in combos: print("    pass=%s, counts self=%s, marks count=%s, thick lines block=%s, must cover %s" % c)
    print("sum of numbers", sum(NUMS.values()), "| empty cells", len(EMPTY), "| numbers", len(NUMS))
