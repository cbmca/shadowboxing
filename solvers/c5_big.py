import sys, json
from concurrent.futures import ThreadPoolExecutor
from c5_metric import run
if __name__ == '__main__':
    limit = 250
    combos = [(m, d, False, h, s) for s in (9, 11) for m, d in ((None, False), (None, True), ("axis", True), ("extends", True)) for h in (False, True)]
    with ThreadPoolExecutor(6) as ex:
        for a, res in zip(combos, ex.map(lambda a: run(a, limit), combos)):
            print(a, "TIMEOUT/untested" if res is None else f"{len(res)} solutions (cap 2)", flush=True)
            if res: json.dump(res, open(f"c5_metric_big_{a[0]}_{int(a[1])}{int(a[3])}_{a[4]}.json", "w"))
