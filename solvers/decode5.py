"""Page 5 as text: numbers as letters, commas/periods as punctuation, marks as Morse, per pinwheel block."""
import json
G = json.load(open("grids.json"))["page5"]
S = {(r, c): s for r, c, s in G["symbols"]}
letter = lambda s: chr(64 + int(s))
seq = [letter(s) if s.isdigit() else s for _, s in sorted(S.items()) if s.isdigit() or s in (",", "small-dot")]
print("numbers + punctuation in reading order:", "".join(seq).replace("small-dot", "."))

M = dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split(),
             "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
blocks = {"top-left": (0, 0, 6, 5), "top-right": (0, 5, 5, 6), "bottom-right": (5, 6, 6, 5), "bottom-left": (6, 0, 5, 6)}
for name, (r0, c0, h, w) in blocks.items():
    grid = [[S.get((r, c), " ") for c in range(c0, c0 + w)] for r in range(r0, r0 + h)]
    for turns in range(4):
        print(f"\n{name}, turned {turns * 90}°")
        for row in grid:
            show = "".join({"black": "#", "dot": ".", "small-dot": ".", "short-": "~", " ": "_"}.get(s, letter(s) if s.isdigit() else s) for s in row)
            out, code = "", ""
            for s in row + ["black"]:
                if s == "-": code += "-"
                elif s == "dot": code += "."
                elif s in ("|", "black") or s.isdigit() or s in (",", "small-dot"):
                    if code: out += M.get(code, "?")
                    code = ""
                    out += letter(s) if s.isdigit() else {",": ",", "small-dot": "."}.get(s, "")
            print(f"   {show:8} {out}")
        grid = [[{"-": "|", "|": "-"}.get(s, s) for s in row] for row in map(list, zip(*grid[::-1]))]
