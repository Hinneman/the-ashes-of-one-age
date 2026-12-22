# The Ashes of One Age

*Unofficial fan fiction based on Enshrouded. Not affiliated with or endorsed by Keen Games. Enshrouded and its content are the property of Keen Games GmbH. This novel is not for sale.*

A novel set in Embervale. A woman with no memory wakes in a Cinder Vault with an Ancient Flame inside her that speaks of "we", into a kingdom that fell while she slept. To rebuild it she must wake the sleepers and bring back the dead, and find out what is left of a person when something else lives inside them.

Present-day chapters follow her. Between them, past chapters follow the people who lived through the fall, from 492 to 512 D.A.: the alchemist Balthazar, the deserter Athalan Skree, Queen Jezmina of Orindell, and, in short interludes, Lord Vorgoth himself. The two timelines meet at the end.

**[Read the novel](chapters/README.md)**

## Status

Planning is done; drafting has begun. Chapters 1 to 8 are written and have been revised against the game; chapter 5 is the first Elixir Well, chapter 6 the first Flame Sanctum, chapter 7 the second obelisk, and chapter 8 the first chapter in the past (Jezmina at the ball, 492). Chapter 9, the Ancient Spire and three more sleepers, has been drafted and revised against the game. Chapter 10, Balthazar and the coming of the Shroud (498 to 501), has been drafted and revised twice. Chapter 11, in which she learns her name, has been drafted and revised after two reviews. The first page of Balthazar's notes closes Part One. Chapter 12, the first in the Revelwood, has been drafted and revised, and so have chapter 13 (Athalan's desertion, 502 to 503), chapter 14 (the first gem, and the edge of the deadly Shroud below the Maelstrom), chapter 15 (Athalan at Westcott and at the siege of the capital, 503) and chapter 16 (the ruined capital today: Emily's kettle, the first of the dead brought back, and the Fell Wispwyvern). The first of Lord Vorgoth's interludes to be written, *Hands* (the night the capital fell), follows chapter 16. Chapter 17 (the Blackmire: Braelyn, Valory and the queen's boots), which closes Part Two, is a first draft, and so is chapter 18, the first in the Nomad Highlands (Oswald's daughter Rochelle, and the first red). The novel reads like playing an RPG without the interface: the Flameborn levels like a melee character, felt in her body, never shown as numbers.

## The experiment

This is an experiment: how creative can I be, as a non-writer, writing a novel with a given background story and its lore, using Claude? I want to drive the narrative based on the player's experience, but give the novel a personal touch beyond the content of the game.

I played the game during Early Access and again after 1.0. I can't say I remember everything that happened; there is just so much. So for the novel I asked Claude to guide me: What screenshots do you need? What should we focus on? We can't possibly fit all that content into a novel.

Findings so far:

It has been challenging. The first chapters felt good and well written. After reading the chapters again and again, I found repetitive patterns, hallucinated content and hard-to-read wording, which I have tried to "fix" with checklists and guardrails the AI needs to follow, as well as with Claude skills for reviewing existing and new content.

After numerous iterations (check the git history), I found the chapters to work quite well: the lore intact, the wording as I wanted it… (WIP)

## Contents

| Path | What it is |
| --- | --- |
| [chapters/](chapters/README.md) | The novel, one chapter per file; its README is the title page and chapter list. |
| [book/](book/) | Front matter (title page, disclaimer, foreword) and the script that builds the PDF: `python book/build_pdf.py` (add `--with-drafts` to include chapters marked WIP, and `--booklet` for an A4 booklet to print at home: double-sided, flip on short edge, folded in groups of 4 sheets, or `--booklet N` for N sheets a group; needs `pypdf`). `python book/build_cover.py` builds the wrap-around cover (back text in `book/back-cover.md`); pass `--spine-mm` with the printer's spine width, and `--size-mm WIDTH HEIGHT` when the printer gives the whole cover size (Lulu: "Dimensions"; also covers a hardcover's turn-in), and `--a3` for the cover on an A3 sheet with crop and fold marks, to print one-sided and cut out (for the home booklet, measure the stacked groups and pass that as `--spine-mm`). Needs Chrome and `markdown-it-py`. GitHub Actions ([build-book.yml](.github/workflows/build-book.yml)) builds the novel, the booklet, the cover and the A3 cover when a version tag `v*` is pushed, names them by the tag and attaches them to a release; run by hand, it names them by commit date and hash. |
| [planning/premise.md](planning/premise.md) | Premise, theme, protagonist and structure. |
| [planning/bible.md](planning/bible.md) | Story bible: world rules, timeline, places, cast, motifs, style sheet. |
| [planning/outline.md](planning/outline.md) | Chapter-by-chapter outline with datelines and beats. |
| [planning/game-checks.md](planning/game-checks.md) | Open questions to check in the game, by chapter. |
| [planning/game-checks-answered.md](planning/game-checks-answered.md) | The answered ones, with their answers. |
| [planning/style-sample.md](planning/style-sample.md) | The scene that set the voice, with review notes. |
| [planning/checklist.md](planning/checklist.md) | One-page drafting checklist, condensed from the bible. |
| [source/chronicle-of-embervale.md](source/chronicle-of-embervale.md) | *Chronicle of Embervale*, a retelling of the game's lore that the novel draws on. |

Spoilers: the planning documents and the chronicle cover the whole story, including the ending.

## Printing the booklet at home

`the-ashes-of-one-age-booklet.pdf` puts the A5 pages two to each A4 side, in the order needed for folding.

1. **Print** on A4, double-sided, **flipped on the short edge** (some printers call it short-edge binding or "flip up"), at **actual size**: turn off "Fit to page" and "Shrink to fit". Print the first four sheets as a test; if the backs come out upside down, switch to the other flip edge.
2. **Fold in groups.** Take the printed sheets four at a time, in the order they came out, and fold each group of four in half together, so the sheets sit inside one another like a small magazine. Each group makes 16 pages in order. The last group may be thinner.
3. **Stack the groups** one behind the other, not inside each other, with all the folds on the same side.
4. **Bind** along the folds: glue, sew or clamp them.
5. **Cover:** measure the thickness of the stacked groups, build the A3 cover with that spine width (`python book/build_cover.py --a3 --spine-mm <mm>`), print it one-sided on A3 landscape at actual size, cut it out at the crop marks, and wrap it round the book.
