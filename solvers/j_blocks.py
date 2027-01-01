"""Pinwheel arithmetic: can each block be filled by its own numbers (a partition-first chain)?"""
import json
G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
for name, rs, cs in (("top-left", range(0, 6), range(0, 5)), ("top-right", range(0, 5), range(5, 11)),
                     ("bottom-right", range(5, 11), range(6, 11)), ("bottom-left", range(6, 11), range(0, 6))):
    cells = [(r, c) for r in rs for c in cs]
    nums = [int(S[g]) for g in cells if S.get(g, "").isdigit()]
    black = sum(S.get(g) == "black" for g in cells)
    print(f"{name}: {len(cells)} cells, {black} black, numbers {nums} sum {sum(nums)}, left over {len(cells)-black-sum(nums)}")
