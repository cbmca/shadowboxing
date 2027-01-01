"""Lay the solved grids over each other, by position and by reading order, and draw the results."""
import json, itertools
from PIL import Image, ImageDraw, ImageFont

def grid(n, cells): return [[int((r, c) in cells) for c in range(n)] for r in range(n)]
p1 = {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}
p2 = {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}
kept = {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}
cut = {(r, c) for r in range(16) for c in range(16)} - kept
# page 3 from the solver agent's picture
p3rows = """......#....#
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
p3 = {(r, c) for r, row in enumerate(p3rows) for c, ch in enumerate(row) if ch == "#"}
assert len(p1) == len(cut) == 144 and len(p3) == 68

def turns(g):
    for flip in (False, True):
        h = [row[::-1] for row in g] if flip else g
        for _ in range(4):
            yield h
            h = [list(row) for row in zip(*h[::-1])]

panels = []  # (title, n, {cell: colour})
BLACK, GREY = (0, 0, 0), (215, 215, 215)

# 1. pour page 3's pattern (all 8 orientations) into the 144 cells of page 1 and page 4, and keep the marked ones
for name, host, n in (("p1", p1, 17), ("p4cut", cut, 16)):
    order = sorted(host)
    for k, g in enumerate(turns(grid(12, p3))):
        bits = [v for row in g for v in row]
        for val in (1, 0):
            panels.append((f"p3[{k}]={val} into {name}", n, {cell: BLACK if b == val else GREY for cell, b in zip(order, bits)}))
# 3. stack by position, smaller grid at every offset on the larger
def stack(name, big, nb, small, ns):
    for dr in range(nb - ns + 1):
        for dc in range(nb - ns + 1):
            for op, f in (("and", lambda a, b: a and b), ("xor", lambda a, b: a != b), ("neither", lambda a, b: not a and not b)):
                cells = {(r, c): BLACK if f((r + dr, c + dc) in big, (r, c) in small) else GREY for r in range(ns) for c in range(ns)}
                panels.append((f"{name} {op} @{dr},{dc}", ns, cells))
stack("p1/p3", p1, 17, p3, 12)
stack("p2/p3", p2, 13, p3, 12)
stack("kept/p3", kept, 16, p3, 12)
stack("kept/p2", kept, 16, p2, 13)

font = ImageFont.load_default()
S, W, per = 9, 9 * 17 + 14, 80
for s in range(0, len(panels), per):
    img = Image.new("RGB", (W * 10, (W + 6) * 8), "white")
    d = ImageDraw.Draw(img)
    for i, (title, n, cells) in enumerate(panels[s:s + per]):
        x0, y0 = i % 10 * W + 4, i // 10 * (W + 6) + 14
        d.text((x0, y0 - 12), title, font=font, fill=(200, 0, 0))
        for (r, c), col in cells.items():
            d.rectangle([x0 + c * S, y0 + r * S, x0 + c * S + S - 2, y0 + r * S + S - 2], fill=col)
    img.save(f"combine_sheet{s // per}.png")
print(len(panels), "panels")

# 4. braille: a 12x12 grid holds 4 x 6 = 24 six-dot cells, the number of regions on page 1
BR = dict(zip("1 12 14 145 15 124 1245 125 24 245 13 123 134 1345 135 1234 12345 1235 234 2345 136 1236 2456 1346 13456 1356".split(),
              "abcdefghijklmnopqrstuvwxyz"))
for k, g in enumerate(turns(grid(12, p3))):
    for inv in (0, 1):
        text = ""
        for r in range(0, 12, 3):
            for c in range(0, 12, 2):
                dots = "".join(str(i + 1) for i, (y, x) in enumerate([(0,0),(1,0),(2,0),(0,1),(1,1),(2,1)]) if g[r+y][c+x] ^ inv)
                text += BR.get(dots, ".")
        print(f"braille p3 orientation {k} inverted {inv}: {text}  letters={sum(ch != '.' for ch in text)}/24")
