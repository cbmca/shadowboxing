"""Do the solved grids predict page 5's marks? Slide page 5 over each, in all 8 orientations,
and compare with the same search run on shuffled marks, so a lucky best fit isn't mistaken for a clue."""
import json, random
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
grids = {
    "page1": (17, {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}),
    "page2": (13, {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}),
    "page3": (12, {(r, c) for r, row in enumerate(p3) for c, ch in enumerate(row) if ch == "#"}),
    "page4": (16, {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}),
}

def orientations(marks):
    swap = {"-": "|", "|": "-"}
    cur = marks
    for mirror in (False, True):
        cur = marks if not mirror else {(r, 10 - c): s for (r, c), s in marks.items()}
        for _ in range(4):
            yield cur
            cur = {(c, 10 - r): swap.get(s, s) for (r, c), s in cur.items()}

def run(g, shaded, n, step):
    colour, length = g in shaded, 1
    for s in (1, -1):
        h = (g[0] + s * step[0], g[1] + s * step[1])
        while 0 <= h[0] < n and 0 <= h[1] < n and (h in shaded) == colour:
            length += 1
            h = (h[0] + s * step[0], h[1] + s * step[1])
    return length

def best(marks, n, shaded):
    lines = black = way = 0
    horiz = {(r, c): run((r, c), shaded, n, (0, 1)) - run((r, c), shaded, n, (1, 0)) for r in range(n) for c in range(n)}
    for m in orientations(marks):
        for dr in range(n - 10):
            for dc in range(n - 10):
                at = lambda kinds: [((r + dr, c + dc), s) for (r, c), s in m.items() if s in kinds]
                for kinds, key in ((("-", "|"), "lines"), (("black",), "black")):
                    hits = sum(g in shaded for g, _ in at(kinds))
                    share = max(hits, len(at(kinds)) - hits)
                    if key == "lines": lines = max(lines, share)
                    else: black = max(black, share)
                told = [(horiz[g] > 0) == (s == "-") for g, s in at(("-", "|")) if horiz[g]]
                if told:
                    way = max(way, max(sum(told), len(told) - sum(told)) / len(told))
    return lines, black, way

random.seed(1)
for name, (n, shaded) in grids.items():
    real = best(P5, n, shaded)
    fake = [best(dict(zip(random.sample([(r, c) for r in range(11) for c in range(11)], len(P5)), P5.values())), n, shaded)
            for _ in range(100)]
    print(name)
    for i, label in enumerate(["line marks all on one colour", "black squares all on one colour", "- vs | follows the run direction"]):
        beat = sum(f[i] >= real[i] for f in fake)
        print(f"   {label}: best {real[i]:.2f}   random marks do as well in {beat} of 100")
