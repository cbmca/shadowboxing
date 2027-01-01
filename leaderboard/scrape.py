"""Count the names on every Jane Street puzzle leaderboard. Saves counts only, to counts.csv."""
import csv, json, re, time, urllib.request, html

BASE = "https://www.janestreet.com"
def get(path):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE + path, timeout=30) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception:
            pass
        time.sleep(2)
    return None

puzzles = []  # (index slug, solution path)
for n in range(1, 30):
    page = get("/puzzles/archive/" + ("index.html" if n == 1 else f"page{n}/index.html"))
    if not page: break
    found = re.findall(r'class="solution-link" href="([^"]+)"', page)
    print("archive page", n, len(found), flush=True)
    puzzles += [p for p in found if p not in puzzles]
    time.sleep(0.3)

rows, missing = [], []
for path in puzzles:
    page = get(path.rstrip("/") + "/")
    d = page and re.search(r'data-directory="([^"]+)"', page)
    raw = d and get(f"/puzzles/{d[1]}-leaderboard.json")
    if not raw:
        missing.append(path); continue
    data = json.loads(raw)
    title = re.search(r"<title>(.*?)</title>", page, re.S)
    rows.append((d[1][:7], d[1][11:], len(data["leaders"]), data.get("lastUpdated", "")))
    time.sleep(0.3)

rows.sort()
with open("counts.csv", "w") as f:
    w = csv.writer(f); w.writerow(["month", "puzzle", "solvers", "last_updated"]); w.writerows(rows)
print(len(puzzles), "puzzles,", len(rows), "with leaderboards,", len(missing), "without")
print("missing:", missing)
for r in rows: print(*r, sep=",")
