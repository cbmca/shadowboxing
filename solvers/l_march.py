"""Literal 'time marches on' / 'bumper' / 'crop' readings of page 5, each scored against shuffled marks."""
import json, random, re, itertools
G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
N = 11
CELLS = [(r, c) for r in range(N) for c in range(N)]
NUMS = sorted(k for k, v in S.items() if v.isdigit())
D = [(-1, 0), (0, 1), (1, 0), (0, -1)]
inside = lambda g: 0 <= g[0] < N and 0 <= g[1] < N
words = {w.strip().upper() for w in open("/usr/share/dict/words") if len(w.strip()) >= 3}

def cover(t):
    """share of letters inside dictionary words of 4+ (DP segmentation)."""
    best = [0] * (len(t) + 1)
    for i in range(1, len(t) + 1):
        best[i] = best[i - 1]
        for L in range(4, min(i, 12) + 1):
            if t[i - L:i] in words: best[i] = max(best[i], best[i - L] + L)
    return best[-1] / max(len(t), 1)

A = lambda n: chr(65 + (n - 1) % 26)

def march(S, g, d, mode, steps):
    """A piece starts on number g and walks; marks steer it. Returns visited path."""
    path, seen = [], set()
    while len(path) < steps:
        h = (g[0] + D[d][0], g[1] + D[d][1])
        if not inside(h) or S.get(h) == "black":
            if mode == "stop": break
            d = (d + (2 if mode == "bounce" else 1)) % 4
            if (g, d) in seen: break
            seen.add((g, d)); continue
        g = h; path.append(g)
        s = S.get(g)
        if s in ("-", "|"):
            vert = d in (0, 2)
            if mode == "mirror":      # marks as 45-degree deflectors
                d = d ^ 1 if s == "-" else 3 - d
            elif mode == "turnonto":  # turn to run along the mark
                if (s == "-") == vert: d = (d + 1) % 4
            elif mode == "bumper":    # mark across the path reflects
                if (s == "-") == vert: d = (d + 2) % 4
    return path

def marches(S):
    """All number walkers, several behaviours; output strings from the symbol/coordinate they end on."""
    nums = sorted(k for k, v in S.items() if v.isdigit())
    out = {}
    for mode, start, rule in itertools.product(["stop", "bounce", "turn", "mirror", "turnonto", "bumper"], range(4), ["value", "fixed"]):
        ends = []
        for g in nums:
            p = march(S, g, start, mode, int(S[g]) if rule == "value" else 60)
            e = p[-1] if p else g
            ends.append(e)
        for name, t in (("col", "".join(A(c + 1) for r, c in ends)), ("row", "".join(A(r + 1) for r, c in ends)),
                        ("index", "".join(A(r * 11 + c + 1) for r, c in ends))):
            out[(mode, start, rule, name)] = t
    return out

def slides(S):
    """'Time marches on': slide every mark along its own axis until blocked; read where numbers/punct sit."""
    res = {}
    for signs in itertools.product([1, -1], repeat=2):
        cur = dict(S)
        moved = True
        while moved:
            moved = False
            for g, s in list(cur.items()):
                if s not in "-|" or cur.get(g) != s: continue
                h = (g[0], g[1] + signs[0]) if s == "-" else (g[0] + signs[1], g[1])
                if inside(h) and h not in cur:
                    cur[h] = cur.pop(g); moved = True
        res[signs] = cur
    return res

def clock(S):
    """'-' and '|' as clock hands / each number stepped forward in time (Caesar by position or neighbour marks)."""
    nums = sorted(k for k, v in S.items() if v.isdigit())
    out = {}
    for k in range(26): out["shift%d" % k] = "".join(A(int(S[g]) + k) for g in nums)
    for name, f in (("row", lambda g: g[0] + 1), ("col", lambda g: g[1] + 1),
                    ("dashes_row", lambda g: sum(S.get((g[0], c)) == "-" for c in range(N))),
                    ("pipes_col", lambda g: sum(S.get((r, g[1])) == "|" for r in range(N)))):
        for sign in (1, -1):
            out[name + str(sign)] = "".join(A(int(S[g]) + sign * f(g)) for g in nums)
    return out

def best(S, fn):
    o = fn(S)
    k = max(o, key=lambda k: cover(o[k]))
    return cover(o[k]), k, o[k]

def shuffled():
    cells = random.sample(CELLS, len(S))
    return dict(zip(cells, S.values()))

random.seed(0)
ctrl = [shuffled() for _ in range(100)]
for name, fn in (("walkers from numbers", marches), ("clock/time shifts", clock)):
    real = best(S, fn)
    scores = [best(c, fn)[0] for c in ctrl]
    print(f"{name}: {len(fn(S))} readings, best {real[2]!r} cover {real[0]:.2f} {real[1]}; shuffled doing as well: {sum(x >= real[0] for x in scores)}/100")

# walkers that visit everything: does any behaviour make the 8 walks of length = value tile the grid?
print("\nwalks of length = number: distinct cells covered (sum of numbers = 76; 68 empty cells)")
tab = []
for mode in ["stop", "bounce", "turn", "mirror", "turnonto", "bumper"]:
    for start in range(4):
        cells = [x for g in NUMS for x in march(S, g, start, mode, int(S[g]))]
        tab.append((len(set(cells)), len(cells), mode, "URDL"[start]))
print("  ", sorted(tab, reverse=True)[:4])

print("\nsliding marks along own axis:")
for k, cur in slides(S).items():
    lines = ["".join({None: " ", "black": "#", "dot": ".", "small-dot": ".", "comma": ",", "short-": "~"}.get(cur.get((r, c)), cur.get((r, c)) if not str(cur.get((r, c))).isdigit() else A(int(cur[r, c])))
                     for c in range(N)) for r in range(N)]
    print(" signs", k); print("\n".join("   |" + l + "|" for l in lines))

# Life-like time steps on marked cells, look for a settled/readable state
print("\ncellular automaton (Life) from page 5's marked cells:")
def life(live, t):
    out = []
    for i in range(t):
        cnt = {}
        for r, c in live:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr or dc) and inside((r + dr, c + dc)): cnt[r + dr, c + dc] = cnt.get((r + dr, c + dc), 0) + 1
        live = {g for g, n in cnt.items() if n == 3 or (n == 2 and g in live)}
        out.append(len(live))
    return out
for name, kinds in (("all symbols", None), ("lines only", "-|")):
    live = {g for g, s in S.items() if kinds is None or s in ("-", "|")}
    print("  ", name, "population over 30 steps:", life(live, 30))
