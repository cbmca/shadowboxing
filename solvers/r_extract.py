"""Methods seen in official Jane Street phrase extractions, applied to our grids.
Some Ones, Somewhere: fill cells with a repeating alphabet, or read coordinates as letter pairs.
Games Night: read what is missing. Controls are by eye: every string below is printed."""
import json
A = lambda i: "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i % 26]
G = json.load(open("grids.json"))
P5 = {(r, c): s for r, c, s in G["page5"]["symbols"]}

print("1. Page 5 filled with a repeating alphabet, read under each mark type")
for label, kinds in [("black", {"black"}), ("dots", {"dot"}), ("typed punct", {"comma", "short-", "small-dot"}),
                     ("-", {"-"}), ("|", {"|"}), ("numbers", None)]:
    cells = sorted(g for g, s in P5.items() if (s.isdigit() if kinds is None else s in kinds))
    print(f"   {label:12} rows: {''.join(A(r*11+c) for r, c in cells)}   columns: {''.join(A(c*11+r) for r, c in sorted(cells, key=lambda g: (g[1], g[0])))}")
empty = [(r, c) for r in range(11) for c in range(11) if (r, c) not in P5]
nums = [int(s) for _, s in sorted(P5.items()) if s.isdigit()]
print("   nth empty cell's alphabet letter for each number:", "".join(A(empty[n-1][0]*11 + empty[n-1][1]) for n in nums))

print("\n2. Coordinates of the 'ones' (number 1 or single-cell piece) as letter pairs")
for p in (2, 3, 5):
    ones = [(r, c) for r, c, v in G["page%d" % p].get("numbers", [])if v == 1] or [g for g, s in P5.items() if p == 5 and s == "1"]
    print(f"   page {p}:", [A(r) + A(c) for r, c in ones])

print("\n3. What is missing from page 5's numbers 1-21?", [n for n in range(1, 22) if n not in nums])
print("   letters present:", "".join(sorted(A(n-1) for n in set(nums))))
