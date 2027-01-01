"""Build walkthrough2.html: page 2 solved step by step. Deductions use clues first, symmetry only when stuck."""
import json
from solve2 import N, NUMBERS, CELLS, WAYS, inside, rays, tuples, component

SHADED, EMPTY = 1, 0
ALL = {g: tuples(g) for g in NUMBERS}
WORD = ["up", "down", "left", "right"]


class Contradiction(Exception):
    pass


def name(g):
    return f"row {g[0] + 1}, column {g[1] + 1}"


def clue_rule(state, g):
    """Keep the sight-length combinations that still fit, then take what they all agree on."""
    fits = []
    for t in ALL[g]:
        need = {}
        for ray, n in zip(rays(g), t):
            need.update({h: SHADED for h in ray[:n]})
            if n < len(ray):
                need[ray[n]] = EMPTY
        if all(state.get(h, v) == v for h, v in need.items()):
            fits.append((t, need))
    if not fits:
        raise Contradiction
    new = {h: v for h, v in fits[0][1].items() if h not in state and all(need.get(h) == v for _, need in fits)}
    if len(fits) == 1:
        sight = ", ".join(f"{n} {w}" for n, w in zip(fits[0][0], WORD) if n)
        how = f"only one way is left: {sight}"
    else:
        how = f"{len(fits)} combinations of sight lengths still fit, and they all agree on these cells"
    return new, f"The {NUMBERS[g]} at {name(g)}: {how}."


def connect_rule(state):
    """The shaded shape is one piece, so a numbered group with a single way out must use it."""
    shaded = {g for g in CELLS if state.get(g) == SHADED}
    seen = set()
    for g in NUMBERS:
        if g in seen:
            continue
        group = component(g, shaded)
        seen |= group
        if all(h in group for h in NUMBERS):
            break
        exits = {(r + dr, c + dc) for r, c in group for dr, dc in WAYS if inside(r + dr, c + dc)} - set(state)
        if not exits:
            raise Contradiction
        if len(exits) == 1:
            return {exits.pop(): SHADED}, f"The shape must be one piece. The group at {name(g)} has only one way to grow."
    return {}, ""


def mirror_rule(state, image):
    for g, v in list(state.items()):
        h = image[g]
        if not inside(*h):
            if v == SHADED:
                raise Contradiction
            continue
        if state.get(h, v) != v:
            raise Contradiction
    new = {image[g]: v for g, v in state.items() if inside(*image[g]) and image[g] not in state}
    for g in CELLS:  # cells whose partner is off the grid can never be shaded
        if not inside(*image[g]) and g not in state:
            new[g] = EMPTY
    return new, "Symmetry: every cell matches its partner after a 180° turn (cells with no partner are empty)."


def propagate(state, image=None, log=None):
    changed = True
    while changed:
        changed = False
        for g in NUMBERS:
            new, why = clue_rule(state, g)
            if new:
                state.update(new)
                changed = True
                if log:
                    log("Number", why, new, g)
        for kind, result in (("Shape", lambda: connect_rule(state)),
                             ("Symmetry", lambda: mirror_rule(state, image) if image else ({}, ""))):
            new, why = result()
            if new:
                state.update(new)
                changed = True
                if log:
                    log(kind, why, new)


def what_if(state, image):
    for g in (g for g in CELLS if g not in state):
        for guess in (SHADED, EMPTY):
            trial = {**state, g: guess}
            try:
                propagate(trial, image)
            except Contradiction:
                return g, 1 - guess
    return None


def exhaust(state, image, log):
    while True:
        propagate(state, image, log)
        found = what_if(state, image)
        if not found:
            return
        g, value = found
        state[g] = value
        words = ("empty", "shaded")
        log("What if", f"Suppose {name(g)} were {words[1 - value]}: following the rules leads to a contradiction. "
            f"So it is {words[value]}.", {g: value}, g)


if __name__ == "__main__":
    solutions = json.load(open("solution2.json"))
    assert len(solutions) == 1
    final = {tuple(g) for g in solutions[0]["shaded"]}
    offset = tuple(solutions[0]["symmetries"][0][1])
    image = {(r, c): (offset[0] - r, offset[1] - c) for r, c in CELLS}
    state, steps = {}, []

    def log(kind, why, new, clue=None):
        steps.append({"kind": kind, "why": why, "clue": clue, "new": [[r, c, v] for (r, c), v in new.items()]})

    log("Start", "The untouched grid. Shade one connected shape. Each number is shaded, and equals the product of how "
        "many shaded cells it sees up, down, left and right (directions that see none are skipped).", {})
    new = {g: SHADED for g in NUMBERS}
    state.update(new)
    log("Rule", "Numbered cells are part of the shape, so shade them.", new)
    exhaust(state, None, log)
    log("New rule", f"The numbers alone can go no further: {N * N - len(state)} cells are still open. The shape must also "
        "be symmetric. The solver tried every rotation and mirror; only a 180° turn about this centre works.", {})
    exhaust(state, image, log)
    assert all((g in final) == (v == SHADED) for g, v in state.items()), "deductions disagree with the solver"
    rest = {g: SHADED if g in final else EMPTY for g in CELLS if g not in state}
    if rest:
        log("Solver", f"The last {len(rest)} cells need longer chains of reasoning; taken from the solver's answer.", rest)
    data = {"n": N, "numbers": [[r, c, v] for (r, c), v in NUMBERS.items()], "steps": steps,
            "centre": [(offset[0] + 1) / 2, (offset[1] + 1) / 2], "shaded": sorted(final)}
    open("walkthrough2.html", "w").write(open("walk2_template.html").read().replace("/*DATA*/null", json.dumps(data)))

    # independent check of the answer
    for (r, c), v in NUMBERS.items():
        product = 1
        for dr, dc in WAYS:
            n = 0
            while (r + dr * (n + 1), c + dc * (n + 1)) in final:
                n += 1
            product *= n or 1
        assert (r, c) in final and product == v, (r, c, v, product)
    assert component(min(final), final) == final and {image[g] for g in final} == final
    empty, areas = set(CELLS) - final, []
    while empty:
        group = component(next(iter(empty)), empty)
        areas.append(len(group))
        empty -= group
    kinds = [s["kind"] for s in steps]
    print("steps:", len(steps), {k: kinds.count(k) for k in set(kinds)}, "from solver:", len(rest))
    print("all rules hold; shaded", len(final), "empty areas", sorted(areas, reverse=True),
          "sum of squares", sum(a * a for a in areas))
