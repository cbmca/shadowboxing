"""Build solvers.xlsx: every leaderboard entry, and a ranking by name."""
import json, re, time, unicodedata, urllib.request, collections
from openpyxl import Workbook
from openpyxl.styles import Font

BASE = "https://www.janestreet.com"
def get(path):
    for _ in range(3):
        try:
            with urllib.request.urlopen(BASE + path, timeout=30) as r:
                return r.read().decode()
        except Exception:
            time.sleep(2)

paths = []
for n in range(1, 17):
    page = get("/puzzles/archive/" + ("index.html" if n == 1 else f"page{n}/index.html")) or ""
    paths += [p for p in re.findall(r'class="solution-link" href="([^"]+)"', page) if p not in paths]
paths.append("/puzzles/current-puzzle")

entries, failed = [], []
for path in paths:
    page = get(path.rstrip("/") + "/")
    d = page and re.search(r'data-directory="([^"]+)"', page)
    raw = d and get(f"/puzzles/{d[1]}-leaderboard.json")
    if not raw:
        failed.append(path); continue
    for name in json.loads(raw)["leaders"]:
        entries.append((d[1][:7], d[1][11:], str(name).strip()))
    time.sleep(0.3)

def key(name):
    """Same person if the names match once a school or year in brackets and letter case are ignored."""
    n = unicodedata.normalize("NFKC", name)
    n = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]\s*$", "", n)
    return " ".join(n.casefold().split())

people = collections.defaultdict(list)
for month, puzzle, name in entries:
    if key(name):
        people[key(name)].append((month, puzzle, name))
ranked = sorted(people.items(), key=lambda kv: (-len({p for _, p, _ in kv[1]}), kv[0]))

wb = Workbook()
top = wb.active; top.title = "Ranking"
top.append(["Rank", "Name (latest form)", "Puzzles", "First", "Last", "Other spellings", "Single word or initials?",
            "At Jane Street? (you fill in)", "Start date YYYY-MM (you fill in)", "Puzzles before start", "Puzzles since start", "Notes", "match key"])
for i, (k, rows) in enumerate(ranked, 1):
    rows.sort()
    latest = rows[-1][2]
    n = i + 1
    before = f'=IF(I{n}="","",SUMPRODUCT((Entries!$D$2:$D${len(entries) + 1}=M{n})*(Entries!$A$2:$A${len(entries) + 1}<I{n})))'
    since = f'=IF(I{n}="","",C{n}-J{n})'
    weak = "yes" if " " not in k or re.fullmatch(r"(\w\.? ?){1,3}", k) else ""
    top.append([i, latest, len({p for _, p, _ in rows}), rows[0][0], rows[-1][0],
                "; ".join(sorted({r[2] for r in rows} - {latest})), weak, "", "", before, since, "", k])
log = wb.create_sheet("Entries")
log.append(["Month", "Puzzle", "Name as listed", "match key"])
for month, puzzle, name in sorted(entries):
    log.append([month, puzzle, name, key(name)])
for ws, widths in ((top, [7, 34, 9, 10, 10, 50, 12, 18, 20, 14, 14, 30, 26]), (log, [10, 38, 40, 28])):
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    for c in ws[1]:
        c.font = Font(bold=True)
    for i, w in enumerate(widths):
        ws.column_dimensions["ABCDEFGHIJKLM"[i]].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if c.column_letter not in "JK" and isinstance(c.value, str):
                c.data_type = "s"  # names are text, never formulas
for c in top["I"][1:]:
    c.number_format = "@"  # keep a typed YYYY-MM as text
wb.save("solvers.xlsx")

print(len(entries), "entries,", len(people), "distinct names, failed:", failed)
dist = collections.Counter(len({p for _, p, _ in v}) for v in people.values())
print("only once:", dist[1])
for i, (k, rows) in enumerate(ranked[:15], 1):
    print(i, rows[-1][2], len({p for _, p, _ in rows}), rows[0][0], rows[-1][0], " | ".join(sorted({r[2] for r in rows}))[:200])
first = collections.Counter(k.split()[0] for k in people if " " in k)
print("common first names:", first.most_common(10))

# monthly split for the chart: counts only, no names
seen, split = set(), collections.defaultdict(lambda: [0, 0])
for month, puzzle, name in sorted(entries):
    k = key(name) or name
    split[month][k in seen] += 1
    seen.add(k)
with open("first_timers.csv", "w") as f:
    f.write("month,first_time,returning\n" + "".join(f"{m},{a},{b}\n" for m, (a, b) in sorted(split.items())))
