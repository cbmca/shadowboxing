"""Build leaderboard_chart.png from counts.csv and trends.csv (run: python3 chart.py)."""
import csv, subprocess, tempfile, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
BG, INK, SOFT, MUTED, GRID = "#fff6ea", "#221d19", "#4a413b", "#6b5f56", "#eadfcf"
TEAL, VIOLET, CORAL = "#00968a", "#7656cc", "#e0532f"
LIGHT = "#9adbd1"  # first-time names  # GeoProwl landing page hues, darkened to read on cream
W, H, L, R, TOP, BOT = 2400, 1710, 120, 130, 320, 1460

data = {r["month"]: int(r["solvers"]) for r in csv.DictReader(open(HERE / "counts.csv")) if int(r["solvers"]) > 0}
search = {r["month"]: int(r["google_search_interest_us"]) for r in csv.DictReader(open(HERE / "trends.csv"))}
puzzle = {r["month"]: int(r["puzzle_search_interest_us"]) for r in csv.DictReader(open(HERE / "trends.csv"))}
first_time = {r["month"]: int(r["first_time"]) for r in csv.DictReader(open(HERE / "first_timers.csv"))}
months = list(search)
step = (W - L - R) / len(months)
X = lambda m: L + months.index(m) * step
Y = lambda v: BOT - v / 3300 * (BOT - TOP)
S = lambda s: Y(s * 30)  # right-hand scale: a search index of 100 sits level with 3,000 names

out = []
def text(x, y, s, size=24, fill=SOFT, weight=400, anchor="start", family=None):
    extra = f' font-family="{family}"' if family else ""
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}"{extra}>{html.escape(s)}</text>')
def line(x1, y1, x2, y2, stroke, width=1.5, dash=""):
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}" stroke-dasharray="{dash}" stroke-linecap="round"/>')

HEAD = "Caprasimo, Georgia, serif"
text(60, 96, "Good-bye, Leaderboard!", 72, INK, 400, family=HEAD)
text(60, 154, "The end of an era for Jane Street’s Puzzles", 40, INK, 400, family=HEAD)
text(60, 206, "Jane Street released monthly puzzles and kept a leaderboard, but retired it with their December 2026 puzzle.", 28)
text(60, 244, "It suffered under the rise of AI tools to help solve and its own popularity. The puzzles live on, the leaderboard won’t!", 28)

def key(x, colour, label, kind="box"):
    if kind == "box":
        out.append(f'<rect x="{x}" y="284" width="24" height="24" rx="5" fill="{colour}"/>')
    elif kind == "open":
        out.append(f'<rect x="{x}" y="284" width="24" height="24" rx="5" fill="none" stroke="{colour}" stroke-width="2.5"/>')
    else:
        line(x - 12, 296, x + 30, 296, colour, 5)
    text(x + 40, 305, label, 25)
key(60, TEAL, "Leaderboard names per puzzle: returning")
key(590, LIGHT, "Leaderboard names per puzzle: first time")
key(1130, VIOLET, "Searches: “jane street” (right scale)", "line")
key(1620, CORAL, "Searches: “jane street puzzle” (right scale)", "line")

for v in range(0, 3001, 500):
    line(L, Y(v), W - R, Y(v), GRID); text(L - 16, Y(v) + 8, f"{v:,}", 23, MUTED, anchor="end")
for s in range(0, 101, 25):
    text(W - R + 16, S(s) + 8, str(s), 23, MUTED, 600)
text(L - 16, Y(3000) - 34, "Names", 23, MUTED, 600, "end")
text(W - R + 16, S(100) - 34, "Search", 23, MUTED, 600)

for m, v in data.items():
    x, y, w = X(m) + 1.5, Y(v), step - 3
    r = min(4, (BOT - y) / 2)
    path = f"M{x:.1f} {BOT}V{y + r:.1f}q0 {-r} {r} {-r}h{w - 2 * r:.1f}q{r} 0 {r} {r}V{BOT}Z"
    out.append(f'<path d="{path}" fill="{LIGHT}"/>')  # whole bar: everyone that month
    back = v - first_time[m]
    if back:
        out.append(f'<rect x="{x:.1f}" y="{Y(back):.1f}" width="{w:.1f}" height="{BOT - Y(back):.1f}" fill="{TEAL}"/>')

first = next(m for m in months if puzzle[m])  # earlier months had too few searches for Google to report
for series, colour in ((search, VIOLET), ({m: v for m, v in puzzle.items() if m >= first}, CORAL)):
    points = " ".join(f"{X(m) + step / 2:.1f},{S(v):.1f}" for m, v in series.items())
    for stroke, width in ((BG, 8), (colour, 3.5)):
        out.append(f'<polyline points="{points}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')

for year in range(2016, 2027):
    x = X(f"{year}-01")
    line(x, BOT, x, BOT + 12, MUTED); text(x + 6 * step, BOT + 40, str(year), 24, MUTED, anchor="middle")
line(L, BOT, W - R, BOT, MUTED)

# Dated context: when something happened, not proof that it moved the numbers.
# Labels sit in the empty space above 2016-2021, stepping up left to right in date order, so the leaders never cross.
def event(month, left, top, date, lines, news=False):
    x, colour = X(month) + step / 2, VIOLET if news else MUTED
    start = left + len(date) * 14 + 16
    out.append(f'<path d="M{start:.1f} {top - 9}H{x:.1f}V{BOT}" fill="none" stroke="{colour}" stroke-width="1.8" stroke-dasharray="5 7"/>')
    text(left, top, date, 26, colour if news else INK, 800)
    for i, s in enumerate(lines):
        text(left, top + 31 * (i + 1), s, 24, SOFT)
event("2026-05", 750, 430, "Apr–May 2026", ["Record results reported: $39.6B", "for 2025, $16.1B for Q1 2026"], True)
event("2025-07", 610, 560, "3 Jul 2025", ["India’s regulator bars Jane Street", "Record Q2 revenue, $10.1B, reported that Sep"], True)
event("2024-09", 470, 690, "12 Sep 2024", ["OpenAI’s o1 model"])
event("2023-10", 330, 790, "3 Oct 2023", ["Michael Lewis’s “Going Infinite”", "2023 trading revenue: $10.6B", "(reported in 2024)"], True)
event("2022-12", 190, 960, "30 Nov 2022", ["ChatGPT launches"])

foot = ["Sources: janestreet.com/puzzles/archive (one leaderboard per puzzle, collected 1 Jan 2027); Google Trends, US web search, monthly. Revenue figures as reported by Bloomberg and Reuters.",
        "Adding your name is optional and only first submissions qualify, so this is not everyone who solved. Lists before November 2015 are empty. “First time” means the name, ignoring school tags and capitals, is on no earlier list.",
        "Each search line is scaled to its own busiest month (100), so compare shape and timing, not height. “jane street puzzle” is searched far less; before 2022 there is too little data to show, and later drops to 0 are gaps in it.",
        "Dotted lines are context, not proof of cause.",
        "Not affiliated with Jane Street.   Tools: Python, SVG, headless Chrome, built with Claude."]
for i, s in enumerate(foot):
    text(60, 1542 + 35 * i, s, 23, MUTED)

FONTS = Path.home() / "geodata-guesser/src/fonts"
faces = "".join(f"@font-face{{font-family:{fam};font-weight:{wt};src:url({(FONTS / f).as_uri()})}}" for fam, wt, f in
                [("Figtree", 400, "figtree-400.woff2"), ("Figtree", 600, "figtree-600.woff2"), ("Figtree", 800, "figtree-800.woff2"), ("Caprasimo", 400, "caprasimo-400.woff2")])
page = (f'<!doctype html><meta charset="utf-8"><style>{faces}</style><body style="margin:0;background:{BG}"><svg width="{W}" height="{H}" '
        f'font-family="Figtree, Helvetica, sans-serif" style="display:block">{"".join(out)}</svg>')
(HERE / "leaderboard_chart.html").write_text(page)
with tempfile.TemporaryDirectory() as d:
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", f"--user-data-dir={d}",
                    "--allow-file-access-from-files", "--virtual-time-budget=3000", "--force-device-scale-factor=1.5", f"--window-size={W},{H}",
                    f"--screenshot={HERE / 'leaderboard_chart.png'}", (HERE / "leaderboard_chart.html").as_uri()], capture_output=True, timeout=60)
print("ok")
