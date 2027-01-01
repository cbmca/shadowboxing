"""Page 5 as an 11x11 Hooks puzzle: grey-number = neighbour-sum clues (Hooks 10), plus mark twists."""
import itertools, json
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical153

G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
N = 11
CELLS = list(itertools.product(range(N), range(N)))
NUMS = {g: int(s) for g, s in S.items() if s.isdigit()}

def hooks(pool, cnf):
    at = {}  # at[k][(r,c)]: the k-by-k square left after peeling larger hooks starts at (r,c)
    for k in range(1, N + 1):
        at[k] = {p: pool.id(("sq", k, p)) for p in itertools.product(range(N - k + 1), repeat=2)}
        cnf += CardEnc.equals(list(at[k].values()), 1, vpool=pool, encoding=EncType.seqcounter).clauses
    for k in range(2, N + 1):
        for (r, c), v in at[k].items():
            cnf.append([-v] + [at[k - 1][q] for q in ((r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1))])
    inside, hook = {}, {}
    for k in range(N + 1):
        for g in CELLS:
            v = inside[k, g] = pool.id(("in", k, g))
            if k == 0: cnf.append([-v]); continue
            cover = [a for (r, c), a in at[k].items() if r <= g[0] < r + k and c <= g[1] < c + k]
            cnf.append([-v] + cover); cnf.extend([-a, v] for a in cover)
    for g in CELLS:
        for k in range(1, N + 1):
            h = hook[k, g] = pool.id(("hook", k, g))
            cnf.extend([[-h, inside[k, g]], [-h, -inside[k - 1, g]], [h, -inside[k, g], inside[k - 1, g]]])
    return at, hook

def arm_clauses(pool, cnf, at, hook, rule):
    """A hook of size k from square at (r,c) to square at (r2,c2) drops one row and one column."""
    horiz, vert = {g: pool.id(("h", g)) for g in CELLS}, {g: pool.id(("v", g)) for g in CELLS}
    for k in range(2, N + 1):
        for (r, c), a in at[k].items():
            for dr, dc in itertools.product((0, 1), repeat=2):
                b = at[k - 1].get((r + dr, c + dc))
                if b is None: continue
                row = r if dr else r + k - 1
                col = c if dc else c + k - 1
                for i in range(k):
                    cnf.append([-a, -b, horiz[row, c + i]]); cnf.append([-a, -b, vert[r + i, col]])
                    if c + i != col: cnf.append([-a, -b, -vert[row, c + i]])
                    if r + i != row: cnf.append([-a, -b, -horiz[r + i, col]])
    for g, s in S.items():
        if s == "-": cnf.append([horiz[g]] + ([-vert[g]] if rule == "strict" else []))
        if s == "|": cnf.append([vert[g]] + ([-horiz[g]] if rule == "strict" else []))
        if s == "dot" and rule == "strict+dotcorner": cnf.extend([[horiz[g]], [vert[g]]])
    if rule == "strict+dotcorner":
        for g, s in S.items():
            if s == "-": cnf.append([-vert[g]])
            if s == "|": cnf.append([-horiz[g]])
    return horiz, vert

def mark_test(rule, swap=False):
    pool, cnf = IDPool(), []
    at, hook = hooks(pool, cnf)
    arm_clauses(pool, cnf, at, hook, rule)
    with Cadical153(bootstrap_with=cnf) as s:
        return s.solve()

def sum_test(empty, king, limit=2, timeout_models=400):
    pool, cnf = IDPool(), []
    at, hook = hooks(pool, cnf)
    val = {(g, v): pool.id(("val", g, v)) for g in CELLS for v in range(1, N + 1)}
    num = {(k, v): pool.id(("num", k, v)) for k in range(1, N + 1) for v in range(1, N + 1)}
    for i in range(1, N + 1):
        cnf += CardEnc.equals([num[i, v] for v in range(1, N + 1)], 1, vpool=pool, encoding=EncType.seqcounter).clauses
        cnf += CardEnc.equals([num[k, i] for k in range(1, N + 1)], 1, vpool=pool, encoding=EncType.seqcounter).clauses
    fill = {g: pool.id(("f", g)) for g in CELLS}
    for g in CELLS:
        cnf.append([-fill[g]] + [val[g, v] for v in range(1, N + 1)])
        cnf += CardEnc.atmost([val[g, v] for v in range(1, N + 1)], 1, vpool=pool, encoding=EncType.seqcounter).clauses
        for v in range(1, N + 1):
            cnf.append([-val[g, v], fill[g]])
            cnf.extend([-val[g, v], -hook[k, g], num[k, v]] for k in range(1, N + 1))
    for v in range(1, N + 1):
        cnf += CardEnc.equals([val[g, v] for g in CELLS], v, vpool=pool, encoding=EncType.seqcounter).clauses
    for r, c in itertools.product(range(N - 1), repeat=2):
        cnf.append([-fill[r, c], -fill[r + 1, c], -fill[r, c + 1], -fill[r + 1, c + 1]])
    for g, s in S.items():
        if s.isdigit() or (empty == "black" and s == "black") or (empty == "all marks"): cnf.append([-fill[g]])
    for (r, c), n in NUMS.items():
        lits = []
        for dr, dc in itertools.product((-1, 0, 1), repeat=2):
            h = (r + dr, c + dc)
            if (dr or dc) and (king or not (dr and dc)) and h in fill:
                for v in range(1, N + 1): lits += [val[h, v]] * v
        # weighted sum as repeated distinct aliases
        alias = []
        for l in lits:
            a = pool.id(("alias", r, c, len(alias))); cnf.extend([[-a, l], [a, -l]]); alias.append(a)
        if n > len(alias): return "impossible"
        cnf += CardEnc.equals(alias, n, vpool=pool, encoding=EncType.seqcounter).clauses
    found, tries = [], 0
    with Cadical153(bootstrap_with=cnf) as s:
        while len(found) < limit and tries < timeout_models and s.solve():
            tries += 1
            m = set(s.get_model())
            on = {g for g in CELLS if fill[g] in m}
            seen, stack = set(), [next(iter(on))]
            while stack:
                g = stack.pop()
                if g in seen: continue
                seen.add(g)
                stack += [(g[0] + a, g[1] + b) for a, b in ((1,0),(-1,0),(0,1),(0,-1)) if (g[0]+a, g[1]+b) in on]
            if seen != on:
                edge = {(r + a, c + b) for r, c in seen for a, b in ((1,0),(-1,0),(0,1),(0,-1))} - seen
                edge = [fill[h] for h in edge if h in fill]
                other = next(iter(on - seen))
                s.add_clause([-fill[next(iter(seen))], -fill[other]] + edge)
                continue
            vals = {g: v for g in CELLS for v in range(1, N + 1) if val[g, v] in m}
            found.append(vals)
            s.add_clause([-val[g, v] for g, v in vals.items()])
    if tries >= timeout_models and not found: return "gave up"
    return len(found)

if __name__ == "__main__":
    for rule in ("loose", "strict", "strict+dotcorner"):
        print("marks as hook arms,", rule, "->", "possible" if mark_test(rule) else "IMPOSSIBLE", flush=True)
    for empty, king in itertools.product(("number cells only", "black", "all marks"), (False, True)):
        print(f"sum clues, forced empty: {empty}, {'8' if king else '4'} neighbours -> solutions (capped 2):",
              sum_test(empty, king), flush=True)
