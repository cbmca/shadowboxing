"""Is one number to blame? Drop each number in turn and count variants that then have a solution."""
import itertools
from j_chain import *
for clue in [f"{k}:{c}" for k in ("size", "sum+self", "sum", "prod") for c in ("open-num", "shaded-num")]:
    out = {}
    for g in NUMS:
        nums = {k: v for k, v in NUMS.items() if k != g}
        n = to = 0
        for dots, sw, cw, cross, bb in itertools.product(["free", "open"], [False, True], [False, True], [True], [False, True]):
            if clue.startswith("size") and not bb: continue
            f, st = solve(MARKS, nums, clue, dots, sw, cw, cross, bb, limit=1, budget=30)
            if f:
                assert check(f[0], MARKS, nums, clue, bb, cw); n += 1
            to += st == "timeout"
        if n or to: out[f"drop {NUMS[g]} at {g}"] = (n, to)
    print(clue, out or "nothing even with any one number dropped")
