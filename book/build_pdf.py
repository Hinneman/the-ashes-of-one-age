"""Build the novel as a PDF: front matter from book/, chapters from chapters/.

Usage:  python book/build_pdf.py [--with-drafts] [--booklet [SHEETS]]

Reading order comes from chapters/README.md; chapters marked (WIP) there are
left out unless --with-drafts is given. Part divider pages come from the
"## Part ..." headings in planning/outline.md. Needs Google Chrome (headless
printing) and the markdown-it-py package.

--booklet also writes the-ashes-of-one-age-booklet.pdf: the A5 pages two to an
A4 side, in booklet order, in groups of SHEETS sheets (default 4, so 16 pages)
to fold one inside the other. Print it double-sided, flip on short edge, at
actual size; fold each group in the middle and stack the groups. Needs pypdf.
"""

import argparse
import datetime
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"
CHAPTERS = ROOT / "chapters"
OUT = BOOK / "out"
PDF_NAME = "the-ashes-of-one-age.pdf"

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

md = MarkdownIt("commonmark", {"typographer": True}).enable(["strikethrough", "replacements", "smartquotes"])


def reading_order(with_drafts):
    """Chapter files in the order chapters/README.md lists them."""
    files = []
    for line in (CHAPTERS / "README.md").read_text(encoding="utf-8").splitlines():
        m = re.search(r"\]\(([^)]+\.md)\)", line)
        if not m:
            continue
        if "(WIP)" in line and not with_drafts:
            continue
        files.append(CHAPTERS / m.group(1))
    return files


def parts_from_outline():
    """Map the first chapter number of each part to (label, name)."""
    parts = {}
    current = None
    for line in (ROOT / "planning" / "outline.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"## (Part [A-Za-z]+): ([^(]+)", line)
        if m:
            current = (m.group(1).strip(), m.group(2).strip())
            continue
        m = re.match(r"### (\d+)\. ", line)
        if m and current:
            parts.setdefault(current, int(m.group(1)))
    return {first: part for part, first in parts.items()}


def chapter_number(path):
    m = re.match(r"(\d+)", path.name)
    return int(m.group(1)) if m else None


def strip_navigation(text):
    """Drop the trailing '---' and the previous/next links at the end of a chapter."""
    lines = text.rstrip().splitlines()
    while lines and (lines[-1].strip() == "" or re.match(r"^\[.*\]\(.*\.md\)", lines[-1].strip())):
        lines.pop()
    if lines and lines[-1].strip() == "---":
        lines.pop()
    return "\n".join(lines) + "\n"


def render_chapter(path, draft):
    text = strip_navigation(path.read_text(encoding="utf-8"))
    first, _, body = text.partition("\n")
    title = re.sub(r"\s*\(WIP\)\s*$", "", first.lstrip("# ").strip())
    m = re.match(r"(\d+)\.\s+(.*)", title)
    if m:
        heading = f'<div class="ch-num">{m.group(1)}</div><h1>{html.escape(m.group(2))}</h1>'
    else:
        heading = f"<h1>{html.escape(title)}</h1>"
    if draft:
        heading += '<p class="draft">Draft</p>'
    body_html = md.render(body)
    # The italic line right after the heading is the dateline.
    body_html = re.sub(r"^\s*<p><em>(.*?)</em></p>", r'<p class="dateline">\1</p>', body_html, count=1, flags=re.S)
    body_html = body_html.replace("<hr />", '<p class="break">*</p>')
    return f'<section class="chapter">{heading}{body_html}</section>'


def render_title():
    lines = [l.strip() for l in (BOOK / "title.md").read_text(encoding="utf-8").splitlines() if l.strip()]
    title = lines[0].lstrip("# ").strip()
    subtitle = lines[1] if len(lines) > 1 else ""
    author = lines[2] if len(lines) > 2 else ""
    return (
        '<section class="front title-page">'
        f"<h1>{html.escape(title)}</h1>"
        f'<p class="subtitle">{html.escape(subtitle)}</p>'
        f'<p class="author">{html.escape(author)}</p>'
        "</section>"
    )


def render_disclaimer():
    body = md.render((BOOK / "disclaimer.md").read_text(encoding="utf-8"))
    today = datetime.date.today()
    edition = f"Edition of {today.day} {today:%B %Y}"
    return f'<section class="front disclaimer">{body}<p class="edition">{edition}</p></section>'


def render_foreword():
    body = md.render((BOOK / "foreword.md").read_text(encoding="utf-8"))
    return f'<section class="front foreword">{body}</section>'


def render_part(label, name):
    return (
        '<section class="front part">'
        f'<p class="part-label">{html.escape(label)}</p>'
        f"<h1>{html.escape(name)}</h1>"
        "</section>"
    )


def build_html(with_drafts):
    parts = parts_from_outline()
    sections = [render_title(), render_disclaimer(), render_foreword()]
    shown_parts = set()
    for path in reading_order(with_drafts):
        number = chapter_number(path)
        # Part One opens before the first chapter, whatever its number.
        part = parts.get(number) if number is not None else None
        if not shown_parts and parts:
            part = parts[min(parts)]
        if part and part not in shown_parts:
            sections.append(render_part(*part))
            shown_parts.add(part)
        draft = "(WIP)" in path.read_text(encoding="utf-8").splitlines()[0]
        sections.append(render_chapter(path, draft))
    css = (BOOK / "book.css").read_text(encoding="utf-8")
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f"<title>The Ashes of One Age</title><style>{css}</style></head><body>"
        + "\n".join(sections)
        + "</body></html>"
    )


def find_chrome():
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    for name in ("chrome", "msedge", "google-chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("Chrome or Edge not found; it is needed to print the PDF.")


A4_LANDSCAPE = (841.89, 595.28)  # in points


def booklet_order(count, sheets):
    """Page indices for each printed side, as (left, right); None is a blank.

    The pages are cut into groups of `sheets` sheets (4 pages a sheet); the last
    group is as small as the remaining pages allow, padded with blanks at its end.
    Within a group, sheet i carries on its front the group's last page but 2i on
    the left and page 2i on the right, and on its back page 2i+1 on the left and
    the last page but 2i+1 on the right: the order for flipping on the short edge.
    """
    sides = []
    for start in range(0, count, 4 * sheets):
        size = min(4 * sheets, -(-(count - start) // 4) * 4)
        page = lambda i: start + i if start + i < count else None
        for i in range(size // 4):
            sides.append((page(size - 1 - 2 * i), page(2 * i)))
            sides.append((page(2 * i + 1), page(size - 2 - 2 * i)))
    return sides


def build_booklet(pdf_path, booklet_path, sheets):
    from pypdf import PdfReader, PdfWriter, Transformation

    pages = PdfReader(pdf_path).pages
    w, h = A4_LANDSCAPE
    pw = float(pages[0].mediabox.width)
    ph = float(pages[0].mediabox.height)
    if 2 * pw > w + 1 or ph > h + 1:
        sys.exit(f"The book's pages ({pw:.0f} x {ph:.0f} pt) don't fit two to an A4 side.")
    # The two pages meet at the fold in the middle; any spare paper goes to the outer edges.
    x_left, y = w / 2 - pw, (h - ph) / 2
    writer = PdfWriter()
    for left, right in booklet_order(len(pages), sheets):
        side = writer.add_blank_page(w, h)
        for index, x in ((left, x_left), (right, w / 2)):
            if index is not None:
                side.merge_transformed_page(pages[index], Transformation().translate(x, y))
    writer.write(booklet_path)
    return len(pages)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--with-drafts", action="store_true", help="include chapters marked (WIP)")
    ap.add_argument(
        "--booklet", type=int, nargs="?", const=4, metavar="SHEETS",
        help="also write an A4 booklet to print double-sided, in groups of SHEETS sheets (default 4)",
    )
    args = ap.parse_args()
    if args.booklet is not None and args.booklet < 1:
        ap.error("--booklet needs at least 1 sheet a group")
    with_drafts = args.with_drafts
    OUT.mkdir(exist_ok=True)
    html_path = OUT / "the-ashes-of-one-age.html"
    pdf_path = OUT / PDF_NAME
    html_path.write_text(build_html(with_drafts), encoding="utf-8")
    subprocess.run(
        [
            find_chrome(),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ],
        check=True,
        capture_output=True,
    )
    print(f"Wrote {pdf_path}")
    if args.booklet is not None:
        booklet_path = OUT / PDF_NAME.replace(".pdf", "-booklet.pdf")
        count = build_booklet(pdf_path, booklet_path, args.booklet)
        groups = -(-count // (4 * args.booklet))
        print(
            f"Wrote {booklet_path} ({count} pages in {groups} groups of up to {args.booklet} sheets; "
            "print double-sided, flip on short edge, actual size)"
        )


if __name__ == "__main__":
    main()
