"""Draw why plain grouping fails, then filter the looser grouping rules with rules from the solved pages."""
import threading, time
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from pysat.solvers import Cadical153
import k_regions as K

def picture():
    img = Image.open("code_page5.png").convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 17)
    colours = [(231,76,60), (52,152,219), (46,204,113), (241,196,15), (155,89,182), (230,126,34), (26,188,156), (236,64,122)]
    pieces = sorted(K.comps(K.FREE, K.graph("orth", False)), key=len, reverse=True)
    for i, p in enumerate(pieces):
        for r, c in p:
            d.rectangle([34 + c*48 + 2, 34 + r*48 + 2, 34 + c*48 + 46, 34 + r*48 + 46], fill=colours[i % 8] + (90,))
        r, c = min(p)
        d.text((34 + c*48 + 4, 34 + r*48 + 2), str(len(p)), font=font, fill=(120, 0, 0, 255))
    img.save("p_pieces.png")
    print("pieces of blank+number cells (size: numbers inside):")
    print("  ", "; ".join(f"{len(p)}: {[K.NUM[g] for g in p if g in K.NUM] or '-'}" for p in pieces))

def symmetric(cells):
    norm = lambda s: frozenset((r - min(a for a, _ in s), c - min(b for _, b in s)) for r, c in s)
    base = norm(cells)
    maps = [lambda r,c: (-r,-c), lambda r,c: (c,-r), lambda r,c: (r,-c), lambda r,c: (-r,c), lambda r,c: (c,r), lambda r,c: (-c,-r)]
    return any(norm([f(r, c) for r, c in cells]) == base for f in maps)

def job(args):
    adj, walls, budget = args
    found, tried = [], [0]
    class Filtered(Cadical153):
        def solve_limited(self, **kw):
            start = time.time()
            while True:
                ok = super().solve_limited(**kw)
                if not ok: return ok
                model = set(self.get_model())
                bad = False
                pool = holder["p"]
                groups = {}
                for key, v in pool.obj2id.items():
                    if key[0] == "x" and v in model: groups.setdefault(key[1], []).append((key[2], v))
                for cells in groups.values():
                    if not symmetric([g for g, _ in cells]):
                        self.add_clause([-v for _, v in cells]); bad = True  # size is fixed, so this bans exactly this group
                tried[0] += 1
                if not bad: return True
                if time.time() - start > budget: return None
    holder, real_pool = {}, K.IDPool
    K.IDPool = lambda: holder.setdefault("p", real_pool())
    K.Cadical153 = Filtered
    how, sols = K.solve(adj, walls, "none", budget, 2)
    for s in sols: K.check(adj, walls, s)
    return adj, walls, how, len(sols), tried[0], [[[g[0], g[1], i] for g, i in s.items()] for s in sols]

if __name__ == "__main__":
    picture()
    jobs = [(a, w, 600) for a in ("diag", "bridge", "bridge+dots", "bridge-cross", "knight") for w in (False, True)]
    import json
    out = []
    print("\ngroups must also be symmetric (pages 1 and 2):", flush=True)
    with Pool(8) as p:
        for adj, walls, how, n, tried, sols in p.imap_unordered(job, jobs):
            out.append([adj, walls, how, n, sols]); json.dump(out, open("p_groups.json", "w"))
            print(f"   {adj:13} thick lines={walls!s:5}: {how}, {n} solutions", flush=True)
