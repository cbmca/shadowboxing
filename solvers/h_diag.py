import json
from h_hybrid import *
base = dict(num="sum", lines="free", punct="free", black="free", orient=False, sym=0, blocks=False, conn=False)
for mode in ("sum", "sum+self", "prod"):
    v = dict(base, num=mode)
    core = dict(NUM)
    for g in list(core):
        trial = {k: a for k, a in core.items() if k != g}
        if not solve(v, trial, 30, 1)[0]:
            core = trial
    print(mode, "minimal contradicting clues (row,col:value):", {(r+1, c+1): a for (r, c), a in core.items()})
res = json.load(open("h_results.json"))
print("variants in results:", len(res))
for a in res:
    if a["n"]:
        print({k: x for k, x in a["v"].items()}, a["n"], a["how"])
