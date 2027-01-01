from c5_metric import run
if __name__ == "__main__":
    res = run(("extends", True, False, False, 11), 3600)
    print("TIMEOUT/untested" if res is None else f"{len(res)} solutions (cap 2)")
