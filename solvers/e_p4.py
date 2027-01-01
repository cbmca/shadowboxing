"""Page 4, independent encoding.  usage: e_p4.py bounds | e_p4.py a b c"""
import sys, json, itertools
from e_common import *

g4 = G["page4"]; N = g4["size"]
ARW = {(r, c): d for r, c, d in g4["arrows"]}
NUM = {(r, c): v for r, c, v in g4["numbers"]}
CIR = [(r, c) for r, c, k in g4["grey"] if k == "circle"]
SQ = [(r, c) for r, c, k in g4["grey"] if k == "square"]
CELLS = [(r, c) for r in range(N) for c in range(N)]
LIVE = [c for c in CELLS if c not in ARW]
D = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}

def clues(f):
    x = {c: f.v("x", c) for c in CELLS}
    for c in ARW: f.add(-x[c])
    for (r, c), val in NUM.items():
        f.add(x[r, c])
        f.card("equals", [x[a, b] for a in (r-1, r, r+1) for b in (c-1, c, c+1) if 0 <= a < N and 0 <= b < N], val)
    for (r, c), ds in ARW.items():
        # seen[d][k] = a kept cell lies within distance k in direction d
        seen = {}
        for d, (dr, dc) in D.items():
            prev, seen[d] = None, []
            for k in range(1, N):
                h = (r+dr*k, c+dc*k)
                s = f.v("seen", (r, c), d, k)
                lits = ([] if prev is None else [prev]) + ([x[h]] if h in x else [])
                f.add(-s, *lits)
                for l in lits: f.add(-l, s)
                seen[d].append(s); prev = s
        first = sorted(ds)[0]
        near = []
        for k in range(N-1):                       # k+1 = nearest distance
            z = f.v("near", (r, c), k); near.append(z)
            for d in D:
                if d in ds:
                    f.add(-z, seen[d][k])
                    if k: f.add(-z, -seen[d][k-1])
                else:
                    f.add(-z, -seen[d][k])
        f.add(*near)
    return x

def shape(f, x):
    root = {}
    first = sorted(NUM)[0]
    r = f.v("rt"); f.add(r); root[first] = r
    supported(f, "kept", x, root, CELLS, N, 9)
    off = {c: -x[c] for c in CELLS}
    rimroot = {}
    for c in CELLS:
        if 0 in c or N-1 in c:
            z = f.v("rim", c); f.add(z); rimroot[c] = z
    supported(f, "cut", off, rimroot, CELLS, N, 9)

# ---- geometry ----
add = lambda a, b, k=1: tuple(i + k*j for i, j in zip(a, b))
neg = lambda a: tuple(-i for i in a)
dot = lambda a, b: sum(i*j for i, j in zip(a, b))
def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
AXES = [(1,0,0), (-1,0,0), (0,1,0), (0,-1,0), (0,0,1), (0,0,-1)]

def surface(dims):
    size = [2*d for d in dims]; sq = {}
    for ax in range(3):
        for side in (0, 1):
            n = tuple((1 if side else -1) if i == ax else 0 for i in range(3))
            rng = [[side*size[ax]] if i == ax else range(1, size[i], 2) for i in range(3)]
            for p in itertools.product(*rng): sq[p] = n
    return sq

def roll(sq, p, u, d):
    """Move one paper step d from square p with paper-right u. Returns (q, new u)."""
    n = sq[p]; down = cross(u, n)
    t = {"R": u, "L": neg(u), "D": down, "U": neg(down)}[d]
    q = add(p, t, 2)
    if q in sq and sq[q] == n: return q, u
    q = add(add(p, t), n, -1)
    a, b = dot(u, t), dot(u, n)       # quarter turn taking n->t and t->-n
    w = add(add(u, t, -a), n, -b)
    w = add(add(w, n, -a), t, b)
    return q, w

def rotations():
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            M = [tuple(signs[i] if j == perm[i] else 0 for j in range(3)) for i in range(3)]
            if dot(cross(M[0], M[1]), M[2]) == 1: yield perm, signs, M

def solve(dims):
    f = Cnf(); x = clues(f); shape(f, x)
    sq = surface(dims); area = len(sq); size = [2*d for d in dims]
    f.card("equals", [x[c] for c in LIVE], area)
    P = {c: {p: f.v("pos", c, p) for p in sq} for c in LIVE}
    R = {c: {u: f.v("right", c, u) for u in AXES} for c in LIVE}
    for c in LIVE:
        for lits in (list(P[c].values()), list(R[c].values())):
            f.add(-x[c], *lits); f.card("atmost", lits, 1)
            for l in lits: f.add(-l, x[c])
        for p, n in sq.items():
            for u in AXES:
                if dot(u, n): f.add(-P[c][p], -R[c][u])
    for p in sq:
        f.card("equals", [P[c][p] for c in LIVE], 1)
    states = [(p, u) for p, n in sq.items() for u in AXES if not dot(u, n)]
    table = {d: {s: roll(sq, *s, d) for s in states} for d in D}
    for c in LIVE:
        for d, (dr, dc) in D.items():
            h = (c[0]+dr, c[1]+dc)
            if h not in P: continue
            for p, u in states:
                q, w = table[d][p, u]
                f.add(-P[c][p], -R[c][u], -x[h], P[h][q])
                f.add(-P[c][p], -R[c][u], -x[h], R[h][w])
    # symmetry: first numbered cell only in one representative of each box-rotation orbit
    good = []
    for perm, signs, M in rotations():
        if all(dims[i] == dims[perm[i]] for i in range(3)):
            good.append(M)
    centre = tuple(dims)
    def act(M, p, u):
        rel = add(p, centre, -1)
        return add(tuple(dot(row, rel) for row in M), centre), tuple(dot(row, u) for row in M)
    g0 = sorted(NUM)[0]
    for s in states:
        if s != min(act(M, *s) for M in good):
            f.add(-P[g0][s[0]], -R[g0][s[1]])
    # grey clues
    axis = {p: next(i for i in range(3) if n[i]) for p, n in sq.items()}
    for c in CIR:
        for p in sq:
            opp = tuple(size[i]-v if i == axis[p] else v for i, v in enumerate(p))
            f.add(-P[c][p], *[P[h][opp] for h in CIR if h != c])
    for c in SQ:
        for p, n in sq.items():
            nb = [q for q in sq if sq[q] == n and sum(abs(a-b) for a, b in zip(p, q)) == 2]
            f.add(-P[c][p], *[P[h][q] for q in nb for h in SQ if h != c])
    sols = []
    with Solver("cd153", bootstrap_with=f.cl) as s:
        while len(sols) < 2 and s.solve():
            m = set(s.get_model()); on = sorted(c for c in CELLS if x[c] in m)
            sols.append(on); s.add_clause([-x[c] if x[c] in m else x[c] for c in CELLS])
    return sols

def bounds():
    def feasible(kind, k):
        f = Cnf(); x = clues(f); shape(f, x); f.card(kind, [x[c] for c in LIVE], k)
        with Solver("cd153", bootstrap_with=f.cl) as s:
            return s.solve()
    lo, hi = len(NUM), len(LIVE)          # max kept
    while lo < hi:
        m = (lo+hi+1)//2
        lo, hi = (m, hi) if feasible("atleast", m) else (lo, m-1)
    top = lo
    lo, hi = len(NUM), top                # min kept
    while lo < hi:
        m = (lo+hi)//2
        lo, hi = (lo, m) if feasible("atmost", m) else (m+1, hi)
    return lo, top

if __name__ == "__main__":
    if sys.argv[1] == "bounds":
        print(*bounds())
    else:
        dims = tuple(map(int, sys.argv[1:4]))
        sols = solve(dims)
        extra = ""
        if dims == (4, 4, 5) and sols:
            stored = sorted(tuple(c) for c in json.load(open("solution4.json"))[0]["kept"])
            extra = f" equals-stored={sols[0] == stored}"
        print(f"RESULT {dims} solutions={len(sols)}{extra}", flush=True)
