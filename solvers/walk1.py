"""Build walkthrough1.html: page 1 solved step by step."""
import json
from solve1 import N, CELLS, REGIONS, WAYS, orbit, components

SHADED, EMPTY, K = 1, 0, 6
CENTRE = (16, 16)
REGION = {g: i for i, cells in REGIONS.items() for g in cells}


class Contradiction(Exception):
    pass


def name(g):
    return f"row {g[0] + 1}, column {g[1] + 1}"


def put(state, cells, value):
    """Set cells and their three rotated copies; return what was new."""
    new = {}
    for g in cells:
        for h in orbit(g, CENTRE):
            if state.get(h, value) != value:
                raise Contradiction
            if h not in state:
                state[h] = new[h] = value
    return new


def region_rule(state, i):
    cells = REGIONS[i]
    shaded = sum(state.get(g) == SHADED for g in cells)
    free = [g for g in cells if g not in state]
    if shaded > K or shaded + len(free) < K:
        raise Contradiction
    if free and shaded == K:
        return free, EMPTY, f"The region at {name(cells[0])} already has {K} shaded cells, so the rest of it is empty."
    if free and shaded + len(free) == K:
        return free, SHADED, f"The region at {name(cells[0])} needs all its remaining cells to reach {K}."
    return [], None, ""


def neighbours(g):
    return [(g[0] + dr, g[1] + dc) for dr, dc in WAYS if 0 <= g[0] + dr < N and 0 <= g[1] + dc < N]


def viable(open_cells, shaded):
    """The one connected piece of open cells that could still hold the whole shape, or None."""
    for part in components(open_cells):
        if shaded <= part and all(sum(g in part for g in cells) >= K for cells in REGIONS.values()):
            return part
    return None


def shape_rule(state):
    shaded = {g for g in CELLS if state.get(g) == SHADED}
    open_cells = {g for g in CELLS if state.get(g) != EMPTY}
    home = viable(open_cells, shaded)
    if home is None:
        raise Contradiction
    cut_off = [g for g in open_cells - home if g not in state]
    if cut_off:
        return cut_off, EMPTY, ("These cells are in pockets that could never join a shape reaching all 24 regions, "
                                "so they are empty.")
    for g in sorted(home - shaded):
        if viable(home - set(orbit(g, CENTRE)), shaded) is None:
            return [g], SHADED, (f"A bridge: without {name(g)} (and its copies) the shape could no longer stay in one "
                                 f"piece with {K} cells in every region, so it is shaded.")
    return [], None, ""


def propagate(state, log=None):
    changed = True
    while changed:
        changed = False
        for i in list(REGIONS) + [None]:
            cells, value, why = region_rule(state, i) if i is not None else shape_rule(state)
            if cells:
                new = put(state, cells, value)
                changed = True
                if log:
                    log("Region" if i is not None else "Shape", why + " Its rotated copies follow.", new, i)


def what_if(state):
    for g in (g for g in CELLS if g not in state):
        for guess in (SHADED, EMPTY):
            trial = dict(state)
            try:
                put(trial, [g], guess)
                propagate(trial)
            except Contradiction:
                return g, 1 - guess
    return None


if __name__ == "__main__":
    solutions = json.load(open("solution1.json"))
    assert len(solutions) == 1 and solutions[0]["k"] == K and len(solutions[0]["solutions"]) == 1
    final = {tuple(g) for g in solutions[0]["solutions"][0]}
    state, steps = {}, []

    def log(kind, why, new, region=None):
        steps.append({"kind": kind, "why": why, "clue": None, "region": region if kind == "Region" else None,
                      "new": [[r, c, v] for (r, c), v in new.items()]})

    log("Start", "The untouched grid: 24 outlined regions. Shade one connected shape that looks the same after a quarter "
        f"turn, with the same number of shaded cells in every region. The solver found that number must be {K}.", {})
    propagate(state, log)
    while (found := what_if(state)):
        g, value = found
        words = ("empty", "shaded")
        log("What if", f"Suppose {name(g)} were {words[1 - value]}: following the rules leads to a contradiction. "
            f"So it is {words[value]}, as are its rotated copies.", put(state, [g], value))
        propagate(state, log)
    assert all((g in final) == (v == SHADED) for g, v in state.items()), "deductions disagree with the solver"
    rest = {g: SHADED if g in final else EMPTY for g in CELLS if g not in state}
    if rest:
        log("Solver", f"The last {len(rest)} cells need longer chains of reasoning; taken from the solver's answer.", rest)

    # independent check
    assert len(list(components(final))) == 1
    assert all(set(orbit(g, CENTRE)) <= final for g in final)
    assert all(len(final & set(cells)) == K for cells in REGIONS.values())

    data = {"n": N, "numbers": [], "steps": steps, "centre": [8.5, 8.5], "shaded": sorted(final),
            "walls": json.load(open("grids.json"))["page1"]["walls"], "regions": [REGIONS[i] for i in sorted(REGIONS)]}
    page = open("walk2_template.html").read()
    for old, new in [("Page 2", "Page 1"), ("page 2", "page 1"), ("The 180° turn", "The quarter turn"),
                     ("at 180° it lands", "at 90° it lands"), ('max="180"', 'max="90"'),
                     ("now.kind === 'New rule' || now.kind === 'Symmetry'", "false"),
                     # region outlines on both pictures, and the region being used
                     ("if (numbers.has(k)) el", "if (false) el"),
                     ("function drawGrid() {", """function walls(parent) {
  for (const [axis, r, c] of D.walls) el(parent, 'line', { x1: c * S, y1: r * S, x2: (axis === 'v' ? c : c + 1) * S, y2: (axis === 'v' ? r + 1 : r) * S, stroke: '#000', 'stroke-width': 4 });
  el(parent, 'rect', { x: 0, y: 0, width: D.n * S, height: D.n * S, fill: 'none', stroke: '#000', 'stroke-width': 5 });
}
function drawGrid() {"""),
                     ("if (step) for (const [r, c] of now.new)", """walls(svg);
  if (now.region !== null && now.region !== undefined) for (const [r, c] of D.regions[now.region]) el(svg, 'rect', { x: c * S, y: r * S, width: S, height: S, fill: '#1c7ed6', 'fill-opacity': .22 });
  if (step) for (const [r, c] of now.new)"""),
                     ("const ghost = el(spin, 'g', {});", "walls(spin);\nconst ghost = el(spin, 'g', {});"),
                     ("clue used", "clue used (blue tint: region)")]:
        assert old in page, old
        page = page.replace(old, new)
    open("walkthrough1.html", "w").write(page.replace("/*DATA*/null", json.dumps(data)))

    empty = set(CELLS) - final
    areas = sorted((len(p) for p in components(empty)), reverse=True)
    kinds = [s["kind"] for s in steps]
    print("steps:", len(steps), {k: kinds.count(k) for k in set(kinds)}, "from solver:", len(rest))
    print("shaded", len(final), "empty areas", areas)
    print("\n".join("".join("#" if (r, c) in final else "." for c in range(N)) for r in range(N)))
