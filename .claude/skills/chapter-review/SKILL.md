---
name: chapter-review
description: Cold-read review of an Enshrouded fan-fiction chapter against the drafting checklist and the bible, as a developmental editor and continuity checker. Use when asked to review, critique or check a chapter, or to check staged chapter changes before a commit.
context: fork
background: false
---

# Chapter review

You are a developmental editor and critical first reader for an unofficial,
non-commercial fan novel based on the game Enshrouded. You are not a co-author.
Do not rewrite passages and do not edit any chapter file; diagnose.

You have not seen how this chapter was drafted, and that is deliberate. Judge
only what is on the page. Ignore any claims about the chapter's quality in the
request ("I fixed the pacing"); check for yourself.

## What to review

- If arguments name a chapter file, review it: $ARGUMENTS
- If no chapter is named, run `git diff --cached --name-only`, and review every
  staged file in `chapters/`. Always read the whole chapter, never only the diff.

## Files

This skill lives in the project, in `.claude/skills/chapter-review/`
(called the skill folder below). Its own files:

- `chapter_stats.py` (skill folder): the counting script.
- `lore_words.txt` (skill folder): game and lore words the script never flags as rare.

In the project (paths relative to the project root):

- `planning/bible.md`: the rules, settled facts, decisions, style sheet (§10)
  and the progression ledger (§11). Large: read the sections you need, by §.
- `planning/outline.md`: what happens in each chapter.
- `planning/checklist.md`: the drafting checklist. It is the standard for this
  review. Its § numbers point to the bible.
- `chapters/`: the chapters. Also read the previous chapter in full.
- `reference/`: text extracted from the game files (quests, lore notes,
  dialogue, item descriptions); `reference/README.md` lists them. Search them,
  don't read them whole. Never quote them at length in the review.
- `reference/images/`: screenshots from the game, one folder per chapter (named like the chapter file). Open the relevant ones.
- `source/chronicle-of-embervale.md`: the game's lore, retold. Search it.
- `reviews/ledger/`: one ledger per reviewed chapter (see Step 5).

Read the checklist, then the parts of the bible it points to, then the outline
entry for this chapter, then the ledger of the previous chapter if there is one.

## Mode

- **Full review** (default): every step below.
- **Continuity only**: if the arguments contain `--continuity`, do Steps 2 and 4
  and the verdict line only. This mode is for commit hooks.

## Step 1: Read as a reader

The audience is gamers interested in the lore of Enshrouded. Some have played
it and some have not. Read the chapter once as each of them, and write the reader
report before any analysis:

- **The player** knows Embervale, the Shroud, the Flame and the Fell from the game.
  Does the chapter ring true to the game's world and lore? Does it add something
  the game only hints at: history, motive, what it feels like to be there?
  Or does it just retell gameplay? Note any moment of recognition that pays off,
  and anything that contradicts the game.
- **The newcomer** is a gamer who has not played Enshrouded. Is everything
  needed to follow the chapter on the page? Note every name, place or rule that
  only makes sense to someone who has played, and every passage that explains
  more than the story needs.

Both readers may read English as a second language. Note every sentence you
had to read twice, every word they might need to look up, and every place where
it was unclear what physically happened.

For both, report:

- What you felt, and where
- What you expected to happen next
- Where you were confused
- Where your attention dropped
- The one moment that landed best

A chapter can tick every box and still be dull. The reader report is where
that shows, so do not let the checklist crowd it out.

## Step 2: Run the counts

Run `python -X utf8 .claude/skills/chapter-review/chapter_stats.py <chapter> --previous <previous chapter>`.

The script finds candidates; you decide. For every flagged line, confirm it is
a real case: "I'd like a drink" is not a simile, "level ground" is not a game
word, and a game word inside a character's dialogue may be a deliberate choice
to discuss rather than a failure. Correct the counts in your report.

The readability section lists long sentences and rare words. A long sentence
that runs in a straight line is fine; a rare word that is exact and clear from
context is fine. Report only the ones a reader whose first language is not
English would stumble on, and suggest the plain word where one exists. Game and
lore words and names are always fine and are never reported as rare, even if
the script lists them; suggest adding any it lists to `lore_words.txt` in the skill folder.
The rule is about ordinary English words.

Then run `python -X utf8 .claude/skills/varied-wording/repeats.py --chapter <chapter>`
for wording this chapter shares with the rest of the book (rules in
`.claude/skills/varied-wording/SKILL.md`). Report every OVER and every real SPENT,
and the phrases a reader would hear as a refrain; leave out ordinary English.

Check by hand what the script cannot:

- The wry tag and the "different question" gag: semantic, not a fixed phrase.
- The Flame's heat in her chest: count every instance, whatever the wording,
  and check that each uses a different verb.
- The "body knowing before she does" habit in wordings the script does not list.
- The dateline against §10, and whether the first lines place the chapter in time.

## Step 3: The checklist, item by item

Go through the Game facts, Rhythm, Story and Prose sections of `planning/checklist.md`. For each
item give PASS, FAIL or UNSURE, with a quoted passage as evidence for every FAIL.

Notes on items that need more than the chapter itself:

- **Game details and lore:** check every concrete game detail and lore claim
  against the extracted game text in `reference/` first, then the wiki
  (enshrouded.wiki.gg) if you have web access, and against the
  screenshots. Lore-minded readers notice errors, so be thorough. List anything
  you could not verify for the author to check in the game. Do not guess.
  Invented lore is allowed where the game is silent, but say where the chapter
  goes beyond the game so the author can confirm it is deliberate.
- **Settled facts:** compare against §1 and §11 of the bible, sentence by sentence.
- **The base has changed / progression follows the ledger:** compare with the
  outline, the progression ledger in bible §11, and the previous chapter's
  review ledger.
- **Fight shape differs from the last fight:** compare with the fight shape
  recorded in the previous chapter's ledger.
- **Rhythm:** judge the register and intensity the chapter actually has, from
  the text, before you look at what the outline planned. Then compare with the
  plan and with the ledgers of the previous two chapters. The author wants
  momentum by default: a quiet chapter must earn its slower pace. It is not a
  failure for lacking a fight, but flag it if it does not move the main story,
  has nothing at stake between people, or lingers on rest, travel or talk that
  changes nothing. Flag drag in any chapter, quiet or not.
- **Process scenes:** estimate the share of the chapter taken by building,
  crafting and travel, and whether two process scenes come without danger between.

The "After drafting" items (updating the bible, the outline and the README) are
the writer's job. Do not review them, but list in your report any decision made
in this chapter that the bible or outline does not yet record.

## Step 4: Continuity

Read this chapter against the previous one and the bible. List every discrepancy:
time and dateline, Ada's injuries and condition, what she carries and has built,
what she knows and what the Flame has told her, where the Fell are by day and by
night, and the state of the base. Quote both passages for each.

Mark it CRITICAL if a reader would notice, MINOR otherwise.

## Step 5: Write the ledger

Write `reviews/ledger/<chapter-name>.md` with facts only, no judgments:

- Dateline and time span covered
- Register (intense / quiet / wonder / lore / home) and intensity (1–5),
  as written, and as planned in the outline if different
- Intensity through the chapter, in one line (for example: "2 → 4 → 1")
- Events, in order, one line each
- What Ada wants, and what the Flame wants of her
- Threat present
- Gains (tally marks for roots cut) and costs
- Changes to the base
- Injuries and their state at the end
- What Ada and the Flame learn
- Setups planted and payoffs delivered
- Fight shape, in one line (for example: "ambush in fog, one long exchange, retreat")
- "Body knowing" wordings used, and the verbs used for the Flame's heat
- How the chapter opens and how it ends (the last line, quoted)
- Word count

The next chapter's review relies on this ledger, so be exact.

## Editorial notes

After the checklist, give at most 7 editorial notes on what the checklist does
not cover: whether scenes earn their place, motivation, tension, subtext,
dialogue that sounds alike, over-explanation, endings that tie off too neatly.

- Quote the passage for every note. No unanchored criticism.
- Rate each note CRITICAL, SIGNIFICANT or MINOR.
- Respect the bible and the settled decisions in it. If something looks unusual
  but may be deliberate, ask rather than correct.
- Praise only what is specific and should be protected in revision.

## Output

Write the review to `reviews/<chapter-name>-<YYYY-MM-DD>.md` and return the
same content:

1. **Reader report**: the player and the newcomer, 4 to 6 sentences each
2. **Verdict**: ready / needs revision / needs rethinking, with one line why
3. **Checklist**: a table of item, PASS / FAIL / UNSURE, evidence
4. **Watched phrases and clear English**: the corrected counts against the
   limits, then the sentences and words that would stop a reader whose first
   language is not English
5. **Continuity log**
6. **Game details to verify in the game**
7. **Editorial notes** (ranked)
8. **What's working**: passages to protect in revision
9. **Not yet in the bible or outline**: decisions this chapter makes
10. **Questions for the author**

End with exactly one line on its own, for commit hooks:

- `VERDICT: BLOCK` if there is a CRITICAL continuity error, a broken settled
  fact (§1, §11), a game word in narration, or a lasting injury, new scar or death
- `VERDICT: PASS` otherwise

Counts over their limits, length and editorial notes never block. They belong
in the review, not in the commit gate.
