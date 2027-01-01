"""Shared pieces for the independent checks: static (non-lazy) connectivity via depth numbers."""
import json
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

G = json.load(open("grids.json"))

class Cnf:
    def __init__(s):
        s.pool, s.cl = IDPool(), []
    def v(s, *k):
        return s.pool.id(k)
    def add(s, *c):
        s.cl.append(list(c))
    def card(s, kind, lits, k):
        f = getattr(CardEnc, kind)(lits, k, vpool=s.pool, encoding=EncType.seqcounter)
        s.cl += f.clauses

def adj(g, n):
    r, c = g
    return [(a, b) for a, b in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)) if 0 <= a < n and 0 <= b < n]

def greater(f, cond, a, b, name):
    """cond -> a > b, a and b little-endian bit vectors."""
    prev = None                      # prev <-> a>b on lower bits (false for no bits)
    for i, (x, y) in enumerate(zip(a, b)):
        g = f.v("gt", name, i)       # g -> a[..i] > b[..i]
        p = [] if prev is None else [prev]
        f.add(-g, x, *p)             # x=0 needs y=0 and prev
        f.add(-g, -y, *p)            # y=1 needs x=1 and prev
        f.add(-g, x, -y)
        prev = g
    f.add(-cond, prev)

def supported(f, tag, member, root, cells, n, bits, link=None):
    """Every member except the root has a member neighbour (joined by link) of smaller depth,
    so all members are connected to the root. root[g] is a literal (or missing)."""
    depth = {g: [f.v("d", tag, g, i) for i in range(bits)] for g in cells}
    for g in cells:
        choices = [root[g]] if g in root else []
        for h in adj(g, n):
            if h not in member:
                continue
            p = f.v("par", tag, g, h)
            choices.append(p)
            f.add(-p, member[h])
            if link:
                f.add(-p, link(g, h))
            greater(f, p, depth[g], depth[h], (tag, g, h))
        f.add(-member[g], *choices)

def components(cells, n):
    left = set(cells)
    while left:
        st = [left.pop()]; grp = set(st)
        while st:
            for h in adj(st.pop(), n):
                if h in left:
                    left.remove(h); grp.add(h); st.append(h)
        yield grp
