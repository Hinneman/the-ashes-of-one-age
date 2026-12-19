"""Build the book's wrap-around cover (back, spine, front) as a print PDF.

Usage:  python book/build_cover.py [--spine-mm 9.4] [--bleed-mm 3.175]
        python book/build_cover.py --spine-mm 15.88 --size-mm 356.49 254.51

Title, subtitle and author come from book/title.md, the back text from
book/back-cover.md. Without --spine-mm the spine width is estimated from the
page count of book/out/the-ashes-of-one-age.pdf (build that first); for print,
take the exact width from the printer's cover calculator and pass it here.
For a printer that states the whole cover size (Lulu shows "Dimensions" and
"Spine Width"), pass both: the edge allowance follows from them, which covers
a hardcover's turn-in as well as a paperback's bleed.
Needs Google Chrome and the markdown-it-py package, like build_pdf.py.

--a3 also writes cover-a3.pdf: the cover at actual size in the middle of an
A3 landscape sheet, with crop marks at the trim and fold marks at the spine,
to print at home or at a copy shop (one-sided, actual size) and cut out. For a
home-printed booklet, measure the stacked groups and pass that as --spine-mm.
Needs pypdf.
"""

import argparse
import html
import math
import random
import re
import subprocess

from build_pdf import BOOK, OUT, PDF_NAME, find_chrome, md

TRIM_W, TRIM_H = 148.0, 210.0  # A5, in mm
STANDARD_BLEED = 3.175  # 0.125 in, a paperback's bleed
MM_PER_PAGE = 0.0572  # rough thickness of one page of 80 g/m2 paper; check with the printer
SPINE_TEXT_MIN = 6.0  # narrower spines carry no text
AUTHOR_TOP = 112.0  # the author's name on the front, from the top of the trim: above the glow, so it needs no shadow


def px_up(mm):
    """Chrome sizes pages in whole CSS pixels and then rounds to whole points: round up and
    add a margin of 4 px, so the art covers the exact size that set_page_size crops to."""
    return math.ceil(mm / 25.4 * 96) + 4


def set_page_size(pdf, width_mm, height_mm):
    """Write the exact page size into the PDF, cropping the margin px_up added.

    The new /MediaBox is padded to the old one's length, so the PDF's byte
    offsets stay valid.
    """
    data = pdf.read_bytes()
    m = re.search(rb"/MediaBox\s*\[[^\]]*\]", data)
    if not m:
        raise SystemExit("No /MediaBox in the cover PDF; can't set its exact size.")
    w_pt, h_pt = width_mm / 25.4 * 72, height_mm / 25.4 * 72
    old = m.group(0)
    # PDF counts from the bottom-left and Chrome lays the art out from the top-left:
    # keep the top edge where Chrome put it and crop the extra at the right and bottom.
    old_h = float(old.split(b"[")[1].rstrip(b"]").split()[3])
    new = f"/MediaBox [0 {old_h - h_pt:.2f} {w_pt:.2f} {old_h:.2f}".encode()
    if len(new) + 1 > len(old):
        raise SystemExit("Can't set the exact page size in place; the PDF keeps Chrome's size.")
    new = new + b" " * (len(old) - len(new) - 1) + b"]"
    pdf.write_bytes(data[: m.start()] + new + data[m.end():])


def page_count(pdf):
    data = pdf.read_bytes()
    return len(re.findall(rb"/Type\s*/Page(?!s)", data))


def embers(width, front_x0, author_band, margin, rng):
    """SVG circles for sparks: dense along the foot of the front, sparse elsewhere.

    The sparks are laid out as for a paperback with standard bleed, then moved
    down by the extra edge allowance, so they sit at the foot of the visible
    front whatever is folded around the boards.
    """
    height = TRIM_H + 2 * STANDARD_BLEED
    dy = margin - STANDARD_BLEED
    author_band = (author_band[0] - dy, author_band[1] - dy)
    parts = []
    # A bed of glowing ash along the bottom of the front.
    for _ in range(420):
        x = front_x0 + rng.uniform(-4, width - front_x0 + 4)
        y = height - rng.gauss(0, 7)  # half falls below the trim, into the bleed or turn-in
        r = rng.uniform(0.15, 0.7)
        o = rng.uniform(0.25, 0.9)
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="url(#hot)" opacity="{o:.2f}"/>')
    # Sparks rising: more near the bottom, thinning out upward.
    for _ in range(140):
        x = front_x0 + rng.uniform(5, TRIM_W)
        y = height - rng.expovariate(1 / 45)
        if y < 20:
            continue
        r = rng.uniform(0.25, 1.1) * (0.5 + y / height)
        o = rng.uniform(0.35, 1.0) * (0.3 + 0.7 * y / height)
        if abs(x - (front_x0 + TRIM_W / 2)) < 30 and author_band[0] < y < author_band[1]:
            continue  # keep the author's name clear
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="url(#hot)" opacity="{o:.2f}" filter="url(#glow)"/>')
    # A few stray sparks drifting over the spine and back.
    for _ in range(26):
        x = rng.uniform(0, front_x0)
        y = height - rng.expovariate(1 / 30)
        if y < 30:
            continue
        r = rng.uniform(0.2, 0.6)
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="url(#hot)" opacity="{rng.uniform(0.2, 0.6):.2f}" filter="url(#glow)"/>')
    return f'<g transform="translate(0 {dy:.2f})">' + "\n".join(parts) + "</g>"


def build(spine, bleed, size=None):
    lines = [l.strip() for l in (BOOK / "title.md").read_text(encoding="utf-8").splitlines() if l.strip()]
    title = lines[0].lstrip("# ").strip()
    subtitle = lines[1] if len(lines) > 1 else ""
    author = lines[2] if len(lines) > 2 else ""
    back = md.render((BOOK / "back-cover.md").read_text(encoding="utf-8"))

    width, height = size or (2 * bleed + 2 * TRIM_W + spine, 2 * bleed + TRIM_H)
    spine_x0 = (width - spine) / 2  # the design is centred on the spine
    back_x0 = spine_x0 - TRIM_W
    front_x0 = spine_x0 + spine
    rng = random.Random(512)

    m = re.match(r"(?i)(the ashes of)\s+(.*)", title)
    title_html = (
        f"<span>{html.escape(m.group(1))}</span><span>{html.escape(m.group(2))}</span>" if m else html.escape(title)
    )
    spine_html = ""
    if spine >= SPINE_TEXT_MIN:
        spine_html = (
            f'<div class="spine" style="left:{spine_x0}mm;width:{spine}mm;top:{bleed}mm;height:{TRIM_H}mm">'
            f'<div class="spine-text"><span class="s-title">{html.escape(title)}</span>'
            f'<span class="s-author">{html.escape(author)}</span></div></div>'
        )

    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Cover</title><style>
@page {{ size: {px_up(width)}px {px_up(height)}px; margin: 0; }}
html, body {{ margin: 0; padding: 0; overflow: hidden; }}
html {{ background: #0c0a09; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{
  width: {width}mm; height: {height}mm; position: relative; overflow: hidden;
  background: #0c0a09;
  font-family: "Palatino Linotype", "Book Antiqua", "P052", Georgia, serif;
  color: #efe6d6;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}}
.glow {{
  position: absolute; left: {front_x0 - 20}mm; width: {width - front_x0 + 20}mm; bottom: 0; height: {95 + bleed - STANDARD_BLEED:.2f}mm;
  background: radial-gradient(ellipse {0.6 * (width - front_x0 + 20):.2f}mm 71.25mm at 50% 95mm, rgba(255,110,30,0.55), rgba(200,60,10,0.18) 45%, rgba(12,10,9,0) 75%);
}}
.glow-back {{
  position: absolute; left: 0; width: {spine_x0}mm; bottom: 0; height: {60 + bleed - STANDARD_BLEED:.2f}mm;
  background: radial-gradient(ellipse {0.7 * spine_x0:.2f}mm 36mm at 60% 60mm, rgba(255,100,30,0.16), rgba(12,10,9,0) 70%);
}}
svg {{ position: absolute; left: 0; top: 0; }}
.front {{ position: absolute; left: {front_x0}mm; top: {bleed}mm; width: {TRIM_W}mm; height: {TRIM_H}mm; text-align: center; }}
.front h1 {{
  margin: 46mm 0 0; font-weight: normal; font-size: 27pt; line-height: 1.25;
  letter-spacing: 0.16em; text-transform: uppercase; color: #f3ead9;
}}
.front h1 span {{ display: block; }}
.front .rule {{ width: 22mm; height: 0.3mm; margin: 8mm auto 6mm; background: #c9772f; }}
.front .subtitle {{ font-style: italic; font-size: 11.5pt; color: #d9c9b0; letter-spacing: 0.03em; }}
.front .author {{
  position: absolute; left: 0; right: 0; top: {AUTHOR_TOP}mm; margin: 0;
  font-size: 11pt; letter-spacing: 0.3em; text-transform: uppercase; color: #f3ead9;
}}
.back {{ position: absolute; left: {back_x0 + 18}mm; top: {bleed + 32}mm; width: {TRIM_W - 36}mm; }}
.back p {{ margin: 0 0 4.5mm; font-size: 10.5pt; line-height: 1.5; color: #e6dccb; text-align: left; }}
.back p:last-child {{ margin-top: 10mm; font-size: 8pt; color: #a8998a; }}
.spine {{ position: absolute; display: flex; align-items: center; justify-content: center; }}
.spine-text {{
  writing-mode: vertical-rl; white-space: nowrap; display: flex; align-items: center; gap: 14mm;
  font-size: {min(9.5, spine * 1.05):.1f}pt; letter-spacing: 0.18em; text-transform: uppercase; color: #f3ead9;
}}
.spine-text .s-author {{ color: #c9772f; }}
</style></head><body>
<div class="glow-back"></div>
<div class="glow"></div>
<svg width="{width}mm" height="{height}mm" viewBox="0 0 {width} {height}">
<defs>
<radialGradient id="hot"><stop offset="0" stop-color="#fff1c4"/><stop offset="0.45" stop-color="#ffab45"/><stop offset="1" stop-color="#e2501a"/></radialGradient>
<filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="0.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
{embers(width, front_x0, (bleed + AUTHOR_TOP - 6, bleed + AUTHOR_TOP + 10), bleed, rng)}
</svg>
<div class="back">{back}</div>
{spine_html}
<div class="front">
<h1>{title_html}</h1>
<div class="rule"></div>
<div class="subtitle">{html.escape(subtitle)}</div>
<div class="author">{html.escape(author)}</div>
</div>
</body></html>"""


A3_LANDSCAPE = (420.0, 297.0)  # in mm
MARK_GAP, MARK_LEN = 1.0, 8.0  # marks start this far outside the cover's edge, and are this long (mm)


def pt(mm):
    return mm / 25.4 * 72


def on_a3(cover_pdf, a3_pdf, size, spine):
    """Place the cover in the middle of an A3 landscape sheet, with crop and fold marks.

    The cover PDF carries a little art past its MediaBox (see px_up), and pypdf
    doesn't clip a merged page, so the sheet outside the cover's edge is painted
    white again before the marks go on.
    """
    from pypdf import PageObject, PdfReader, PdfWriter, Transformation
    from pypdf.generic import DecodedStreamObject

    sheet_w, sheet_h = A3_LANDSCAPE
    w, h = size
    if w + 2 * (MARK_GAP + MARK_LEN) > sheet_w or h + 2 * (MARK_GAP + MARK_LEN) > sheet_h:
        raise SystemExit(f"The cover ({w:.1f} x {h:.1f} mm) and its marks don't fit on A3; cover-a3.pdf not written.")
    x0, y0 = (sheet_w - w) / 2, (sheet_h - h) / 2  # the cover's edge on the sheet, from the bottom left
    x1, y1 = x0 + w, y0 + h
    edge_x = (w - 2 * TRIM_W - spine) / 2  # edge allowance outside the trim, left and right
    edge_y = (h - TRIM_H) / 2
    trim_x = (x0 + edge_x, x1 - edge_x)
    trim_y = (y0 + edge_y, y1 - edge_y)
    folds = (sheet_w / 2 - spine / 2, sheet_w / 2 + spine / 2)

    cover = PdfReader(cover_pdf).pages[0]
    box = cover.mediabox
    writer = PdfWriter()
    sheet = writer.add_blank_page(pt(sheet_w), pt(sheet_h))
    sheet.merge_transformed_page(
        cover, Transformation().translate(pt(x0) - float(box.left), pt(y0) - float(box.bottom))
    )

    def rect(x, y, rw, rh):
        return f"{pt(x):.2f} {pt(y):.2f} {pt(rw):.2f} {pt(rh):.2f} re"

    def line(xa, ya, xb, yb):
        return f"{pt(xa):.2f} {pt(ya):.2f} m {pt(xb):.2f} {pt(yb):.2f} l"

    ops = ["1 g",
           rect(0, 0, sheet_w, y0), rect(0, y1, sheet_w, sheet_h - y1),
           rect(0, y0, x0, h), rect(x1, y0, sheet_w - x1, h), "f",
           "0 G 0.25 w"]
    near, far = MARK_GAP, MARK_GAP + MARK_LEN
    for x in trim_x:  # crop marks: short vertical lines above and below each trim corner
        ops += [line(x, y1 + near, x, y1 + far), line(x, y0 - near, x, y0 - far)]
    for y in trim_y:  # and short horizontal lines beside them
        ops += [line(x0 - near, y, x0 - far, y), line(x1 + near, y, x1 + far, y)]
    ops.append("S")
    if spine > 0:  # fold marks at the spine's edges, dashed so they don't read as cuts
        ops.append("[2 2] 0 d")
        for x in folds:
            ops += [line(x, y1 + near, x, y1 + far), line(x, y0 - near, x, y0 - far)]
        ops.append("S")
    stream = DecodedStreamObject()
    stream.set_data("\n".join(ops).encode())
    marks = PageObject.create_blank_page(width=pt(sheet_w), height=pt(sheet_h))
    marks.replace_contents(stream)
    sheet.merge_page(marks)
    writer.write(a3_pdf)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spine-mm", type=float, help="spine width in mm, from the printer's cover calculator")
    ap.add_argument("--bleed-mm", type=float, default=STANDARD_BLEED, help="bleed on each outer edge (default 3.175 mm = 0.125 in)")
    ap.add_argument(
        "--size-mm", type=float, nargs=2, metavar=("WIDTH", "HEIGHT"),
        help="whole cover size the printer asks for (e.g. Lulu's 'Dimensions'); needs --spine-mm. "
        "The edge allowance (bleed, plus the turn-in on a hardcover) is worked out from it.",
    )
    ap.add_argument("--a3", action="store_true", help="also write cover-a3.pdf: the cover on an A3 sheet with crop marks, to print and cut out")
    args = ap.parse_args()

    if args.size_mm:
        if args.spine_mm is None:
            raise SystemExit("--size-mm needs --spine-mm as well.")
        w, h = args.size_mm
        args.bleed_mm = round((h - TRIM_H) / 2, 3)
        panel = (w - args.spine_mm - 2 * args.bleed_mm) / 2
        if abs(panel - TRIM_W) > 1:
            raise SystemExit(
                f"That size gives front and back panels {panel:.1f} mm wide, not {TRIM_W} mm (A5). "
                "Check the book size chosen at the printer."
            )

    if args.spine_mm is not None:
        spine = args.spine_mm
        note = "given"
    else:
        interior = OUT / PDF_NAME
        if not interior.exists():
            raise SystemExit("Build the interior first (python book/build_pdf.py), or pass --spine-mm.")
        pages = page_count(interior)
        spine = round(pages * MM_PER_PAGE, 2)
        note = f"estimated from {pages} pages"

    OUT.mkdir(exist_ok=True)
    html_path = OUT / "cover.html"
    pdf_path = OUT / "cover.pdf"
    size = tuple(args.size_mm) if args.size_mm else (2 * args.bleed_mm + 2 * TRIM_W + spine, 2 * args.bleed_mm + TRIM_H)
    html_path.write_text(build(spine, args.bleed_mm, size), encoding="utf-8")
    subprocess.run(
        [find_chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
         f"--print-to-pdf={pdf_path}", html_path.as_uri()],
        check=True, capture_output=True,
    )
    set_page_size(pdf_path, *size)
    print(f"Wrote {pdf_path} (spine {spine} mm, {note}; edge allowance {args.bleed_mm} mm)")
    if args.a3:
        a3_path = OUT / "cover-a3.pdf"
        on_a3(pdf_path, a3_path, size, spine)
        print(f"Wrote {a3_path} (print one-sided on A3 landscape at actual size; cut at the crop marks)")


if __name__ == "__main__":
    main()
