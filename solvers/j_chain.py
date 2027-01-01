"""Chained page-5 rules. Stage 1: every '-'/'|' mark grows into a segment (shaded). Stage 2: numbers read the result."""
import itertools, json, random, time
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical153

G = json.load(open("grids.json"))["page5"]
N = G["size"]
S = {(r, c): s for r, c, s in G["symbols"]}
WALLS = {tuple(w) for w in G["walls"]}
NUMS = {k: int(v) for k, v in S.items() if v.isdigit()}
BLACK = {k for k, v in S.items() if v == "black"}
CELLS = [(r, c) for r in range(N) for c in range(N)]
W = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ins = lambda g: 0 <= g[0] < N and 0 <= g[1] < N
nb = lambda g: [(g[0]+a, g[1]+b) for a, b in W if ins((g[0]+a, g[1]+b))]
walled = lambda g, h: (("h", max(g[0], h[0]), g[1]) if g[1] == h[1] else ("v", g[0], max(g[1], h[1]))) in WALLS

def walk(g, d, block_black, block_walls, block_nums):
    out, cur = [], g
    while True:
        h = (cur[0]+d[0], cur[1]+d[1])
        if not ins(h) or (block_walls and walled(cur, h)) or (block_black and h in BLACK) or (block_nums and h in NUMS):
            return out
        out.append(h); cur = h

def segments(pool, cnf, x, marks, seg_walls, cross):
    cover = {}
    for m, s in marks.items():
        cnf.append([x[m]])
        if s == "n": continue
        for d in (W[2:] if s == "-" else W[:2]):
            prev = None
            for h in walk(m, d, True, seg_walls, True):
                if marks.get(h, s) != s: break
                v = pool.id(("seg", s, m, d, h))
                cnf.append([-v, x[h]])
                if prev: cnf.append([-v, prev])
                prev = v
                cover.setdefault((h, s), []).append(v)
    for g in CELLS:
        if g in marks: continue
        h, v = cover.get((g, "-"), []), cover.get((g, "|"), [])
        cnf.append([-x[g]] + h + v)
        if not cross:
            cnf.extend([-a, -b] for a in h for b in v)

def sight_clue(pool, cnf, x, g, value, kind, look_shaded, bb, bw):
    lit = lambda h: x[h] if look_shaded else -x[h]
    rays = [walk(g, d, bb, bw, False) for d in W]
    exact = []
    for ray in rays:
        es = []
        for k in range(len(ray)+1):
            e = pool.id(("len", g, ray[0] if ray else None, len(es), id(ray)))
            es.append(e)
            cnf.extend([-e, lit(h)] for h in ray[:k])
            if k < len(ray): cnf.append([-e, -lit(ray[k])])
        cnf.append(es); exact.append(es)
    opts = []
    for t in itertools.product(*[range(len(r)+1) for r in rays]):
        if kind == "sum+self": val = 1 + sum(t)
        elif kind == "sum": val = sum(t)
        else:
            val = 1
            for k in t: val *= k or 1
        if val == value:
            o = pool.id(("opt", g, t)); opts.append(o)
            cnf.extend([-o, exact[i][k]] for i, k in enumerate(t))
    cnf.append(opts)

def size_clue(pool, cnf, x, g, v, colour_shaded, bw):
    """connected group of g (same shading) has exactly v cells; black is never part of a group."""
    lit = lambda h: x[h] if colour_shaded else -x[h]
    adj = lambda a: [h for h in nb(a) if h not in BLACK and not (bw and walled(a, h))]
    cnf.append([lit(g)])
    reach, front = {g}, [g]
    for _ in range(v):
        front = [h for a in front for h in adj(a) if h not in reach and not reach.add(h)]
    prev = {g: pool.id(("R", g, g, 0))}; cnf.append([prev[g]])
    dist = {g: 0}
    q = [g]
    for a in q:
        for h in adj(a):
            if h not in dist: dist[h] = dist[a]+1; q.append(h)
    for d in range(1, v):
        cur = {}
        for h in [h for h, k in dist.items() if k <= d]:
            m = pool.id(("R", g, h, d)); cur[h] = m
            src = [prev[n] for n in adj(h)+[h] if n in prev]
            cnf.append([-m]+src); cnf.append([-m, lit(h)])
            cnf.extend([-s, -lit(h), m] for s in src)
        prev = cur
    for h, m in prev.items():
        cnf.extend([-m, -lit(n)] + ([prev[n]] if n in prev else []) for n in adj(h))
    cnf.extend(CardEnc.equals(list(prev.values()), v, vpool=pool, encoding=EncType.seqcounter).clauses)

def solve(marks, nums, clue, dots, seg_walls, clue_walls, cross, black_blocks=True, limit=2, budget=60):
    pool = IDPool(); x = {g: pool.id(("x", g)) for g in CELLS}; cnf = []
    for g in BLACK: cnf.append([-x[g]])
    for g in NUMS:
        cnf.append([x[g]] if clue.endswith("shaded-num") else [-x[g]])
    if dots != "free":
        for g, s in S.items():
            if s == "dot": cnf.append([x[g]] if dots == "shaded" else [-x[g]])
    # number cells are not produced by segments even when they count as shaded
    segments(pool, cnf, x, {**marks, **({g: "n" for g in NUMS} if clue.endswith("shaded-num") else {})}, seg_walls, cross)
    for g, v in nums.items():
        kind = clue.split(":")[0]
        if kind == "size": size_clue(pool, cnf, x, g, v, clue.endswith("shaded-num"), clue_walls)
        else: sight_clue(pool, cnf, x, g, v, kind, clue.endswith("shaded-num"), black_blocks, clue_walls)
    found = []
    t = time.time()
    with Cadical153(bootstrap_with=cnf) as s:
        while len(found) < limit:
            if time.time()-t > budget: return found, "timeout"
            if not s.solve(): return found, "exhausted"
            m = set(s.get_model()); on = frozenset(g for g in CELLS if x[g] in m)
            found.append(on)
            s.add_clause([-x[g] if g in on else x[g] for g in CELLS])
    return found, "limit"

def check(on, marks, nums, clue, black_blocks, clue_walls):
    """independent re-check of the stage-2 numbers"""
    want = clue.endswith("shaded-num")
    for g, v in nums.items():
        if clue.startswith("size"):
            seen, st = {g}, [g]
            while st:
                a = st.pop()
                for h in nb(a):
                    if h not in seen and h not in BLACK and (h in on) == want and not (clue_walls and walled(a, h)):
                        seen.add(h); st.append(h)
            got = len(seen)
        else:
            lens = []
            for d in W:
                n = 0
                for h in walk(g, d, black_blocks, clue_walls, False):
                    if (h in on) != want: break
                    n += 1
                lens.append(n)
            prod = 1
            for k in lens: prod *= k or 1
            got = {"sum+self": 1+sum(lens), "sum": sum(lens), "prod": prod}[clue.split(":")[0]]
        if got != v or (g in on) != want: return False
    return all(m in on for m in marks) and not (on & BLACK)

MARKS = {k: v for k, v in S.items() if v in ("-", "|")}

def planted(clue, bb):
    """random segments, numbers computed from them: the solver must find an answer."""
    random.seed(1)
    on = set(MARKS)
    for m, s in MARKS.items():
        for d in (W[2:] if s == "-" else W[:2]):
            for h in walk(m, d, True, False, True)[:random.randint(0, 2)]:
                if MARKS.get(h, s) != s: break
                on.add(h)
    want = clue.endswith("shaded-num")
    if want: on |= set(NUMS)
    nums = {}
    for g in NUMS:
        if clue.startswith("size"):
            seen, st = {g}, [g]
            while st:
                for h in nb(st.pop()):
                    if h not in seen and h not in BLACK and (h in on) == want: seen.add(h); st.append(h)
            if len(seen) > 30: continue
            nums[g] = len(seen)
        else:
            lens = []
            for d in W:
                n = 0
                for h in walk(g, d, bb, False, False):
                    if (h in on) != want: break
                    n += 1
                lens.append(n)
            prod = 1
            for k in lens: prod *= k or 1
            nums[g] = {"sum+self": 1+sum(lens), "sum": sum(lens), "prod": prod}[clue.split(":")[0]]
    f, st = solve(MARKS, nums, clue, "free", False, False, True, bb, limit=1)
    return bool(f) and check(f[0], MARKS, nums, clue, bb, False), len(nums)

if __name__ == "__main__":
    clues = [f"{k}:{c}" for k in ("size", "sum+self", "sum", "prod") for c in ("open-num", "shaded-num")]
    print("planted self-test:", {c: planted(c, False) for c in clues})
    tally = {}
    for clue, dots, sw, cw, cross, bb in itertools.product(clues, ["free", "open", "shaded"], [False, True], [False, True], [False, True], [False, True]):
        if clue.startswith("size") and not bb: continue
        f, st = solve(MARKS, NUMS, clue, dots, sw, cw, cross, bb)
        key = (clue, "SOLUTIONS %d" % len(f) if f else ("timeout" if st == "timeout" else "none"))
        tally.setdefault(key, []).append((dots, sw, cw, cross, bb))
        if f:
            assert all(check(o, MARKS, NUMS, clue, bb, cw) for o in f)
    for k, v in sorted(tally.items()):
        print(k, len(v), "variants", v[:3] if k[1] != "none" else "")
