---
name: varied-wording
description: Creative writing without repetitive wording. Use when drafting, revising or patching chapter prose for the novel, when asked to check or thin repeated phrases, tics or refrains across chapters, or before calling a chapter done. Finds wording a chapter shares with the rest of the book and rewrites it so the replacements don't form a new pattern.
---

# Varied wording

A habit that works once becomes a fingerprint when every chapter has it. The per-chapter
limits in `planning/checklist.md` ("Watched phrases") catch a habit inside one chapter. This
skill catches what only shows across the book: a wording that is fine in each chapter, and
heard in ten of them.

## Files (in `.claude/skills/varied-wording/`)

- `repeats.py`: the counting script.
- `families.txt`: the tic families (a habit, whatever its wording), each with a per-chapter
  limit and a regex. Add a family when a new habit shows up.
- `callbacks.txt`: deliberate callbacks, repeats that mean something because they repeat.
  The script skips them. Add one only after the user agrees it is deliberate.
- `exceptions.txt`: chapters allowed over a family's limit on purpose (Ch. 1, the body
  knowing). Add one only after the user agrees.

## The commit hook

`.githooks/pre-commit` runs `repeats.py --chapter <file> --gate` on every staged chapter.
A family over its limit blocks the commit (BLOCK lines); a spent wording only warns, and only
in the third or later chapter to use it, in book order. It reads the chapter as it is in the
working tree. It is enabled per clone with `git config core.hooksPath .githooks`.
When it blocks, fix the chapter (see "How to replace a repeat"); never commit with
`--no-verify` unless the user says so.

## The rules

1. **One wording, two chapters.** A narration wording (not dialogue, not a name or place) appears
   in at most two chapters of the whole book. A third use needs a different wording, or none.
2. **A family stays under its per-chapter limit** (`families.txt`). The family is the habit
   (the body knowing before she does, how the fog lies, eyes going somewhere, a hand laid flat,
   a pause before she answers, how a Fell dies, coming home up the slope). Changing the words
   does not change the habit: if a chapter already has one, the next is cut, not reworded.
3. **Callbacks repeat on purpose** and are listed in `callbacks.txt`. A callback works because
   it is rare: the well handle "where her hand expected it to be" lands in Ch. 11 because it
   was last heard in Ch. 1.
4. **The replacement must not become the next tic.** Before you use a new wording, run the
   script (or search the chapters) to check it isn't already in two chapters. Use each new
   verb or construction once in a batch of fixes, not in every place.
5. **Ch. 1 is the exception for the body-knowing family:** it sets up the habit the rest of
   the book draws on, and is over the limit on purpose.

## How to replace a repeat

In order of preference:

1. **Cut it.** Most tags ("she could not have said why", "She thought about it.") can go;
   the action or the line of dialogue already carries the beat.
2. **Say plainly what happens.** "Her right hand already had the axe out" instead of
   "Her right hand had the axe out. She had not told it to." The reader sees the body acting
   ahead of her without being told so.
3. **Give the beat something only this scene has:** a detail from the place, the person or
   the moment ("she tied them off by feel, quick and tight, in a soldier's knot").
4. **Change the verb, not the frame.** The fog fills, covers, sits in the hollows, shines,
   keeps to the valleys; each verb once or twice in the book, never the same one everywhere.

Never swap a tic for a synonym that keeps its shape ("could not have said" → "could not
have told"): that is the same habit and readers hear it.

## Steps

### When drafting or revising a chapter

1. Before writing, run
   `python -X utf8 .claude/skills/varied-wording/repeats.py --book --min 99`
   and read the list of spent wordings. Don't use them.
2. Write. Keep a habit to one appearance per family per chapter (rule 2).
3. When the chapter is drafted, run
   `python -X utf8 .claude/skills/varied-wording/repeats.py --chapter chapters/<file>.md`.
   - **Tic families:** fix every OVER, and every SPENT that is a real use of the habit (the
     regexes are wide; another character's "his eyes went" in dialogue may be fine).
   - **Phrases already in two or more other chapters:** most are ordinary English ("the far
     side", "the long house", names, places). Judge each. Fix only what a reader would hear
     as a refrain: an image, a gesture, a formula for a recurring event.
   - **Word echoes:** the same notable word twice within 20 words of narration (dialogue
     and italics are skipped, and so are names, lore words and the book's everyday vocabulary).
     Fix the ones a reader would hear ("white… white" in one image); keep deliberate ones
     (a repeated word that carries the rhythm or the point, "unkind… unkind").
   - **Workhorse verbs:** plain verbs (looked, turned, put, began, held…) used at least 1.6
     times as often as in the other chapters. Replace some with what the person actually
     does, or cut the verb ("She looked at the door" → "The door was shut").
   - **Distinctive words:** a word that is rare in English (needs `wordfreq`) but turns up
     in three or more chapters. Readers notice an unusual word the second and third time;
     keep it where it is exact and vary it elsewhere.
4. Fix, then run `--chapter` again to make sure the fixes made no new repeats.

### When asked to check the whole book

1. Run `--book` (default `--min 4`). Sort the phrase list by hand: drop ordinary English,
   group the rest into habits.
2. Report the habits ranked by how often a reader would hear them, with chapter and line
   for each use, and say which uses to keep (the strongest one or two, the deliberate callbacks).
3. Change chapters only when the user asks. When they do, follow "How to replace a repeat",
   then run `--book` again and check that no replacement now appears in three chapters.
4. If a habit isn't in `families.txt` yet, add it.

Dialogue is the characters' own: a character's way of speaking may repeat (the spent lines
in bible §6 govern that). This skill is about the narration.
