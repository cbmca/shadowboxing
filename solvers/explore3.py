"""Quick tests of shading rules for page 3."""
import json, sys, time
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical153

G = json.load(open("grids.json"))["page3"]
N = G["size"]
NUM = {(r, c): v for r, c, v in G["numbers"]}
CELLS = [(r, c) for r in range(N) for c in range(N)]
W = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ins = lambda r, c: 0 <= r < N and 0 <= c < N
nb = lambda g: [(g[0]+a, g[1]+b) for a, b in W if ins(g[0]+a, g[1]+b)]

def comps(s):
    left = set(s)
    while left:
        st = [left.pop()]; grp = set(st)
        while st:
            for h in nb(st.pop()):
                if h in left:
                    left.remove(h); grp.add(h); st.append(h)
        yield grp

def choco(pool, x, cnf):
    """x = shaded. Shaded pieces rectangles, unshaded not, number = size of own piece."""
    for r in range(N-1):
        for c in range(N-1):
            q = [x[r, c], x[r+1, c], x[r, c+1], x[r+1, c+1]]
            for i in range(4):  # never exactly three shaded in a 2x2
                cnf.append([q[i]] + [-q[j] for j in range(4) if j != i])
    for g, v in NUM.items():
        reach = {h for h in CELLS if abs(h[0]-g[0]) + abs(h[1]-g[1]) < v}
        same = pool.id(("col", g))
        cnf += [[-same, x[g]], [same, -x[g]]]
        def eq(h):
            e = pool.id(("eq", g, h))
            cnf.extend([[-e, -x[h], same], [-e, x[h], -same], [e, x[h], same], [e, -x[h], -same]])
            return e
        E = {h: eq(h) for h in {n for h in reach for n in nb(h)} | reach}
        L = [{g: pool.id(("L", g, g, 0))}]
        cnf.append([L[0][g]])
        for d in range(1, v):
            cur = {}
            for h in reach:
                if abs(h[0]-g[0]) + abs(h[1]-g[1]) > d: continue
                m = pool.id(("L", g, h, d)); cur[h] = m
                src = [L[-1][n] for n in nb(h) + [h] if n in L[-1]]
                cnf.append([-m] + src); cnf.append([-m, E[h]])
                for s in src: cnf.append([-s, -E[h], m])
            L.append(cur)
        last = L[-1]
        for h, m in last.items():  # closed under same colour
            for n in nb(h):
                cnf.append([-m, -E[n]] + ([last[n]] if n in last else []))
        cnf.extend(CardEnc.equals(list(last.values()), v, vpool=pool, encoding=EncType.seqcounter).clauses)

def sight(inclusive, combine):
    """x = open. Number is an open cell; combine sight lengths."""
    def add(pool, x, cnf):
        for g, v in NUM.items():
            cnf.append([x[g]])
            rays = [[(g[0]+a*j, g[1]+b*j) for j in range(1, N) if ins(g[0]+a*j, g[1]+b*j)] for a, b in W]
            D = []
            for k, ray in enumerate(rays):
                opts = [pool.id(("d", g, k, n)) for n in range(len(ray)+1)]
                D.append(opts)
                cnf.append(opts)
                for n, z in enumerate(opts):
                    cnf.extend([-z, x[h]] for h in ray[:n])
                    if n < len(ray): cnf.append([-z, -x[ray[n]]])
            # running sum over the four directions
            prev = {(1 if inclusive else 0): pool.id(("s", g, -1))}
            cnf.append(list(prev.values()))
            for k in range(4):
                cur = {}
                for t, p in prev.items():
                    for n, z in enumerate(D[k]):
                        if t + n > v: cnf.append([-p, -z]); continue
                        u = cur.setdefault(t+n, pool.id(("s", g, k, t+n)))
                        cnf.append([-p, -z, u])
                prev = cur
            for t, p in prev.items():
                if t != v: cnf.append([-p])
    return add

def symmetric_maps():
    lin = [(0,-1,1,0),(-1,0,0,-1),(1,0,0,-1),(-1,0,0,1),(0,1,1,0),(0,-1,-1,0)]
    for a,b,c,d in lin:
        for dr in range(-2*N, 2*N):
            for dc in range(-2*N, 2*N):
                im = {(r, k): (a*r+b*k+dr, c*r+d*k+dc) for r, k in CELLS}
                if all(ins(*im[g]) for g in NUM): yield (a,b,c,d,dr,dc), im

def run(name, add, oc=False, osolid=None, edge_out=False, nonrect=False, noadj_closed=False, image=None, limit=2, budget=120):
    """oc: x-cells connected. edge_out: every non-x piece touches the rim. osolid: non-x connected."""
    pool = IDPool(); x = {g: pool.id(("x", g)) for g in CELLS}; cnf = []
    add(pool, x, cnf)
    if noadj_closed:
        cnf += [[x[g], x[h]] for g in CELLS for h in nb(g)]
    if image:
        for g, h in image.items():
            cnf.append([-x[g], x[h]] if ins(*h) else [-x[g]])
    found, start, it = [], time.time(), 0
    with Cadical153(bootstrap_with=cnf) as S:
        while len(found) < limit:
            if time.time() - start > budget: return found, "timeout"
            if not S.solve(): return found, "exhausted"
            m = set(S.get_model()); on = {g for g in CELLS if x[g] in m}; it += 1
            bad = False
            def rim(p): return {n for g in p for n in nb(g)} - p
            if oc:
                parts = sorted(comps(on), key=len)
                for p in parts[:-1]:
                    bad = True
                    S.add_clause([-x[min(p)], -x[min(parts[-1])]] + [x[h] for h in rim(p)])
            if edge_out or osolid:
                parts = sorted(comps(set(CELLS) - on), key=len)
                for i, p in enumerate(parts):
                    if edge_out and not any(r in (0, N-1) or c in (0, N-1) for r, c in p):
                        bad = True
                        for g in p: S.add_clause([x[g]] + [-x[h] for h in rim(p)])
                    if osolid and i < len(parts)-1:
                        bad = True
                        S.add_clause([x[min(p)], x[min(parts[-1])]] + [-x[h] for h in rim(p)])
            if nonrect:
                for p in comps(set(CELLS) - on):
                    rs = [r for r, _ in p]; cs = [c for _, c in p]
                    if len(p) == (max(rs)-min(rs)+1) * (max(cs)-min(cs)+1):
                        bad = True
                        S.add_clause([x[g] for g in p] + [-x[h] for h in rim(p)])
            if not bad:
                found.append(sorted(on))
                S.add_clause([-x[g] if g in on else x[g] for g in CELLS])
    return found, "limit"

def show(on):
    print("\n".join("".join(("o" if (r, c) in NUM else "#") if (r, c) in on else "." for c in range(N)) for r in range(N)))

if __name__ == "__main__":
    tests = {
        "choco banana (x=shaded)": dict(add=choco, nonrect=True),
        "cave": dict(add=sight(True, sum), oc=True, edge_out=True),
        "kurodoko": dict(add=sight(True, sum), oc=True, noadj_closed=True),
        "sum of sight excl self, connected": dict(add=sight(False, sum), oc=True),
        "sum of sight incl self, connected": dict(add=sight(True, sum), oc=True),
    }
    for name, kw in tests.items():
        t = time.time(); found, status = run(name, **kw)
        print(f"{name}: {len(found)} solutions ({status}) {time.time()-t:.1f}s", flush=True)
        if found: show(set(map(tuple, found[0])))
    for name, inc in (("symmetric sum excl self", False), ("symmetric sum incl self", True)):
        hits = 0
        for key, im in symmetric_maps():
            found, status = run(name, sight(inc, sum), oc=True, image=im, budget=20)
            if found or status == "timeout":
                hits += 1; print(name, key, len(found), status); found and show(set(map(tuple, found[0])))
        print(name, "maps with solutions/timeouts:", hits)
