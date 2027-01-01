"""Solve page 2 under the It's Symmetric 2 rules, trying every rotation and reflection of the shaded shape."""
import itertools
import json
from math import prod
from pysat.formula import IDPool
from pysat.solvers import Cadical153

G = json.load(open("grids.json"))["page2"]
N = G["size"]
NUMBERS = {(r, c): v for r, c, v in G["numbers"]}
CELLS = [(r, c) for r in range(N) for c in range(N)]
WAYS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
inside = lambda r, c: 0 <= r < N and 0 <= c < N


def rays(g):
    r, c = g
    return [[(r + dr * j, c + dc * j) for j in range(1, N) if inside(r + dr * j, c + dc * j)] for dr, dc in WAYS]


def tuples(g):
    """All (up, down, left, right) sight lengths that give this cell its number. Zero directions are skipped."""
    return [t for t in itertools.product(*(range(len(ray) + 1) for ray in rays(g)))
            if prod(n for n in t if n) == NUMBERS[g]]


def symmetries():
    """Every rotation/reflection (with any centre) that keeps all numbered cells on the grid."""
    linear = {"rotate 90": (0, -1, 1, 0), "rotate 180": (-1, 0, 0, -1), "mirror left-right": (1, 0, 0, -1),
              "mirror top-bottom": (-1, 0, 0, 1), "mirror diagonal": (0, 1, 1, 0), "mirror anti-diagonal": (0, -1, -1, 0)}
    for name, (a, b, c, d) in linear.items():
        for dr in range(-2 * N, 2 * N):
            for dc in range(-2 * N, 2 * N):
                image = {(r, col): (a * r + b * col + dr, c * r + d * col + dc) for r, col in CELLS}
                if all(inside(*image[g]) for g in NUMBERS):
                    yield name, (dr, dc), image


def component(start, cells):
    seen, stack = {start}, [start]
    while stack:
        r, c = stack.pop()
        for dr, dc in WAYS:
            h = (r + dr, c + dc)
            if h in cells and h not in seen:
                seen.add(h)
                stack.append(h)
    return seen


def base_clauses():
    pool = IDPool()
    x = {g: pool.id(("x", g)) for g in CELLS}
    cnf = []
    for g in NUMBERS:
        cnf.append([x[g]])
        choices = []
        for t in tuples(g):
            z = pool.id(("t", g, t))
            choices.append(z)
            for ray, n in zip(rays(g), t):
                cnf.extend([-z, x[h]] for h in ray[:n])
                if n < len(ray):
                    cnf.append([-z, -x[ray[n]]])
        cnf.append(choices)
    return x, cnf


def solve(extra_image=None, limit=2):
    x, cnf = base_clauses()
    for g, h in (extra_image or {}).items():
        cnf.append([-x[g], x[h]] if inside(*h) else [-x[g]])
    found = []
    with Cadical153(bootstrap_with=cnf) as sat:
        while len(found) < limit and sat.solve():
            model = set(sat.get_model())
            shaded = {g for g in CELLS if x[g] in model}
            anchor = min(NUMBERS)
            main = component(anchor, shaded)
            if main != shaded:  # lazily require one connected shape
                stray = component(min(shaded - main), shaded)
                edge = {(r + dr, c + dc) for r, c in stray for dr, dc in WAYS if inside(r + dr, c + dc)} - stray
                for g in stray:
                    sat.add_clause([-x[g], -x[anchor]] + [x[h] for h in edge])
                continue
            found.append(sorted(shaded))
            sat.add_clause([-x[g] if g in shaded else x[g] for g in CELLS])
    return found


if __name__ == "__main__":
    maps = list(symmetries())
    print("candidate symmetries:", len(maps))
    solutions = {}
    for name, offset, image in maps:
        for shaded in solve(image):
            solutions.setdefault(tuple(map(tuple, shaded)), []).append([name, offset])
    print("distinct solutions:", len(solutions))
    out = [{"shaded": k, "symmetries": v} for k, v in solutions.items()]
    json.dump(out, open("solution2.json", "w"))
    for s in out[:4]:
        shaded = set(map(tuple, s["shaded"]))
        print(len(shaded), "shaded;", s["symmetries"])
        print("\n".join("".join("#" if (r, c) in shaded else "." for c in range(N)) for r in range(N)))
