"""Are page 3's repeated numbers needed? Remove one of each pair and see if the answer stays unique."""
import random
import explore3 as E

full = dict(E.NUM)
solution = set(E.run("full", E.choco, nonrect=True)[0][0])
groups = list(E.comps(solution)) + list(E.comps(set(E.CELLS) - solution))
pairs = [sorted(g & set(full)) for g in groups if len(g & set(full)) == 2]
print("pairs (value, two cells as row,col):")
for a, b in pairs:
    print(f"   {full[a]:>2}: ({a[0]+1},{a[1]+1}) ({b[0]+1},{b[1]+1})")

def unique(removed):
    E.NUM.clear()
    E.NUM.update({k: v for k, v in full.items() if k not in removed})
    found, how = E.run("t", E.choco, nonrect=True)
    return "timeout" if how == "timeout" else len(found) == 1

print("\nremove one number from a single pair:")
for a, b in pairs:
    print(f"   pair of {full[a]}: without first -> still unique: {unique({a})}; without second -> still unique: {unique({b})}")
random.seed(0)
picks = [{p[0] for p in pairs}, {p[1] for p in pairs}] + [{random.choice(p) for p in pairs} for _ in range(8)]
print("\nremove one from all 8 pairs at once:", [unique(p) for p in picks])
