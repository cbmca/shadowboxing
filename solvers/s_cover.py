"""Lay each solved sheet over page 5 (cell aligned); read the uncovered marks as Morse. Random covers = control."""
import json, random
P5 = {(r, c): s for r, c, s in json.load(open("grids.json"))["page5"]["symbols"]}
p3 = """......#....# ..####.#...# ##.....#...# ##.....#...# ..#####.##.# ..#####.##.# ..#####.##.# ..#####...#. .#.....##.#. #.####.##.#. #.####...#.. #.....###...""".split()
sh = {
 "page1": (17, {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}),
 "page2": (13, {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}),
 "page3": (12, {(r, c) for r, row in enumerate(p3) for c, ch in enumerate(row) if ch == "#"}),
 "page4": (16, {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}),
}
M = dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(), "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
WORDS = {w.strip().upper() for w in open("/usr/share/dict/words") if 3 <= len(w.strip()) <= 12 and w[0].islower()}
ORDER = sorted(P5)

def decode(visible, pipe):
    out, code = "", ""
    for g in ORDER + [None]:
        s = P5.get(g)
        if g is not None and g not in visible: continue
        if s == "-" or (s == "|" and pipe == "dash"): code += "-"
        elif s == "dot" or (s == "|" and pipe == "dot"): code += "."
        else:
            if code: out += M.get(code, "?"); code = ""
    return out

def longest(t):
    return max((n for n in range(3, len(t) + 1) for i in range(len(t) - n + 1) if t[i:i+n] in WORDS), default=0)

def score(t):  # fraction of the string covered by dictionary words, none undecodable
    if not t or "?" in t: return 0
    best = [0] * (len(t) + 1)
    for i in range(1, len(t) + 1):
        best[i] = max([best[i-1]] + [best[j] + i - j for j in range(0, i-2) if t[j:i] in WORDS])
    return best[-1] / len(t) * min(1, len(t) / 6)

def covers(n, shaded):
    for flip in (0, 1):
        m = {(r, n-1-c) if flip else (r, c) for r, c in shaded}
        for rot in range(4):
            for dr in range(n - 10):
                for dc in range(n - 10):
                    yield (flip, rot, dr, dc), {(r, c) for r in range(11) for c in range(11) if (r+dr, c+dc) in m}
            m = {(c, n-1-r) for r, c in m}

def run(n, shaded):
    top = []
    for key, on in covers(n, shaded):
        for hide, vis in (("shaded covers", set(P5) - on), ("shaded shows", set(P5) & on)):
            for pipe in ("break", "dash", "dot"):
                t = decode(vis, pipe)
                s = score(t)
                if s: top.append((s, len(t), t, key, hide, pipe))
    return sorted(top, reverse=True)

random.seed(0)
for name, (n, shaded) in sh.items():
    real = run(n, shaded)
    ctrl = []
    for _ in range(20):
        fake = set(random.sample([(r, c) for r in range(n) for c in range(n)], len(shaded)))
        res = run(n, fake)
        ctrl.append((res[0][0], res[0][1]) if res else (0, 0))
    best = real[0][:2] if real else (0, 0)
    print(name, "best:", [(round(s, 2), t, h, p) for s, _, t, _, h, p in real[:6]])
    print("   random covers doing at least as well:", sum(c >= best for c in ctrl), "of 20")
