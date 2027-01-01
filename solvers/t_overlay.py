"""Lay the inner corner of each solved sheet on one pinwheel block of page 5, then read the visible marks
as Morse twice (rows by width, columns by height). Decoded text goes to t_phrase.txt only."""
import itertools, json
from PIL import Image, ImageDraw

G = json.load(open("grids.json"))
P5 = {(r, c): s for r, c, s in G["page5"]["symbols"]}
s3 = json.load(open("solution3.json"))["shaded"]
S = {
    1: (17, {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}),
    2: (13, {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}),
    3: (12, {tuple(x) for x in s3}),
    4: (16, {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}),
}
BLOCKS = {"TL": (0, 0, 6, 5), "TR": (0, 5, 5, 6), "BR": (5, 6, 6, 5), "BL": (6, 0, 5, 6)}
WHERE = {"TL": 2, "TR": 1, "BR": 4, "BL": 3}  # upright sheets, counter-clockwise by date from top right

def origin(page, block):
    """Top-left cell of the crop: the sheet corner that points at the middle of page 5."""
    n, _ = S[page]; _, _, h, w = BLOCKS[block]
    return (n - h if block[0] == "T" else 0, n - w if block[1] == "L" else 0)

def orient(cells, n, k):
    if k >= 4: cells = {(r, n - 1 - c) for r, c in cells}
    for _ in range(k % 4): cells = {(c, n - 1 - r) for r, c in cells}
    return cells

def mask(page, block, k=0):
    n, sh = S[page]; sh = orient(sh, n, k); r0, c0, h, w = BLOCKS[block]; y, x = origin(page, block)
    return frozenset((r0 + r, c0 + c) for r in range(h) for c in range(w) if (y + r, x + c) in sh)

nums = {g for g, s in P5.items() if s.isdigit()}
punct = {g for g, s in P5.items() if s in ("short-", "comma", "small-dot")}
cover = frozenset().union(*(mask(p, b) for b, p in WHERE.items()))
print("numbers hidden:", len(nums & cover), "of", len(nums), "| punctuation visible:", len(punct - cover), "of", len(punct))
print("visible marks:", sum(g not in cover for g in P5), "| covered cells:", len(cover))

# Independent evidence: does each covered number obey that sheet's own rule on the uncropped solved grid?
def product(page, g):
    n, sh = S[page]; out = 1
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        k = 0
        while (g[0] + dr * (k + 1), g[1] + dc * (k + 1)) in sh: k += 1
        out *= k or 1
    return out

def group(page, g):
    n, sh = S[page]; col = g in sh; seen = {g}; st = [g]
    while st:
        r, c = st.pop()
        for h in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= h[0] < n and 0 <= h[1] < n and h not in seen and (h in sh) == col:
                seen.add(h); st.append(h)
    return len(seen)

for block, page, rule in (("TL", 2, product), ("BL", 3, group)):
    r0, c0, h, w = BLOCKS[block]; y, x = origin(page, block)
    for g in sorted(nums):
        if r0 <= g[0] < r0 + h and c0 <= g[1] < c0 + w:
            at = (y + g[0] - r0, x + g[1] - c0)
            print(f"  {block} number {P5[g]:>2} on sheet {page}: rule value there = {rule(page, at)}")
print("  TR numbers read from the centre outward:", [P5[g] for g in sorted((g for g in nums if g[0] < 5 and g[1] >= 5), key=lambda g: -g[0])],
      "(sheet 1 = September 2018)")

MORSE = dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(), "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
PUNCT = {"short-": "-", "comma": ",", "small-dot": "."}
ACROSS = {"-": "-", "|": ".", "black": "-", "dot": ".", "short-": ".", "comma": ".", "small-dot": "."}
DOWN = {"-": ".", "|": "-", "black": "-", "dot": ".", "short-": ".", "comma": ".", "small-dot": "."}

def read(cov, lines, code):
    out, codes = "", []
    for line in lines:
        marks = [P5[g] for g in line if g in P5 and g not in cov and not P5[g].isdigit()]
        if not marks: out += " "; codes.append("")
        elif all(m in PUNCT for m in marks): out += "".join(PUNCT[m] for m in marks); codes.append("punct")
        else:
            c = "".join(code[m] for m in marks); codes.append(c); out += MORSE.get(c, "?")
    return out, codes

rows = [[(r, c) for c in range(11)] for r in range(11)]
cols = [[(r, c) for r in range(11)] for c in range(11)]
(a, ac), (d, dc) = read(cover, rows, ACROSS), read(cover, cols, DOWN)
open("t_phrase.txt", "w").write(f"rows:    {a!r}\ncolumns: {d!r}\nrow codes: {ac}\ncolumn codes: {dc}\n")

words = {w.strip().upper() for w in open("/usr/share/dict/words")}
toks = [t for t in "".join(ch if ch.isalpha() else " " for ch in a + d[:10]).split()]
print("unreadable rows/cols:", (a + d).count("?"), "| last column is the odd one out:", len(dc[-1]) == 2)

# how selective is it? all sheet-to-block assignments and all 8 turns per sheet, corners fixed
M = {(p, k, b): mask(p, b, k) for p in S for k in range(8) for b in BLOCKS}
good = set(); total = 0
for perm in itertools.permutations(S):
    for turns in itertools.product(range(8), repeat=4):
        total += 1
        cv = frozenset().union(*(M[p, k, b] for p, k, b in zip(perm, turns, BLOCKS)))
        if nums <= cv and not punct & cv: good.add(cv)
clean = [cv for cv in good if "?" not in read(cv, rows, ACROSS)[0] + read(cv, cols, DOWN)[0]]
print(f"placements tried: {total} | distinct covers hiding all numbers and keeping punctuation: {len(good)}"
      f" | of those, readable in every row and column: {len(clean)} | is it ours: {clean == [cover]}")
json.dump({"covered": sorted(cover), "visible_marks": [[r, c, s] for (r, c), s in sorted(P5.items()) if (r, c) not in cover]},
          open("t_cover.json", "w"))

img = Image.open("code_page5.png").convert("RGB"); dr = ImageDraw.Draw(img, "RGBA")
for r, c in cover:
    dr.rectangle([34 + c * 48 + 1, 34 + r * 48 + 1, 34 + c * 48 + 47, 34 + r * 48 + 47], fill=(40, 40, 60, 215))
img.save("t_cover.png")

# which readable covers give real words both ways (no knowledge of the expected text used)
def wordy(cv):
    a, d = read(cv, rows, ACROSS)[0], read(cv, cols, DOWN)[0]
    parts = "".join(ch if ch.isalpha() else " " for ch in a + d[:10]).split()
    whole = "".join(ch for ch in a + d[:10] if ch.isalpha())
    def splits(s):  # can the whole letter run be cut into dictionary words of 3+ letters?
        ok = [True] + [False] * len(s)
        for i in range(3, len(s) + 1):
            ok[i] = any(ok[j] and s[j:i] in words for j in range(max(0, i - 15), i - 2))
        return ok[-1]
    return sum(p in words for p in parts) >= 2 or splits(whole)

hits = [cv for cv in clean if wordy(cv)]
print(f"our upright cover is among the readable ones: {cover in clean} | readable covers that form words: {len(hits)} | ours among them: {cover in hits}")
