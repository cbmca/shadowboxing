"""Redraw each grid from grids.json next to the original PDF page, into review.html."""
import json
import fitz
from PIL import Image, ImageDraw, ImageFont

CELL, PAD = 48, 34
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
big, small = ImageFont.truetype(FONT, 24), ImageFont.truetype(FONT, 14)
data = json.load(open("grids.json"))
doc = fitz.open("dec-2026.pdf")


def draw(g):
    n = g["size"]
    side = n * CELL + PAD * 2
    img = Image.new("RGB", (side, side), "white")
    d = ImageDraw.Draw(img)
    xy = lambda r, c: (PAD + c * CELL, PAD + r * CELL)
    mid = lambda r, c: (PAD + c * CELL + CELL / 2, PAD + r * CELL + CELL / 2)

    for r, c, kind in g.get("grey", []):
        x, y = mid(r, c)
        (d.ellipse if kind == "circle" else d.rectangle)([x - 17, y - 17, x + 17, y + 17], fill=(200, 200, 200))
    for i in range(n + 1):
        width = 4 if i in (0, n) else 1
        d.line([xy(0, i), xy(n, i)], fill="black", width=width)
        d.line([xy(i, 0), xy(i, n)], fill="black", width=width)
        if i < n:
            d.text((PAD + i * CELL + CELL / 2, PAD / 2), str(i + 1), font=small, fill=(200, 0, 0), anchor="mm")
            d.text((PAD / 2, PAD + i * CELL + CELL / 2), str(i + 1), font=small, fill=(200, 0, 0), anchor="mm")
    for axis, r, c in g["walls"]:
        d.line([xy(r, c), xy(r + 1, c) if axis == "v" else xy(r, c + 1)], fill="black", width=5)
    for r, c, v in g.get("numbers", []):
        d.text(mid(r, c), str(v), font=big, fill="black", anchor="mm")
    for r, c, dirs in g.get("arrows", []):
        x, y = mid(r, c)
        for way in dirs:
            dx, dy = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}[way]
            tip = (x + dx * 19, y + dy * 19)
            d.line([(x, y), tip], fill="black", width=3)
            d.polygon([tip, (tip[0] - dx * 8 + dy * 5, tip[1] - dy * 8 + dx * 5),
                       (tip[0] - dx * 8 - dy * 5, tip[1] - dy * 8 - dx * 5)], fill="black")
    for r, c, s in g.get("symbols", []):
        x, y = mid(r, c)
        if s == "black":
            d.rectangle([x - 17, y - 17, x + 17, y + 17], fill="black")
        elif s in ("-", "short-"):
            half = 15 if s == "-" else 5
            d.line([(x - half, y), (x + half, y)], fill="black", width=4)
        elif s == "|":
            d.line([(x, y - 15), (x, y + 15)], fill="black", width=4)
        elif s in ("dot", "small-dot"):
            rad = 3 if s == "dot" else 2
            d.ellipse([x - rad, y - rad + (10 if s == "small-dot" else 0), x + rad, y + rad + (10 if s == "small-dot" else 0)], fill="black")
        elif s == "comma":
            d.text((x, y), ",", font=big, fill="black", anchor="mm")
        else:
            d.text((x, y), s, font=big, fill="black", anchor="mm")
    return img


def original(page):
    rects = [dr["rect"] for dr in page.get_drawings()] or [fitz.Rect(page.get_image_info()[0]["bbox"])]
    clip = fitz.Rect(min(r.x0 for r in rects), min(r.y0 for r in rects), max(r.x1 for r in rects), max(r.y1 for r in rects))
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=clip)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    box = img.convert("L").point(lambda v: 255 if v < 235 else 0).getbbox()
    return img.crop(box)


html = ["<!doctype html><meta charset=utf-8><title>Shadowboxing grid check</title>",
        "<style>body{font-family:system-ui;margin:24px;background:#eee}div{display:flex;gap:24px}"
        "figure{margin:0;flex:1}img{width:100%;background:white}</style>",
        "<h1>Shadowboxing: original (left) vs. redrawn from code (right)</h1>"]
for i in range(5):
    name = f"page{i + 1}"
    mine, theirs = draw(data[name]), original(doc[i])
    theirs = theirs.resize((mine.width - 2 * PAD,) * 2)
    framed = Image.new("RGB", mine.size, "white")
    framed.paste(theirs, (PAD, PAD))
    framed.save(f"original_{name}.png")
    mine.save(f"code_{name}.png")
    pair = Image.new("RGB", (mine.width * 2 + 20, mine.height), (120, 120, 120))
    pair.paste(framed, (0, 0))
    pair.paste(mine, (mine.width + 20, 0))
    pair.save(f"check_{name}.png")
    n = data[name]["size"]
    html.append(f"<h2>Page {i + 1} ({n}×{n})</h2><div><figure><img src=original_{name}.png></figure>"
                f"<figure><img src=code_{name}.png></figure></div>")
open("review.html", "w").write("\n".join(html))
