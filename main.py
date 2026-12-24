#!/usr/bin/env python3
"""Draw Your Wisp Open Golf Card — warcomander / RICO.
Real round at runbynobody.com/golf: 10 of 10 holes solved, bytes below
are the server-accepted program sizes (bytes = strokes).
"""
import os
import shutil
import sys

# The grader image has no Pillow, so the card is rendered ahead of time
# (render_card.py, kept in this repo) and this program copies it out,
# exactly the simple entry form the rules describe.
if "--render" not in sys.argv:
    _here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(os.path.join(_here, "entry.png"), "/output/entry.png")
    os.chmod("/output/entry.png", 0o644)
    raise SystemExit(0)

from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
HOLES = [  # (name, bytes, par)
    ("SUM", 85, 170), ("FIZZ", 172, 234), ("LETTERS", 165, 227),
    ("SAY", 187, 250), ("ROMAN", 335, 406), ("SPIRAL", 364, 238),
    ("LIFE", 398, 511), ("FACTORS", 217, 315), ("MAZE", 524, 596),
    ("CALC", 383, 593),
]
TOTAL = sum(b for _, b, _ in HOLES)          # 2830
PAR = sum(p for _, _, p in HOLES)            # 3540

CREAM = (252, 245, 222)
GOLD = (255, 201, 92)
INK = (24, 46, 34)
GREEN = (20, 101, 58)
RUST = (178, 74, 32)
GREY = (110, 108, 92)


def font(name, size):
    return ImageFont.truetype(os.path.join(HERE, name), size)


def spaced(draw, xy, text, fnt, fill, tracking=6, anchor="la"):
    x, y = xy
    widths = [draw.textlength(c, font=fnt) for c in text]
    total = sum(widths) + tracking * (len(text) - 1)
    if anchor == "ma":
        x -= total / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=fnt, fill=fill)
        x += w + tracking
    return total


def main():
    img = Image.open(os.path.join(HERE, "bg.webp")).convert("RGB")
    img = img.resize((1024, 1024), Image.LANCZOS)

    # darken top sky band + bottom strip for type
    shade = Image.new("L", (1, 1024), 0)
    for y in range(1024):
        a = 0
        if y < 300:
            a = int(150 * (1 - y / 300))
        if y > 880:
            a = max(a, int(170 * (y - 880) / 144))
        shade.putpixel((0, y), a)
    black = Image.new("RGB", (1024, 1024), (6, 24, 18))
    img = Image.composite(black, img, shade.resize((1024, 1024)))

    d = ImageDraw.Draw(img, "RGBA")
    serif = lambda s: font("NotoSerif-Bold.ttf", s)
    sans = lambda s: font("NotoSans-Bold.ttf", s)
    reg = lambda s: font("NotoSans-Regular.ttf", s)

    # ---- title ----
    spaced(d, (512, 34), "THE WISP OPEN", sans(33), GOLD, 10, "ma")
    d.text((512, 78), "warcomander", font=serif(96), fill=CREAM, anchor="ma",
           stroke_width=2, stroke_fill=(10, 30, 20))
    spaced(d, (512, 196), "RICO  ·  10 OF 10 HOLES SOLVED", sans(31), GOLD, 3, "ma")
    d.line([(312, 248), (712, 248)], fill=GOLD + (200,), width=3)

    # ---- scorecard panel ----
    panel = (44, 276, 980, 884)
    shadow = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (panel[0], panel[1] + 10, panel[2], panel[3] + 10), 30, fill=(0, 0, 0, 130))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              shadow.filter(ImageFilter.GaussianBlur(10))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(panel, 30, fill=CREAM + (246,), outline=GOLD, width=4)

    for hx in (84, 540):
        spaced(d, (hx, 300), "HOLE", sans(24), GREY, 4)
        bw = spaced(d, (0, -100), "BYTES = STROKES", sans(24), GREY, 4)
        spaced(d, (hx + 396 - bw, 300), "BYTES = STROKES", sans(24), GREY, 4)
    # wisp light-trail dots + flag pin riding the panel's top edge
    for i in range(14):
        cx = 120 + i * 58
        cy = 276 - int(14 * abs(((i * 37) % 10) - 5) / 5)
        r = 3 + (i % 3)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD + (220,))
    d.line([(948, 276), (948, 196)], fill=CREAM, width=5)
    d.polygon([(948, 196), (1002, 212), (948, 230)], fill=(206, 48, 42))
    d.ellipse([930, 264, 966, 282], fill=(10, 34, 24, 160))
    d.line([(84, 340), (940, 340)], fill=(210, 196, 158), width=2)
    d.line([(512, 352), (512, 856)], fill=(222, 210, 178), width=2)

    for i, (name, b, par) in enumerate(HOLES):
        col, row = divmod(i, 5)
        x = 84 + col * 456
        y = 356 + row * 100
        # hole number disc
        d.ellipse([x, y + 8, x + 52, y + 60], fill=GREEN)
        d.text((x + 26, y + 34), str(i + 1), font=sans(30), fill=CREAM, anchor="mm")
        d.text((x + 68, y + 2), name, font=sans(33), fill=INK)
        d.text((x + 68, y + 44), "par %d" % par, font=reg(24), fill=GREY)
        over = b > par
        d.text((x + 396, y - 4), str(b), font=serif(58),
               fill=RUST if over else GREEN, anchor="ra")
        delta = b - par
        d.text((x + 396, y + 58), "%+d vs par" % delta, font=reg(22),
               fill=RUST if over else GREY, anchor="ra")
        if row < 4:
            d.line([(x, y + 92), (x + 396, y + 92)], fill=(228, 218, 190), width=1)

    # ---- footer total ----
    d.text((512, 902), "TOTAL  %s BYTES" % format(TOTAL, ","),
           font=serif(54), fill=CREAM, anchor="ma",
           stroke_width=2, stroke_fill=(8, 26, 18))
    spaced(d, (512, 968), "PAR %s  ·  %d UNDER PAR" % (format(PAR, ","), PAR - TOTAL),
           sans(27), GOLD, 3, "ma")

    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
