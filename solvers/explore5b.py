"""Quick elimination tests for page 5 rule ideas."""
import json
G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
walls = {tuple(w) for w in G["walls"]}
N = 11
nums = {k: int(v) for k, v in S.items() if v.isdigit()}
black = [k for k, v in S.items() if v == "black"]
print("black squares:", black)

def sight(g, stop_black, stop_wall, stop_mark):
    """Most cells a number could see along its row and column, not counting itself."""
    total = 0
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        r, c = g
        while True:
            y, x = r + dr, c + dc
            wall = ("h", max(r, y), c) if dr else ("v", r, max(c, x))
            if not (0 <= y < N and 0 <= x < N) or (stop_wall and wall in walls) \
               or (stop_black and S.get((y, x)) == "black") or (stop_mark and (y, x) in S):
                break
            total += 1
            r, c = y, x
    return total

print("\n1. Numbers as sight counts: is each number even reachable? (+self allowed)")
for stops in [(0,0,0),(1,0,0),(0,1,0),(1,1,0),(0,0,1)]:
    short = [(k, v, sight(k, *stops)) for k, v in nums.items() if v > sight(k, *stops) + 1]
    print(f"   blocked by black={stops[0]} thick lines={stops[1]} marks={stops[2]}: ",
          "all reachable" if not short else f"impossible for {[(v, 'max', m + 1) for _, v, m in short]}")

free = [(r, c) for r in range(N) for c in range(N) if S.get((r, c)) != "black"]
even = sum((r + c) % 2 == 0 for r, c in free)
print(f"\n2. One loop through every non-black cell: needs equal colours, has {even} vs {len(free) - even}")

print("\n3. Numbers as counts of marks already on the page (row+column):")
for g, v in sorted(nums.items()):
    line = [S[h] for h in S if h != g and (h[0] == g[0] or h[1] == g[1])]
    print(f"   {v:>2} at row {g[0]+1}, col {g[1]+1}: {len(line)} marks "
          f"(-:{line.count('-')} |:{line.count('|')} dot:{line.count('dot')} black:{line.count('black')})")

print("\n4. Do the marks repeat between the four blocks? (quarter turn about the centre, - and | swapping)")
turn = lambda r, c: (c, N - 1 - r)
swap = {"-": "|", "|": "-"}
for label, kinds in (("lines only", {"-", "|"}), ("dots only", {"dot"}), ("black only", {"black"})):
    have = {k: v for k, v in S.items() if v in kinds}
    match = sum(S.get(turn(*k)) == swap.get(v, v) for k, v in have.items())
    print(f"   {label}: {match} of {len(have)} land on their turned partner")
