


# Good-bye, Leaderboard!

Jane Street's December 2026 puzzle, "Shadowboxing", was the last one with a leaderboard. This is how the leaderboard grew, and a video of how that last puzzle comes apart.

A fan project, not affiliated with Jane Street. **Contains the solution.**

## The leaderboard, 2015–2026

![Names on each Jane Street puzzle leaderboard, split into first-time and returning, with Google search interest, 2015 to 2026](leaderboard/leaderboard_chart.png)

## The video

[[![Watch the 5-minute explainer](video/title-card.png)](https://cbmca.github.io/portfolio/assets/shadowboxing/explainer.mp4)](https://github.com/user-attachments/assets/5be277a0-d0c4-4a02-a648-efa1ffe327e0)

▶ [Watch the explainer](https://cbmca.github.io/portfolio/assets/shadowboxing/explainer.mp4) (5:16). The narration is AI-generated. Puzzle photo: Jane Street.

## How it was made

| Folder | What is in it |
|---|---|
| [`leaderboard/`](leaderboard) | `scrape.py` collects the counts, `chart.py` draws the chart. Names on a leaderboard are optional, so the counts are not total solvers. |
| [`video/`](video) | `script.md` is the narration; the Python and JavaScript files build, voice and join each animated section. |
| [`solvers/`](solvers) | The solvers and solved grids (`solution1.json` to `solution4.json`), experiments and dead ends included. Run them from inside the folder. |

Jane Street's puzzle sheet and past-puzzle images, voice models, virtual environments and the per-person solver list are not included. Some builds need the images from janestreet.com/puzzles.
