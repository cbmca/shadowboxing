"""Test page 1 against the Spiral Region rules: one connected shaded shape, 90° rotational
symmetry, and the same number (k) of shaded cells in every region. Tries every centre and k."""
import json
import time
from multiprocessing import Pool
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical153

G = json.load(open("grids.json"))["page1"]
N = G["size"]
CELLS = [(r, c) for r in range(N) for c in range(N)]
REGIONS = {}
for r, c in CELLS:
    REGIONS.setdefault(G["regions"][r][c], []).append((r, c))
WAYS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def turn(g, centre):
    """Quarter turn about centre, which is given in doubled coordinates."""
    a, b = 2 * g[0] - centre[0], 2 * g[1] - centre[1]
    return (centre[0] + b) // 2, (centre[1] - a) // 2


def orbit(g, centre):
    out = [g]
    for _ in range(3):
        out.append(turn(out[-1], centre))
    return out


def components(cells):
    left = set(cells)
    while left:
        group, stack = set(), [left.pop()]
        while stack:
            r, c = stack.pop()
            group.add((r, c))
            for dr, dc in WAYS:
                if (r + dr, c + dc) in left:
                    left.remove((r + dr, c + dc))
                    stack.append((r + dr, c + dc))
        yield group


def solve(centre, k, limit=2, budget=60):
    """Returns (solutions, finished). finished is False if the time budget ran out."""
    pool = IDPool()
    x = {g: pool.id(("x", g)) for g in CELLS}
    cnf = []
    usable = {g for g in CELLS if all(h in x for h in orbit(g, centre))}
    for g in CELLS:
        if g not in usable:
            cnf.append([-x[g]])
        else:
            cnf.append([-x[g], x[turn(g, centre)]])
    for cells in REGIONS.values():
        cnf.extend(CardEnc.equals([x[g] for g in cells], k, vpool=pool, encoding=EncType.seqcounter).clauses)
    found, start = [], time.time()
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(found) < limit:
            if time.time() - start > budget:
                return found, False
            if not sat.solve():
                return found, True
            model = set(sat.get_model())
            shaded = {g for g in CELLS if x[g] in model}
            parts = sorted(components(shaded), key=len, reverse=True)
            if len(parts) == 1:
                found.append(sorted(shaded))
                sat.add_clause([-x[g] if g in shaded else x[g] for g in CELLS])
                continue
            for part in parts:  # a piece must either vanish or reach out, unless it is the whole shape
                rim = {(r + dr, c + dc) for r, c in part for dr, dc in WAYS} - part
                rim = [x[h] for h in rim if h in x]
                other = next(p for p in parts if p is not part)
                sat.add_clause([-x[min(part)], -x[min(other)]] + rim)
        return found, True


def job(args):
    centre, k = args
    found, finished = solve(centre, k)
    return centre, k, found, finished


if __name__ == "__main__":
    jobs = []
    for a in range(2 * N - 1):
        for b in range(2 * N - 1):
            if (a - b) % 2:
                continue
            usable = [g for g in CELLS if all(0 <= h[0] < N and 0 <= h[1] < N for h in orbit(g, (a, b)))]
            usable = set(usable)
            most = min(len(usable & set(cells)) for cells in REGIONS.values())
            jobs += [((a, b), k) for k in range(1, most + 1)]
    print(len(jobs), "centre/k combinations; regions:", len(REGIONS), flush=True)
    results, unfinished = [], []
    with Pool() as workers:
        for i, (centre, k, found, finished) in enumerate(workers.imap_unordered(job, jobs)):
            if found:
                results.append({"centre": centre, "k": k, "solutions": found})
                json.dump(results, open("solution1.json", "w"))
                print("FOUND centre", centre, "k", k, "count", len(found), flush=True)
            if not finished:
                unfinished.append((centre, k))
                print("timeout", centre, k, flush=True)
            if i % 50 == 0:
                print("done", i + 1, flush=True)
    print("finished; with solutions:", len(results), "timed out:", len(unfinished))
