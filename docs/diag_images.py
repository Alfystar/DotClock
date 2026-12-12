#!/usr/bin/env python3
"""Generate the diagnostics screen images used in docs/DIAGNOSTICS.md.

  python3 diag_images.py <warm_photo.jpg> <cold_photo.jpg> img/

- diagnostics_photo.jpg     : warm-boot photo, uncropped clock
- diagnostics_annotated.jpg : warm-boot screen with the fields boxed
- diagnostics_cold.jpg      : cold-boot screen with the fields boxed
LED grid positions were measured on the original 1659x2212 photos.
Crops are kept tight on the clock (no bystanders in the pictures).
"""
import sys
from PIL import Image, ImageDraw, ImageFont

PHOTO, COLD_PHOTO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FONT = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"

# field: name, col0, col1, row0, row1, colour
WARM = [("T", 0, 2, 0, 4, "#ff3b30"), ("RRR", 8, 18, 0, 4, "#ffcc00"),
        ("SSS", 0, 10, 6, 10, "#00b0ff"), ("AA", 16, 22, 6, 10, "#ff2d95"),
        ("MM", 0, 6, 11, 15, "#ffffff"), ("J", 16, 18, 11, 15, "#ff9500")]
COLD = [("T", 0, 2, 0, 4, "#ff3b30"), ("RRR", 8, 18, 0, 4, "#ffcc00"),
        ("TT", 0, 6, 6, 10, "#18ffff"), ("DDD", 12, 22, 6, 10, "#b388ff"),
        ("MM", 0, 6, 11, 15, "#ffffff"), ("J", 16, 18, 11, 15, "#ff9500")]


def draw_boxes(d, boxes, X, Y, pitch, scale, font):
    px, py = pitch * 0.45, pitch * 0.38
    for n, c0, c1, r0, r1, col in boxes:
        x0, y0, x1, y1 = X(c0) - px, Y(r0) - py, X(c1) + px, Y(r1) + py
        d.rectangle([x0, y0, x1, y1], outline=col, width=max(2, int(5 * scale)))
        tw = d.textlength(n, font=font)
        th = font.size * 1.2
        lx = x0 - tw - 14 * scale if c0 == 0 else x1 + 10 * scale
        ly = (y0 + y1) / 2 - th / 2
        d.rectangle([lx - 5 * scale, ly - 2 * scale, lx + tw + 5 * scale, ly + th], fill=col)
        d.text((lx, ly), n, fill="#000", font=font)


# ---- annotated photo (warm boot) ----
im = Image.open(PHOTO).convert("RGB")
k = im.size[0] / 1659                      # positions measured on the 1659 px wide original
P = 27.0 * k
X = lambda c: 461 * k + P * c
Y = lambda r: 1239 * k + P * r
d = ImageDraw.Draw(im)
draw_boxes(d, WARM, X, Y, P, k, ImageFont.truetype(FONT, int(24 * k)))
im.crop((int(330 * k), int(1180 * k), int(1180 * k), int(1700 * k))).save(f"{OUT}/diagnostics_annotated.jpg", quality=88)
Image.open(PHOTO).crop((int(130 * k), int(950 * k), int(1400 * k), int(1980 * k))).resize((760, 616)).save(
    f"{OUT}/diagnostics_photo.jpg", quality=85)

# ---- annotated photo (cold boot) ----
im = Image.open(COLD_PHOTO).convert("RGB")
k = im.size[0] / 1659
P = 26.7 * k
X = lambda c: 545 * k + P * c
Y = lambda r: 1210 * k + P * r
d = ImageDraw.Draw(im)
draw_boxes(d, COLD, X, Y, P, k, ImageFont.truetype(FONT, int(24 * k)))
im.crop((int(380 * k), int(1150 * k), int(1330 * k), int(1680 * k))).save(f"{OUT}/diagnostics_cold.jpg", quality=88)
