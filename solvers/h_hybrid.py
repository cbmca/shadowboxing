"""Page 5 hybrids: shading rules mixing pages 1-4. x = shaded."""
import itertools, json, random, sys, time
from math import prod
from multiprocessing import Pool
from pysat.formula import IDPool
from pysat.solvers import Cadical153
import explore3 as E

G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
N = 11
CELLS = [(r, c) for r in range(N) for c in range(N)]
NUM = {k: int(v) for k, v in S.items() if v.isdigit()}
E.N, E.CELLS = N, CELLS
W = E.W
ins = lambda r, c: 0 <= r < N and 0 <= c < N
BLOCKS = [[(r, c) for r in range(a, a + h) for c in range(b, b + w)] for a, b, h, w in ((0, 0, 6, 5), (0, 5, 5, 6), (5, 6, 6, 5), (6, 0, 5, 6))]
CLASS = {"lines": [g for g, s in S.items() if s in "-|"], "punct": [g for g, s in S.items() if s in ("dot", "comma", "short-", "small-dot")],
         "black": [g for g, s in S.items() if s == "black"]}

def counter(pool, cnf, lits):
    """out[j] <=> at least j+1 of lits are true."""
    prev = []
    for x in lits:
        cur = []
        for j in range(len(prev) + 1):
            s = pool.id(("cnt", len(pool.obj2id), j))
            a = prev[j] if j < len(prev) else None
            b = prev[j - 1] if j else None
            if a: cnf.append([-a, s])
            cnf.append([-x, s] + ([-b] if b else []))
            cnf.append([-s, x] + ([a] if a else []))
            if b: cnf.append([-s, b] + ([a] if a else []))
            cur.append(s)
        prev = cur
    return prev

def rays(g):
    return [[(g[0] + a * j, g[1] + b * j) for j in range(1, N) if ins(g[0] + a * j, g[1] + b * j)] for a, b in W]

def sight(pool, x, cnf, mode, nums):
    for g, v in nums.items():
        cnf.append([x[g]])
        reach = []
        for d, ray in enumerate(rays(g)):
            prev, lits = None, []
            for h in ray:
                a = pool.id(("reach", g, d, h))
                cnf.extend([[-a, x[h]]] + ([[-a, prev], [a, -prev, -x[h]]] if prev else [[a, -x[h]]]))
                lits.append(a); prev = a
            reach.append(lits)
        if mode in ("sum", "sum+self"):
            need = v - (mode == "sum+self")
            out = counter(pool, cnf, [l for r in reach for l in r])
            if need < 0 or need > len(out): cnf.append([]); continue
            if need: cnf.append([out[need - 1]])
            if need < len(out): cnf.append([-out[need]])
        else:
            choices = []
            for t in itertools.product(*(range(len(r) + 1) for r in reach)):
                if prod(n for n in t if n) != v: continue
                z = pool.id(("t", g, t)); choices.append(z)
                for r, n in zip(reach, t):
                    if n: cnf.append([-z, r[n - 1]])
                    if n < len(r): cnf.append([-z, -r[n]])
            cnf.append(choices)

def solve(v, nums=NUM, budget=15, limit=2):
    pool = IDPool(); x = {g: pool.id(("x", g)) for g in CELLS}; cnf = []
    num = v["num"]
    if num == "choco":
        E.NUM = nums; E.choco(pool, x, cnf)
    else:
        sight(pool, x, cnf, num, nums)
    for cls, cells in CLASS.items():
        if v[cls] != "free":
            cnf += [[x[g] if v[cls] == "on" else -x[g]] for g in cells]
    if v["orient"]:  # '-' / '|': own colour continues along the mark and not across it
        for g, s in S.items():
            if s not in "-|": continue
            al = [(g[0], g[1] + d) for d in (-1, 1)] if s == "-" else [(g[0] + d, g[1]) for d in (-1, 1)]
            ac = [(g[0] + d, g[1]) for d in (-1, 1)] if s == "-" else [(g[0], g[1] + d) for d in (-1, 1)]
            for col in (1, -1):
                cnf.append([-col * x[g]] + [col * x[h] for h in al if ins(*h)])
                cnf += [[-col * x[g], -col * x[h]] for h in ac if ins(*h)]
    if v["sym"]:
        for r, c in CELLS:
            h = (10 - r, 10 - c) if v["sym"] == 180 else (c, 10 - r)
            cnf += [[-x[r, c], x[h]], [x[r, c], -x[h]]]
    if v["blocks"]:
        outs = [counter(pool, cnf, [x[g] for g in b]) for b in BLOCKS]
        for o in outs[1:]:
            for a, b in zip(outs[0], o): cnf += [[-a, b], [a, -b]]
    found, start = [], time.time()
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(found) < limit:
            left = budget - (time.time() - start)
            if left <= 0: return found, "timeout"
            import threading
            t = threading.Timer(left, sat.interrupt); t.start()
            ok = sat.solve_limited(expect_interrupt=True); t.cancel()
            if ok is None: return found, "timeout"
            if not ok: return found, "done"
            m = set(sat.get_model()); on = {g for g in CELLS if x[g] in m}; bad = False
            rim = lambda p: {n for g in p for n in E.nb(g)} - p
            if v["conn"]:
                parts = sorted(E.comps(on), key=len)
                for p in parts[:-1]:
                    bad = True
                    sat.add_clause([-x[min(p)], -x[min(parts[-1])]] + [x[h] for h in rim(p)])
            if num == "choco":
                for p in E.comps(set(CELLS) - on):
                    rs = [r for r, _ in p]; cs = [c for _, c in p]
                    if len(p) == (max(rs) - min(rs) + 1) * (max(cs) - min(cs) + 1):
                        bad = True
                        sat.add_clause([x[g] for g in p] + [-x[h] for h in rim(p)])
            if not bad:
                found.append(sorted(on))
                sat.add_clause([-x[g] if g in on else x[g] for g in CELLS])
    return found, "limit"

def check(v, on, nums=NUM):
    on = set(on)
    comp = lambda g: next(p for p in E.comps(on if g in on else set(CELLS) - on) if g in p)
    for g, val in nums.items():
        if v["num"] == "choco":
            assert len(comp(g)) == val, ("size", g)
        else:
            n = []
            for ray in rays(g):
                k = 0
                while k < len(ray) and ray[k] in on: k += 1
                n.append(k)
            got = {"sum": sum(n), "sum+self": sum(n) + 1, "prod": prod(k for k in n if k)}[v["num"]]
            assert g in on and got == val, ("sight", g, got, val)
    if v["num"] == "choco":
        for col in (on, set(CELLS) - on):
            for p in E.comps(col):
                rs = [r for r, _ in p]; cs = [c for _, c in p]
                assert (len(p) == (max(rs)-min(rs)+1) * (max(cs)-min(cs)+1)) == (col is on)
    for cls, cells in CLASS.items():
        if v[cls] != "free": assert all((g in on) == (v[cls] == "on") for g in cells)
    if v["conn"]: assert len(list(E.comps(on))) == 1
    if v["blocks"]: assert len({len(on & set(b)) for b in BLOCKS}) == 1
    if v["sym"]: assert {((10-r, 10-c) if v["sym"] == 180 else (c, 10-r)) for r, c in on} == on

KEYS = ["num", "lines", "punct", "black", "orient", "sym", "blocks", "conn"]
ALL = [dict(zip(KEYS, c)) for c in itertools.product(["sum", "sum+self", "prod", "choco"], ["free", "on", "off"], ["free", "on", "off"],
                                                      ["free", "on", "off"], [False, True], [0, 180, 90], [False, True], [False, True])
       if not (c[0] == "choco" and c[7])]

def job(v):
    found, how = solve(v)
    for f in found: check(v, f)
    return v, len(found), how, found[:1]

def plant():
    """Encoder self-test: a random grid's own clues must be solvable."""
    random.seed(3)
    base = dict(num="sum", lines="free", punct="free", black="free", orient=False, sym=0, blocks=False, conn=False)
    for mode in ("sum", "sum+self", "prod"):
        on = {g for g in CELLS if random.random() < .7} | set(NUM)
        nums = {}
        for g in NUM:
            n = []
            for ray in rays(g):
                k = 0
                while k < len(ray) and ray[k] in on: k += 1
                n.append(k)
            nums[g] = {"sum": sum(n), "sum+self": sum(n) + 1, "prod": prod(k for k in n if k)}[mode]
        found, how = solve(dict(base, num=mode), nums)
        assert found, mode
        check(dict(base, num=mode), found[0], nums)
    print("planted self-test passed", flush=True)

if __name__ == "__main__":
    plant()
    print(len(ALL), "variants", flush=True)
    res = []
    with Pool(6) as p:
        for i, (v, n, how, f) in enumerate(p.imap_unordered(job, ALL, chunksize=4)):
            res.append({"v": v, "n": n, "how": how, "sol": f})
            if n == 1 and how == "done": print("UNIQUE", v, flush=True)
            if i % 250 == 249:
                json.dump(res, open("h_results.json", "w")); print(i + 1, "done", flush=True)
    json.dump(res, open("h_results.json", "w"))
    for num in ("sum", "sum+self", "prod", "choco"):
        r = [a for a in res if a["v"]["num"] == num]
        print(num, "none:", sum(a["n"] == 0 and a["how"] == "done" for a in r), "unique:", sum(a["n"] == 1 and a["how"] == "done" for a in r),
              "multiple:", sum(a["n"] >= 2 for a in r), "one+timeout:", sum(a["n"] == 1 and a["how"] == "timeout" for a in r),
              "timeout:", sum(a["n"] == 0 and a["how"] == "timeout" for a in r))
