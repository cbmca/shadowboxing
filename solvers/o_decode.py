"""Index page 5's typed numbers into many sources; compare the best real hit with the best hit on shuffled numbers."""
import json, math, random, re
from collections import Counter
random.seed(5)
NUMS = [7, 8, 1, 9, 21, 7, 3, 20]
words = [w.strip().upper() for w in open("/usr/share/dict/words") if w.strip().isalpha()]
# letter-trigram model: mean log-probability of a string
tri, bi = Counter(), Counter()
for w in words:
    s = f"^{w}$"
    for i in range(len(s) - 2): tri[s[i:i+3]] += 1; bi[s[i:i+2]] += 1
def score(t):
    if len(t) < 6: return -99
    s = f"^{t}$"
    return sum(math.log((tri[s[i:i+3]] + .1) / (bi[s[i:i+2]] + 2.7)) for i in range(len(s) - 2)) / (len(s) - 2)

card1 = "time marches on; to finish out the year, here's a bumper crop of extra puzzle..."
card2 = "here's a mix of old ideas and new ones; when combined they reveal a short phrase."
names = ["Spiral Region", "It's Symmetric 2", "Choco Banana", "Shut the Box"]
slugs = ["spiral-region", "it-s-symmetric-2", "choco-banana", "shut-the-box"]
rules = [open(f"o_{s}.txt").read().split("Show Solution", 1)[1] for s in slugs]
dates = ["September 2018", "July 2021", "July 2023", "November 2025"]
texts = {"card1": card1, "card2": card2, "cards": card1 + " " + card2, "cards_rev": card2 + " " + card1,
         "title": "Shadowboxing", "names": " ".join(names), "dates": " ".join(dates), "rules": " ".join(rules)}
for n, r, m in zip(names, rules, dates): texts["rules " + n] = r

L = lambda s: re.sub("[^A-Z]", "", s.upper())
W = lambda s: [L(w) for w in s.split() if L(w)]
def A(n): return chr(65 + (n - 1) % 26)

def readings(nums):
    out = {}
    for k, t in texts.items():
        l, w = L(t), W(t)
        for tag, seq in ((k, l), (k + " reversed", l[::-1])):
            if len(seq) >= max(nums):
                out[tag + " | nth letter"] = "".join(seq[n-1] for n in nums)
            run, pos = "", 0
            for n in nums:
                pos += n; run += seq[(pos-1) % len(seq)]
            out[tag + " | skip n letters"] = run
        out[k + " | nth char incl spaces"] = "".join(t[n-1] for n in nums if n <= len(t) and t[n-1].isalpha())
        if len(w) >= max(nums):
            out[k + " | nth word initial"] = "".join(w[n-1][0] for n in nums)
            out[k + " | nth word last"] = "".join(w[n-1][-1] for n in nums)
        pairs = list(zip(nums[::2], nums[1::2]))
        out[k + " | pair (word, letter)"] = "".join(w[a-1][b-1] for a, b in pairs if a <= len(w) and b <= len(w[a-1]))
    pairs = list(zip(nums[::2], nums[1::2]))
    # one pair per page, date order
    for label, src in (("name", names), ("date", dates), ("rules", rules)):
        out[f"page {label}: two letters each"] = "".join(L(s)[n-1] for s, p in zip(src, pairs) for n in p if n <= len(L(s)))
        out[f"page {label}: (word, letter)"] = "".join(W(s)[a-1][b-1] for s, (a, b) in zip(src, pairs) if a <= len(W(s)) and b <= len(W(s)[a-1]))
    return out

# solved-grid data: A=1 values read at cell n, or at (row, col) = pair
G = json.load(open("grids.json"))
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
shaded = [{tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]},
          {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]},
          {(r, c) for r, row in enumerate(p3) for c, ch in enumerate(row) if ch == "#"},
          {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}]
sizes = [G[f"page{i}"]["size"] for i in range(1, 5)]
def values(i):
    n, s = sizes[i], shaded[i]
    def group(g):
        col, seen, st = g in s, {g}, [g]
        while st:
            r, c = st.pop()
            for h in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                if 0 <= h[0] < n and 0 <= h[1] < n and h not in seen and (h in s) == col: seen.add(h); st.append(h)
        return len(seen)
    def sight(g):
        t = 1
        for dr, dc in ((1,0), (-1,0), (0,1), (0,-1)):
            r, c = g[0]+dr, g[1]+dc
            while 0 <= r < n and 0 <= c < n and ((r, c) in s) == (g in s): t += 1; r, c = r+dr, c+dc
        return t
    near = lambda g: sum((g[0]+a, g[1]+b) in s for a in (-1,0,1) for b in (-1,0,1))
    cells = [(r, c) for r in range(n) for c in range(n)]
    return {f: {g: fn(g) for g in cells} for f, fn in (("group", group), ("sight", sight), ("near", near))}
VALS = [values(i) for i in range(4)]
def grid_readings(nums):
    out, pairs = {}, list(zip(nums[::2], nums[1::2]))
    for f in ("group", "sight", "near"):
        for t in (False, True):
            out[f"pair=cell {'(col,row)' if t else '(row,col)'} of its page, {f}"] = "".join(
                A(VALS[i][f][(b-1, a-1) if t else (a-1, b-1)] or 26) if max(a, b) <= sizes[i] else "" for i, (a, b) in enumerate(pairs))
        for i in range(4):
            cells = sorted(VALS[i][f])
            out[f"page {i+1} nth cell {f}"] = "".join(A(VALS[i][f][cells[n-1]] or 26) for n in nums)
    return out

# drawn layer as key, or numbers selecting drawn marks / cells
P5 = {(r, c): s for r, c, s in G["page5"]["symbols"]}
order = sorted(P5)
drawn = [(g, P5[g]) for g in order if P5[g] in ("-", "|", "dot", "black")]
typed = [g for g in order if P5[g].isdigit()]
idx = lambda g: g[0]*11 + g[1]
def keys():
    ks = {}
    cuts = [-1] + [idx(g) for g in typed] + [121]
    for kind in ("-", "|", "dot", "black", "all", "-minus|", "empty"):
        def cnt(lo, hi):
            seg = [P5.get((i//11, i%11)) for i in range(lo+1, hi)]
            if kind == "all": return sum(x in ("-", "|", "dot", "black") for x in seg)
            if kind == "-minus|": return seg.count("-") - seg.count("|")
            if kind == "empty": return seg.count(None)
            return seg.count(kind)
        ks[kind + " before"] = [cnt(cuts[i], cuts[i+1]) for i in range(8)]
        ks[kind + " after"] = [cnt(cuts[i+1], cuts[i+2]) for i in range(8)]
        ks[kind + " in row"] = [sum(1 for (r, c), s in P5.items() if r == g[0] and (s == kind or kind == "all")) for g in typed]
        ks[kind + " in col"] = [sum(1 for (r, c), s in P5.items() if c == g[1] and (s == kind or kind == "all")) for g in typed]
    ks["p3 pair values"] = [8, 16, 4, 7, 4, 20, 8, 7]
    for i, a in enumerate(("6243874065", "401", "2264924160", "7142400")): ks[f"page {i+1} answer"] = [int(a[j % len(a)]) for j in range(8)]
    ks["face sums"] = [31, 16, 16, 30, 2, 15, 31, 16]
    return ks
KEYS = keys()
def key_readings(nums):
    out = {}
    for k, v in KEYS.items():
        out[k + " add"] = "".join(A(n + x) for n, x in zip(nums, v))
        out[k + " sub"] = "".join(A(n - x) for n, x in zip(nums, v))
        out[k + " key-n"] = "".join(A(x - n) for n, x in zip(nums, v))
    marks = [s for _, s in drawn]
    return out

def everything(nums):
    d = readings(nums); d.update(grid_readings(nums)); d.update(key_readings(nums)); return d

real = everything(NUMS)
rank = sorted(((score(t), k, t) for k, t in real.items()), reverse=True)
print(len(real), "readings; best by letter-trigram score:")
for s, k, t in rank[:10]: print(f"  {s:6.2f}  {t:18} {k}")
best = []
for _ in range(300):
    p = NUMS[:]; random.shuffle(p)
    best.append(max(score(t) for t in everything(p).values()))
print("real best %.2f; shuffled numbers reach that in %d of %d trials (median shuffled best %.2f)" % (
    rank[0][0], sum(b >= rank[0][0] for b in best), len(best), sorted(best)[150]))

print("\nselections from the drawn layer / page:")
for label, seq in (("nth drawn mark", [s for _, s in drawn]), ("nth cell", [P5.get((i//11, i%11), "_") for i in range(121)]),
                   ("nth empty cell (row,col)", [f"({i//11+1},{i%11+1})" for i in range(121) if (i//11, i%11) not in P5])):
    print(" ", label, ":", " ".join(seq[n-1] for n in NUMS))
print("  drawn marks between typed numbers:", [("".join({"dot": ".", "black": "#"}.get(s, s) for g, s in drawn if a < idx(g) < b))
      for a, b in zip([-1] + [idx(g) for g in typed], [idx(g) for g in typed] + [121])])
el = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc".split()
print("  elements:", "".join(el[n-1] for n in NUMS), "| A1Z26:", "".join(map(A, NUMS)), "| total:", sum(NUMS))
for k in ("cards | nth word initial", "rules | nth word initial", "names | nth letter", "page name: two letters each",
          "page name: (word, letter)", "page rules: (word, letter)", "pair=cell (row,col) of its page, group"):
    print(f"  {k}: {real.get(k)}")
