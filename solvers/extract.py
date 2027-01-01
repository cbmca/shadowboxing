"""Read the five grids out of dec-2026.pdf into grids.json.

Pages 1-4 are vector drawings (exact). Page 5 is a raster image, classified per cell.
"""
import json
import fitz
from PIL import Image

doc = fitz.open("dec-2026.pdf")


def vector_page(page):
    drawings = page.get_drawings()
    lines = [(d.get("width") or 0, it[1], it[2]) for d in drawings if d["type"] == "s"
             for it in d["items"] if it[0] == "l"]
    cell = 28.5
    ends = [p for _, a, b in lines for p in (a, b)]
    frame = fitz.Rect(min(p.x for p in ends), min(p.y for p in ends), max(p.x for p in ends), max(p.y for p in ends))
    n = round(frame.width / cell)

    def at(x, y):
        return int((y - frame.y0) / cell), int((x - frame.x0) / cell)

    # walls[("v", r, c)]: thick line on the left edge of cell (r, c); "h": top edge
    walls = set()
    for width, a, b in lines:
        if width < 2:
            continue
        if abs(a.x - b.x) < 0.1 and abs(a.y - b.y) > cell / 2:
            r, c = int((min(a.y, b.y) - frame.y0) / cell + 0.5), int((a.x - frame.x0) / cell + 0.5)
            if 0 < c < n:
                walls.add(("v", r, c))
        elif abs(a.y - b.y) < 0.1 and abs(a.x - b.x) > cell / 2:
            r, c = int((a.y - frame.y0) / cell + 0.5), int((min(a.x, b.x) - frame.x0) / cell + 0.5)
            if 0 < r < n:
                walls.add(("h", r, c))

    numbers = {}
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                x0, y0, x1, y1 = span["bbox"]
                numbers[at((x0 + x1) / 2, (y0 + y1) / 2)] = int(span["text"])

    arrows, grey = {}, {}
    for d in drawings:
        r = d["rect"]
        where = at((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        if d["type"] == "f" and d["fill"] == (0, 0, 0):
            pts = {(round(p.x, 1), round(p.y, 1)) for it in d["items"] for p in it[1:]}
            axis = 1 if r.height > r.width else 0  # each shape is a whole arrow, long side = its axis
            lo, hi = min(p[axis] for p in pts), max(p[axis] for p in pts)
            ends = [sum(abs(p[axis] - v) < 0.5 for p in pts) for v in (lo, hi)]
            assert sorted(ends) == [1, 3], (where, ends)  # one tip vertex, three tail vertices
            tip_low = ends[0] == 1
            direction = ("U" if tip_low else "D") if axis == 1 else ("L" if tip_low else "R")
            arrows.setdefault(where, set()).add(direction)
        elif d["type"] == "fs" and d["fill"] and abs(d["fill"][0] - 0.8) < 0.01:
            grey[where] = "circle" if d["items"][0][0] == "c" else "square"
    return n, walls, numbers, arrows, grey


def regions(n, walls):
    label = [[None] * n for _ in range(n)]
    count = 0
    for r in range(n):
        for c in range(n):
            if label[r][c] is not None:
                continue
            stack = [(r, c)]
            label[r][c] = count
            while stack:
                y, x = stack.pop()
                for yy, xx, wall in ((y - 1, x, ("h", y, x)), (y + 1, x, ("h", y + 1, x)),
                                     (y, x - 1, ("v", y, x)), (y, x + 1, ("v", y, x + 1))):
                    if 0 <= yy < n and 0 <= xx < n and label[yy][xx] is None and wall not in walls:
                        label[yy][xx] = count
                        stack.append((yy, xx))
            count += 1
    return label


def raster_page():
    xref = doc[4].get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    pix.save("page5.png")
    img = Image.open("page5.png").convert("L")
    dark = img.point(lambda v: 255 if v < 128 else 0)
    W, H = img.size
    # grid lines: rows/columns of pixels that are mostly non-white
    def line_positions(length, sample):
        hits = [i for i in range(length) if sample(i) > 0.55]
        groups = []
        for i in hits:
            if groups and i - groups[-1][-1] <= 2:
                groups[-1].append(i)
            else:
                groups.append([i])
        return [(g[0] + g[-1]) / 2 for g in groups]

    ink = img.point(lambda v: 255 if v < 235 else 0)
    bbox = ink.getbbox()
    frac = lambda box: sum(1 for v in ink.crop(box).get_flattened_data() if v) / ((box[2] - box[0]) * (box[3] - box[1]))
    xs = line_positions(W, lambda x: frac((x, bbox[1], x + 1, bbox[3])))
    ys = line_positions(H, lambda y: frac((bbox[0], y, bbox[2], y + 1)))
    assert len(xs) == 12 and len(ys) == 12, (len(xs), len(ys))

    symbols = {}
    for r in range(11):
        for c in range(11):
            cw, ch = xs[c + 1] - xs[c], ys[r + 1] - ys[r]
            box = (int(xs[c] + cw * .12), int(ys[r] + ch * .12), int(xs[c + 1] - cw * .12), int(ys[r + 1] - ch * .12))
            found = dark.crop(box).getbbox()
            if not found:
                continue
            w, h = (found[2] - found[0]) / cw, (found[3] - found[1]) / ch
            if w > .68 and h > .68:
                kind = "black"
            elif h < .15 and w > .4:
                kind = "-"
            elif h < .09 and w > .12:
                kind = "short-"
            elif w < .15 and h > .4:
                kind = "|"
            elif w < .15 and h > .12:
                kind = "comma"
            elif w < .15 and h < .15:
                kind = "dot" if w > .08 else "small-dot"
            else:
                kind = "digit"
            symbols[(r, c)] = (kind, round(w, 3), round(h, 3))

    walls = set()
    def thick(x0, y0, x1, y1):
        return sum(1 for v in dark.crop((int(x0), int(y0), int(x1) + 1, int(y1) + 1)).get_flattened_data() if v)
    for r in range(11):
        for c in range(1, 11):
            mid = (ys[r] + ys[r + 1]) / 2
            if thick(xs[c] - 6, mid, xs[c] + 6, mid) >= 4:
                walls.add(("v", r, c))
    for r in range(1, 11):
        for c in range(11):
            mid = (xs[c] + xs[c + 1]) / 2
            if thick(mid, ys[r] - 6, mid, ys[r] + 6) >= 4:
                walls.add(("h", r, c))
    return symbols, walls


out = {}
for i in range(4):
    n, walls, numbers, arrows, grey = vector_page(doc[i])
    out[f"page{i + 1}"] = {
        "size": n,
        "walls": sorted(walls),
        "numbers": [[r, c, v] for (r, c), v in sorted(numbers.items())],
        "arrows": [[r, c, "".join(sorted(v))] for (r, c), v in sorted(arrows.items())],
        "grey": [[r, c, v] for (r, c), v in sorted(grey.items())],
    }
out["page1"]["regions"] = regions(out["page1"]["size"], {tuple(w) for w in out["page1"]["walls"]})

symbols, walls = raster_page()
# digits are read by eye from the image; the assert ties them to the detected cells
digits = {(0, 4): 7, (0, 10): 8, (1, 9): 1, (4, 5): 9, (5, 0): 21, (6, 5): 7, (9, 1): 3, (10, 0): 20}
assert {k for k, v in symbols.items() if v[0] == "digit"} == set(digits), sorted(k for k, v in symbols.items() if v[0] == "digit")
out["page5"] = {
    "size": 11,
    "walls": sorted(walls),
    "symbols": [[r, c, str(digits.get((r, c), v[0]))] for (r, c), v in sorted(symbols.items())],
}

with open("grids.json", "w") as f:
    json.dump(out, f)

for name, g in out.items():
    print(name, g["size"], {k: len(v) for k, v in g.items() if k not in ("size", "regions")})
ids = [x for row in out["page1"]["regions"] for x in row]
print("page1 regions:", max(ids) + 1, "sizes:", sorted(ids.count(i) for i in set(ids)))
