"""solutions.html: the solved grids for pages 1-4 side by side, linking to the walkthroughs."""
import json
G = json.load(open("grids.json"))
S = 30
s4 = json.load(open("solution4.json"))[0]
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

# independent check of page 3: shaded groups are rectangles, unshaded ones are not, numbers give group size
left, groups = {(r, c) for r in range(12) for c in range(12)}, []
while left:
    start = left.pop()
    group, stack, col = {start}, [start], p3[start[0]][start[1]]
    while stack:
        r, c = stack.pop()
        for h in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
            if h in left and p3[h[0]][h[1]] == col:
                left.remove(h); group.add(h); stack.append(h)
    rows, cols = {r for r, _ in group}, {c for _, c in group}
    rect = len(group) == len(rows) * len(cols)
    assert rect == (col == "#"), ("shape rule", start)
    groups.append(group)
for r, c, v in G["page3"]["numbers"]:
    assert len(next(g for g in groups if (r, c) in g)) == v, ("number", r, c, v)
print("page 3 checks pass")

def picture(page, shaded, fill, walls=(), face=None):
    n = G[page]["size"]
    nums = {(r, c): v for r, c, v in G[page]["numbers"]} if "numbers" in G[page] else {}
    grey = {(r, c): k for r, c, k in G[page].get("grey", [])}
    out = [f'<svg viewBox="-3 -3 {n*S+6} {n*S+6}">']
    for r in range(n):
        for c in range(n):
            x, y, on = c*S, r*S, (r, c) in shaded
            colour = (face[f"{r},{c}"] if face else fill) if on else "#57534e"
            out.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" fill="{colour}" stroke="#999"/>')
            if grey.get((r, c)) == "circle": out.append(f'<circle cx="{x+S/2}" cy="{y+S/2}" r="11" fill="#999"/>')
            if grey.get((r, c)) == "square": out.append(f'<rect x="{x+4}" y="{y+4}" width="{S-8}" height="{S-8}" fill="#999"/>')
            if (r, c) in nums:
                out.append(f'<text x="{x+S/2}" y="{y+S/2+5}" text-anchor="middle" font-size="15" fill="{"#000" if on else "#fff"}">{nums[r, c]}</text>')
    for axis, r, c in walls:
        out.append(f'<line x1="{c*S}" y1="{r*S}" x2="{(c if axis=="v" else c+1)*S}" y2="{(r+1 if axis=="v" else r)*S}" stroke="#000" stroke-width="3"/>')
    out.append(f'<rect width="{n*S}" height="{n*S}" fill="none" stroke="#000" stroke-width="4"/></svg>')
    return "".join(out)

colours = ['#ffc9c9', '#ffe066', '#b2f2bb', '#a5d8ff', '#d0bfff', '#ffd8a8']
faces = {}
for k, (p, u, v) in s4["place"].items():
    nx = (v[1]*u[2]-v[2]*u[1], v[2]*u[0]-v[0]*u[2], v[0]*u[1]-v[1]*u[0])
    axis = next(i for i in range(3) if nx[i])
    faces[k] = colours[2*axis + (nx[axis] > 0)]
cards = [
    (1, "Spiral Region", "One connected shape, same after a quarter turn, 6 shaded cells in every outlined region.",
     picture("page1", {tuple(x) for x in json.load(open("solution1.json"))[0]["solutions"][0]}, "#f4a261", G["page1"]["walls"])),
    (2, "It's Symmetric 2", "One connected shape, same after a half turn. Each number multiplies its sight lengths.",
     picture("page2", {tuple(x) for x in json.load(open("solution2.json"))[0]["shaded"]}, "#f4a261")),
    (3, "Choco Banana", "Shaded groups are rectangles, unshaded groups are not. Each number is its group's size.",
     picture("page3", {(r, c) for r in range(12) for c in range(12) if p3[r][c] == "#"}, "#f4a261").replace('"#57534e"', '"#fff"').replace('fill="#fff">', 'fill="#000">')),
    (4, "Shut the Box", "Coloured cells fold into a 4×4×5 box, one colour per face. Dark cells are cut away.",
     picture("page4", {tuple(x) for x in s4["kept"]}, "", face=faces)),
]
html = ['<!doctype html><meta charset=utf-8><title>Shadowboxing: pages 1-4</title><style>body{font-family:system-ui;margin:24px;background:#fafaf7}'
        'main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px}svg{width:100%;height:auto}</style><h1>Solved: pages 1 to 4</h1><main>']
for n, title, rule, svg in cards:
    html.append(f'<section><h2>Page {n}: {title}</h2><p>{rule}</p>{svg}<p><a href="walkthrough{n}.html">Step-by-step walkthrough</a></p></section>')
open("solutions.html", "w").write("".join(html) + "</main>")
