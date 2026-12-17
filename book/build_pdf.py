"""Build the novel as a PDF: front matter from book/, chapters from chapters/.

Usage:  python book/build_pdf.py [--with-drafts]

Reading order comes from chapters/README.md; chapters marked (WIP) there are
left out unless --with-drafts is given. Part divider pages come from the
"## Part ..." headings in planning/outline.md. Needs Google Chrome (headless
printing) and the markdown-it-py package.
"""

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


def main():
    with_drafts = "--with-drafts" in sys.argv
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


if __name__ == "__main__":
    main()
