"""Solve page 4 under the Shut the Box (Nov 2025) rules, for every possible box size.

Writes solution4.json with each solution found (up to two, to test uniqueness).
"""
import itertools
import json
import time
from multiprocessing import Pool
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical153

G = json.load(open("grids.json"))["page4"]
N = G["size"]
ARROWS = {(r, c): d for r, c, d in G["arrows"]}
NUMBERS = {(r, c): v for r, c, v in G["numbers"]}
CIRCLES = [(r, c) for r, c, k in G["grey"] if k == "circle"]
SQUARES = [(r, c) for r, c, k in G["grey"] if k == "square"]
STEP = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
CELLS = [(r, c) for r in range(N) for c in range(N)]
inside = lambda r, c: 0 <= r < N and 0 <= c < N

add = lambda a, b, k=1: tuple(x + k * y for x, y in zip(a, b))
neg = lambda a: tuple(-x for x in a)
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def box(dims):
    """States of a paper cell lying on the box: (centre, paper-right, paper-down), doubled coordinates."""
    size = [2 * d for d in dims]
    states = []
    for axis in range(3):
        others = [i for i in range(3) if i != axis]
        for side in (0, 1):
            normal = tuple((1 if side else -1) if i == axis else 0 for i in range(3))
            for i, j in itertools.product(range(1, size[others[0]], 2), range(1, size[others[1]], 2)):
                p = [0, 0, 0]
                p[axis], p[others[0]], p[others[1]] = side * size[axis], i, j
                for k in others:
                    for s in (1, -1):
                        u = tuple(s if m == k else 0 for m in range(3))
                        states.append((tuple(p), u, cross(u, normal)))

    def move(state, d):
        p, u, v = state
        n = cross(v, u)  # outward normal
        way = {"R": u, "L": neg(u), "D": v, "U": neg(v)}[d]
        flat = add(p, way, 2)
        if all(0 <= flat[i] <= size[i] for i in range(3)):
            return flat, u, v
        folded = add(add(p, way), n, -1)  # over the edge: the travel direction becomes -normal
        turn = {"R": (neg(n), v), "L": (n, v), "D": (u, neg(n)), "U": (u, n)}[d]
        return folded, *turn

    return states, move


def clue_clauses(x, pool, cnf):
    """Constraints that do not depend on the box size."""
    for g in ARROWS:
        cnf.append([-x[g]])
    for (r, c), v in NUMBERS.items():
        cnf.append([x[r, c]])
        around = [x[y, z] for y in (r - 1, r, r + 1) for z in (c - 1, c, c + 1) if inside(y, z)]
        cnf.extend(CardEnc.equals(around, v, vpool=pool, encoding=EncType.seqcounter).clauses)
    for (r, c), dirs in ARROWS.items():
        choices = []
        for k in range(1, N):
            z = pool.id(("dist", r, c, k))
            choices.append(z)
            for d, (dr, dc) in STEP.items():
                line = [(r + dr * j, c + dc * j) for j in range(1, k + 1)]
                if d in dirs:
                    if not inside(*line[-1]):
                        cnf.append([-z])
                        continue
                    cnf.append([-z, x[line[-1]]])
                    line = line[:-1]
                cnf.extend([-z, -x[h]] for h in line if inside(*h))
        cnf.append(choices)


def components(cells):
    left = set(cells)
    while left:
        group, stack = set(), [left.pop()]
        while stack:
            r, c = stack.pop()
            group.add((r, c))
            for dr, dc in STEP.values():
                h = (r + dr, c + dc)
                if h in left:
                    left.remove(h)
                    stack.append(h)
        yield group


def rim(group):
    return {(r + dr, c + dc) for r, c in group for dr, dc in STEP.values() if inside(r + dr, c + dc)} - group


def solve(dims, limit):
    states, move = box(dims)
    index = {s: i for i, s in enumerate(states)}
    squares = {}
    for i, (p, _, _) in enumerate(states):
        squares.setdefault(p, []).append(i)
    pool = IDPool()
    x = {g: pool.id(("in",) + g) for g in CELLS}
    live = [g for g in CELLS if g not in ARROWS]
    at = {g: [pool.id(("at", g, i)) for i in range(len(states))] for g in live}
    cnf = []
    clue_clauses(x, pool, cnf)

    for g in live:
        cnf.append([-x[g]] + at[g])
        cnf.extend([-a, x[g]] for a in at[g])
        cnf.extend(CardEnc.atmost(at[g], 1, vpool=pool, encoding=EncType.seqcounter).clauses)
    for members in squares.values():  # every box square is covered exactly once
        lits = [at[g][i] for g in live for i in members]
        cnf.extend(CardEnc.equals(lits, 1, vpool=pool, encoding=EncType.seqcounter).clauses)
    moves = {d: [index[move(s, d)] for s in states] for d in STEP}
    for (r, c) in live:  # paper neighbours that are both kept stay joined on the box
        for d, (dr, dc) in STEP.items():
            h = (r + dr, c + dc)
            if h in at:
                cnf.extend([-at[r, c][i], -x[h], at[h][j]] for i, j in enumerate(moves[d]))

    def opposite(p):
        axis = next(i for i in range(3) if p[i] in (0, 2 * dims[i]))
        return tuple(2 * dims[i] - p[i] if i == axis else p[i] for i in range(3))

    for g in CIRCLES:
        for i, (p, _, _) in enumerate(states):
            cnf.append([-at[g][i]] + [at[h][j] for h in CIRCLES if h != g for j in squares[opposite(p)]])
    for g in SQUARES:
        for i, (p, u, v) in enumerate(states):
            normal = cross(v, u)
            near = []
            for way in (u, neg(u), v, neg(v)):
                q = add(p, way, 2)
                if q in squares and cross(states[squares[q][0]][2], states[squares[q][0]][1]) == normal:
                    near.append(q)
            cnf.append([-at[g][i]] + [at[h][j] for q in near for j in squares[q] for h in SQUARES if h != g])

    found = []
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(found) < limit and sat.solve():
            model = set(l for l in sat.get_model() if l > 0)
            kept = {g for g in CELLS if x[g] in model}
            # lazily forbid split shapes, and cut-away groups that never reach the edge
            parts = list(components(kept))
            holes = [h for h in components(set(CELLS) - kept)
                     if not any(r in (0, N - 1) or c in (0, N - 1) for r, c in h)]
            if len(parts) > 1:
                for part in sorted(parts, key=len)[:-1]:
                    other = next(p for p in parts if p is not part)
                    sat.add_clause([-x[next(iter(part))], -x[next(iter(other))]] + [x[h] for h in rim(part)])
                continue
            if holes:
                for hole in holes:
                    for g in hole:
                        sat.add_clause([x[g]] + [-x[h] for h in rim(hole)])
                continue
            place = {f"{g[0]},{g[1]}": states[i] for g in kept for i in range(len(states)) if at[g][i] in model}
            found.append({"dims": dims, "kept": sorted(kept), "place": place})
            sat.add_clause([-x[g] if g in kept else x[g] for g in CELLS])
    return found


def timed(dims):
    start = time.time()
    return dims, solve(dims, 2), time.time() - start


if __name__ == "__main__":
    room = N * N - len(ARROWS)
    sizes = [(a, b, c) for a in range(1, 11) for b in range(a, 30) for c in range(b, 60)
             if len(NUMBERS) <= 2 * (a * b + b * c + a * c) <= room]
    print(len(sizes), "box sizes to try", flush=True)
    sizes.sort(key=lambda d: (d[2] / d[0], -(d[0] * d[1] + d[1] * d[2] + d[0] * d[2])))  # cube-like first
    solutions = []
    with Pool() as workers:
        for dims, found, took in workers.imap_unordered(timed, sizes):
            print(dims, "->", len(found), f"{took:.1f}s", flush=True)
            if found:
                solutions += found
                json.dump(solutions, open("solution4.json", "w"))
    print("total solutions:", len(solutions))
