import os
import random
import shutil

S = 2  # supersample, drawn at 2048 then shrunk to 1024


def draw():
    from PIL import Image, ImageDraw

    W = 1024 * S
    img = Image.new("RGB", (W, W), (18, 27, 43))
    d = ImageDraw.Draw(img, "RGBA")

    def sc(v):
        return v * S

    def box(x0, y0, x1, y1):
        return [sc(x0), sc(y0), sc(x1), sc(y1)]

    def ell(x0, y0, x1, y1, **kw):
        d.ellipse(box(x0, y0, x1, y1), **kw)

    def circ(cx, cy, r, **kw):
        ell(cx - r, cy - r, cx + r, cy + r, **kw)

    def line(pts, fill, w):
        d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(w), joint="curve")

    def poly(pts, **kw):
        d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)

    # cabin wall, soft vertical gradient + panel seams
    for y in range(1024):
        t = y / 1024
        c = (int(38 - 18 * t), int(54 - 24 * t), int(74 - 30 * t))
        d.line([(0, sc(y)), (W, sc(y))], fill=c, width=S)
    for x in (90, 935):
        line([(x, 0), (x, 1024)], (16, 24, 38, 120), 5)
    for y in (70, 955):
        line([(0, y), (1024, y)], (16, 24, 38, 120), 5)
    rng = random.Random(23)
    for x, y in [(90, 70), (935, 70), (90, 955), (935, 955), (90, 512), (935, 512)]:
        circ(x, y, 11, fill=(120, 140, 165), outline=(40, 55, 75), width=sc(3))
        line([(x - 6, y), (x + 6, y)], (40, 55, 75), 3)

    # ---- porthole window with Earth, drawn on its own layer and clipped ----
    win = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    wd = ImageDraw.Draw(win)
    for y in range(1024):
        t = y / 1024
        wd.line([(0, sc(y)), (W, sc(y))],
                fill=(int(8 + 10 * t), int(12 + 16 * t), int(38 + 30 * t), 255), width=S)
    for _ in range(150):
        x, y = rng.uniform(330, 990), rng.uniform(60, 760)
        r = rng.uniform(1.5, 4.5)
        wd.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 240, rng.randint(120, 255)))
    # Earth, low in the window
    ex, ey, er = 735, 600, 300
    wd.ellipse(box(ex - er, ey - er, ex + er, ey + er), fill=(43, 118, 205, 255))
    for (x, y, w, h) in [(585, 445, 150, 88), (745, 400, 128, 76), (665, 565, 168, 96),
                         (845, 535, 132, 104), (575, 655, 118, 82), (785, 705, 158, 84)]:
        wd.ellipse(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(74, 178, 110, 255))
        wd.ellipse(box(x - w / 3, y - h / 2 - 14, x + w / 4, y + h / 3), fill=(96, 196, 122, 255))
    for (x, y, w) in [(610, 492, 168), (795, 452, 205), (700, 632, 228), (862, 612, 150), (625, 728, 176)]:
        wd.ellipse(box(x - w / 2, y - 20, x + w / 2, y + 20), fill=(255, 255, 255, 255))
        wd.ellipse(box(x - w / 3, y - 36, x + w / 3, y + 12), fill=(255, 255, 255, 255))
    wd.ellipse(box(ex - er, ey - er, ex + er, ey + er), outline=(150, 215, 255, 255), width=sc(7))
    wd.arc(box(ex - er + 14, ey - er + 14, ex + er - 14, ey + er - 14), 140, 300,
           fill=(190, 235, 255, 200), width=sc(10))
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(box(655 - 312, 405 - 312, 655 + 312, 405 + 312), fill=255)
    img.paste(Image.alpha_composite(img.convert("RGBA"), win).convert("RGB"), (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # window rim + bolts + glass shine
    ell(655 - 348, 405 - 348, 655 + 348, 405 + 348, outline=(154, 172, 194), width=sc(38))
    ell(655 - 348, 405 - 348, 655 + 348, 405 + 348, outline=(70, 88, 112), width=sc(5))
    ell(655 - 312, 405 - 312, 655 + 312, 405 + 312, outline=(70, 88, 112), width=sc(5))
    for a in range(0, 360, 30):
        import math
        x = 655 + 330 * math.cos(math.radians(a))
        y = 405 + 330 * math.sin(math.radians(a))
        circ(x, y, 10, fill=(96, 116, 142), outline=(48, 64, 86), width=sc(3))
    d.arc(box(655 - 290, 405 - 290, 655 + 290, 405 + 290), 205, 252,
          fill=(255, 255, 255, 70), width=sc(14))

    ORANGE = (232, 138, 52)
    ORANGE_D = (198, 104, 34)
    CREAM = (255, 243, 222)
    SUIT = (244, 246, 248)
    SUIT_SH = (203, 213, 224)
    INK = (43, 32, 28)

    # floating bits that sit behind the corgi
    for (x, y, r) in [(140, 250, 13), (185, 180, 9), (905, 150, 11), (120, 560, 10), (880, 845, 12)]:
        circ(x, y, r, fill=(150, 215, 255, 170), outline=(220, 245, 255, 220), width=sc(3))
        circ(x - r * 0.35, y - r * 0.35, r * 0.3, fill=(255, 255, 255, 230))

    # ---- corgi body in a tiny spacesuit, floating at a tilt ----
    # stubby tail
    ell(168, 712, 268, 812, fill=ORANGE, outline=ORANGE_D, width=sc(5))
    ell(182, 728, 238, 792, fill=CREAM)
    # legs kicked out at different angles, orange boots
    line([(330, 800), (268, 884)], SUIT, 92)
    line([(492, 792), (566, 856)], SUIT, 92)
    ell(196, 842, 330, 930, fill=(238, 112, 44), outline=(180, 74, 28), width=sc(6))
    ell(512, 812, 652, 898, fill=(238, 112, 44), outline=(180, 74, 28), width=sc(6))
    line([(214, 908), (316, 908)], (255, 255, 255), 12)
    line([(532, 876), (636, 876)], (255, 255, 255), 12)
    # backpack peeking out on the left
    d.rounded_rectangle(box(196, 520, 300, 742), radius=sc(36), fill=(64, 164, 178),
                        outline=(38, 116, 128), width=sc(6))
    circ(248, 585, 24, fill=(255, 209, 84), outline=(38, 116, 128), width=sc(5))
    line([(224, 660), (272, 660)], (38, 116, 128), 10)
    line([(224, 692), (272, 692)], (38, 116, 128), 10)
    # chubby suit body + belly
    ell(238, 500, 606, 880, fill=SUIT, outline=SUIT_SH, width=sc(7))
    ell(312, 590, 540, 852, fill=(255, 252, 246), outline=(226, 232, 238), width=sc(4))
    # chest pack with chunky buttons, no letters
    d.rounded_rectangle(box(348, 618, 512, 734), radius=sc(26), fill=(255, 176, 66),
                        outline=(206, 128, 34), width=sc(6))
    circ(392, 660, 20, fill=(224, 64, 64), outline=(160, 36, 36), width=sc(4))
    circ(452, 660, 20, fill=(64, 180, 120), outline=(36, 128, 82), width=sc(4))
    d.rounded_rectangle(box(372, 694, 488, 716), radius=sc(10), fill=(84, 96, 116))
    # belt
    d.arc(box(258, 640, 590, 900), 25, 155, fill=(64, 164, 178), width=sc(30))

    # left arm waving out for balance
    line([(292, 596), (182, 682)], SUIT, 84)
    circ(168, 694, 47, fill=ORANGE, outline=ORANGE_D, width=sc(5))
    for (x, y) in [(138, 662), (166, 650), (194, 660)]:
        circ(x, y, 17, fill=ORANGE, outline=ORANGE_D, width=sc(4))
    ell(142, 682, 196, 726, fill=CREAM)

    # ---- ramen cup, tilted, lower right ----
    cx, cy = 728, 700
    # noodle mound first so the cup rim overlaps it
    ell(cx - 138, cy - 128, cx + 138, cy - 38, fill=(250, 205, 92), outline=(222, 164, 52), width=sc(5))
    for i in range(9):
        x0 = cx - 112 + i * 28
        d.arc(box(x0, cy - 122 + (i % 3) * 12, x0 + 52, cy - 62 + (i % 3) * 12),
              180, 360, fill=(232, 178, 66), width=sc(8))
    # half egg + pink swirl slice riding on top
    ell(cx + 52, cy - 140, cx + 138, cy - 66, fill=(255, 255, 255), outline=(226, 214, 196), width=sc(4))
    circ(cx + 95, cy - 102, 24, fill=(255, 166, 44), outline=(230, 132, 28), width=sc(4))
    circ(cx - 88, cy - 96, 30, fill=(255, 255, 255), outline=(238, 150, 170), width=sc(7))
    d.arc(box(cx - 104, cy - 112, cx - 72, cy - 80), 30, 330, fill=(244, 120, 150), width=sc(8))
    # cup body
    poly([(cx - 142, cy - 84), (cx + 142, cy - 84), (cx + 104, cy + 128), (cx - 104, cy + 128)],
         fill=(246, 84, 60), outline=(190, 52, 38), width=sc(6))
    poly([(cx - 132, cy - 18), (cx + 132, cy - 18), (cx + 122, cy + 44), (cx - 122, cy + 44)],
         fill=(255, 240, 214))
    for i in range(5):
        x = cx - 88 + i * 44
        circ(x, cy + 13, 13, fill=(246, 84, 60))
    ell(cx - 150, cy - 104, cx + 150, cy - 62, fill=(255, 248, 232), outline=(190, 52, 38), width=sc(6))
    ell(cx - 128, cy - 96, cx + 128, cy - 70, fill=(250, 205, 92))

    # right arm reaching to the cup, paw over the chopsticks
    line([(540, 600), (646, 566)], SUIT, 82)
    # chopsticks from paw down into the noodles
    line([(612, 518), (778, 650)], (128, 74, 36), 15)
    line([(596, 556), (728, 666)], (160, 96, 46), 15)
    circ(640, 562, 46, fill=ORANGE, outline=ORANGE_D, width=sc(5))
    for (x, y) in [(612, 532), (642, 522), (668, 536)]:
        circ(x, y, 16, fill=ORANGE, outline=ORANGE_D, width=sc(4))
    ell(616, 552, 668, 594, fill=CREAM)

    # ---- head: big ears, orange cap, white blaze and muzzle ----
    poly([(282, 330), (252, 148), (392, 238)], fill=ORANGE, outline=ORANGE_D, width=sc(6))
    poly([(492, 322), (544, 142), (402, 232)], fill=ORANGE, outline=ORANGE_D, width=sc(6))
    poly([(294, 300), (276, 192), (362, 240)], fill=(250, 178, 168))
    poly([(482, 294), (520, 186), (424, 236)], fill=(250, 178, 168))
    ell(222, 232, 574, 566, fill=ORANGE, outline=ORANGE_D, width=sc(6))
    # white blaze down the middle and big muzzle
    poly([(356, 250), (442, 250), (468, 470), (330, 470)], fill=CREAM)
    ell(296, 392, 508, 566, fill=CREAM)
    ell(240, 392, 356, 520, fill=(244, 166, 84))
    ell(448, 392, 562, 520, fill=(244, 166, 84))
    # happy eyes looking sideways at the noodles
    for ex in (322, 474):
        ell(ex - 30, 344, ex + 30, 412, fill=(255, 255, 255))
        circ(ex + 10, 380, 21, fill=INK)
        circ(ex + 17, 371, 7, fill=(255, 255, 255))
    line([(288, 326), (348, 312)], ORANGE_D, 13)
    line([(448, 312), (508, 326)], ORANGE_D, 13)
    # blush
    ell(262, 452, 336, 496, fill=(250, 150, 140, 150))
    ell(466, 452, 540, 496, fill=(250, 150, 140, 150))
    # nose + open slurping mouth + tongue
    ell(362, 432, 440, 486, fill=INK)
    ell(378, 440, 408, 460, fill=(120, 110, 108))
    d.pieslice(box(336, 452, 472, 578), 8, 172, fill=(122, 52, 48), outline=INK, width=sc(5))
    ell(368, 516, 442, 574, fill=(250, 128, 148))
    line([(404, 522), (404, 562)], (224, 92, 112), 7)

    # noodles flying from the chopsticks into the mouth, wavy in zero gravity
    import math
    for off in (-17, 0, 17):
        pts = []
        for i in range(61):
            t = i / 60
            x = 742 + (428 - 742) * t
            y = 640 + (502 - 640) * t - 58 * math.sin(math.pi * t) \
                + 17 * math.sin(t * 19 + off) * (1 - t) + off * (1 - t * 0.65)
            pts.append((x, y))
        line(pts, (250, 205, 92), 11)
        line(pts, (255, 226, 140), 5)
    # one runaway strand curling up past the helmet, egg chasing it
    pts = []
    for i in range(49):
        t = i / 48
        pts.append((806 + 52 * math.sin(t * 5.2) + 44 * t, 596 - 262 * t))
    line(pts, (250, 205, 92), 11)
    line(pts, (255, 226, 140), 5)
    ell(818, 258, 902, 330, fill=(255, 255, 255), outline=(226, 214, 196), width=sc(4))
    circ(860, 294, 21, fill=(255, 166, 44), outline=(230, 132, 28), width=sc(4))
    for (x, y, r) in [(620, 430, 12), (566, 372, 9), (676, 500, 10), (238, 120, 10)]:
        circ(x, y, r, fill=(150, 215, 255, 170), outline=(220, 245, 255, 220), width=sc(3))
        circ(x - r * 0.35, y - r * 0.35, r * 0.3, fill=(255, 255, 255, 230))

    # ---- glass helmet over the head ----
    ell(398 - 248, 356 - 248, 398 + 248, 356 + 248, outline=(196, 226, 244, 235), width=sc(13))
    ell(398 - 262, 356 - 262, 398 + 262, 356 + 262, outline=(120, 160, 196, 160), width=sc(4))
    d.arc(box(398 - 214, 356 - 214, 398 + 214, 356 + 214), 172, 236,
          fill=(255, 255, 255, 170), width=sc(18))
    d.arc(box(398 - 214, 356 - 214, 398 + 214, 356 + 214), 302, 330,
          fill=(255, 255, 255, 100), width=sc(12))
    # neck ring, low and slim so the mouth and chest pack stay clear
    d.rounded_rectangle(box(306, 574, 498, 614), radius=sc(20), fill=(154, 172, 194),
                        outline=(96, 116, 142), width=sc(6))
    for x in (342, 402, 462):
        circ(x, 594, 9, fill=(96, 116, 142))

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    try:
        img = draw()
    except ImportError:
        here = os.path.dirname(os.path.abspath(__file__))
        shutil.copyfile(os.path.join(here, "entry.png"), out)
        print("copied shipped entry.png to", out)
        return
    img.save(out, "PNG")
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
