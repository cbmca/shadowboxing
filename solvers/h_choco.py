"""Page 3 rule on page 5, plus twists to pin it down: thick lines cut groups, black squares are holes,
'-' / '|' shape their group (wider/taller), rotational symmetry, equal blocks."""
import itertools, json, time, threading
from multiprocessing import Pool
from pysat.formula import IDPool
from pysat.solvers import Cadical153
from h_hybrid import *

WALLS = {tuple(w) for w in G["walls"]}
def adj(a, b):
    (r, c), (y, z) = sorted([a, b])
    return (("h", y, z) if c == z else ("v", y, z)) not in WALLS

def make(walls, holes):
    live = [g for g in CELLS if not (holes and S.get(g) == "black")]
    ls = set(live)
    def nb(g):
        return [h for a, b in W for h in [(g[0]+a, g[1]+b)] if h in ls and (not walls or adj(g, h))]
    squares = []
    for r in range(10):
        for c in range(10):
            q = [(r, c), (r+1, c), (r, c+1), (r+1, c+1)]
            if all(g in ls for g in q) and (not walls or all(adj(q[i], q[j]) for i, j in ((0,1),(0,2),(1,3),(2,3)))):
                squares.append(q)
    return live, nb, squares

def bbox(p):
    rs = [r for r, _ in p]; cs = [c for _, c in p]
    return max(rs)-min(rs)+1, max(cs)-min(cs)+1

def run(v, limit, budget):
    live, nb, squares = make(v["walls"], v["holes"])
    E.CELLS, E.nb, E.NUM = live, nb, NUM
    pool = IDPool(); x = {g: pool.id(("x", g)) for g in CELLS}; cnf = []
    E.choco(pool, x, cnf)
    cnf = cnf[4 * (11 - 1) ** 2:]  # replace choco's 2x2 clauses with wall/hole-aware ones
    for q in squares:
        for i in range(4):
            cnf.append([x[q[i]]] + [-x[q[j]] for j in range(4) if j != i])
    for cls in ("punct", "black"):
        if v[cls] != "free" and not (cls == "black" and v["holes"]):
            cnf += [[x[g] if v[cls] == "on" else -x[g]] for g in CLASS[cls]]
    if v["sym"]:
        for r, c in CELLS:
            h = (10-r, 10-c) if v["sym"] == 180 else (c, 10-r)
            cnf += [[-x[r, c], x[h]], [x[r, c], -x[h]]]
    if v["blocks"]:
        outs = [counter(pool, cnf, [x[g] for g in b]) for b in BLOCKS]
        for o in outs[1:]:
            for a, b in zip(outs[0], o): cnf += [[-a, b], [a, -b]]
    marks = [(g, s) for g, s in S.items() if s in "-|"]
    found, start = [], time.time()
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(found) < limit:
            left = budget - (time.time() - start)
            if left <= 0: return found, "timeout"
            t = threading.Timer(left, sat.interrupt); t.start()
            ok = sat.solve_limited(expect_interrupt=True); t.cancel()
            if ok is None: return found, "timeout"
            if not ok: return found, "done"
            m = set(sat.get_model()); on = {g for g in live if x[g] in m}; bad = False
            rim = lambda p: {n for g in p for n in nb(g)} - p
            groups = [(True, p) for p in E.comps(on)] + [(False, p) for p in E.comps(set(live) - on)]
            where = {g: (col, p) for col, p in groups for g in p}
            def forbid(col, p):  # this exact group may not recur
                sat.add_clause([-x[g] if col else x[g] for g in p] + [x[h] if col else -x[h] for h in rim(p)])
            for col, p in groups:
                h, w = bbox(p)
                if not col and len(p) == h * w: bad = True; forbid(col, p)
                if col and len(p) != h * w: bad = True; forbid(col, p)
            if v["shape"] != "none":
                for g, s in marks:
                    if g not in where: continue
                    col, p = where[g]; h, w = bbox(p)
                    if v["shape"] == "shaded-only" and not col: continue
                    if not (w > h if s == "-" else h > w): bad = True; forbid(col, p)
            if not bad:
                found.append(sorted(on))
                sat.add_clause([-x[g] if g in on else x[g] for g in live])
    return found, "limit"

def check(v, on):
    live, nb, _ = make(v["walls"], v["holes"])
    E.nb = nb
    on = set(on)
    for col, cells in ((True, on), (False, set(live) - on)):
        for p in E.comps(cells):
            h, w = bbox(p)
            assert (len(p) == h * w) == col
            for g in p:
                if g in NUM: assert len(p) == NUM[g]
                if v["shape"] != "none" and S.get(g) in ("-", "|") and (col or v["shape"] == "all"):
                    assert (w > h if S[g] == "-" else h > w)

KEYS = ["walls", "holes", "shape", "punct", "black", "sym", "blocks"]
ALL = [dict(zip(KEYS, c)) for c in itertools.product([False, True], [False, True], ["none", "shaded-only", "all"],
                                                      ["free", "on", "off"], ["free", "on", "off"], [0, 180, 90], [False, True])
       if not (c[1] and c[4] != "free")]

def job(v):
    found, how = run(v, 2, 20)
    for f in found: check(v, f)
    return {"v": v, "n": len(found), "how": how, "sol": found}

if __name__ == "__main__":
    base = dict(walls=False, holes=False, shape="none", punct="free", black="free", sym=0, blocks=False)
    for name, v in (("plain", base), ("black unshaded, dots unshaded", dict(base, black="off", punct="off"))):
        f, how = run(v, 500, 60)
        for s in f[:20]: check(v, s)
        print(name, ": solutions found", len(f), how, flush=True)
    res = []
    with Pool(6) as p:
        for r in p.imap_unordered(job, ALL):
            res.append(r)
            if r["n"] == 1 and r["how"] == "done": print("UNIQUE", r["v"], flush=True)
            if len(res) % 100 == 0: print(len(res), "of", len(ALL), flush=True); json.dump(res, open("h_choco.json", "w"))
    json.dump(res, open("h_choco.json", "w"))
    print(len(res), "variants | none:", sum(r["n"] == 0 and r["how"] == "done" for r in res), "unique:", sum(r["n"] == 1 and r["how"] == "done" for r in res),
          "multiple:", sum(r["n"] >= 2 for r in res), "one+timeout:", sum(r["n"] == 1 and r["how"] == "timeout" for r in res),
          "timeout:", sum(r["n"] == 0 and r["how"] == "timeout" for r in res))
