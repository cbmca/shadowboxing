"""3x3 around each number, and each number's row/column marks as strings."""
import json
S={(r,c):s for r,c,s in json.load(open("grids.json"))["page5"]["symbols"]}
show=lambda g:{"black":"#","dot":".","small-dot":"_","short-":"~","comma":",",None:" "}.get(S.get(g),S.get(g))
for (r,c),s in sorted(S.items()):
    if s.isdigit():
        box=["".join(show((y,x)).ljust(2) if 0<=y<11 and 0<=x<11 else "X " for x in (c-1,c,c+1)) for y in (r-1,r,r+1)]
        print(f"{s:>2} at ({r+1},{c+1}):",box)
