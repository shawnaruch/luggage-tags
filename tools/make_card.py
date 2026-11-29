"""Make a print-ready luggage tag card: a name on top, the tag's QR code, "SCAN IF FOUND".

Usage:
  python3 tools/make_card.py OUT_DIR TAG_ID "ARUCH" [--w 2.12] [--h 3.4] [--dpi 600]

Writes card-<TAG_ID>.png and .pdf at exact size (inches) and DPI. The output
contains the secret tag URL, so OUT_DIR must not be inside this repo.
Requires: pip install segno pillow
"""
import argparse
import pathlib

import segno
from PIL import Image, ImageDraw, ImageFont

BASE_URL = "https://home.esemay.com/luggage-tags/"
FONT_DIR = pathlib.Path("/usr/share/fonts/opentype/inter")

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("tag_id")
ap.add_argument("name")
ap.add_argument("--w", type=float, default=2.12)
ap.add_argument("--h", type=float, default=3.4)
ap.add_argument("--dpi", type=int, default=600)
a = ap.parse_args()

dpi = a.dpi
W, H = round(a.w * dpi), round(a.h * dpi)
px = lambda inches: round(inches * dpi)
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

margin = px(0.16)
usable = W - 2 * margin


def fit_font(path, text, max_w, max_h, tracking=0.0):
    """Largest font size where text (with letter tracking as a fraction of size) fits the box."""
    size = 10
    while True:
        f = ImageFont.truetype(str(path), size + 2)
        tw = sum(f.getlength(ch) for ch in text) + tracking * (size + 2) * (len(text) - 1)
        asc, desc = f.getmetrics()
        if tw > max_w or asc > max_h:
            return ImageFont.truetype(str(path), size)
        size += 2


def draw_tracked(text, font, y, tracking):
    widths = [font.getlength(ch) for ch in text]
    gap = tracking * font.size
    total = sum(widths) + gap * (len(text) - 1)
    x = (W - total) / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=font, fill="black")
        x += w + gap


# Name across the top.
name_track = 0.08
name_font = fit_font(FONT_DIR / "Inter-ExtraBold.otf", a.name, usable, px(0.42), name_track)
name_top = px(0.24)
# Align by cap height so the visible letters sit exactly at name_top.
cap_off = name_font.getbbox("H")[1]
draw_tracked(a.name, name_font, name_top - cap_off, name_track)
name_bottom = name_top + (name_font.getbbox("H")[3] - cap_off)

# QR code, pixel-aligned modules so every edge is crisp.
url = f"{BASE_URL}?t={a.tag_id}"
qr = segno.make(url, error="h", micro=False)
matrix = [list(r) for r in qr.matrix]
n = len(matrix)
quiet = 2  # modules of white each side; the card's own white margin adds the rest
module = (usable) // (n + 2 * quiet)
qr_px = module * (n + 2 * quiet)
qx = (W - qr_px) // 2
qy = name_bottom + px(0.14)
for r, row in enumerate(matrix):
    for c, v in enumerate(row):
        if v:
            x0 = qx + (c + quiet) * module
            y0 = qy + (r + quiet) * module
            d.rectangle([x0, y0, x0 + module - 1, y0 + module - 1], fill="black")
qr_bottom = qy + qr_px

# "SCAN IF FOUND" under the code.
cta = "SCAN IF FOUND"
cta_track = 0.12
cta_font = fit_font(FONT_DIR / "Inter-Bold.otf", cta, usable * 0.86, px(0.2), cta_track)
cta_cap = cta_font.getbbox("H")
cta_top = qr_bottom + px(0.08)
draw_tracked(cta, cta_font, cta_top - cta_cap[1], cta_track)
cta_bottom = cta_top + cta_cap[3] - cta_cap[1]

assert cta_bottom < H - px(0.12), "Content runs past the bottom edge; shorten the name or enlarge the card"

# Center the whole block vertically on the card.
from PIL import ImageOps
box = ImageOps.invert(img).getbbox()
block = img.crop(box)
img = Image.new("RGB", (W, H), "white")
img.paste(block, (box[0], (H - (box[3] - box[1])) // 2))

out = pathlib.Path(a.out)
out.mkdir(parents=True, exist_ok=True)
stem = out / f"card-{a.tag_id}"
img.save(f"{stem}.png", dpi=(dpi, dpi))
img.save(f"{stem}.pdf", resolution=dpi)
print(f"{W}x{H}px @ {dpi}dpi = {a.w}x{a.h} in | QR v{qr.version}, {module}px modules, "
      f"{qr_px / dpi:.2f} in square | {url}\nWrote {stem}.png / .pdf")
