"""Do pages 1-4's solutions act as input to page 5? Every hit is compared with random controls."""
import json, random
from math import prod
G = json.load(open("grids.json"))
P5 = {(r, c): s for r, c, s in G["page5"]["symbols"]}
NUM = {k: int(v) for k, v in P5.items() if v.isdigit()}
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
p1 = {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}
grids = {
    "p1": (17, p1),
    "p2": (13, {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}),
    "p3": (12, {(r, c) for r, row in enumerate(p3) for c, ch in enumerate(row) if ch == "#"}),
    "p4": (16, {tuple(x) for x in json.load(open("solution4.json"))[0]["kept"]}),
}
WAYS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
print("counts: empty", 121 - len(P5), "| punctuation", sum(s in ("dot", "comma", "short-", "small-dot") for s in P5.values()),
      "| - and |", sum(s in "-|" for s in P5.values()), "| page3 shaded", len(grids["p3"][1]))

def measures(n, shaded):
    out = {k: {} for k in ("group size", "sight sum", "sight sum+1", "sight product", "3x3 count", "row+col count")}
    for r in range(n):
        for c in range(n):
            g, col = (r, c), (r, c) in shaded
            seen, st = {g}, [g]
            while st:
                y, x = st.pop()
                for dy, dx in WAYS:
                    h = (y + dy, x + dx)
                    if 0 <= h[0] < n and 0 <= h[1] < n and h not in seen and (h in shaded) == col:
                        seen.add(h); st.append(h)
            rays = []
            for dy, dx in WAYS:
                k = 0
                while 0 <= r + dy*(k+1) < n and 0 <= c + dx*(k+1) < n and ((r + dy*(k+1), c + dx*(k+1)) in shaded) == col:
                    k += 1
                rays.append(k)
            out["group size"][g] = len(seen)
            out["sight sum"][g] = sum(rays)
            out["sight sum+1"][g] = sum(rays) + 1
            out["sight product"][g] = prod(k or 1 for k in rays)
            out["3x3 count"][g] = sum((r+a, c+b) in shaded for a in (-1, 0, 1) for b in (-1, 0, 1))
            out["row+col count"][g] = sum((r, i) in shaded for i in range(n)) + sum((i, c) in shaded for i in range(n)) - col
    return out

def orient(cells):
    for mirror in (False, True):
        cur = {(r, 10-c): v for (r, c), v in cells.items()} if mirror else dict(cells)
        for _ in range(4):
            yield cur
            cur = {(c, 10-r): v for (r, c), v in cur.items()}

M = {name: (n, measures(n, s)) for name, (n, s) in grids.items()}
def best(nums):
    top = (0, None)
    for name, (n, ms) in M.items():
        for k, m in enumerate(orient(nums)):
            for dr in range(n - 10):
                for dc in range(n - 10):
                    for label, table in ms.items():
                        hits = sum(table[r+dr, c+dc] == v for (r, c), v in m.items())
                        if hits > top[0]: top = (hits, (name, label, k, dr, dc))
    return top

random.seed(5)
real = best(NUM)
all_cells = [(r, c) for r in range(11) for c in range(11)]
fake = [best(dict(zip(random.sample(all_cells, 8), NUM.values())))[0] for _ in range(200)]
print(f"\n1. numbers = a measurement of a solved grid at the same spot: best {real[0]}/8 {real[1]}; "
      f"random positions do as well in {sum(f >= real[0] for f in fake)}/200")

# 2. page 5 empty cells = page 3 (or other) colouring in an 11x11 window
def agree(marks):
    top = 0
    for name, (n, s) in grids.items():
        for m in orient(marks):
            for dr in range(n - 10):
                for dc in range(n - 10):
                    same = sum((((r+dr, c+dc) in s) == ((r, c) in m)) for r, c in all_cells)
                    top = max(top, same, 121 - same)
    return top
real = agree(P5)
fake = [agree(dict.fromkeys(random.sample(all_cells, len(P5)), 1)) for _ in range(100)]
print(f"2. page 5 marked/empty pattern matches a window of a solved grid: best {real}/121; random does as well in {sum(f >= real for f in fake)}/100")

# 3. page 1's 24 regions, 6 shaded cells each
regs = {}
for r in range(17):
    for c in range(17):
        regs.setdefault(G["page1"]["regions"][r][c], []).append((r, c))
connected = []
for i, cells in regs.items():
    s = set(cells) & p1
    seen, st = set(), [min(s)]
    while st:
        y, x = st.pop()
        if (y, x) in s and (y, x) not in seen:
            seen.add((y, x)); st += [(y+a, x+b) for a, b in WAYS]
    if len(seen) == 6: connected.append(i)
print(f"3. page 1 regions whose 6 shaded cells form one piece (possible cube nets): {len(connected)} of {len(regs)}")

# 4. numbers as indices into the 24 regions (reading order)
sizes = [len(regs[i]) for i in sorted(regs)]
print("4. numbers -> page 1 region sizes:", [sizes[v-1] for v in NUM.values() for _ in [0]],
      "as letters:", "".join(chr(64 + sizes[v-1]) for _, v in sorted(NUM.items())))

# 5. five black squares as coordinates
black = sorted(k for k, v in P5.items() if v == "black")
print("5. black squares as (row,col) letters:", " ".join(chr(65+r) + chr(65+c) for r, c in black))
for name, (n, s) in grids.items():
    print(f"   {name} colour under the black squares:", "".join("#" if g in s else "." for g in black))
