"""Page 1: every rotation centre and every count, static encoding."""
import time, sys
from multiprocessing import Pool
from e_common import *

g1 = G["page1"]; N = g1["size"]
CELLS = [(r, c) for r in range(N) for c in range(N)]
# rebuild the regions from the walls myself
walls = {tuple(w) for w in g1["walls"]}
def open_between(a, b):
    if a[0] == b[0]:
        return ("v", a[0], max(a[1], b[1])) not in walls
    return ("h", max(a[0], b[0]), a[1]) not in walls
left, REG = set(CELLS), []
while left:
    st = [min(left)]; left.remove(st[0]); grp = [st[0]]
    while st:
        x = st.pop()
        for y in adj(x, N):
            if y in left and open_between(x, y):
                left.remove(y); st.append(y); grp.append(y)
    REG.append(grp)

def turn(cell, A, B):
    """(A,B) = twice the centre. 90 degrees: (dr,dc) -> (-dc,dr) on doubled coords."""
    dr, dc = 2*cell[0]-A, 2*cell[1]-B
    return ((A-dc)//2, (B+dr)//2)

def inside(h):
    return 0 <= h[0] < N and 0 <= h[1] < N

def build(A, B, k, connect):
    f = Cnf(); x = {g: f.v("x", g) for g in CELLS}
    for g in CELLS:
        h = turn(g, A, B)
        if inside(h):
            f.add(-x[g], x[h]); f.add(x[g], -x[h]) if inside(turn(h, A, B)) else None
        else:
            f.add(-x[g])
    for reg in REG:
        f.card("equals", [x[g] for g in reg], k)
    if connect:
        # root = first shaded cell of region 0
        root, before = {}, []
        for g in sorted(REG[0]):
            z = f.v("root", g); root[g] = z
            f.add(-z, x[g])
            for y in before: f.add(-z, -y)
            before.append(x[g])
        supported(f, "p1", x, root, CELLS, N, 9)
    return f, x

def job(args):
    A, B, k = args
    f, x = build(A, B, k, False)
    with Solver("cd153", bootstrap_with=f.cl) as s:
        if not s.solve():
            return args, "infeasible-without-connectivity", []
    f, x = build(A, B, k, True)
    sols = []
    with Solver("cd153", bootstrap_with=f.cl) as s:
        while len(sols) < 3 and s.solve():
            m = set(s.get_model())
            on = sorted(g for g in CELLS if x[g] in m)
            sols.append(on)
            s.add_clause([-x[g] if x[g] in m else x[g] for g in CELLS])
    return args, "done", sols

if __name__ == "__main__":
    print("regions", len(REG), "smallest", min(map(len, REG)), flush=True)
    jobs = [(A, B, k) for A in range(2*N-1) for B in range(2*N-1) if (A-B) % 2 == 0
            for k in range(1, min(map(len, REG))+1)]
    print(len(jobs), "centre/count cases", flush=True)
    found, quick, full = [], 0, 0
    with Pool(5) as p:
        for i, (a, how, sols) in enumerate(p.imap_unordered(job, jobs)):
            quick += how != "done"; full += how == "done"
            if how == "done":
                print("case", a, "needed connectivity check; solutions:", len(sols), f"[{i+1}/{len(jobs)}]", flush=True)
            if sols: found.append((a, sols))
    print("infeasible before connectivity:", quick, "full checks:", full)
    print("cases with solutions:", [(a, len(s)) for a, s in found])
    import json
    mine = [tuple(g) for g in json.load(open("solution1.json"))[0]["solutions"][0]]
    ok = len(found) == 1 and len(found[0][1]) == 1 and found[0][1][0] == sorted(mine)
    on = set(mine)
    print("valid:", len(list(components(on, N))) == 1 and all(sum(g in on for g in r) == 6 for r in REG)
          and {turn(g, 16, 16) for g in on} == on, "unique & equals stored:", ok)
