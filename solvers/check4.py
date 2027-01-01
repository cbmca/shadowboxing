"""Check the page 4 solution against each rule, without using the solver's constraints."""
import json
g = json.load(open("grids.json"))["page4"]
s = json.load(open("solution4.json"))[0]
n, dims = g["size"], s["dims"]
kept = {tuple(c) for c in s["kept"]}
cells = {(r, c) for r in range(n) for c in range(n)}
nbrs = lambda r, c: [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]

def reach(start, allowed):
    seen, stack = set(start), list(start)
    while stack:
        for h in nbrs(*stack.pop()):
            if h in allowed and h not in seen:
                seen.add(h); stack.append(h)
    return seen

assert reach([min(kept)], kept) == kept, "not connected"
cut = cells - kept
assert reach([c for c in cut if 0 in c or n - 1 in c], cut) == cut, "hole"
for r, c, v in g["numbers"]:
    assert (r, c) in kept and sum((y, x) in kept for y in (r-1, r, r+1) for x in (c-1, c, c+1)) == v, ("number", r, c)
for r, c, d in g["arrows"]:
    dist = {}
    for w, (dr, dc) in dict(U=(-1, 0), D=(1, 0), L=(0, -1), R=(0, 1)).items():
        dist[w] = next((k for k in range(1, n) if (r + dr * k, c + dc * k) in kept), 99)
    assert (r, c) in cut and "".join(sorted(w for w in dist if dist[w] == min(dist.values()))) == d, ("arrow", r, c)
pos = {tuple(map(int, k.split(","))): tuple(v[0]) for k, v in s["place"].items()}
a, b, c = dims
assert set(pos) == kept and len(set(pos.values())) == len(kept) == 2 * (a*b + b*c + a*c), "not a full cover"
axis = lambda p: next(i for i in range(3) if p[i] in (0, 2 * dims[i]))
for r, c_ in kept:  # paper neighbours stay neighbours on the surface
    for h in nbrs(r, c_):
        if h in kept:
            assert sum((x - y) ** 2 for x, y in zip(pos[r, c_], pos[h])) in (2, 4), ("torn", r, c_, h)
grey = {k: [(r, c) for r, c, t in g["grey"] if t == k] for k in ("circle", "square")}
for x in grey["circle"]:
    p, i = pos[x], axis(pos[x])
    opp = tuple(2 * dims[i] - v if j == i else v for j, v in enumerate(p))
    assert any(pos[y] == opp for y in grey["circle"] if y != x), ("circle", x)
for x in grey["square"]:
    i = axis(pos[x])
    assert any(axis(pos[y]) == i and pos[y][i] == pos[x][i] and sum((u - v) ** 2 for u, v in zip(pos[x], pos[y])) == 4
               for y in grey["square"] if y != x), ("square", x)
print("all rules hold:", len(kept), "cells on a", dims, "box")
