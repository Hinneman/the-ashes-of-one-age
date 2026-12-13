# Handoff

2026-12-13 · branch `main` · last commit `0f08229` (pushed).
Phase goal: chapters 1–3 match the game; next comes drafting Interlude I, then Ch. 4.

## Uncommitted work (everything since `0f08229`)

The user has not asked for a commit yet. Commit and push only when asked.

- The old Ch. 2 is now two chapters: `chapters/02-the-blacksmith.md`, which ends on arriving home, and the new `chapters/03-the-forge.md`. The outline has 30 chapters, and every "Ch. N" reference in the bible, outline and style sample is renumbered.
- Ch. 3 adds:
  - the Fell night attack during the kiln burn
  - the **Fell Thunderbrute** guarding the first Elixir Well (confirmed by the user)
  - its Shroud Core, which upgrades the altar so the glow widens over the village
- Ch. 1–2, waking as in screenshot 10:
  - an upright bronze vessel with a door (never "shell" or "lid")
  - **barefoot**, sleeveless grey shirt, torn trousers, linen on her shin
  - the padded jacket with the cut-off badge lies folded at the vessel's foot
  - **red hair**
  - Oswald's vessel works the same way
- New files: `planning/checklist.md` (drafting checklist and watched phrases) and `CLAUDE.md`.
- `planning/bible.md`:
  - §1: Flame level 2 (screenshot 11: Spark plus gathered items; Shroud time 5 → 6 min) and altar level 2 (screenshot 12: Shroud Core; 40 → 80 m).
  - The vessel's look.
  - §6: Ada's hair and clothes.
  - §11: ledger rows 3, 7 and 8.
- README status line updated.

## Next steps

1. Ask the user whether to commit and push.
2. Do a continuity read of Ch. 1–3 after this round:
   - Bare feet: the Shroud crossing, the wolves, the three-day walk, the climb into the well. Does anything still imply shoes?
   - Hair colour.
   - "the way " appears 5 times each in Ch. 1 and Ch. 2, against a checklist limit of 4. Count only the similes.
3. Settle the open guesses from the extracted game text in `reference/` before asking the user. See `reference/README.md`: `quests.md`, `lore.md`, `items.json` and `dialog/`. Candidates:
   - the Thunderbrute's look and fighting style
   - the Shroud Core item text
   - the "Clear The Elixir Well" quest text
   - where the first footwear comes from
   - the Scavengers' look
   - the inside of the Elixir Well
4. Draft Interlude I "The Flask" (outline, Part One), then Ch. 4 "The Ball". Run `planning/checklist.md` on each.

## Decisions waiting on the user

- **Part Three rhythm.** Either merge the Jezmina chapters 18 and 22, or move Balthazar's "Igni" (Ch. 20) into Part Four. See the outline's "Open items for drafting".
- **Ch. 8 big fight.** The Thunderbrute moved to Ch. 3. Candidate: Scavengers at the bridge stumps.
- **The base's name after Ch. 7.** Does it keep Emily's name or go back to Longkeep?
- **Ada's look.** Confirm the red hair and keep the jacket, which is our invention and not in the game.
- **Guesses to check in the game.** Grep `Unverified` in `planning/bible.md` for the full list.

## Traps

- `reference/` holds Keen Games' copyrighted text and is git-ignored. Never commit or quote it at length; the repo is public.
