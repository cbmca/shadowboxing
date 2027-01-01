import random, a5_hooks as h
real = dict(h.S)
# 1. arms: marks generated from a random hook partition must be accepted
random.seed(1); r0 = c0 = 0; r1 = c1 = 10; arm = {}
while r0 <= r1:
    row = random.choice([r0, r1]); col = random.choice([c0, c1])
    for c in range(c0, c1 + 1): arm[row, c] = "-"
    for r in range(r0, r1 + 1):
        if r != row: arm[r, col] = "|"
    r0, r1 = (r0 + 1, r1) if row == r0 else (r0, r1 - 1)
    c0, c1 = (c0 + 1, c1) if col == c0 else (c0, c1 - 1)
h.S.clear(); h.S.update({g: s for g, s in arm.items() if random.random() < .3 and s == "|" or random.random() < .3})
for g, s in list(h.S.items()):
    if s != arm[g]: del h.S[g]
print("synthetic marks", len(h.S), "->", h.mark_test("loose"))
# 2. sum clues: with no clues at all, an 11x11 hooks fill must exist
h.S.clear(); h.NUMS.clear()
print("no clues, fills found:", h.sum_test("number cells only", False, limit=1))
# 3. how few real marks already contradict hooks
h.S.update({g: s for g, s in real.items() if s in "-|"})
for g in sorted(h.S):
    s = h.S.pop(g)
    if h.mark_test("loose"): h.S[g] = s
print("minimal contradicting marks:", sorted((r + 1, c + 1, s) for (r, c), s in h.S.items()))
