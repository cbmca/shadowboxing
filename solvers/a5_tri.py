"""Tri Tri Again on page 5: right triangle of area n around each number. Also arithmetic eliminations."""
import itertools, json
from pysat.solvers import Cadical153
G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
N = 11
NUMS = {g: int(s) for g, s in S.items() if s.isdigit()}
BLACK = [g for g, s in S.items() if s == "black"]

def overlap(a, b):
    for poly in (a, b):
        for i in range(len(poly)):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
            ax, ay = y2 - y1, x1 - x2
            pa = [ax * x + ay * y for x, y in a]; pb = [ax * x + ay * y for x, y in b]
            if max(pa) <= min(pb) or max(pb) <= min(pa): return False
    return True

def inside(tri, pt):
    signs = [(tri[(i+1)%3][0]-x)*(pt[1]-y) - (tri[(i+1)%3][1]-y)*(pt[0]-x) for i, (x, y) in enumerate(tri)]
    return all(s >= 0 for s in signs) or all(s <= 0 for s in signs)

def options(g, n, avoid_black):
    r, c = g
    out = []
    for w in range(1, N + 1):
        if 2 * n % w: continue
        h = 2 * n // w
        for x, y in itertools.product(range(N + 1), repeat=2):
            for dx, dy in itertools.product((-1, 1), repeat=2):
                t = [(x, y), (x + dx * w, y), (x, y + dy * h)]
                if not all(0 <= a <= N and 0 <= b <= N for a, b in t): continue
                if not all(inside(t, (c + i, r + j)) for i in (0, 1) for j in (0, 1)): continue
                if avoid_black and any(overlap(t, [(q, p), (q+1, p), (q+1, p+1), (q, p+1)]) for p, q in BLACK): continue
                out.append(t)
    return out

for avoid in (False, True):
    opts = [(g, t) for g, n in NUMS.items() for t in options(g, n, avoid)]
    cnf = [[i + 1 for i, (g, _) in enumerate(opts) if g == h] for h in NUMS]
    for (i, (g, a)), (j, (h, b)) in itertools.combinations(enumerate(opts), 2):
        if g == h or overlap(a, b): cnf.append([-i - 1, -j - 1])
    count = 0
    with Cadical153(bootstrap_with=cnf) as s:
        while count < 1000 and s.solve():
            m = s.get_model(); count += 1
            s.add_clause([-v for v in m if v > 0])
    print(f"tri-tri, triangles avoid black={avoid}: solutions (capped 1000) =", count)

print("\nArithmetic eliminations")
far = {(n, g): max(abs(g[0]-r) + abs(g[1]-c) for r in range(N) for c in range(N)) for g, n in NUMS.items()}
print(" block party (nearest same value exactly K away): impossible for", [(n, "farthest cell", d) for (n, g), d in far.items() if n > d])
print(" fences (arms from the post): impossible for", [(n, "max", N-1+max(g[1], N-1-g[1])) for g, n in NUMS.items() if n > N-1+max(g[1], N-1-g[1])])
print(" subtiles (n copies of n): largest n fitting is", max(k for k in range(20) if k*(k+1)//2 <= N*N), "but givens include 20, 21")
print(" knight path labels, parity (label - colour) within top-right block:", sorted((n, (n - sum(g)) % 2) for g, n in NUMS.items() if g[0] < 5 and g[1] >= 5))
