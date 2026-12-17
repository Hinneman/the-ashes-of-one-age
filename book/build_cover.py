"""Build the book's wrap-around cover (back, spine, front) as a print PDF.

Usage:  python book/build_cover.py [--spine-mm 9.4] [--bleed-mm 3.175]

Title, subtitle and author come from book/title.md, the back text from
book/back-cover.md. Without --spine-mm the spine width is estimated from the
page count of book/out/the-ashes-of-one-age.pdf (build that first); for print,
take the exact width from the printer's cover calculator and pass it here.
Needs Google Chrome and the markdown-it-py package, like build_pdf.py.
"""

import argparse
import html
import random
import re
import subprocess

from build_pdf import BOOK, OUT, PDF_NAME, find_chrome, md

TRIM_W, TRIM_H = 148.0, 210.0  # A5, in mm
MM_PER_PAGE = 0.0572  # rough thickness of one page of 80 g/m2 paper; check with the printer
SPINE_TEXT_MIN = 6.0  # narrower spines carry no text


def page_count(pdf):
    data = pdf.read_bytes()
    return len(re.findall(rb"/Type\s*/Page(?!s)", data))


def embers(width, height, front_x0, author_band, rng):
    """SVG circles for sparks: dense along the foot of the front, sparse elsewhere."""
    parts = []
    # A bed of glowing ash along the bottom of the front.
    for _ in range(420):
        x = front_x0 + rng.uniform(-4, width - front_x0 + 4)
        y = height - abs(rng.gauss(0, 7))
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
    return "\n".join(parts)


def build(spine, bleed):
    lines = [l.strip() for l in (BOOK / "title.md").read_text(encoding="utf-8").splitlines() if l.strip()]
    title = lines[0].lstrip("# ").strip()
    subtitle = lines[1] if len(lines) > 1 else ""
    author = lines[2] if len(lines) > 2 else ""
    back = md.render((BOOK / "back-cover.md").read_text(encoding="utf-8"))

    width = 2 * bleed + 2 * TRIM_W + spine
    height = 2 * bleed + TRIM_H
    back_x0 = bleed
    spine_x0 = bleed + TRIM_W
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
@page {{ size: {width}mm {height}mm; margin: 0; }}
html, body {{ margin: 0; padding: 0; overflow: hidden; }}
body {{
  width: {width}mm; height: {height}mm; position: relative; overflow: hidden;
  background: #0c0a09;
  font-family: "Palatino Linotype", "Book Antiqua", Georgia, serif;
  color: #efe6d6;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}}
.glow {{
  position: absolute; left: {front_x0 - 20}mm; width: {width - front_x0 + 20}mm; bottom: 0; height: 95mm;
  background: radial-gradient(ellipse 60% 75% at 50% 100%, rgba(255,110,30,0.55), rgba(200,60,10,0.18) 45%, rgba(0,0,0,0) 75%);
}}
.glow-back {{
  position: absolute; left: 0; width: {spine_x0}mm; bottom: 0; height: 60mm;
  background: radial-gradient(ellipse 70% 60% at 60% 100%, rgba(255,100,30,0.16), rgba(0,0,0,0) 70%);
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
  position: absolute; left: 0; right: 0; bottom: 23mm;
  font-size: 11pt; letter-spacing: 0.3em; text-transform: uppercase; color: #f3ead9;
  text-shadow: 0 0 2mm #0c0a09, 0 0 1mm #0c0a09;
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
{embers(width, height, front_x0, (height - bleed - 34, height - bleed - 20), rng)}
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spine-mm", type=float, help="spine width in mm, from the printer's cover calculator")
    ap.add_argument("--bleed-mm", type=float, default=3.175, help="bleed on each outer edge (default 3.175 mm = 0.125 in)")
    args = ap.parse_args()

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
    html_path.write_text(build(spine, args.bleed_mm), encoding="utf-8")
    subprocess.run(
        [find_chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
         f"--print-to-pdf={pdf_path}", html_path.as_uri()],
        check=True, capture_output=True,
    )
    print(f"Wrote {pdf_path} (spine {spine} mm, {note}; bleed {args.bleed_mm} mm)")


if __name__ == "__main__":
    main()
