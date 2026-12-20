# The Ashes of One Age

An unofficial fan-fiction novel based on the game Enshrouded (Keen Games), written in English, about 110,000 words in 32 chapters. Not for sale.

## Where things are

| Need | File |
| --- | --- |
| Rules to check a chapter against | [planning/checklist.md](planning/checklist.md) (read this first when drafting or revising) |
| What happens in each chapter | [planning/outline.md](planning/outline.md) |
| World rules, cast, decisions, style sheet, progression ledger | [planning/bible.md](planning/bible.md) (large; read the sections you need, by § number) |
| Open questions for the user to check in the game, by chapter | [planning/game-checks.md](planning/game-checks.md) (add new ones when drafting or reviewing, numbered; when answered, move them to [planning/game-checks-answered.md](planning/game-checks-answered.md)) |
| Premise and theme | [planning/premise.md](planning/premise.md) |
| The game's lore, retold | [source/chronicle-of-embervale.md](source/chronicle-of-embervale.md) (large; search it, don't read it whole) |
| User's screenshots from the game | `reference/images/` (git-ignored, local only): one folder per chapter, named like the chapter file (`05-the-root/`), with a subfolder per place where a chapter has several; `unsorted/` for shots no chapter uses yet |
| Game text: quests, lore notes, dialogue, item descriptions | `reference/` (git-ignored, local only; [reference/README.md](reference/README.md) lists the files; search them, don't read them whole) |
| The novel | `chapters/`, one file per chapter |
| Chapter review skill, its counting script and lore-word list | [.claude/skills/chapter-review/](.claude/skills/chapter-review/) |
| Repeated wording across chapters: rules, script, tic families, deliberate callbacks | [.claude/skills/varied-wording/](.claude/skills/varied-wording/) (use when drafting or revising prose) |

## Working rules

- **Game facts:** don't guess; look them up in this order:
  1. The game text in `reference/`, for all text.
  2. enshrouded.gamevault.in, for looks. It has renders of every creature from the game's own models (`/wiki/creatures/{slug}`), the game's item icons, and a 3D map with lore-note pins and location pages (`/wiki/locations/{slug}`). Its quest and lore text is the same as ours, but it doesn't name a game version.
  3. The wiki (enshrouded.wiki.gg).

  When none of them says (colours, looks, how something moves or behaves, what a place is like inside), ask the user before writing it; don't invent it and flag it afterwards. The user checks in the game. Only what is clearly the novel's own ([N] in the bible) is invented. The user's screenshots outrank all of these.
- **Never commit or quote at length anything from `reference/`:** it is Keen Games' copyrighted text, and the repository is public.
- **Planning stays in step with the text:** when a chapter changes something the bible or outline describes, update them in the same round.
- **After a round of fixes,** do a continuity read; patched prose drifts.
- **Chapter references:** "Ch. N" in the planning documents means the novel's chapters; "[Ch. N]" in square brackets in the outline's "Driven by" lines means the chronicle's chapters.
