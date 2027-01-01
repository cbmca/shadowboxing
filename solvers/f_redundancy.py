"""Clue redundancy: page 3 (every clue), pages 2 and 4, and the 2023 Choco Banana as a control."""
import sys
from multiprocessing import Pool
import explore3 as E

def c3(drop):
    E.NUM.clear(); E.NUM.update({k: v for k, v in FULL.items() if k not in drop})
    f, how = E.run("t", E.choco, nonrect=True, budget=300)
    return None if how == "timeout" else len(f) == 1
FULL = dict(E.NUM)

OLD = {0:{0:6,1:6,18:6,19:6},1:{0:6,9:8,10:12,19:6},2:{3:10,4:10,15:12,16:12},3:{3:10,6:10,7:10,12:11,13:11,16:4},
 4:{6:10,13:11},5:{1:15,9:3,10:4,18:3},6:{1:4,9:6,10:5,18:12},7:{6:9,13:8},8:{3:15,6:9,7:9,12:8,13:8,16:8},
 9:{3:1,4:9,15:1,16:7},10:{0:4,9:12,10:8,19:4},11:{0:4,1:4,18:4,19:4}}
OLDNUM = {(r, c): v for r, row in OLD.items() for c, v in row.items()}

def old(drop):
    E.N, R, C = 20, 12, 20
    E.CELLS = [(r, c) for r in range(R) for c in range(C)]
    ins = lambda r, c: 0 <= r < R and 0 <= c < C
    E.ins = ins
    E.nb = lambda g: [(g[0]+a, g[1]+b) for a, b in E.W if ins(g[0]+a, g[1]+b)]
    E.NUM.clear(); E.NUM.update({k: v for k, v in OLDNUM.items() if k not in drop})
    # the 2x2 rule in choco() loops over N-1 square; redo it for a rectangle
    def add(pool, x, cnf):
        class P(dict):
            def __missing__(s, k): return x.get(k) or pool.id(("off", k))
        E.choco(pool, P(x), cnf)
        for r in range(R, 19):
            for c in range(19):
                for k in [(r+1, c), (r, c), (r, c+1), (r+1, c+1)]:
                    if not ins(*k): cnf.append([-pool.id(("off", k))])
    f, how = E.run("t", add, nonrect=True, budget=300)
    return None if how == "timeout" else (len(f), [sorted(p) for p in f])

def p2(drop):
    import solve2 as S
    full = dict(S.NUMBERS)
    for k in drop: del S.NUMBERS[k]
    sols = set()
    for _, _, image in S.symmetries():
        for s in S.solve(image):
            sols.add(tuple(map(tuple, s)))
        if len(sols) > 1: break
    S.NUMBERS.clear(); S.NUMBERS.update(full)
    return len(sols) == 1

def p4(drop):
    import solve4 as S
    full = dict(S.NUMBERS)
    for k in drop: del S.NUMBERS[k]
    n = len(S.solve((4, 4, 5), 2))
    S.NUMBERS.clear(); S.NUMBERS.update(full)
    return n == 1

if __name__ == "__main__":
    which = sys.argv[1]
    if which == "old":
        base = old(set())
        print("2023 grid solutions (cap 2):", base[0])
        sol = {tuple(g) for g in base[1][0]}
        groups = list(E.comps(sol)) + list(E.comps(set(E.CELLS) - sol))
        multi = [sorted(g & set(OLDNUM)) for g in groups if len(g & set(OLDNUM)) > 1]
        print("groups:", len(groups), "clues:", len(OLDNUM), "groups with 2+ clues:", len(multi))
        keys = [k for m in multi for k in m]
        with Pool(6) as w: res = w.map(old, [{k} for k in keys])
        print("repeats removable one at a time:", sum(r is not None and r[0] == 1 for r in res), "of", len(keys), "| timeouts:", res.count(None))
        for n, i in (("first", 0), ("last", -1)):
            r = old({m[i] for m in multi}); print(f"drop the {n} clue of every repeated group:", None if r is None else r[0] == 1)
    else:
        fn, keys = {"p3": (c3, list(FULL)), "p2": (p2, None), "p4": (p4, None)}[which]
        if which == "p2":
            import solve2; keys = list(solve2.NUMBERS)
        if which == "p4":
            import solve4; keys = list(solve4.NUMBERS)
        with Pool(5) as w: res = w.map(fn, [{k} for k in keys])
        print(which, "clues removable one at a time:", res.count(True), "of", len(keys), "| timeouts:", res.count(None))
        print("  needed:", [(k[0]+1, k[1]+1) for k, r in zip(keys, res) if r is False])
