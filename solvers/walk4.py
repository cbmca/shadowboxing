"""Build walkthrough4.html: page 4 solved step by step, from the blank grid to the folded box.

Reads grids.json and solution4.json. Deductions are replayed with the same rules a person would use;
whatever those cannot settle is filled from the solver's answer and labelled as such.
"""
import json
from solve4 import ARROWS, NUMBERS, CELLS, STEP, N, inside, components, rim, cross

KEPT, CUT = 1, 0
EDGE = {g for g in CELLS if 0 in g or N - 1 in g}


class Contradiction(Exception):
    pass


def name(g):
    return f"row {g[0] + 1}, column {g[1] + 1}"


def around(g):
    r, c = g
    return [(y, z) for y in (r - 1, r, r + 1) for z in (c - 1, c, c + 1) if inside(y, z)]


def number_rule(state, g):
    block, v = around(g), NUMBERS[g]
    kept = sum(state.get(h) == KEPT for h in block)
    free = [h for h in block if h not in state]
    if kept > v or kept + len(free) < v:
        raise Contradiction
    if free and kept == v:
        return {h: CUT for h in free}, f"The {v} at {name(g)} already has its {v} box cells nearby, so every other cell around it is cut."
    if free and kept + len(free) == v:
        return {h: KEPT for h in free}, f"The {v} at {name(g)} needs every remaining cell around it, so they all stay."
    return {}, ""


def arrow_rule(state, g):
    """Try each possible distance to the nearest box cell; keep what every surviving distance agrees on."""
    r, c = g
    options = []
    for k in range(1, N):
        need, ok = {}, True
        for d, (dr, dc) in STEP.items():
            for j in range(1, k + 1):
                h = (r + dr * j, c + dc * j)
                want = KEPT if (d in ARROWS[g] and j == k) else CUT
                if not inside(*h):
                    ok = ok and want == CUT
                    continue
                if state.get(h, want) != want:
                    ok = False
                need[h] = want
        if ok:
            options.append((k, need))
    if not options:
        raise Contradiction
    agreed = {h: v for h, v in options[0][1].items()
              if h not in state and all(need.get(h) == v for _, need in options)}
    words = "/".join({"U": "up", "D": "down", "L": "left", "R": "right"}[d] for d in ARROWS[g])
    dist = " or ".join(str(k) for k, _ in options) if len(options) <= 4 else f"{len(options)} different values"
    return agreed, f"The arrow at {name(g)} points {words}. The nearest box cell can only be at distance {dist}, and that settles these cells."


def shape_rule(state):
    cut = {g for g in CELLS if state.get(g) == CUT}
    for group in components(cut):
        if not group & EDGE:
            exits = [h for h in rim(group) if h not in state]
            if not exits:
                raise Contradiction
            if len(exits) == 1:
                return {exits[0]: CUT}, f"Every cut-away piece must reach the edge (no holes). The piece at {name(min(group))} has only one way out."
    kept = list(components({g for g in CELLS if state.get(g) == KEPT}))
    if len(kept) > 1:
        for group in kept:
            exits = [h for h in rim(group) if h not in state]
            if not exits:
                raise Contradiction
            if len(exits) == 1:
                return {exits[0]: KEPT}, f"The box must be one connected piece. The piece at {name(min(group))} has only one way to join the rest."
    return {}, ""


RULES = [(number_rule, g) for g in NUMBERS] + [(arrow_rule, g) for g in ARROWS]


def propagate(state, log=None):
    changed = True
    while changed:
        changed = False
        for rule, g in RULES + [(None, None)]:
            new, why = rule(state, g) if rule else shape_rule(state)
            if new:
                state.update(new)
                changed = True
                if log is not None:
                    kind = {number_rule: "Number", arrow_rule: "Arrow", None: "Shape"}[rule]
                    log(kind, why, new, g)


def what_if(state):
    for g in sorted(g for g in CELLS if g not in state):
        for guess in (KEPT, CUT):
            trial = dict(state)
            trial[g] = guess
            try:
                propagate(trial)
            except Contradiction:
                return g, 1 - guess
    return None


def walkthrough(solution):
    kept_final = {tuple(g) for g in solution["kept"]}
    state, steps = {}, []

    def log(kind, why, new, clue=None):
        steps.append({"kind": kind, "why": why, "clue": clue,
                      "new": [[r, c, v] for (r, c), v in new.items()]})

    log("Start", "The untouched grid. Grey cells and numbers are clues; arrows are clues that are not on the box.", {})
    new = {g: CUT for g in ARROWS}
    state.update(new)
    log("Rule", "Arrow cells are never part of the box, so cut all of them.", new)
    new = {g: KEPT for g in NUMBERS}
    state.update(new)
    log("Rule", "Numbered cells are always part of the box, so mark all of them as staying.", new)
    while True:
        propagate(state, log)
        found = what_if(state)
        if not found:
            break
        g, value = found
        state[g] = value
        log("What if", f"Suppose {name(g)} were {'cut' if value == KEPT else 'kept'}: following the rules leads to a "
            f"contradiction. So it is {'kept' if value == KEPT else 'cut'}.", {g: value}, g)
    wrong = [g for g, v in state.items() if (g in kept_final) != (v == KEPT)]
    assert not wrong, f"deductions disagree with the solver at {wrong}"
    rest = {g: KEPT if g in kept_final else CUT for g in CELLS if g not in state}
    if rest:
        log("Folding", f"Numbers and arrows cannot settle the last {len(rest)} cells. Only one choice folds into a box "
            "with the grey cells in place; the solver found it.", rest)
    return steps


def faces(solution):
    """Which face of the box each kept cell lands on (0-5), and each cell's position on that face."""
    out = {}
    for key, (p, u, v) in solution["place"].items():
        n = cross(v, u)
        axis = next(i for i in range(3) if n[i])
        out[key] = 2 * axis + (n[axis] > 0)
    return out


if __name__ == "__main__":
    solutions = json.load(open("solution4.json"))
    solution = solutions[0]
    face = faces(solution)
    sums = [sum(v for (r, c), v in NUMBERS.items() if face[f"{r},{c}"] == f) for f in range(6)]
    product = 1
    for s in sums:
        product *= s
    steps = walkthrough(solution)
    data = {"n": N, "numbers": [[r, c, v] for (r, c), v in NUMBERS.items()],
            "arrows": [[r, c, d] for (r, c), d in ARROWS.items()],
            "grey": json.load(open("grids.json"))["page4"]["grey"],
            "steps": steps, "face": face, "dims": solution["dims"], "sums": sums, "product": product,
            "unique": len(solutions) == 1}
    html = open("walk4_template.html").read().replace("/*DATA*/null", json.dumps(data))
    open("walkthrough4.html", "w").write(html)
    kinds = [s["kind"] for s in steps]
    print("steps:", len(steps), {k: kinds.count(k) for k in set(kinds)})
    print("settled by folding:", len(steps[-1]["new"]) if kinds[-1] == "Folding" else 0)
    print("box", solution["dims"], "face sums", sums, "product", product)
