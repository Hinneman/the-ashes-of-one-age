"""Find wording that repeats across the novel's chapters.

Usage:
  python -X utf8 .claude/skills/varied-wording/repeats.py --chapter chapters/17-x.md
  python -X utf8 .claude/skills/varied-wording/repeats.py --book [--min 4]

--chapter: every phrase in that chapter that also appears in at least two other
           chapters, plus how each tic family stands book-wide and in this chapter.
--book:    every phrase used in at least --min places across at least two chapters,
           plus the tic families book-wide.

The script finds candidates; most phrases it lists are ordinary English. Judge each one.
"""
import argparse, glob, os, re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

STOP = set("""a an the and or but of to in on at by for with from as is was were be been it its it's he she
his her him they them their we us our you your i me my that this there then than so not no
had has have did do does would could should will can into out up down over off one all what
who which when where how if just only very too said says say""".split())


def load_lines(name):
    path = os.path.join(HERE, name)
    out = []
    for line in open(path, encoding="utf-8-sig"):
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def chapter_files():
    files = glob.glob(os.path.join(ROOT, "chapters", "*.md"))
    return sorted(f for f in files if not f.endswith("README.md"))


def chapter_id(path):
    return os.path.basename(path).split("-")[0]


def prose_lines(path):
    for ln, line in enumerate(open(path, encoding="utf-8"), 1):
        if line.startswith(("[", "#", "---")) or not line.strip():
            continue
        yield ln, line


def ngrams(files, allowed):
    occ = defaultdict(list)
    for f in files:
        ch = chapter_id(f)
        for ln, line in prose_lines(f):
            words = re.findall(r"[a-zA-Z']+", line.lower())
            for n in range(3, 8):
                for i in range(len(words) - n + 1):
                    g = words[i:i + n]
                    if len([w for w in g if w not in STOP]) < 2:
                        continue
                    phrase = " ".join(g)
                    if any(a in phrase or phrase in a for a in allowed):
                        continue
                    occ[phrase].append((ch, ln))
    return occ


def prune(cands):
    """Drop a phrase contained in a longer one with the same places."""
    kept = []
    for p in sorted(cands, key=lambda p: -len(p.split())):
        if any(p in q and len(cands[q]) == len(cands[p]) for q in kept):
            continue
        kept.append(p)
    return sorted(kept, key=lambda p: (-len(cands[p]), p))


def families(files):
    fams = []
    for line in load_lines("families.txt"):
        name, limit, rx = [x.strip() for x in line.split("|", 2)]
        fams.append((name, int(limit), re.compile(rx, re.I)))
    hits = {name: [] for name, _, _ in fams}
    for f in files:
        ch = chapter_id(f)
        for ln, line in prose_lines(f):
            for name, _, rx in fams:
                m = rx.search(line)  # one hit per family per line
                if m:
                    hits[name].append((ch, ln, m.group(0)))
    return fams, hits


# --- Single words: echoes, workhorse verbs, distinctive words -------------------------

ECHO_WINDOW = 20        # words: the same word twice within this distance is an echo
ECHO_MAX_FREQ = 40      # words used more often than this in the book are its vocabulary
DISTINCT_MAX_FREQ = 6   # a "distinctive" word is used at most this often in the book...
DISTINCT_MIN_CHAPTERS = 3  # ...but turns up in at least this many chapters
WORKHORSE = """looked looking turned stood went held came put took felt saw seemed began started
got nodded smiled sighed shrugged glanced stared reached watched waited moved""".split()
WORKHORSE_MIN = 6       # flag a verb only from this count in the chapter...
WORKHORSE_RATIO = 1.6   # ...and at this multiple of its rate in the other chapters


def norm(w):
    w = w.lower()
    if w.endswith("'s"):
        w = w[:-2]
    return w


def narration_tokens(path):
    """(line, word, capitalised) for narration: dialogue and italics removed."""
    out = []
    for ln, line in prose_lines(path):
        text = re.sub(r'"[^"]*"', " ", line)
        text = re.sub(r"\*[^*]*\*", " ", text)
        for m in re.finditer(r"[A-Za-z']+", text):
            word = m.group(0).strip("'")
            if not word:
                continue
            out.append((ln, norm(word), word[0].isupper()))
    return out


def word_stats(files):
    tokens = {chapter_id(f): narration_tokens(f) for f in files}
    freq, caps, chapters = defaultdict(int), defaultdict(int), defaultdict(set)
    for ch, toks in tokens.items():
        for _, w, cap in toks:
            freq[w] += 1
            caps[w] += cap
            chapters[w].add(ch)
    names = {w for w in freq if caps[w] == freq[w]}  # never written in lower case
    lore = set()
    lore_file = os.path.join(ROOT, ".claude", "skills", "chapter-review", "lore_words.txt")
    if os.path.exists(lore_file):
        for line in open(lore_file, encoding="utf-8-sig"):
            line = line.strip().lower()
            if line and not line.startswith("#"):
                lore.add(line)
    skip = STOP | names | lore
    return tokens, freq, chapters, skip


REFLEXIVE = set("himself herself itself themselves myself yourself ourselves".split())


def echoes(toks, freq, skip):
    """Runs of one word repeated within ECHO_WINDOW: (word, first line, last line, count)."""
    runs, last = [], {}
    for i, (ln, w, _) in enumerate(toks):
        if len(w) < 5 or w in skip or w in REFLEXIVE or w in WORKHORSE or freq[w] > ECHO_MAX_FREQ:
            continue
        if w in last and i - last[w][0] <= ECHO_WINDOW:
            run = last[w][1]
            run[2], run[3] = ln, run[3] + 1
        else:
            run = [w, ln, ln, 1]
            runs.append(run)
        last[w] = (i, run)
    return [tuple(r) for r in runs if r[3] > 1]


try:
    from wordfreq import zipf_frequency
except ImportError:
    zipf_frequency = None
RARE_ZIPF = 3.5  # with wordfreq: below this an English word counts as uncommon


def workhorse(tokens, target):
    rows = []
    def counts(toks):
        c = defaultdict(int)
        for _, w, _ in toks:
            if w in WORKHORSE:
                c[w] += 1
        return c, max(len(toks), 1)
    here, n_here = counts(tokens[target])
    others = defaultdict(int)
    n_others = 0
    for ch, toks in tokens.items():
        if ch == target:
            continue
        c, n = counts(toks)
        n_others += n
        for w, k in c.items():
            others[w] += k
    for w in WORKHORSE:
        k = here.get(w, 0)
        if k < WORKHORSE_MIN:
            continue
        rate = k * 1000 / n_here
        base = others.get(w, 0) * 1000 / max(n_others, 1)
        if base == 0 or rate >= WORKHORSE_RATIO * base:
            rows.append((w, k, rate, base))
    return rows


def distinctive(freq, chapters, skip, target=None):
    rows = []
    for w, n in freq.items():
        if len(w) < 5 or w in skip or n > DISTINCT_MAX_FREQ:
            continue
        if zipf_frequency is None or zipf_frequency(w, "en") >= RARE_ZIPF:
            continue
        chs = chapters[w]
        if len(chs) < DISTINCT_MIN_CHAPTERS or (target and target not in chs):
            continue
        rows.append((w, n, sorted(chs)))
    return sorted(rows, key=lambda r: (-len(r[2]), r[0]))


def single_words(files, target):
    tokens, freq, chapters, skip = word_stats(files)
    targets = [target] if target else sorted(tokens)

    print(f"\n# Word echoes (the same word twice within {ECHO_WINDOW} words of narration)\n")
    for ch in targets:
        found = echoes(tokens[ch], freq, skip)
        if not found:
            continue
        def where(a, b):
            return f"line {a}" if a == b else f"lines {a}–{b}"
        if target:
            for w, a, b, n in found:
                print(f"- {w} ×{n}: {where(a, b)}")
        else:
            print(f"- {ch}: {len(found)}: " + ", ".join(f"{w} ×{n} ({a})" for w, a, b, n in found))

    print(f"\n# Workhorse verbs ({WORKHORSE_RATIO}× their rate in the other chapters, "
          f"at least {WORKHORSE_MIN})\n")
    for ch in targets:
        for w, k, rate, base in workhorse(tokens, ch):
            print(f"- {ch}: '{w}' {k} times ({rate:.1f} per 1,000 words; elsewhere {base:.1f})")

    print(f"\n# Distinctive words (at most {DISTINCT_MAX_FREQ} uses in the book, "
          f"in {DISTINCT_MIN_CHAPTERS} or more chapters)\n")
    if zipf_frequency is None:
        print("(skipped: needs wordfreq to tell rare words from common ones. "
              "pip install wordfreq)\n")
    for w, n, chs in distinctive(freq, chapters, skip, target):
        print(f"- {w}: {n} uses in {', '.join(chs)}")


def gate(chapter):
    """Commit gate for one chapter. Returns 1 if a family is over its limit."""
    files = chapter_files()
    target = chapter_id(os.path.abspath(chapter))
    exceptions = set()
    for line in load_lines("exceptions.txt"):
        ch, name = [x.strip() for x in line.split("|", 1)]
        exceptions.add((ch, name))
    fams, hits = families(files)
    blocked = False
    name_of_file = os.path.basename(chapter)
    for name, limit, _ in fams:
        h = hits[name]
        here = [x for x in h if x[0] == target]
        if not here:
            continue
        by_wording = defaultdict(set)
        for c, _, t in h:
            by_wording[t.lower()].add(c)
        if len(here) > limit and (target, name) not in exceptions:
            blocked = True
            places = ", ".join(f"line {l} '{t}'" for _, l, t in here)
            print(f"BLOCK {name_of_file}: '{name}' {len(here)} times (limit {limit}): {places}")
        for _, l, t in here:
            users = sorted(by_wording[t.lower()])
            # the first two chapters (in book order) to use a wording may keep it
            if len(users) > 2 and target not in users[:2]:
                others = [c for c in users if c != target]
                print(f"warn  {name_of_file}: line {l} '{t}' is spent (also in chapters {', '.join(others)})")
    return 1 if blocked else 0


def fmt(places):
    return ", ".join(f"{c}:{l}" for c, l in places)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--chapter")
    g.add_argument("--book", action="store_true")
    ap.add_argument("--min", type=int, default=4, help="--book: minimum number of places")
    ap.add_argument("--gate", action="store_true",
                    help="with --chapter, for the commit hook: families only; exit 1 on OVER")
    args = ap.parse_args()
    if args.gate:
        if not args.chapter:
            raise SystemExit("--gate needs --chapter")
        raise SystemExit(gate(args.chapter))

    files = chapter_files()
    allowed = [a.lower() for a in load_lines("callbacks.txt")]
    target = None
    if args.chapter:
        target = chapter_id(os.path.abspath(args.chapter))
        if target not in {chapter_id(f) for f in files}:
            raise SystemExit(f"not a chapter in chapters/: {args.chapter}")

    # Tic families
    fams, hits = families(files)
    chapters = [target] if target else sorted({chapter_id(f) for f in files})
    print("# Tic families (per-chapter limit; each exact wording in at most two chapters)\n")
    if not target:
        print("Only chapters over a family's limit are listed; spent wordings follow the table.\n")
    print("| Family | Chapter | Count | Limit | Status | Places, and other chapters with the same wording |")
    print("| --- | --- | --- | --- | --- | --- |")
    spent_all = []
    for name, limit, _ in fams:
        h = hits[name]
        by_wording = defaultdict(set)
        for c, _, t in h:
            by_wording[t.lower()].add(c)
        for w, chs in sorted(by_wording.items()):
            if len(chs) > 2:
                spent_all.append(f"'{w}' ({name}): {', '.join(sorted(chs))}")
        for ch in chapters:
            here = [x for x in h if x[0] == ch]
            if not here:
                continue
            spent = [t for _, _, t in here if len(by_wording[t.lower()]) > 2]
            over = len(here) > limit
            status = "OVER" if over else ("SPENT" if spent else "ok")
            if not target and not over:
                continue
            places = "; ".join(
                f"{l} '{t}'" + (f" (also {', '.join(sorted(by_wording[t.lower()] - {ch}))})"
                                if len(by_wording[t.lower()]) > 1 else "")
                for _, l, t in here)
            print(f"| {name} | {ch} | {len(here)} | {limit} | {status} | {places} |")
    if not target and spent_all:
        print("\n# Spent wordings (already in three or more chapters: don't use them again)\n")
        for s in spent_all:
            print(f"- {s}")

    # Repeated phrases
    occ = ngrams(files, allowed)
    if target:
        cands = {p: v for p, v in occ.items()
                 if any(c == target for c, _ in v)
                 and len({c for c, _ in v if c != target}) >= 2}
        print(f"\n# Phrases in chapter {target} already used in two or more other chapters\n")
    else:
        cands = {p: v for p, v in occ.items()
                 if len(v) >= args.min and len({c for c, _ in v}) >= 2}
        print(f"\n# Phrases used in {args.min} or more places across chapters\n")
    for p in prune(cands):
        print(f"{len(cands[p]):3}  {p}  |  {fmt(cands[p])}")

    single_words(files, target)


if __name__ == "__main__":
    main()
