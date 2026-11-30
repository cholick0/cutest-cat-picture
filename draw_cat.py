#!/usr/bin/env python3
"""Draw 'Mochi' — a ginger kitten caught mid-yawn, wedged in her favourite
cardboard box — as a single 1024x1024 PNG, using only Pillow primitives.

Everything is drawn from scratch (no photos, no downloaded assets). The
scene is rendered at 2x and downscaled for smooth edges.
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2            # supersampling factor
W = H = 1024    # final size
CW, CH = W * S, H * S

# ---- palette ------------------------------------------------------------
WALL_TOP = (255, 246, 232)
WALL_BOT = (255, 229, 205)
FLOOR_A = (224, 178, 120)
FLOOR_B = (206, 158, 100)
FLOOR_LINE = (176, 128, 74)
BOX = (198, 141, 74)
BOX_DARK = (172, 114, 56)
BOX_LIGHT = (216, 162, 96)
BOX_INNER = (120, 76, 34)
FUR = (245, 168, 76)
FUR_LIGHT = (252, 196, 120)
FUR_DARK = (222, 138, 48)
CREAM = (255, 236, 205)
PINK = (244, 150, 168)
PINK_DARK = (228, 110, 135)
NOSE = (232, 110, 130)
MOUTH = (122, 46, 46)
TONGUE = (240, 130, 145)
EYE_BROWN = (92, 58, 28)
BLUSH = (248, 170, 160)
YARN = (214, 74, 96)
CAPTION = (120, 76, 36)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rr(draw, box, radius, **kw):
    """Rounded rectangle, box in 1024-space coords."""
    x0, y0, x1, y1 = [v * S for v in box]
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius * S, **kw)


def ell(draw, cx, cy, rx, ry, **kw):
    draw.ellipse([(cx - rx) * S, (cy - ry) * S,
                  (cx + rx) * S, (cy + ry) * S], **kw)


def poly(draw, pts, **kw):
    draw.polygon([(x * S, y * S) for x, y in pts], **kw)


def line(draw, pts, width, **kw):
    draw.line([(x * S, y * S) for x, y in pts], width=int(width * S), **kw)


def arc(draw, box, start, end, width, **kw):
    x0, y0, x1, y1 = [v * S for v in box]
    draw.arc([x0, y0, x1, y1], start, end, fill=kw.get("fill"),
             width=int(width * S))


def soft_shadow(base, cx, cy, rx, ry, blur, alpha=90):
    """Blurred dark ellipse composited under the subject."""
    layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
              fill=(60, 35, 15, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * S))
    base.alpha_composite(layer)


def main(out_path):
    img = Image.new("RGB", (CW, CH), WALL_TOP)
    d = ImageDraw.Draw(img)

    # ---- wall: warm vertical gradient ----------------------------------
    for y in range(0, 700 * S):
        t = y / (700 * S)
        c = lerp(WALL_TOP, WALL_BOT, t)
        d.line([(0, y), (CW, y)], fill=c)

    # soft sunbeam from the top-left window
    beam = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(60 * S, 0), (300 * S, 0), (760 * S, 700 * S),
                (430 * S, 700 * S)], fill=(255, 255, 240, 34))
    img = Image.alpha_composite(img.convert("RGBA"), beam)
    d = ImageDraw.Draw(img)

    # ---- wooden floor ---------------------------------------------------
    for y in range(700 * S, CH):
        t = (y - 700 * S) / (324 * S)
        c = lerp(FLOOR_A, FLOOR_B, t)
        d.line([(0, y), (CW, y)], fill=c)
    for px in (0, 256, 512, 768, 1024):
        d.line([(px * S, 700 * S), (px * S, CH)], fill=FLOOR_LINE, width=2 * S)
    d.line([(0, 700 * S), (CW, 700 * S)], fill=FLOOR_LINE, width=3 * S)
    # plank seams
    for y in (790, 880, 960):
        d.line([(0, y * S), (CW, y * S)], fill=FLOOR_LINE, width=2 * S)

    # ---- soft shadows on the floor --------------------------------------
    soft_shadow(img, 512, 948, 330, 34, 14, alpha=80)
    soft_shadow(img, 842, 918, 95, 18, 10, alpha=70)

    # ---- cardboard box --------------------------------------------------
    # back rim / inner opening (dark, behind the kitten)
    poly(d, [(282, 648), (742, 648), (712, 700), (312, 700)], fill=BOX_INNER)
    # left flap, open outward
    poly(d, [(282, 648), (196, 600), (196, 700), (282, 700)], fill=BOX_LIGHT)
    poly(d, [(282, 648), (196, 600), (196, 700), (282, 700)],
         outline=BOX_DARK, width=3)
    # right flap, open outward
    poly(d, [(742, 648), (830, 600), (830, 700), (742, 700)], fill=BOX_LIGHT)
    poly(d, [(742, 648), (830, 600), (830, 700), (742, 700)],
         outline=BOX_DARK, width=3)
    # front face
    rr(d, (272, 660, 752, 946), 14, fill=BOX)
    # top edge highlight of the front face
    d.line([(272 * S, 664 * S), (752 * S, 664 * S)], fill=BOX_LIGHT, width=5 * S)
    # packing tape strip down the middle
    poly(d, [(492, 662), (532, 662), (532, 946), (492, 946)],
         fill=(190, 150, 96))
    d.line([(492 * S, 662 * S), (492 * S, 946 * S)], fill=BOX_DARK, width=2 * S)
    d.line([(532 * S, 662 * S), (532 * S, 946 * S)], fill=BOX_DARK, width=2 * S)
    # little "this side up" heart doodle on the box
    hx, hy = 330, 830
    ell(d, hx - 14, hy - 4, 13, 12, fill=PINK_DARK)
    ell(d, hx + 14, hy - 4, 13, 12, fill=PINK_DARK)
    poly(d, [(hx - 26, hy), (hx + 26, hy), (hx, hy + 30)], fill=PINK_DARK)

    # ---- tail lying on the floor, curling out from the box's left side --
    tail = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    td = ImageDraw.Draw(tail)
    pts = []
    for i in range(41):
        t = i / 40
        x = 274 - 132 * t
        y = 872 + 30 * math.sin(t * math.pi * 1.1) + 16 * t
        pts.append((x * S, y * S))
    td.line(pts, fill=FUR + (255,), width=30 * S, joint="curve")
    # rounded tail tip
    tx, ty = 274 - 132, 872 + 30 * math.sin(math.pi * 1.1) + 16
    td.ellipse([(tx - 15) * S, (ty - 15) * S, (tx + 15) * S, (ty + 15) * S],
               fill=FUR + (255,))
    # tail stripes across the tail
    for t in (0.3, 0.55, 0.8):
        x = 274 - 132 * t
        y = 872 + 30 * math.sin(t * math.pi * 1.1) + 16 * t
        td.line([(x * S - 12 * S, (y - 12) * S), (x * S + 12 * S, (y + 12) * S)],
                fill=FUR_DARK + (255,), width=6 * S)
    tail = tail.filter(ImageFilter.GaussianBlur(1 * S))
    img.alpha_composite(tail)
    soft_shadow(img, 205, 918, 92, 12, 8, alpha=55)
    d = ImageDraw.Draw(img)

    # ---- kitten body (mostly hidden in the box) -------------------------
    ell(d, 512, 660, 150, 80, fill=FUR)

    # ---- ears ------------------------------------------------------------
    # left ear
    poly(d, [(392, 392), (428, 268), (500, 372)], fill=FUR)
    poly(d, [(410, 372), (432, 300), (472, 358)], fill=PINK)
    # right ear
    poly(d, [(632, 392), (596, 268), (524, 372)], fill=FUR)
    poly(d, [(614, 372), (592, 300), (552, 358)], fill=PINK)
    # ear outline accents
    line(d, [(392, 392), (428, 268), (500, 372)], 4, fill=FUR_DARK)
    line(d, [(632, 392), (596, 268), (524, 372)], 4, fill=FUR_DARK)

    # ---- head ------------------------------------------------------------
    ell(d, 512, 500, 168, 152, fill=FUR)
    # cheek fluff
    ell(d, 372, 540, 42, 46, fill=FUR)
    ell(d, 652, 540, 42, 46, fill=FUR)
    # forehead stripes: three short vertical strokes between the ears
    for (x0, y0, x1, y1) in [(484, 356, 480, 392), (512, 350, 512, 388),
                            (540, 356, 544, 392)]:
        line(d, [(x0, y0), (x1, y1)], 8, fill=FUR_DARK)
    # cream muzzle
    ell(d, 512, 592, 92, 62, fill=CREAM)

    # ---- open eye (viewer left): big, round, sparkling ------------------
    ell(d, 436, 492, 40, 46, fill=(255, 255, 255))
    ell(d, 438, 496, 26, 30, fill=EYE_BROWN)
    ell(d, 438, 498, 14, 17, fill=(20, 12, 8))
    ell(d, 428, 478, 9, 10, fill=(255, 255, 255))
    ell(d, 452, 516, 4, 5, fill=(255, 255, 255))
    # ---- closed eye (viewer right): squeezed shut mid-yawn --------------
    arc(d, (540, 462, 616, 522), 180, 360, 8, fill=EYE_BROWN)

    # ---- nose ------------------------------------------------------------
    poly(d, [(496, 556), (528, 556), (512, 574)], fill=NOSE)
    # ---- wide yawning mouth ----------------------------------------------
    ell(d, 512, 622, 52, 40, fill=MOUTH)
    ell(d, 512, 640, 34, 22, fill=TONGUE)
    # little tooth peeking at the top of the yawn
    poly(d, [(492, 590), (504, 590), (498, 602)], fill=(255, 255, 255))
    # ---- blush ------------------------------------------------------------
    ell(d, 392, 566, 26, 14, fill=BLUSH)
    ell(d, 632, 566, 26, 14, fill=BLUSH)

    # ---- whiskers (short, staying on the muzzle) -------------------------
    for (x0, y0, x1, y1) in [
            (436, 598, 352, 584), (436, 612, 356, 612), (436, 624, 360, 640),
            (588, 598, 672, 584), (588, 612, 668, 612), (588, 624, 664, 640)]:
        line(d, [(x0, y0), (x1, y1)], 3, fill=(255, 250, 240))

    # ---- paws draped over the box rim -------------------------------------
    for cx in (398, 626):
        ell(d, cx, 668, 52, 34, fill=CREAM)
        # toe beans
        for dx in (-22, 0, 22):
            ell(d, cx + dx, 688, 8, 10, fill=PINK)
        ell(d, cx, 672, 12, 9, fill=PINK)

    # ---- floating hearts ---------------------------------------------------
    for (hx, hy, s) in [(300, 330, 1.0), (726, 300, 0.8)]:
        r = 13 * s
        ell(d, hx - r, hy - 2 * s, r * 0.95, r * 0.9, fill=PINK)
        ell(d, hx + r, hy - 2 * s, r * 0.95, r * 0.9, fill=PINK)
        poly(d, [(hx - 2 * r, hy), (hx + 2 * r, hy), (hx, hy + 2.4 * r)],
             fill=PINK)

    # ---- ball of yarn beside the box ---------------------------------------
    ell(d, 842, 872, 58, 58, fill=YARN)
    # wrapped-yarn bands: short arc segments around the ball's edge
    for (a0, a1) in [(10, 80), (100, 170), (190, 260), (280, 350)]:
        arc(d, (800, 830, 884, 914), a0, a1, 6, fill=(170, 40, 70))
    # a couple of diagonal thread strokes across the face of the ball
    arc(d, (812, 836, 872, 908), 300, 30, 5, fill=(170, 40, 70))
    arc(d, (812, 836, 872, 908), 120, 210, 5, fill=(170, 40, 70))
    # small highlight
    ell(d, 818, 838, 12, 8, fill=(255, 150, 170))
    # loose string curling from the ball toward the box
    pts = []
    for i in range(31):
        t = i / 30
        x = 800 - 60 * t
        y = 912 + 26 * math.sin(t * math.pi * 2.2) * (1 - t * 0.4)
        pts.append((x, y))
    line(d, pts, 4, fill=YARN)

    # ---- caption ------------------------------------------------------------
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 40 * S)
    except OSError:
        font = ImageFont.load_default()
    caption = "Mochi — caught mid-yawn in her favourite box"
    d.text((512 * S, 990 * S), caption, font=font, fill=CAPTION,
           anchor="mm")

    # ---- downscale to final size -------------------------------------------
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    img.save(out_path, "PNG", optimize=True)
    size = os.path.getsize(out_path)
    print(f"wrote {out_path} ({img.size[0]}x{img.size[1]}, {size} bytes)")
    if size > 1_048_576:
        print("WARNING: over 1 MiB", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
