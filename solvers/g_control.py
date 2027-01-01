import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    src = open("g_box.py").read().split('print("\\n1.')[0]
    exec(src)
import json
kept = [tuple(c) for c in json.load(open("solution4.json"))[0]["kept"]]
print("positive control, page 4 shape, joins kept:", wrap(kept, False, 60))
print("positive control, page 4 shape, cuts allowed:", wrap(kept, True, 60))
