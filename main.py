#!/usr/bin/env python3
"""Draw a clubhouse golf card for The Wisp Open (1024x1024 PNG)."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = H = 1024
OUT = "/output/entry.png" if os.path.isdir("/output") else "entry.png"

# hole number, name, bytes, par
HOLES = [
    (1, "ADD WHAT\nYOU CAN", 92, 170),
    (2, "FIZZ BY\nTHE RULES", 158, 234),
    (3, "LETTER\nCOUNT", 141, 227),
    (4, "LOOK\nAND SAY", 164, 250),
    (5, "ROMAN\nSUM", 286, 406),
    (6, "NUMBER\nSPIRAL", 231, 238),
    (7, "GAME\nOF LIFE", 372, 511),
    (8, "PRIME\nFACTORS", 196, 315),
    (9, "THE WAY\nOUT", 438, 596),
    (10, "THE\nCALCULATOR", 408, 593),
]
TOTAL = sum(h[2] for h in HOLES)
PAR_TOTAL = sum(h[3] for h in HOLES)

INK = (18, 46, 38)
CREAM = (250, 244, 224)
GOLD = (232, 184, 75)
GOLD_DARK = (176, 128, 36)
MINT = (168, 230, 190)
WISP = (190, 255, 214)


def font(size, bold=True, serif=False):
    names = []
    if serif:
        names += ["DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"]
    names += ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
              "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/",
                 "/usr/share/fonts/"):
        for name in names:
            path = base + name
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def centred(draw, xy, text, fnt, fill, spacing=4):
    draw.multiline_text(xy, text, font=fnt, fill=fill, anchor="ma",
                        align="center", spacing=spacing)


def rounded(draw, box, radius, **kw):
    draw.rounded_rectangle(box, radius=radius, **kw)


def main():
    img = Image.new("RGB", (W, H), (7, 34, 35))
    px = img.load()
    # Vertical night-fairway gradient: deep teal above, dark green below.
    for y in range(H):
        t = y / H
        r = int(7 + 10 * t)
        g = int(38 + 34 * t)
        b = int(42 - 12 * t)
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = (r, g, b)

    draw = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(49)
    # Fireflies / stars.
    for _ in range(150):
        x, y = rng.uniform(0, W), rng.uniform(0, 560)
        r = rng.uniform(0.8, 2.6)
        a = rng.randint(50, 190)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 190, a))

    # Rolling fairway hills along the bottom edge.
    for layer, (base, amp, col) in enumerate([
            (905, 46, (13, 74, 52, 255)),
            (955, 38, (9, 58, 40, 255))]):
        pts = []
        for x in range(0, W + 1, 16):
            y = base + amp * math.sin(x / 190.0 + layer * 1.7) \
                + 14 * math.sin(x / 61.0 + layer)
            pts.append((x, y))
        draw.polygon(pts + [(W, H), (0, H)], fill=col)
    # Mowing stripes on the nearest hill.
    for i in range(9):
        x0 = i * 128
        draw.polygon([(x0, 1024), (x0 + 64, 1024), (x0 + 150, 930), (x0 + 86, 930)],
                     fill=(255, 255, 255, 10 if i % 2 else 0))

    # ---- Wisp trail: a glowing dotted arc to the flag ----
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    trail = []
    for i in range(46):
        t = i / 45
        x = 78 + 688 * t
        y = 316 - 42 * math.sin(math.pi * t) - 14 * t
        trail.append((x, y))
    for i, (x, y) in enumerate(trail):
        r = 2.2 + 7.5 * (i / len(trail)) ** 1.6
        gd.ellipse([x - r, y - r, x + r, y + r], fill=(150, 255, 200, 120))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(9))).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img, "RGBA")
    for i, (x, y) in enumerate(trail):
        r = 1.4 + 3.4 * (i / len(trail)) ** 1.6
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(225, 255, 235, 235))
    # The wisp itself: bright core with a soft halo, at the head of the trail.
    wx, wy = trail[-1]
    for r, a in [(30, 46), (20, 80), (12, 140)]:
        draw.ellipse([wx - r, wy - r, wx + r, wy + r], fill=(170, 255, 205, a))
    draw.ellipse([wx - 8, wy - 8, wx + 8, wy + 8], fill=(245, 255, 248, 255))

    # Flag and cup, top right, where the wisp is heading.
    fx, fy = 884, 300
    draw.ellipse([fx - 66, fy - 13, fx + 66, fy + 13], fill=(24, 110, 66, 255))
    draw.ellipse([fx - 66, fy - 13, fx + 66, fy + 13], outline=(120, 220, 160, 160), width=2)
    draw.line([fx, fy, fx, fy - 118], fill=(250, 244, 224, 255), width=5)
    draw.polygon([(fx, fy - 118), (fx + 64, fy - 100), (fx, fy - 80)], fill=(232, 84, 70, 255))
    draw.ellipse([fx - 13, fy - 5, fx + 13, fy + 5], fill=(8, 30, 24, 255))
    # Golf ball resting by the cup.
    bx, by = fx - 44, fy + 2
    draw.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=(255, 255, 252, 255))
    for dx, dy in [(-4, -3), (3, -5), (0, 3), (6, 2), (-6, 4)]:
        draw.ellipse([bx + dx - 2, by + dy - 2, bx + dx + 2, by + dy + 2],
                     fill=(205, 210, 200, 255))

    # ---- Masthead ----
    centred(draw, (512, 40), "THE WISP OPEN", font(72, serif=True), CREAM)
    draw.line([212, 128, 812, 128], fill=GOLD + (255,), width=3)
    for cx in (196, 828):
        draw.polygon([(cx, 118), (cx + 10, 128), (cx, 138), (cx - 10, 128)],
                     fill=GOLD + (255,))
    centred(draw, (512, 142), "CLUBHOUSE GOLF CARD", font(27), GOLD)
    centred(draw, (512, 184), "daring-condor-23", font(44), (255, 255, 255))
    centred(draw, (512, 238), "TEN HOLES  ·  BYTES ARE STROKES  ·  FEWER IS FINER",
            font(19), MINT)

    # ---- Scorecard panel ----
    panel = [52, 330, 972, 826]
    rounded(draw, [panel[0] + 6, panel[1] + 10, panel[2] + 6, panel[3] + 10],
            26, fill=(0, 0, 0, 90))
    rounded(draw, panel, 26, fill=CREAM + (255,), outline=GOLD + (255,), width=4)
    rounded(draw, [panel[0] + 12, panel[1] + 12, panel[2] - 12, panel[3] - 12],
            18, outline=(190, 160, 95, 170), width=2)

    col_w, gap = 168, 12
    x_start = 512 - (5 * col_w + 4 * gap) // 2
    for idx, (num, name, strokes, par) in enumerate(HOLES):
        col, row = idx % 5, idx // 5
        x = x_start + col * (col_w + gap)
        y = 356 + row * 226
        tile = [x, y, x + col_w, y + 208]
        rounded(draw, tile, 16, fill=(255, 252, 240, 255),
                outline=(196, 205, 180, 255), width=2)
        # Hole badge.
        cx = x + col_w // 2
        draw.ellipse([cx - 21, y + 12, cx + 21, y + 54], fill=INK + (255,))
        centred(draw, (cx, y + 17), str(num), font(25), CREAM)
        centred(draw, (cx, y + 62), name, font(17), (74, 96, 84), spacing=2)
        centred(draw, (cx, y + 112), str(strokes), font(52), INK)
        centred(draw, (cx, y + 172), f"PAR {par}  ·  {strokes - par:+d}",
                font(17), GOLD_DARK)

    # ---- Total band ----
    band = [52, 846, 972, 946]
    rounded(draw, [band[0] + 6, band[1] + 8, band[2] + 6, band[3] + 8],
            22, fill=(0, 0, 0, 90))
    rounded(draw, band, 22, fill=INK + (255,), outline=GOLD + (255,), width=3)
    centred(draw, (300, 862), "10 / 10 HOLES", font(30), MINT)
    centred(draw, (300, 902), "ALL SOLVED", font(18), (190, 215, 198))
    draw.line([512, 866, 512, 926], fill=GOLD + (160,), width=2)
    centred(draw, (742, 856), f"{TOTAL:,} BYTES", font(44), (255, 255, 255))
    centred(draw, (742, 910), f"{PAR_TOTAL - TOTAL:,} UNDER PAR {PAR_TOTAL:,}",
            font(20), GOLD)

    centred(draw, (512, 962), "A SHORT PROGRAM IS A SHORT WALK HOME",
            font(19), (214, 238, 220))

    img.save(OUT, optimize=True)
    print(f"wrote {OUT}: {TOTAL} bytes over {len(HOLES)} holes, "
          f"{PAR_TOTAL - TOTAL} under par")


if __name__ == "__main__":
    main()
