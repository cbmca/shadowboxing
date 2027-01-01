import json
from concurrent.futures import ThreadPoolExecutor
from c5_metric import run
if __name__ == '__main__':
    combos = [(m, d, w, False, s) for s in (9, 11) for m in ("extends", "through", "longer", "extends-only", "has-mirror", "axis-swapped") for d in (False, True) for w in (False, True)]
    with ThreadPoolExecutor(7) as ex:
        for a, res in zip(combos, ex.map(lambda a: run(a, 100), combos)):
            print(a, "TIMEOUT/untested" if res is None else f"{len(res)} solutions (cap 2)", flush=True)
            if res: json.dump(res, open(f"c5_metric_more_{a[0]}_{int(a[1])}{int(a[2])}_{a[4]}.json", "w"))
