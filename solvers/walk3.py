"""Page 3 (Choco Banana): solve, check independently, and build walkthrough3.html."""
import json
from explore3 import run, choco, comps, nb, CELLS, NUM, N

SHADED, OPEN = 1, 0
WORD = {1: "shaded", 0: "unshaded"}

class Contradiction(Exception):
    pass

def name(g):
    return f"row {g[0]+1}, column {g[1]+1}"

def rect(p):
    rs = [r for r, _ in p]; cs = [c for _, c in p]
    return len(p) == (max(rs)-min(rs)+1) * (max(cs)-min(cs)+1)

def square_rule(s):
    for r in range(N-1):
        for c in range(N-1):
            q = [(r, c), (r, c+1), (r+1, c), (r+1, c+1)]
            known = [s.get(g) for g in q]
            if known.count(SHADED) == 3 and known.count(OPEN) == 1:
                raise Contradiction
            free = [g for g in q if g not in s]
            if len(free) == 1:
                rest = known.count(SHADED)
                if rest == 3:
                    return {free[0]: SHADED}, "Shaded groups are rectangles: three shaded cells in a 2×2 force the fourth.", None
                if rest == 2 and known.count(OPEN) == 1:
                    return {free[0]: OPEN}, "A 2×2 can never hold exactly three shaded cells (that would be a bent shaded group), so this one is unshaded.", None
    return {}, "", None

def group_rule(s):
    for colour in (SHADED, OPEN):
        for p in comps({g for g in CELLS if s.get(g) == colour}):
            values = {NUM[g] for g in p if g in NUM}
            exits = sorted({h for g in p for h in nb(g)} - set(s))
            if len(values) > 1:
                raise Contradiction
            if values:
                v = values.pop()
                clue = min(g for g in p if g in NUM)
                if len(p) > v:
                    raise Contradiction
                if len(p) == v:
                    if colour == OPEN and rect(p):
                        raise Contradiction
                    if exits:
                        return {h: 1-colour for h in exits}, f"The {v} at {name(clue)} has its full group of {v} {WORD[colour]} cells, so close it off with the other colour.", clue
                    continue
                # room the group could still grow into
                room = set(p)
                stack = list(p)
                while stack:
                    for h in nb(stack.pop()):
                        if h not in room and s.get(h, colour) == colour and NUM.get(h, v) == v:
                            room.add(h); stack.append(h)
                if len(room) < v or not exits:
                    raise Contradiction
                if len(room) == v:
                    return {h: colour for h in room if h not in s}, f"The {v} at {name(clue)} needs {v} cells and only {v} are reachable, so take them all.", clue
                if len(exits) == 1:
                    return {exits[0]: colour}, f"The {v} at {name(clue)} has {len(p)} of {v} cells and only one way to grow.", clue
                for h in exits:  # stepping here would merge in too many cells, or a different number
                    merged = next(q for q in comps({g for g in CELLS if s.get(g) == colour} | {h}) if h in q)
                    if len(merged) > v or any(NUM.get(g, v) != v for g in merged):
                        return {h: 1-colour}, f"Adding {name(h)} to the {v}'s group would make it too big or join a different number, so it takes the other colour.", clue
            else:
                if not exits and colour == OPEN and rect(p):
                    raise Contradiction
                if len(exits) == 1 and colour == OPEN and rect(p):
                    return {exits[0]: OPEN}, f"Unshaded groups cannot be rectangles. The one at {name(min(p))} must grow, and has one way out.", None
    return {}, "", None

def neighbour_rule(s):
    for g, v in NUM.items():
        for h in nb(g):
            if h in NUM and NUM[h] != v and g in s and h not in s:
                return {h: 1-s[g]}, f"Neighbouring {v} and {NUM[h]} are in different groups, so their colours differ.", g
    return {}, "", None

def propagate(s, log=None):
    while True:
        for kind, rule in (("Number", group_rule), ("Neighbours", neighbour_rule), ("2×2", square_rule)):
            new, why, clue = rule(s)
            if new:
                s.update(new)
                if log: log(kind, why, new, clue)
                break
        else:
            return

def what_if(s):
    for g in (g for g in CELLS if g not in s):
        for guess in (SHADED, OPEN):
            trial = {**s, g: guess}
            try:
                propagate(trial)
            except Contradiction:
                return g, 1-guess
    return None

if __name__ == "__main__":
    found, status = run("choco", choco, nonrect=True, budget=600)
    assert status == "exhausted" and len(found) == 1, (status, len(found))
    final = set(map(tuple, found[0]))
    # independent check
    for p in comps(final):
        assert rect(p) and all(NUM[g] == len(p) for g in p if g in NUM), p
    for p in comps(set(CELLS) - final):
        assert not rect(p) and all(NUM[g] == len(p) for g in p if g in NUM), p

    state, steps = {}, []
    def log(kind, why, new, clue=None):
        steps.append({"kind": kind, "why": why, "clue": clue, "new": [[r, c, v] for (r, c), v in new.items()]})
    log("Start", "The untouched grid. Shade cells so that every connected shaded group is a rectangle, every connected "
        "unshaded group is not a rectangle, and each number is the size of its own group (either colour).", {})
    new = {g: SHADED for g, v in NUM.items() if v == 1}
    state.update(new)
    log("Rule", "A group of 1 is a single square, which is a rectangle. So every 1 is shaded.", new)
    while True:
        propagate(state, log)
        f = what_if(state)
        if not f: break
        g, v = f
        state[g] = v
        log("What if", f"Suppose {name(g)} were {WORD[1-v]}: following the rules leads to a contradiction. So it is {WORD[v]}.", {g: v}, g)
    wrong = [g for g, v in state.items() if (g in final) != (v == SHADED)]
    assert not wrong, f"deductions disagree with the solver at {wrong}"
    rest = {g: SHADED if g in final else OPEN for g in CELLS if g not in state}
    if rest:
        log("Solver", f"The last {len(rest)} cells need longer chains of reasoning; taken from the solver's answer.", rest)

    page = open("walk2_template.html").read()
    head, tail = page[:page.index("<h2>The 180° turn</h2>")], page[page.index("<script>"):page.index("const spin =")]
    page = head + tail + "go(0);\n</script>\n"
    for old, new_ in [("Page 2", "Page 3"), ("page 2", "page 3"),
                      (">shaded<span style=\"background:#57534e\"></span>empty", ">shaded<span style=\"background:#dbe4ea\"></span>unshaded"),
                      ("'#57534e'", "'#dbe4ea'"), ("now.kind === 'New rule' || now.kind === 'Symmetry'", "false"),
                      ("shaded} shaded, ${state.size - shaded} empty", "shaded} shaded, ${state.size - shaded} unshaded")]:
        assert old in page, old
        page = page.replace(old, new_)
    data = {"n": N, "numbers": [[r, c, v] for (r, c), v in NUM.items()], "steps": steps, "centre": [6, 6], "shaded": sorted(final)}
    open("walkthrough3.html", "w").write(page.replace("/*DATA*/null", json.dumps(data)))
    json.dump({"shaded": sorted(final)}, open("solution3.json", "w"))

    kinds = [t["kind"] for t in steps]
    print("steps:", len(steps), {k: kinds.count(k) for k in set(kinds)}, "from solver:", len(rest))
    per_row = [sum((r, c) not in final for c in range(N)) for r in range(N)]
    prod = 1
    for n in per_row: prod *= n
    print("shaded", len(final), "unshaded", N*N-len(final), "unshaded per row", per_row, "product", prod)
    print("shaded rectangle sizes", sorted((len(p) for p in comps(final)), reverse=True))
    print("unshaded group sizes", sorted((len(p) for p in comps(set(CELLS)-final)), reverse=True))
    print("\n".join("".join("#" if (r, c) in final else "." for c in range(N)) for r in range(N)))
