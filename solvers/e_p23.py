"""Pages 2 and 3, static encodings (no lazy clauses)."""
import json, itertools, time
from math import prod
from e_common import *

def page2():
    g = G["page2"]; N = g["size"]; NUM = {(r, c): v for r, c, v in g["numbers"]}
    CELLS = [(r, c) for r in range(N) for c in range(N)]
    f = Cnf(); x = {c: f.v("x", c) for c in CELLS}
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    for c, val in NUM.items():
        f.add(x[c])
        lens = []
        for d, (a, b) in enumerate(dirs):
            ray = []
            while 0 <= c[0]+a*(len(ray)+1) < N and 0 <= c[1]+b*(len(ray)+1) < N:
                ray.append((c[0]+a*(len(ray)+1), c[1]+b*(len(ray)+1)))
            exact = [f.v("len", c, d, k) for k in range(len(ray)+1)]
            f.add(*exact)
            for k, z in enumerate(exact):
                for h in ray[:k]: f.add(-z, x[h])
                if k < len(ray): f.add(-z, -x[ray[k]])
            lens.append(exact)
        # forbid wrong products by prefix
        def rec(d, chosen, p):
            if d == 4:
                if p != val: f.add(*[-l for l in chosen])
                return
            for k, z in enumerate(lens[d]):
                q = p * max(k, 1)
                if val % q: f.add(*[-l for l in chosen + [z]])
                else: rec(d+1, chosen+[z], q)
        rec(0, [], 1)
    root = sorted(NUM)[0]
    r = f.v("rt"); f.add(r)
    supported(f, "p2", x, {root: r}, CELLS, N, 8)
    # one selector per isometry (all 7 non-identity linear parts, any translation)
    lin = [((0,-1),(1,0)), ((-1,0),(0,-1)), ((0,1),(-1,0)), ((1,0),(0,-1)), ((-1,0),(0,1)), ((0,1),(1,0)), ((0,-1),(-1,0))]
    sel = {}
    for i, ((a, b), (c_, d)) in enumerate(lin):
        for tr in range(-2*N, 2*N+1):
            for tc in range(-2*N, 2*N+1):
                im = lambda p: (a*p[0]+b*p[1]+tr, c_*p[0]+d*p[1]+tc)
                if not all(0 <= im(p)[0] < N and 0 <= im(p)[1] < N for p in NUM): continue
                z = f.v("sym", i, tr, tc); sel[z] = (i, tr, tc)
                for p in CELLS:
                    q = im(p)
                    if 0 <= q[0] < N and 0 <= q[1] < N: f.add(-z, -x[p], x[q])
                    else: f.add(-z, -x[p])
    f.add(*sel)
    sols = []
    with Solver("cd153", bootstrap_with=f.cl) as s:
        while len(sols) < 3 and s.solve():
            m = set(s.get_model()); on = {c for c in CELLS if x[c] in m}
            sols.append(on); s.add_clause([-x[c] if x[c] in m else x[c] for c in CELLS])
    stored = {tuple(c) for c in json.load(open("solution2.json"))[0]["shaded"]}
    print("page2 isometry candidates:", len(sel), "solutions:", len(sols), "equals stored:", len(sols) == 1 and sols[0] == stored, flush=True)

def page3():
    g = G["page3"]; N = g["size"]; NUM = {(r, c): v for r, c, v in g["numbers"]}
    CELLS = [(r, c) for r in range(N) for c in range(N)]
    f = Cnf(); x = {c: f.v("x", c) for c in CELLS}        # true = shaded
    for r in range(N-1):
        for c in range(N-1):
            q = [(r, c), (r+1, c), (r, c+1), (r+1, c+1)]
            for i in q:
                f.add(x[i], *[-x[j] for j in q if j != i])
    # no unshaded component may be a rectangle
    for r0, c0 in CELLS:
        for r1 in range(r0, N):
            for c1 in range(c0, N):
                inner = [(r, c) for r in range(r0, r1+1) for c in range(c0, c1+1)]
                rim = {h for p in inner for h in adj(p, N)} - set(inner)
                f.add(*[x[p] for p in inner], *[-x[h] for h in rim])
    same = {}
    for p in CELLS:
        for q in adj(p, N):
            if p < q:
                e = f.v("same", p, q); same[p, q] = same[q, p] = e
                f.add(-e, -x[p], x[q]); f.add(-e, x[p], -x[q]); f.add(e, x[p], x[q]); f.add(e, -x[p], -x[q])
    for c, val in NUM.items():
        near = [p for p in CELLS if abs(p[0]-c[0]) + abs(p[1]-c[1]) < val]
        border = {h for p in near for h in adj(p, N)} - set(near)
        mem = {p: f.v("m", c, p) for p in near}
        f.add(mem[c])
        for p in near:
            for q in adj(p, N):
                if q in mem: f.add(-mem[p], -same[p, q], mem[q])
                else: f.add(-mem[p], -same[p, q])          # too far: component would exceed val
        root = f.v("rt", c); f.add(root)
        supported(f, ("p3", c), mem, {c: root}, near, N, max(1, val.bit_length()), link=lambda a, b: same[a, b])
        f.card("equals", list(mem.values()), val)
    sols = []
    with Solver("cd153", bootstrap_with=f.cl) as s:
        while len(sols) < 3 and s.solve():
            m = set(s.get_model()); on = {c for c in CELLS if x[c] in m}
            sols.append(on); s.add_clause([-x[c] if x[c] in m else x[c] for c in CELLS])
    import json as j
    d = j.load(open("solution3.json"))
    print("page3 solutions:", len(sols), "file keys:", list(d)[:5] if isinstance(d, dict) else type(d))
    stored = d.get("shaded") if isinstance(d, dict) else d
    if stored and isinstance(stored[0], str):
        stored = {(r, c) for r, row in enumerate(stored) for c, ch in enumerate(row) if ch in "#o"}
    else:
        stored = {tuple(p) for p in stored}
    print("page3 unique & equals stored:", len(sols) == 1 and sols[0] == stored, "shaded", len(sols[0]) if sols else 0, flush=True)

if __name__ == "__main__":
    for fn in (page3, page2):
        t = time.time(); fn(); print(f"  {time.time()-t:.0f}s", flush=True)
