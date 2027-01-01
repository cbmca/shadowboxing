"""It's a Metric, Too on page 5 (and the published 5x5 example as a validator).
Regions are symmetric polyominoes up to MAXSIZE; marks are optional extra constraints."""
import itertools, json, sys, heapq, multiprocessing as mp
from functools import lru_cache
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical153

ISO = [lambda r, c: (-r, -c), lambda r, c: (c, -r), lambda r, c: (-c, r),   # rot180, rot90, rot270
       lambda r, c: (-r, c), lambda r, c: (r, -c), lambda r, c: (c, r), lambda r, c: (-c, -r)]  # flip-TB, flip-LR, diagonals

def norm(cells):
    mr, mc = min(r for r, c in cells), min(c for r, c in cells)
    return frozenset((r - mr, c - mc) for r, c in cells)

@lru_cache(None)
def shapes(maxsize, n):
    """(shape, symmetries {iso index: fixed cells}) for every symmetric fixed polyomino."""
    level, out = {frozenset([(0, 0)])}, []
    for size in range(1, maxsize + 1):
        for s in level:
            syms = {}
            for i, f in enumerate(ISO):
                img = [f(r, c) for r, c in s]
                mr, mc = min(r for r, c in img), min(c for r, c in img)
                m = {(r, c): (f(r, c)[0] - mr, f(r, c)[1] - mc) for r, c in s}
                if all(v in s for v in m.values()):
                    syms[i] = [k for k, v in m.items() if k == v]
            if syms:
                out.append((s, syms))
        if size == maxsize: break
        nxt = set()
        for s in level:
            for r, c in s:
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    h = (r + d[0], c + d[1])
                    if h not in s:
                        t = norm(s | {h})
                        if max(r for r, c in t) < n and max(c for r, c in t) < n:
                            nxt.add(t)
        level = nxt
    return out

def placements(n, maxsize, walls, holes):
    for s, syms in shapes(maxsize, n):
        h, w = max(r for r, c in s) + 1, max(c for r, c in s) + 1
        capitol = all(len(f) == 1 for f in syms.values())
        for dr in range(n - h + 1):
            for dc in range(n - w + 1):
                cells = frozenset((r + dr, c + dc) for r, c in s)
                if cells & holes: continue
                if walls and any((("v", r, c + 1) in walls and (r, c + 1) in cells) or (("h", r + 1, c) in walls and (r + 1, c) in cells) for r, c in cells):
                    continue
                cap = next(iter(syms.values()))[0] if capitol else None
                cap = (cap[0] + dr, cap[1] + dc) if cap else None
                yield cells, cap, {i: [(r + dr, c + dc) for r, c in f] for i, f in syms.items()}

def mark_ok(mode, cell, cells, cap, syms, s):
    """Does this region satisfy the mark printed on `cell`?"""
    if s in ("-", "|"):
        if mode == "axis":      # mirror line through the cell, drawn like the mark
            i = 3 if s == "-" else 4
            return cell in syms.get(i, [])
        if mode == "axis-swapped":
            i = 4 if s == "-" else 3
            return cell in syms.get(i, [])
        if mode == "has-mirror":
            return (3 if s == "-" else 4) in syms
        if mode == "extends":   # region continues from this cell in the mark's direction
            r, c = cell
            ns = [(r, c - 1), (r, c + 1)] if s == "-" else [(r - 1, c), (r + 1, c)]
            return any(h in cells for h in ns)
        if mode == "through":   # region continues both ways from this cell
            r, c = cell
            ns = [(r, c - 1), (r, c + 1)] if s == "-" else [(r - 1, c), (r + 1, c)]
            return all(h in cells for h in ns)
        if mode == "longer":    # region's bounding box is longer in the mark's direction
            h = len({r for r, c in cells}); w = len({c for r, c in cells})
            return w > h if s == "-" else h > w
        if mode == "extends-only":  # continues in the mark's direction and not across it
            r, c = cell
            a, b = [(r, c - 1), (r, c + 1)], [(r - 1, c), (r + 1, c)]
            if s == "|": a, b = b, a
            return any(h in cells for h in a) and not any(h in cells for h in b)
        if mode == "straight":  # region is a straight bar in that direction
            return len({r for r, c in cells}) == 1 if s == "-" else len({c for r, c in cells}) == 1
    return True

def solve(n, clues, maxsize, marks=None, mode=None, dotcap=False, walls=None, holes=frozenset(), count=2):
    pool, cnf = IDPool(), []
    cellset = [(r, c) for r in range(n) for c in range(n) if (r, c) not in holes]
    V = max(clues.values())
    cover = {g: [] for g in cellset}
    L = {g: [None] + [pool.id(("L", g, s)) for s in range(1, maxsize + 2)] for g in cellset}
    cap = {g: pool.id(("cap", g)) for g in cellset}
    capby = {g: [] for g in cellset}
    P = []
    for cells, c, syms in placements(n, maxsize, walls, holes):
        if marks and any(not mark_ok(mode, g, cells, c, syms, marks[g]) for g in cells if g in marks):
            continue
        v = pool.id(("P", len(P))); P.append((cells, c, v))
        size = len(cells)
        for g in cells:
            cover[g].append(v)
            cnf += [[-v, L[g][size]], [-v, -L[g][size + 1]]]
        if c: capby[c].append(v); cnf.append([-v, cap[c]])
    for g in cellset:
        if not cover[g]: return []
        cnf += CardEnc.equals(cover[g], 1, vpool=pool, encoding=EncType.seqcounter).clauses
        cnf.append([L[g][1]])
        cnf += [[-L[g][s + 1], L[g][s]] for s in range(1, maxsize + 1)]
        cnf.append([-cap[g]] + capby[g])
    if dotcap:
        for g, s in (marks or {}).items():
            if s == "dot": cnf.append([cap[g]])
    D = {g: [pool.id(("D", g, k)) for k in range(V + 1)] for g in cellset}
    nb = {(r, c): [h for h in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if h in D] for r, c in cellset}
    for g in cellset:
        cnf += [[-cap[g], D[g][0]], [-D[g][0], cap[g]]]
        cnf += [[-D[g][k], D[g][k + 1]] for k in range(V)]
        for h in nb[g]:  # reachable through h => distance bound holds
            for w in range(1, maxsize + 1):
                for j in range(V - w + 1):
                    cnf += [[-D[h][j], L[g][w + 1], D[g][j + w]], [-D[h][j], L[h][w + 1], D[g][j + w]]]
        for k in range(1, V + 1):  # a distance bound needs a capitol or a neighbour that supplies it
            support = []
            for h in nb[g]:
                t = pool.id(("T", g, h, k)); support.append(t)
                for w in range(1, maxsize + 1):
                    cnf.append([-t, -L[g][w], -L[h][w]] + ([D[h][k - w]] if k >= w else []))
            cnf.append([-D[g][k], cap[g]] + support)
    for g, v in clues.items():
        cnf.append([D[g][v]])
        if v: cnf.append([-D[g][v - 1]])
    sols = []
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(sols) < count and sat.solve():
            model = set(sat.get_model())
            chosen = [(cells, c, v) for cells, c, v in P if v in model]
            sols.append([(sorted(cells), c) for cells, c, v in chosen])
            sat.add_clause([-v for _, _, v in chosen])
    return sols

def check(n, clues, sol, holes=frozenset()):
    """Independent Dijkstra check."""
    size = {g: len(cells) for cells, _ in sol for g in cells}
    assert len(size) == n * n - len(holes) == sum(len(c) for c, _ in sol)
    heap = [(0, tuple(c)) for _, c in sol if c]; dist = {}
    heapq.heapify(heap)
    while heap:
        d, g = heapq.heappop(heap)
        if g in dist: continue
        dist[g] = d
        r, c = g
        for h in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if h in size and h not in dist: heapq.heappush(heap, (d + min(size[g], size[h]), h))
    assert all(dist.get(g) == v for g, v in clues.items())

EXAMPLE = {(0,0):12,(0,4):17,(1,0):8,(1,2):6,(1,3):3,(3,1):7,(3,2):6,(3,4):10,(4,0):25,(4,4):0}

def validate():
    sols = solve(5, EXAMPLE, 11)
    assert sols, "example not solved"
    size = {g: len(c) for c, _ in sols[0] for g in c}
    ans = sum(sum(size[r, c] for c in range(5)) ** 2 for r in range(5))
    check(5, EXAMPLE, [([tuple(x) for x in c], cp) for c, cp in sols[0]])
    print("validator: example solutions =", len(sols), "answer", ans, "(published 8,045)", flush=True)

G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
CLUES = {g: int(v) for g, v in S.items() if v.isdigit()}
MARKS = {g: s for g, s in S.items() if s in ("-", "|", "dot")}
BLACK = frozenset(g for g, s in S.items() if s == "black")
WALLS = {tuple(w) for w in G["walls"]}

def job(q, args):
    mode, dotcap, walls, holes, maxsize = args
    sols = solve(11, CLUES, maxsize, MARKS if (mode or dotcap) else None, mode, dotcap,
                 WALLS if walls else None, BLACK if holes else frozenset())
    for s in sols: check(11, CLUES, [([tuple(x) for x in c], cp) for c, cp in s], BLACK if holes else frozenset())
    q.put(sols)

def run(args, limit):
    q = mp.Queue(); p = mp.Process(target=job, args=(q, args)); p.start()
    try: res = q.get(timeout=limit)
    except Exception: res = None
    p.terminate(); p.join()
    return res

if __name__ == "__main__":
    validate()
    maxsize, limit = int(sys.argv[1]), int(sys.argv[2])
    from concurrent.futures import ThreadPoolExecutor
    combos = [(m, d, w, h, maxsize) for m in ("axis", "axis-swapped", "has-mirror", "extends", "straight", None)
              for d in (True, False) for w in (True, False) for h in (False, True)]
    with ThreadPoolExecutor(8) as ex:
        for args, res in zip(combos, ex.map(lambda a: run(a, limit), combos)):
            tag = "TIMEOUT" if res is None else f"{len(res)}{'+' if len(res) == 2 else ''} solutions"
            print(f"mode={args[0]} dot=capitol:{args[1]} walls:{args[2]} black=holes:{args[3]} max={maxsize}: {tag}", flush=True)
            if res: json.dump(res, open(f"c5_metric_{args[0]}_{int(args[1])}{int(args[2])}{int(args[3])}_{maxsize}.json", "w"))
