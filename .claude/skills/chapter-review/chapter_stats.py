#!/usr/bin/env python3
"""Mechanical checks for one chapter, based on the drafting checklist.

Usage:
    python -X utf8 .claude/skills/chapter-review/chapter_stats.py chapters/07.md [--previous chapters/06.md]

Counts are candidates, not verdicts: a regular expression cannot tell a simile
from "I'd like a drink", or "level" the game word from "level ground".
The reviewer confirms each flagged line. Exit code is always 0.
"""
import argparse
import os
import re
import sys

VIEWPOINT_PRONOUNS = {"she"}  # the viewpoint pronoun(s) for "no two sentences in a row"
WORD_RANGE = (3000, 4500)

# Readability for readers whose first language is not English.
LONG_SENTENCE = 30          # words; longer sentences are listed for a look
READING_EASE_TARGET = 70    # Flesch reading ease; higher is easier
RARE_ZIPF = 2.5             # words rarer than this (wordfreq Zipf scale) are listed
# Game and lore words are always fine. Names with a capital letter are skipped
# automatically; list lower-case game and lore words in lore_words.txt next to this script,
# one per line (lines starting with # are ignored).
LORE_WORDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lore_words.txt")


def load_lore_words():
    try:
        with open(LORE_WORDS_FILE, encoding="utf-8") as f:
            return {w.strip().lower() for w in f if w.strip() and not w.startswith("#")}
    except FileNotFoundError:
        return set()


ALLOWED_RARE = load_lore_words()

# (label, regex, limit, note). limit None = report only.
WATCHED = [
    ("Simile (any kind)",
     r"\blike (?:a|an|the|some|someone|something)\b|\bas if\b|\bas though\b|"
     r"\bthe way (?:a|an|the|some|someone|something|she|he|it|they|you|one)\b",
     10, "also: never two in one paragraph"),
    ("'the way…' simile",
     r"\bthe way (?:a|an|the|some|someone|something|she|he|it|they|you|one)\b", 3, ""),
    ("Correction pattern",
     r"(?:^|(?<=[.!?]\s)|(?<=[.!?][\"”’]\s))Not [^.!?\n]{1,80}[.!?]|\bnot [^.!?\n]{1,60}, but\b",
     3, "'Not X. Y.' / 'Not X, but Y.'"),
    ("Wry tag (candidates)", r",\s*which was (?:a|an|the|something)\b", 1, "check by hand"),
    ("'Different question'", r"\bdifferent question\b", 1, ""),
    ("Frost", r"\bfrost\w*", 1, ""),
    ("Heartbeat", r"\bheart\s?beats?\b|\bheartbeat\w*", 1, ""),
    ("'Lit from inside'", r"\blit from (?:inside|within)\b", 1, ""),
    ("'For a long time/moment'", r"\bfor a long (?:time|moment)\b", 2, ""),
    ("'For a moment/while/time' (all)", r"\bfor a (?:long )?(?:moment|while|time)\b", 3,
     "includes the line above"),
    ("Body knowing: 'could not have said'", r"\bcould(?: not|n't) have said\b", 1, ""),
    ("Body knowing: 'didn't know why'", r"\bdid(?: not|n't) know why\b", 1, ""),
    ("Body knowing: 'without being told/asked'", r"\bwithout being (?:told|asked)\b", 1, ""),
    ("Body knowing: 'before she did'", r"\bbefore she did\b", 1, ""),
    ("Body knowing: 'the hands knew'", r"\bhands knew\b", 1, ""),
    ("'…and nothing else.'", r"\band nothing else[.!?]", 1, ""),
    ("Flame heat in her chest (candidates)",
     r"\bheat (?:in|inside) her\b|\bheat in her chest\b", 3, "check by hand: a different verb each time"),
]

GAME_WORDS = [
    r"\bquests?\b", r"\blevel(?:s|led|ed|ing)?\b", r"\bXP\b", r"\bskill points?\b",
    r"\bspawn\w*", r"\bloot\w*", r"\bfast[- ]travel\w*", r"\bShroud timer\b",
]

BODY_KNOWING = [label for label, *_ in WATCHED if label.startswith("Body knowing")]


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def strip_markup(text):
    # Drop front matter and HTML comments but keep line positions.
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group().count("\n"), text, flags=re.S)
    # Drop navigation lines (links only, joined by "·") so they count neither as words nor as a paragraph.
    link = r"\[[^\]]*\]\([^)]*\)"
    text = re.sub(rf"^[ \t]*{link}(?:[ \t]*·[ \t]*{link})*[ \t]*$", "", text, flags=re.M)
    return text


def paragraphs(text):
    out, start = [], 0
    for m in re.finditer(r"\n\s*\n", text):
        out.append((start, text[start:m.start()]))
        start = m.end()
    out.append((start, text[start:]))
    return [(s, p) for s, p in out if p.strip() and not p.lstrip().startswith("#")]


def sentences(par):
    par = re.sub(r"\s+", " ", par.strip())
    return [s for s in re.split(r"(?<=[.!?])[\"”’]?\s+(?=[\"“‘]?[A-Z])", par) if s]


def first_word(sentence):
    m = re.match(r"[\"“‘(*_]*([A-Za-z']+)", sentence)
    return m.group(1).lower() if m else ""


def syllables(word):
    word = word.lower()
    groups = re.findall(r"[aeiouy]+", word)
    n = len(groups)
    if word.endswith("e") and n > 1 and not word.endswith(("le", "ee", "ye")):
        n -= 1
    return max(n, 1)


def readability(paras_with_lines):
    all_sents, long_sents, fragments = [], [], 0
    for ln, par in paras_with_lines:
        for s in sentences(par):
            words = re.findall(r"[A-Za-z'’-]+", s)
            if not words:
                continue
            all_sents.append(words)
            if len(words) > LONG_SENTENCE:
                long_sents.append((ln, len(words), s[:80]))
            if len(words) <= 3:
                fragments += 1
    n_words = sum(len(w) for w in all_sents)
    n_syll = sum(syllables(x) for w in all_sents for x in w)
    if not all_sents or not n_words:
        return None
    avg = n_words / len(all_sents)
    ease = 206.835 - 1.015 * avg - 84.6 * (n_syll / n_words)
    return dict(avg=avg, ease=ease, long=long_sents, fragments=fragments, n=len(all_sents))


def rare_words(text):
    try:
        from wordfreq import zipf_frequency
    except ImportError:
        return None
    found = {}
    for m in re.finditer(r"(?<![A-Za-z'’-])([a-z][a-z'’-]+)", text):
        w = m.group(1).strip("'’-")
        if len(w) < 4 or w in ALLOWED_RARE or w in found:
            continue
        if zipf_frequency(w, "en") < RARE_ZIPF:
            found[w] = line_of(text, m.start())
    return sorted(found.items(), key=lambda kv: kv[1])


def analyse(path):
    raw = open(path, encoding="utf-8").read()
    text = strip_markup(raw)
    words = len(re.findall(r"\b[\w'’-]+\b", re.sub(r"^#.*$", "", text, flags=re.M)))
    results = {}
    for label, rx, limit, note in WATCHED:
        flags = re.M if label == "Correction pattern" else re.I
        hits = [(line_of(text, m.start()), m.group()) for m in re.finditer(rx, text, flags=flags)]
        results[label] = (hits, limit, note)
    game = []
    for rx in GAME_WORDS:
        game += [(line_of(text, m.start()), m.group()) for m in re.finditer(rx, text, flags=re.I)]
    game.sort()

    simile_rx = WATCHED[0][1]
    double_simile_paras = []
    pronoun_runs = []
    pronoun_paras = 0
    paras = paragraphs(text)
    for start, par in paras:
        if len(re.findall(simile_rx, par, flags=re.I)) >= 2:
            double_simile_paras.append(line_of(text, start))
        sents = sentences(par)
        if sents and first_word(sents[0]) in VIEWPOINT_PRONOUNS:
            pronoun_paras += 1
        for a, b in zip(sents, sents[1:]):
            if first_word(a) in VIEWPOINT_PRONOUNS and first_word(b) in VIEWPOINT_PRONOUNS:
                pronoun_runs.append((line_of(text, start), b[:70]))
    read = readability([(line_of(text, st), p) for st, p in paras])
    rare = rare_words(text)
    return dict(words=words, results=results, game=game, double_simile_paras=double_simile_paras,
                read=read, rare=rare,
                pronoun_runs=pronoun_runs, pronoun_paras=pronoun_paras, n_paras=len(paras))


def status(count, limit):
    if limit is None:
        return ""
    return "OVER" if count > limit else "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chapter")
    ap.add_argument("--previous", help="previous chapter, to catch wordings repeated across chapters")
    args = ap.parse_args()

    a = analyse(args.chapter)
    print(f"# Mechanical checks: {args.chapter}\n")
    lo, hi = WORD_RANGE
    wstat = "ok" if lo <= a["words"] <= hi else ("SHORT" if a["words"] < lo else "LONG (split?)")
    print(f"- Words: {a['words']} (target {lo:,}–{hi:,}): {wstat}")
    ratio = a["pronoun_paras"] / a["n_paras"] if a["n_paras"] else 0
    pstat = "ok" if ratio <= 1 / 3 else "OVER"
    print(f"- Paragraphs opening with the viewpoint pronoun: {a['pronoun_paras']} of {a['n_paras']}"
          f" ({ratio:.0%}, limit 33%): {pstat}")
    print(f"- Consecutive sentences opening with the viewpoint pronoun: {len(a['pronoun_runs'])}"
          f" {'ok' if not a['pronoun_runs'] else 'OVER'}")
    for ln, s in a["pronoun_runs"]:
        print(f"    - paragraph at line {ln}: “{s}…”")
    print(f"- Paragraphs with two or more similes: {len(a['double_simile_paras'])}"
          f" {'ok' if not a['double_simile_paras'] else 'OVER'}"
          + (f" (lines {', '.join(map(str, a['double_simile_paras']))})" if a['double_simile_paras'] else ""))
    print(f"- Game words (check whether they are in narration): {len(a['game'])}"
          f" {'ok' if not a['game'] else 'CHECK'}")
    for ln, w in a["game"]:
        print(f"    - line {ln}: {w}")

    r = a["read"]
    if r:
        print("\n## Readability (readers whose first language is not English)\n")
        estat = "ok" if r["ease"] >= READING_EASE_TARGET else "CHECK"
        print(f"- Flesch reading ease: {r['ease']:.0f} (target {READING_EASE_TARGET} or higher): {estat}")
        print(f"- Average sentence length: {r['avg']:.1f} words")
        print(f"- Sentences over {LONG_SENTENCE} words: {len(r['long'])}")
        for ln, n, sx in r["long"]:
            print(f"    - paragraph at line {ln} ({n} words): “{sx}…”")
        print(f"- Very short sentences and fragments (3 words or fewer): {r['fragments']} of {r['n']}"
              f" ({r['fragments'] / r['n']:.0%})")
    if a["rare"] is None:
        print("- Rare words: skipped (install with: pip install wordfreq)")
    else:
        print(f"- Rare words (check each is needed and clear from context): {len(a['rare'])}")
        for w, ln in a["rare"]:
            print(f"    - line {ln}: {w}")

    print("\n## Watched phrases\n")
    print("| Habit | Count | Limit | Status | Lines |")
    print("| --- | --- | --- | --- | --- |")
    for label, (hits, limit, note) in a["results"].items():
        lines = ", ".join(str(ln) for ln, _ in hits[:15]) + (" …" if len(hits) > 15 else "")
        lab = label + (f" ({note})" if note else "")
        print(f"| {lab} | {len(hits)} | {limit} | {status(len(hits), limit)} | {lines} |")

    if args.previous:
        p = analyse(args.previous)
        repeated = [lab for lab in BODY_KNOWING if a["results"][lab][0] and p["results"][lab][0]]
        print("\n## Repeated from the previous chapter\n")
        if repeated:
            for lab in repeated:
                print(f"- {lab}: used in both chapters (vary the wording)")
        else:
            print("- No 'body knowing' wording repeated from the previous chapter.")


if __name__ == "__main__":
    sys.exit(main())
