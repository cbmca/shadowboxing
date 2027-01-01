"""Rerun the cuts-allowed box fold for 30 minutes, beside two random controls."""
import contextlib, io, random
from multiprocessing import Pool
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("g_box.py").read().split('print("\\n1.')[0])

random.seed(2)
controls = []
while len(controls) < 2:
    cells = set(CELLS) - set(random.sample(CELLS, 9))
    if len(list(parts(cells))) == 1:
        controls.append(cells)

def job(item):
    name, cells = item
    return name, wrap(cells, True, 1800)

if __name__ == "__main__":
    with Pool(3) as p:
        for name, result in p.imap_unordered(job, [("page5", KEEP), ("control1", controls[0]), ("control2", controls[1])]):
            print(name, result, flush=True)
