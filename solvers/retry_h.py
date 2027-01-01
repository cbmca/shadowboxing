"""Rerun the hybrid variants that hit their 20 s limit, with 30 minutes each."""
import json
from multiprocessing import Pool
from h_choco import run, check

def retry(r):
    found, how = run(r["v"], 2, 1800)
    for f in found: check(r["v"], f)
    return r["v"], len(found), how

if __name__ == "__main__":
    late = [r for r in json.load(open("h_choco.json")) if r["how"] == "timeout"]
    print(len(late), "to retry", flush=True)
    with Pool(3) as p:
        for v, n, how in p.imap_unordered(retry, late):
            print(v, "->", n, "solutions,", how, flush=True)
