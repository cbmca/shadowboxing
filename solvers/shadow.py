"""Stack the four solved grids as shadows on page 5 and read the visible marks as Morse."""
import json, random, re
P5 = {(r, c): s for r, c, s in json.load(open("grids.json"))["page5"]["symbols"]}
p3 = """......#....#
..####.#...#
##.....#...#
##.....#...#
..#####.##.#
..#####.##.#
..#####.##.#
..#####...#.
.#.....##.#.
#.####.##.#.
#.####...#..
#.....###...""".split()
sheets = [
    (17, {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}),
    (13, {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}),
    (12, {(r, c) for r, row in enumerate(p3) for c, ch in enumerate(row) if ch == "#"}),
    (16, {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}),
]
MORSE = dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(), "abcdefghijklmnopqrstuvwxyz"))
WORDS = {w.strip().lower() for w in open("/usr/share/dict/words") if 3 <= len(w.strip()) <= 12}
cells = [(r, c) for r in range(11) for c in range(11)]

def turned(mask, k):
    out = mask
    if k >= 4: out = {(r, 10 - c) for r, c in out}
    for _ in range(k % 4): out = {(c, 10 - r) for r, c in out}
    return out

def masks():
    for align in ("top-left", "centred", "bottom-right"):
        base = []
        for n, s in sheets:
            o = {"top-left": 0, "centred": (n - 11) // 2, "bottom-right": n - 11}[align]
            base.append({(r, c) for r, c in cells if (r + o, c + o) in s})
        for k in range(8):
            m = [turned(b, k) for b in base]
            hits = {g: sum(g in b for b in m) for g in cells}
            for rule, keep in (("in no shadow", lambda h: h == 0), ("in all four", lambda h: h == 4), ("odd count", lambda h: h % 2),
                               ("at most one", lambda h: h <= 1), ("at least three", lambda h: h >= 3), ("exactly two", lambda h: h == 2)):
                yield f"{align}, turn {k}, visible if {rule}", {g for g in cells if keep(hits[g])}

def read(visible, order, pipe):
    text, code = "", ""
    for g in order + [None]:
        s = P5.get(g) if g in visible else None
        if g is not None and g not in visible: continue
        if s == "-": code += "-"
        elif s == "dot": code += "."
        elif s == "|" and pipe == "dash": code += "-"
        elif s is None and g is not None: continue
        else:
            text += MORSE.get(code, "?" if code else ""); code = ""
    return text

ORDERS = {"rows": cells, "columns": sorted(cells, key=lambda g: (g[1], g[0]))}

def score(t):
    """share of letters covered by dictionary words"""
    best = [0] * (len(t) + 1)
    for i in range(1, len(t) + 1):
        best[i] = best[i - 1]
        for j in range(max(0, i - 12), i - 2):
            if t[j:i] in WORDS: best[i] = max(best[i], best[j] + i - j)
    return best[-1] / len(t) if len(t) >= 6 else 0

def run(all_masks):
    out = []
    for name, v in all_masks:
        for oname, order in ORDERS.items():
            for pipe in ("break", "dash"):
                t = read(v, order, pipe)
                out.append((score(t), len(t), t, f"{name}; {oname}; | = {pipe}"))
    return sorted(out, reverse=True)

real = list(masks())
results = run(real)
print(len(results), "readings. Best five:")
for s, n, t, how in results[:5]:
    print(f"  {s:.2f} {t}   [{how}]")
random.seed(0)
tops = []
for _ in range(40):
    fake = [(n, set(random.sample(cells, len(v)))) for n, v in real]
    tops.append(run(fake)[0][0])
print(f"random shadows: {sum(t >= results[0][0] for t in tops)} of 40 runs did as well as our best")
