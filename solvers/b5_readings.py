"""Fork B: letter/Morse/braille/overlay readings of page 5, each scored against random controls."""
import itertools, json, random
G = json.load(open("grids.json"))
S = {(r, c): s for r, c, s in G["page5"]["symbols"]}
N = 11
random.seed(1)
WORDS = {w.strip().upper() for w in open("/usr/share/dict/words") if 4 <= len(w.strip()) <= 12 and w.islower()}
def score(t):
    """Fraction of characters covered by dictionary words of 4+ letters."""
    n = len(t); best = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        best[i] = max([best[i + 1]] + [j - i + best[j] for j in range(i + 4, min(n, i + 12) + 1) if t[i:j] in WORDS])
    return best[0] / n if n else 0

M = dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(), "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
rows = [[(r, c) for c in range(N)] for r in range(N)]
cols = [list(x) for x in zip(*rows)]
def spiral():
    g, out = [row[:] for row in rows], []
    while g:
        out += g.pop(0); g = [list(x) for x in zip(*g)][::-1]
    return out
orders = {"rows": rows, "cols": cols, "rows reversed": [r[::-1] for r in rows], "cols upward": [c[::-1] for c in cols],
          "spiral": [spiral()], "spiral inward-out": [spiral()[::-1]]}

# 1. Morse: every assignment of the three repeated marks to dot / dash / letter break
def morse(lines, role, sym, breaks_at_line=True):
    out, code, bad, tot = "", "", 0, 0
    for line in lines:
        for g in line + [None]:
            s = sym.get(g) if g else ("END" if breaks_at_line else "SKIP")
            x = role.get(s, "" if s in (None, "SKIP") else "/")
            if x in ".-" and x: code += x
            elif x == "/" and code:
                tot += 1; bad += code not in M; out += M.get(code, ""); code = ""
    return out, bad / max(tot, 1)
res = []
for perm in itertools.product([".", "-", "/"], repeat=3):
    if "." not in perm or "-" not in perm: continue
    role = dict(zip(["-", "|", "dot"], perm))
    for name, lines in orders.items():
        for brk in (True, False):
            t, bad = morse(lines, role, S, brk)
            res.append((score(t), -bad, len(t), name, perm, brk, t))
ctrl = []
keys = [(r, c) for r in range(N) for c in range(N)]
for _ in range(1000):
    sym = dict(zip(random.sample(keys, len(S)), S.values()))
    role = {"-": "-", "|": "/", "dot": "."}
    ctrl.append(score(morse(rows, role, sym)[0]))
ctrl.sort()
print("MORSE: %d readings; best word cover:" % len(res))
for x in sorted(res, reverse=True)[:4]: print("  %.2f  bad=%.2f %s %s linebreak=%s %s" % (x[0], -x[1], x[3], x[4], x[5], x[6]))
print("  random-grid control 95th / 99.9th pct: %.2f / %.2f" % (ctrl[950], ctrl[999]))

# 2. Braille on page 5 (mark present = raised), every offset, both cell shapes
BR = dict(zip("1 12 14 145 15 124 1245 125 24 245 13 123 134 1345 135 1234 12345 1235 234 2345 136 1236 2456 1346 13456 1356".split(), "abcdefghijklmnopqrstuvwxyz"))
for label, kinds in (("any mark", None), ("lines", {"-", "|"}), ("horizontal", {"-"}), ("vertical", {"|"})):
    on = {k for k, v in S.items() if kinds is None or v in kinds}
    best = (0, "")
    for dr in range(3):
        for dc in range(2):
            t = ""
            for r in range(dr, N - 2, 3):
                for c in range(dc, N - 1, 2):
                    d = "".join(str(i + 1) for i, (y, x) in enumerate([(0,0),(1,0),(2,0),(0,1),(1,1),(2,1)]) if (r+y, c+x) in on)
                    t += BR.get(d, ".") if d else " "
            frac = sum(ch.isalpha() for ch in t) / max(1, sum(ch != " " for ch in t))
            best = max(best, (frac, t))
    print("BRAILLE %-10s best letter fraction %.2f: %s" % (label, best[0], best[1]))

# 3. Numbers on pages 2/3/4 as letters, picked out by page 5's mark positions (all offsets)
picks = {"all marks": set(S), "dots+punct": {k for k, v in S.items() if v in ("dot", "comma", "short-", "small-dot")},
         "black": {k for k, v in S.items() if v == "black"}, "horizontal": {k for k, v in S.items() if v == "-"},
         "vertical": {k for k, v in S.items() if v == "|"}, "number cells": {k for k, v in S.items() if v.isdigit()},
         "empty": set(keys) - set(S)}
over = []
for page in ("page2", "page3", "page4"):
    nums = {(r, c): v for r, c, v in G[page]["numbers"]}
    n = G[page]["size"]
    for dr in range(n - N + 1):
        for dc in range(n - N + 1):
            for name, p in picks.items():
                t = "".join(chr(64 + nums[r+dr, c+dc]) for r, c in sorted(p) if nums.get((r+dr, c+dc), 99) <= 26)
                if len(t) >= 6: over.append((score(t), len(t), page, name, (dr, dc), t))
print("OVERLAY on number grids: %d readings; best:" % len(over))
for x in sorted(over, reverse=True)[:4]: print("  %.2f %s %s %s %s" % (x[0], x[2], x[3], x[4], x[5]))
for page in ("page2", "page3", "page4"):
    t = "".join(chr(64 + v) for r, c, v in sorted(G[page]["numbers"]) if v <= 26)
    print("  %s numbers alone as letters: %s" % (page, t))

# 4. Page 5 numbers as indexes into the card text / as shifts
cards = ("time marches on; to finish out the year, here's a bumper crop of extra puzzle...",
         "here's a mix of old ideas and new ones; when combined they reveal a short phrase.")
idx = [7, 8, 1, 9, 21, 7, 3, 20]
for text in cards + (" ".join(cards),):
    letters = [ch for ch in text if ch.isalpha()]; words = text.split()
    print("CARD letters:", "".join(letters[i-1] for i in idx), "| words:", " ".join(words[i-1] if i <= len(words) else "?" for i in idx))
print("CAESAR GHAIUGCT:", " ".join("".join(chr((ord(c) - 65 + k) % 26 + 65) for c in "GHAIUGCT") for k in range(1, 26)))
