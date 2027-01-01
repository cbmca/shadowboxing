"""Apply pages 1-4, in date order, to page 5. Alignments are fixed in advance (no hunting)."""
import json
G = json.load(open("grids.json"))
P5 = {(r, c): s for r, c, s in G["page5"]["symbols"]}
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
sh = [
    (17, {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}),
    (13, {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}),
    (12, {(r, c) for r, row in enumerate(p3) for c, ch in enumerate(row) if ch == "#"}),
    (16, {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}),
]
AZ = lambda n: chr(64 + (n - 1) % 26 + 1) if n else "_"

print("1. Shaded / unshaded counts per row and column, as letters")
for p, (n, s) in enumerate(sh, 1):
    for label, cells in (("shaded", s), ("empty", {(r, c) for r in range(n) for c in range(n)} - s)):
        rows = "".join(AZ(sum((r, c) in cells for c in range(n))) for r in range(n))
        cols = "".join(AZ(sum((r, c) in cells for r in range(n))) for c in range(n))
        print(f"   page {p} {label:6}: rows {rows}  cols {cols}")

nums = [int(s) for _, s in sorted(P5.items()) if s.isdigit()]
print("\n2. Page 5's numbers (GHAIUGCT) shifted by each page's answer number, then by all four in turn")
answers = ["6243874065", "401", "2264924160", "7142400"]
def shift(vals, key, sign): return "".join(AZ((v + sign * int(key[i % len(key)]) - 1) % 26 + 1) for i, v in enumerate(vals))
for sign in (1, -1):
    print(f"   sign {sign:+}:", "  ".join(shift(nums, k, sign) for k in answers), "| chained:", shift(nums, "".join(answers), sign))

print("\n3. Page 5 marks that survive when pages 1-4 are applied as masks in order")
order = sorted(P5)
for where in ("top-left", "centred"):
    masks = []
    for n, s in sh:
        o = 0 if where == "top-left" else (n - 11) // 2
        masks.append({(r, c) for r in range(11) for c in range(11) if (r + o, c + o) in s})
    keep, flip = set(order), set()
    for i, m in enumerate(masks, 1):
        keep &= m
        flip ^= m
        text = lambda cells: "".join({"black": "#", "dot": ".", "small-dot": ".", "comma": ",", "short-": "~"}.get(P5[g], AZ(int(P5[g])) if P5[g].isdigit() else P5[g])
                                     for g in order if g in cells)
        print(f"   {where:8} after page {i}: kept by all: {text(keep)!r}")
        print(f"   {where:8} after page {i}: toggled   : {text(flip)!r}")
