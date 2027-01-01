# Shadowboxing: narration script (draft 4)


**Target length: about 4:47** (down from 8:10). About 575 spoken words.

"Said" is the voice-over, word for word. "On screen" is a note for the animation. Times are inside each section, so a section can be edited without renumbering the rest.

## Goal

Show Jane Street's puzzle culture and introduce the ideas behind puzzles. December's five-grid puzzle is the worked example; the answer is not the point.

## Concept per section

Each section teaches one idea and shows its name as a short on-screen label.

| ID | Concept label | What the viewer takes away |
|----|---------------|----------------------------|
| S0 | Puzzle culture | Why a trading firm makes puzzles |
| S1 | Flavour text | Titles and wording can carry hints |
| S2 | Old ideas, new twist | Knowing past puzzle types helps |
| S3 | Symmetry | One decision can settle several cells |
| S4 | Counting clues | A number describes cells around it |
| S5 | Forbidden shapes | What may not happen is also a clue |
| S6 | Flat to solid | A grid can be a folded object |
| S7 | Meta puzzle | Earlier answers build the last puzzle |
| S8 | Extraction | A picture turns into words |

## Rules this draft follows

- Say each thing while the picture shows it, never before or after.
- Highlight whatever is being talked about.
- Do not put the narration on screen as sentences. Use short labels only.
- One idea per sentence. Plain words. Show the example first, then name the rule.
- Set the scene first (who Jane Street is, how their clues work), then the puzzle. No channel intro.
- Explain the mechanics. Do not tell the story of how we got stuck or where hints came from.
- Leave silence while things move. Pace is about 140 to 160 words a minute when speaking.

Length: an edX study of 6.9 million video sessions found median watch time topped out around 6 minutes, so 6 is a ceiling. About four and a half minutes suits one story with one payoff. That figure is a judgement call, not a research result.

## Budget

| ID | Section | Time | Starts at | Words (about) |
|----|---------|------|-----------|---------------|
| S0 | Title card and Jane Street | 0:28 | 0:00 | 62 |
| S1 | The puzzle and its hidden clues | 0:34 | 0:28 | 80 |
| S2 | Searching the past puzzles | 0:30 | 1:02 | 62 |
| S3 | Page 1 | 0:24 | 1:32 | 48 |
| S4 | Page 2 | 0:24 | 1:56 | 55 |
| S5 | Page 3 | 0:24 | 2:20 | 41 |
| S6 | Page 4 | 0:32 | 2:44 | 72 |
| S7 | Sheets slide onto page 5 | 0:29 | 3:16 | 45 |
| S8 | Morse and the answer | 0:52 | 3:45 | 102 |

---

## H. Opening (0:15)

Built as `hook_box.html` / `hook_box.mp4` (from `hooks.py`).

| Time | Said | On screen |
|------|------|-----------|
| 0:01 | A trading firm shared a puzzle. | Flat coloured squares arrive, then start to fold |
| 0:06.2 | With no rules or instructions... | Folding |
| 0:10.9 | For fun | Box closed, turning |

## S0. Title card, then who Jane Street is (0:28)

Built as `intro.html` / `intro.mp4`. Quotes are Jane Street's own words from https://www.janestreet.com/puzzles/ ("Why Puzzles").

| Time | Said | On screen |
|------|------|-----------|
| 0:01 | A simple image, five grids. Two handwritten notes.  | Published photo with title card "Shadowboxing" from the first frame; the three phrases appear in turn. Credit on |
| 0:05 | The notes are the only "clues"! | Same card |
| 0:06 | Let's take a closer look. | Same card, question on screen |
| 0:08 | Jane Street is a quantitative trading firm. | Grid lines draw; name card, "founded 2000" |
| 0:13 | In their words, solving puzzles "is intrinsic to the work we do." | Full sentence quoted, that phrase highlighted |
| 0:19 | That includes puzzles with no clear answer, like a real market, and no clearly defined rules | Second quote; each half highlighted as said |

## S1. The puzzle and its hidden clues (0:34)

Built as `clues.html` / `clues.mp4`. On-screen labels: "Order matters?", "Something to crop?", "Old ideas. How old?".

The idea to plant: nothing here is decoration. The title, the wording and the layout can all be clues. The readings below are our interpretation, not Jane Street's explanation.

| Time | Said | On screen |
|------|------|-----------|
| 0:00 | Let's look at the December 2026 puzzle. | The published photo, whole. Credit: "Puzzle and photo: Jane Street" |
| 0:05 | The handwritten notes provide minimal guidance. It's called flavour text. Any of it can be a clue. | Title "Shadowboxing" appears |
| 0:10 | Shadowboxing. We'll keep two words in mind: shadow, and box. | "shadow" and "box" light up in turn |
| 0:15 | The first card: "Time marches on. To finish out the year, here's a bumper crop of extra puzzle." | Zoom to left card |
| 0:21 | Time marches on, so maybe order might matter? A bumper crop: maybe we'll be cropping something? | Underline "time marches on", then "crop" |
| 0:26 | The second: "A mix of old ideas and new ones. When combined, they reveal a short phrase." | Zoom to right card |
| 0:31 | Old ideas. How old? | Underline "old ideas", pull back |

## S2. Searching the past puzzles (0:30)

Built as `wall.html` / `wall.mp4`.

| Time | Said | On screen |
|------|------|-----------|
| 0:00 | "Old ideas", Here are eighty past puzzles going back years! | Zoom out to the wall of all 80 |
| 0:03 | Four of them match. Style, shapes, layout, values. | The four outline, the rest dim |
| 0:05 | One: Spiral Region, 2018. | Page 1 beside its match |
| 0:08 | Two: It's Symmetric 2, 2021. | Same |
| 0:11 | Three: Choco Banana, 2023. | Same |
| 0:14 | Four: Shut the Box, 2025. | Same |
| 0:17 | Oldest to newest. Time marches on. | All four pairs in date order |
| 0:21 | We can use old rules and new code to build a solver for each, check the rules, and explore faster. | Labels; ticks "one answer" appear at 0:23 |
| 0:28 | That leaves page five. | Label |

## S3. Page 1: Spiral Region (0:24)

| Time | Said | On screen |
|------|------|-----------|
| 0:00 | Our new "Spiral Region" teaches symmetry. Shade one connected shape. | Blank blue sheet, then first cells fill |
| 0:04 | Turn it a quarter turn, and it looks the same. | Shade one cell; its three rotated copies appear |
| 0:09 | And every outlined region gets the same number of shaded cells. | One region tinted, count climbs to 6 |
| 0:14 | That number turns out to be six. | Label: "6 per region" |
| 0:17 | And here's the finished grid. | Solve steps run fast to the finished grid |
| 0:21 | Page two swaps regions for numbers. | Green sheet slides in |

## S4. Page 2: It's Symmetric 2 (0:24)

| Time | Said | On screen |
|------|------|-----------|
| 0:00 | This puzzles' version of "It's Symmetric" is actually counting clues. One connected shape, with every number inside it. | Green sheet; all numbered cells shade |
| 0:05 | Each number counts what it can see. | Highlight the 21 in the top row |
| 0:08 | This twenty-one sees three shaded cells to the left, and seven to the right. Three times seven. | Sight lines: 3 left, 7 right. "3 x 7 = 21". Up and down see none and are skipped |
| 0:16 | The shape also has to be symmetric. Only a half turn works. | Grid rotates 180 degrees onto itself |
| 0:21 | Clue by clue, it fills in. | Solve runs to the end |

## S5. Page 3: Choco Banana (0:24)

| Time | Said | On screen |
|------|------|-----------|
| 0:00 | Page three is about what's forbidden. | Pink sheet. Label: "Forbidden shapes" |
| 0:06 | It's the Choco Banana puzzle. | Choco Banana thumbnail beside the sheet |
| 0:08 | Every shaded group is a rectangle. | One shaded rectangle outlined |
| 0:11 | No unshaded group is a rectangle. | One irregular unshaded group outlined |
| 0:14 | And each number is the size of its own group. | One number; count the cells of its group |
| 0:19 | Again, one answer. Page four isn't flat. | Solve runs to the end |

## S6. Page 4: Shut the Box (0:32)

| Time | Said | On screen |
|------|------|-----------|
| 0:00 | Page four was "Shut the Box" and goes from flat to solid. Cut cells away, so what's left folds into a box. | Orange sheet; show a cell being cut |
| 0:05 | A numbered cell stays. It counts the staying cells in the three by three square around it. | One number with its 3 by 3 block counted |
| 0:11 | An arrow cell is cut. It points to the nearest cell that stays. | One arrow with its pointer line |
| 0:16 | Grey circles end up on opposite faces. Grey squares sit side by side in pairs. | Mark the circles and squares |
| 0:22 | Once the flat shape is solved... | Solve runs fast |
| 0:25 | ...it folds. A four by four by five box. Four answers, and still no phrase. | Folding animation and one turn of the box |

## S7. Sheets slide onto page 5 (0:29) — current focus

Times match the built animation (`slide.html`). Each slide takes 2.6 s and its shadow forms in the next 0.8 s. Each sheet stays whole and upright, and keeps its name label until it moves.

| Time | Said | On screen |
|------|------|-----------|
| 0.0 | Page five is the meta puzzle, it's all new. The Shadow box. | All five sheets shown whole, page 5 in the middle |
| 3.0 | Page one, from the top right, casts its shadow. | Blue sheet moves (3.0 to 5.6); shadow forms on the top-right block (5.6 to 6.4) |
| 6.7 | Page two, from the top left. | Green sheet moves (6.7 to 9.3); shadow on the top-left block |
| 10.4 | Page three, bottom left. | Pink sheet moves (10.4 to 13.0); shadow on the bottom-left block |
| 14.1 | Page four, bottom right. Oldest to newest. | Orange sheet moves (14.1 to 16.7); shadow on the bottom-right block |
| 16.8 | The rest is cropped away. | Parts off page 5 fade |
| 18.8 | There's the shadow from the title. | Zoom to page 5 (18.4 to 20.6) |
| 20.6 | What's still showing is the message, which still has to be solved! | Caption: "What is still showing is the message… which still has to be solved!" |
| 27.0 | And all eight numbers are hidden. | The eight numbers pulse, in shadow |

## S8. Morse and the answer (0:52)

| Time | Said | On screen |
|------|------|-----------|
| 0:00 | Dots, dashes, and some real characters. We assume this reveals a short phrase! | Shadowed page 5; visible marks brighten |
| 0:03 | It's Morse, rows first. Wide is dash, narrow is dot. | Highlight row 1 |
| 0:08 | Dash, dash, dot. That's G. | Each mark lights as it is said; "G" appears |
| 0:12 | Keep going. | Rows 2 to 11 run fast. Message builds: GOOD-BYE, L |
| 0:16 | Then the columns. Now height counts: tall is a dash, short is a dot. A black square is both wide and tall, so it's always a dash. | Highlight column 1, then run columns. Message continues: EADERBOARD |
| 0:26 | The last column spells N. But drawn as a bar over a dot, it's an exclamation mark. | Column 11; the two marks morph into "!" |
| 0:33 | Good-bye, leaderboard! | Full phrase, large. Hold 3 s |
| 0:36 | Four old ideas, one new one, one short phrase. | Phrase stays on screen |
| 0:40 | Old ideas and new ones. Scripted code helps test old rules and explore new ones. AI helped us animate the puzzle, so you can see how it works. | A quick replay of the sheets sliding in. Credits: "Puzzle: Jane Street", "Solvers and animation built with AI" |
| 0:46 | Jane Street posts a new puzzle every month or two. Read the title twice. |  |

---

## Notes for editing

- **AI and code wording:** they built the solvers, checked clues, sped up exploring, and above all made the animations (S2 and the end of S8). Solving sections talk about rules, not the computer.
- **Page 5 wording:** lines describe what the sheets do, never how we found the placement. Do not add "we worked out" or similar.
- **The number check is supporting evidence, not proof.** All eight numbers are hidden, and the five numbers under pages 2 and 3 still obey those pages' rules. Other placements also give readable letters, so do not say ours is the only possible one.
- **Before publishing:** check Jane Street's wishes about sharing solutions to a current puzzle.

## Sources for the approach

- [Guo, Kim and Rubin (2014), edX video engagement](https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf): median watch time at most 6 minutes; speaking rates averaged 156 words a minute, and faster speakers often held viewers better. These were course lectures, not puzzle videos.
- [Mayer's multimedia principles (UNH summary)](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf) and [Ohio State summary](https://u.osu.edu/multimedialearning/?p=11): words and pictures together, highlight the essential, break into segments, avoid repeating narration as text.
- [Voice-over script template](https://typecast.ai/learn/explainer-video-script-template-voiceover-timing/): two columns, narration beside visuals, one beat per row.
- [3Blue1Brown FAQ](https://www.3blue1brown.com/faq/): concrete before abstract (seen in search results only).
- [vidIQ on openings](https://vidiq.com/blog/post/youtube-intros/): get to the point in the first seconds (creator-tool advice, weaker evidence).
