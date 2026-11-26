"""Draw the 26 November 2026 world-news front page (1024x1024).

Concept "Oil Shock": a dense cream broadsheet. Three big features across
the top third (Gulf oil shock / US tariffs / consolidated markets), ten
illustrated mediums, a world map with numbered pins, a DATE CHECK box and
24 one-line briefs with sources. All stories come from the verified list
in ../../work/news26-stories.md; nothing is invented here.

Run locally:  python3 draw.py   ->  writes entry.png beside this file.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
CREAM = (247, 241, 227)
PAPER_EDGE = (232, 222, 199)
INK = (26, 23, 18)
SOFT_INK = (74, 66, 54)
RED = (176, 42, 30)
NAVY = (29, 58, 95)
TEAL = (18, 110, 108)
GOLD = (180, 124, 22)
GREEN = (46, 112, 54)
SKY = (168, 200, 224)
SEA = (140, 176, 208)
LAND = (222, 210, 172)
LAND_EDGE = (150, 132, 92)
CARD = (252, 248, 238)
RULE = (120, 108, 84)

BADGE_STYLE = {
    "CONFIRMED": ((46, 112, 54), (255, 255, 255)),
    "OFFICIAL": ((29, 58, 95), (255, 255, 255)),
    "REPORTED": ((196, 138, 20), (255, 255, 255)),
    "CLAIM": ((176, 42, 30), (255, 255, 255)),
}

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, s, f, fill, max_w, leading, max_lines=None):
    """Draw wrapped text; return the y just below the last line."""
    lines = wrap(draw, s, f, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def badge(draw, x, y, label):
    f = font(SANS_B, 8)
    w = int(text_w(draw, label, f)) + 10
    bg, fg = BADGE_STYLE[label]
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=3, fill=bg)
    draw.text((x + 5, y + 2), label, font=f, fill=fg)
    return w


def num_chip(draw, cx, cy, n, r=9):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
    f = font(SANS_B, 10 if n < 10 else 8)
    s = str(n)
    w = text_w(draw, s, f)
    draw.text((cx - w / 2, cy - 6), s, font=f, fill=(255, 255, 255))


def card(draw, x, y, w, h, fill=CARD):
    draw.rectangle([x, y, x + w, y + h], fill=fill, outline=RULE, width=1)


def rule(draw, x0, x1, y, width=1, color=RULE):
    draw.line([x0, y, x1, y], fill=color, width=width)


def gradient(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([x0, y0 + i, x1, y0 + i], fill=c)


def flame(draw, cx, cy, s, outer=(232, 110, 20), inner=(252, 196, 60)):
    draw.polygon(
        [(cx - s, cy), (cx - s * 0.4, cy - s * 1.1), (cx, cy - s * 1.9),
         (cx + s * 0.45, cy - s * 1.0), (cx + s, cy)],
        fill=outer,
    )
    draw.polygon(
        [(cx - s * 0.5, cy), (cx - s * 0.15, cy - s * 0.8),
         (cx + s * 0.1, cy - s * 1.2), (cx + s * 0.5, cy)],
        fill=inner,
    )


def explosion(draw, cx, cy, r, color=(250, 190, 40), edge=(214, 80, 20)):
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=color, outline=edge)


# ------------------------------------------------------- feature pictures
def illus_oil(draw, box):
    """Refinery at dusk + Hormuz strait inset + Brent price line."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gradient(draw, box, (52, 62, 92), (226, 140, 70))
    ground = y1 - 26
    sil = (24, 22, 30)
    # refinery silhouette (left ~58%)
    rx = x0 + 8
    for i, (tw, th) in enumerate([(16, 62), (13, 48), (18, 72)]):
        tx = rx + i * 34
        draw.rectangle([tx, ground - th, tx + tw, ground], fill=sil)
        for yy in range(ground - th + 6, ground - 4, 9):
            draw.line([tx, yy, tx + tw, yy], fill=(70, 66, 84), width=1)
    # spherical tanks
    for cx, r in [(rx + 116, 17), (rx + 146, 13)]:
        draw.ellipse([cx - r, ground - 2 * r, cx + r, ground], fill=sil)
        draw.line([cx - r, ground - r, cx + r, ground - r], fill=(70, 66, 84))
    # flare stack + flame + smoke
    fx = rx + 168
    draw.rectangle([fx, ground - 78, fx + 5, ground], fill=sil)
    flame(draw, fx + 2, ground - 76, 9)
    for i, (sx, sy, sr) in enumerate([(fx + 16, ground - 84, 5),
                                      (fx + 28, ground - 90, 7),
                                      (fx + 42, ground - 95, 9)]):
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(90, 86, 100))
    # lit windows on the towers only
    rng = random.Random(7)
    for i, (tw, th) in enumerate([(16, 62), (13, 48), (18, 72)]):
        tx = rx + i * 34
        for _ in range(6):
            lx = rng.randint(int(tx + 2), int(tx + tw - 4))
            ly = rng.randint(int(ground - th + 4), int(ground - 6))
            draw.rectangle([lx, ly, lx + 2, ly + 2], fill=(255, 210, 110))
    draw.rectangle([x0, ground, x1, y1], fill=(30, 28, 36))
    # strait inset (right)
    ix0, iy0, ix1, iy1 = x0 + int(w * 0.60), y0 + 6, x1 - 6, y0 + int(h * 0.66)
    draw.rectangle([ix0, iy0, ix1, iy1], fill=SEA, outline=(240, 236, 220), width=1)
    draw.polygon([(ix0, iy0), (ix0 + 26, iy0), (ix0 + 20, iy1), (ix0, iy1)], fill=LAND)
    draw.polygon([(ix1 - 24, iy0), (ix1, iy0), (ix1, iy1), (ix1 - 30, iy1)], fill=LAND)
    # tanker mid-strait + mine blast at the bow
    tx, ty = ix0 + 38, iy0 + 24
    draw.polygon([(tx, ty), (tx + 36, ty), (tx + 30, ty + 7), (tx + 6, ty + 7)],
                 fill=(35, 35, 45))
    draw.rectangle([tx + 26, ty - 7, tx + 33, ty], fill=(240, 240, 240))
    draw.rectangle([tx + 28, ty - 10, tx + 32, ty - 7], fill=(200, 60, 40))
    explosion(draw, tx + 4, ty + 3, 7)
    for mx, my in [(ix0 + 36, iy0 + 46), (ix0 + 52, iy0 + 52), (ix0 + 66, iy0 + 42)]:
        draw.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=(20, 20, 24))
        for a in range(0, 360, 45):
            ex = mx + 4 * math.cos(math.radians(a))
            ey = my + 4 * math.sin(math.radians(a))
            draw.line([mx, my, ex, ey], fill=(20, 20, 24), width=1)
    f6 = font(SANS_B, 7)
    draw.text((ix0 + 4, iy1 - 11), "STRAIT OF HORMUZ", font=f6, fill=(20, 40, 70))
    # Brent price line along the bottom strip
    px0, px1 = x0 + 8, x1 - 8
    py_base, py_top = y1 - 4, y1 - 22
    pts = [(px0, py_base - 2), (px0 + 60, py_base - 3), (px0 + 120, py_base - 5),
           (px0 + 180, py_base - 12), (px0 + 225, py_top + 2), (px1 - 66, py_top)]
    draw.line(pts, fill=(255, 190, 60), width=2)
    draw.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3],
                 fill=(255, 190, 60))
    draw.text((px1 - 60, py_top - 3), "BRENT $94.81", font=font(SANS_B, 9),
              fill=(255, 220, 140))
    draw.text((x0 + 30, y0 + 4), "RAS TANURA — CLAIMED HIT",
              font=font(SANS_B, 8), fill=(255, 240, 210))


def illus_tariff(draw, box):
    """Proposed US tariff rates as a bar chart."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(244, 238, 222))
    draw.text((x0 + 30, y0 + 5), "PROPOSED US TARIFF RATES (SECTION 301)",
              font=font(SANS_B, 9), fill=NAVY)
    rows = [("Vietnam", 35, RED), ("India", 25, (196, 96, 30)),
            ("China*", 20, (196, 96, 30)), ("Singapore", 20, GOLD),
            ("5 SE Asian states", 18, GOLD),
            ("EU · JP · KR · CH · TW", 15, NAVY)]
    label_w, bar_x = 118, x0 + 8 + 118
    bar_max = x1 - bar_x - 34
    ry = y0 + 22
    for name, rate, color in rows:
        draw.text((x0 + 8, ry + 1), name, font=font(SANS, 8.5), fill=INK)
        bw = int(bar_max * rate / 35)
        draw.rectangle([bar_x, ry, bar_x + bw, ry + 10], fill=color)
        draw.text((bar_x + bw + 4, ry), f"{rate}%", font=font(SANS_B, 9), fill=INK)
        ry += 15
    draw.text((x0 + 8, ry + 1), "*China: on top of ~25% first-term duties. Comments due Jan 5.",
              font=font(SANS_I, 8), fill=SOFT_INK)


def illus_markets(draw, box):
    """Consolidated multi-index chart."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(250, 247, 238))
    draw.text((x0 + 30, y0 + 4), "WED US CLOSE → THU ASIA (indexed moves)",
              font=font(SANS_B, 8.5), fill=NAVY)
    gx0, gy0, gx1, gy1 = x0 + 10, y0 + 20, x1 - 10, y1 - 24
    for i in range(4):
        gy = gy0 + i * (gy1 - gy0) // 3
        draw.line([gx0, gy, gx1, gy], fill=(220, 212, 190), width=1)
    mid = (gy0 + gy1) // 2
    draw.line([gx0, mid, gx1, mid], fill=(180, 168, 140), width=1)

    def series(shape, color, width=2):
        pts = []
        for i, v in enumerate(shape):
            px = gx0 + i * (gx1 - gx0) // (len(shape) - 1)
            py = mid - int(v * (gy1 - gy0) / 2.4)
            pts.append((px, py))
        draw.line(pts, fill=color, width=width)
        draw.ellipse([pts[-1][0] - 2, pts[-1][1] - 2, pts[-1][0] + 2, pts[-1][1] + 2],
                     fill=color)

    series([0, -0.5, -1.0, -0.85, -0.55, -0.3, -0.15], RED)          # Nasdaq
    series([0, -0.35, -0.7, -0.5, -0.25, -0.1, -0.05], NAVY)         # S&P
    series([0, 0.05, 0.1, 0.3, 0.55, 0.75, 0.85], TEAL)              # Nikkei
    series([0, 0.05, 0.12, 0.35, 0.62, 0.85, 0.95], GREEN)           # Kospi
    series([0, 0.1, 0.25, 0.55, 0.8, 0.88, 0.9], (232, 110, 20))     # Brent
    series([0, 0.08, 0.2, 0.4, 0.6, 0.78, 0.88], GOLD)               # Gold
    legend = [("Nasdaq −0.6", RED), ("S&P −0.3", NAVY), ("Nikkei +1.6", TEAL),
              ("Kospi +1.9", GREEN), ("Brent $94.8", (232, 110, 20)),
              ("Gold $3.6k", GOLD)]
    lx = x0 + 8
    for label, color in legend:
        draw.rectangle([lx, y1 - 20, lx + 8, y1 - 12], fill=color)
        draw.text((lx + 11, y1 - 21), label, font=font(SANS, 7.5), fill=INK)
        lx += 11 + int(text_w(draw, label, font(SANS, 7.5))) + 6


# -------------------------------------------------------- medium pictures
def illus_chip(draw, box):
    x0, y0, x1, y1 = box
    gradient(draw, box, (30, 44, 66), (16, 24, 40))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    draw.rectangle([cx - 16, cy - 13, cx + 16, cy + 13], fill=(58, 120, 70),
                   outline=(160, 220, 170))
    for i in range(-2, 3):
        draw.line([cx + i * 7, cy - 18, cx + i * 7, cy - 13], fill=(200, 210, 220), width=2)
        draw.line([cx + i * 7, cy + 13, cx + i * 7, cy + 18], fill=(200, 210, 220), width=2)
    draw.text((cx - 10, cy - 5), "GPU", font=font(SANS_B, 9), fill=(230, 255, 235))
    # two shields, split verdict
    for sx, col, lab in [(x0 + 14, NAVY, "FBI"), (x1 - 30, RED, "CIA")]:
        draw.polygon([(sx, y0 + 8), (sx + 16, y0 + 8), (sx + 16, y0 + 22),
                      (sx + 8, y0 + 30), (sx, y0 + 22)], fill=col)
        draw.text((sx + 2, y0 + 12), lab, font=font(SANS_B, 7), fill=(255, 255, 255))
    draw.line([cx, y0 + 4, cx, y0 + 12], fill=(255, 220, 120), width=2)


def illus_cairo(draw, box):
    x0, y0, x1, y1 = box
    gradient(draw, box, (70, 52, 60), (30, 24, 28))
    # highway in perspective
    draw.polygon([(x0 + 20, y1), (x1 - 20, y1), (x1 - 70, y0 + 14), (x0 + 70, y0 + 14)],
                 fill=(52, 52, 58))
    for i in range(4):
        yy = y1 - 4 - i * 8
        draw.line([(x0 + x1) // 2 - 6 + i * 2, yy, (x0 + x1) // 2 + 6 - i * 2, yy],
                  fill=(240, 230, 180), width=2)
    # tanker truck
    tx, ty = x0 + 58, y0 + 16
    draw.rounded_rectangle([tx, ty, tx + 52, ty + 13], radius=6, fill=(210, 200, 180))
    draw.rectangle([tx + 52, ty + 3, tx + 66, ty + 13], fill=(120, 60, 40))
    for wx in (tx + 8, tx + 42, tx + 58):
        draw.ellipse([wx, ty + 11, wx + 7, ty + 18], fill=(15, 15, 15))
    flame(draw, tx + 20, ty + 2, 9)
    flame(draw, tx + 38, ty + 1, 7)
    explosion(draw, tx + 62, ty + 6, 8)


def illus_balloon(draw, box):
    x0, y0, x1, y1 = box
    gradient(draw, box, (150, 190, 228), (220, 236, 250))
    cx, cy = x0 + 62, y0 + 20
    draw.ellipse([cx - 34, cy - 15, cx + 34, cy + 15], fill=(200, 60, 50))
    for i in range(-2, 3):
        draw.arc([cx - 34 + i * 6, cy - 15, cx + 34 + i * 6, cy + 15], 90, 270,
                 fill=(255, 240, 220), width=2)
    draw.line([cx - 12, cy + 13, cx - 6, cy + 22], fill=INK, width=1)
    draw.line([cx + 12, cy + 13, cx + 6, cy + 22], fill=INK, width=1)
    draw.rectangle([cx - 7, cy + 22, cx + 7, cy + 28], fill=(120, 80, 40))
    for i, wy in enumerate([y0 + 10, y0 + 20, y0 + 30]):
        draw.arc([x1 - 58 + i * 4, wy - 5, x1 - 18 + i * 4, wy + 5], 300, 60,
                 fill=(70, 110, 160), width=2)
    draw.text((x0 + 6, y1 - 12), "100th PARADE → SAT", font=font(SANS_B, 8), fill=NAVY)


def illus_mine(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(110, 84, 56))
    draw.rectangle([x0, y0, x1, y0 + 8], fill=(88, 120, 70))  # surface
    cx = (x0 + x1) // 2
    draw.polygon([(cx - 16, y0 + 8), (cx + 16, y0 + 8), (cx, y0 - 2)], outline=INK)
    draw.line([cx - 14, y0 + 8, cx, y0], fill=INK, width=2)
    draw.line([cx + 14, y0 + 8, cx, y0], fill=INK, width=2)
    draw.rectangle([cx - 7, y0 + 8, cx + 7, y1 - 4], fill=(60, 44, 30))
    draw.rectangle([cx - 7, y0 + 24, cx + 7, y1 - 4], fill=(60, 110, 170))  # floodwater
    draw.line([cx, y0 + 2, cx, y0 + 22], fill=(230, 220, 190), width=1)
    draw.ellipse([cx - 3, y0 + 20, cx + 3, y0 + 26], fill=(240, 200, 60))
    for i in range(3):
        draw.line([x0 + 8, y0 + 14 + i * 8, x1 - 8, y0 + 14 + i * 8],
                  fill=(90, 66, 42), width=1)
    draw.text((x0 + 6, y1 - 12), "~100 m DOWN", font=font(SANS_B, 8), fill=(255, 240, 210))


def illus_strike(draw, box):
    x0, y0, x1, y1 = box
    gradient(draw, box, (60, 66, 92), (150, 110, 90))
    gy = y1 - 8
    for i, (tw, th) in enumerate([(13, 30), (16, 24)]):
        tx = x0 + 30 + i * 30
        draw.rectangle([tx, gy - th, tx + tw, gy], fill=(30, 30, 38))
    draw.ellipse([x0 + 96, gy - 16, x0 + 122, gy], fill=(30, 30, 38))
    explosion(draw, x0 + 38, gy - 30, 10)
    flame(draw, x0 + 104, gy - 14, 6)
    # drone
    dx, dy = x1 - 34, y0 + 10
    draw.line([dx - 8, dy - 5, dx + 8, dy + 5], fill=INK, width=2)
    draw.line([dx - 8, dy + 5, dx + 8, dy - 5], fill=INK, width=2)
    draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=INK)
    draw.line([dx - 4, dy + 4, x0 + 44, gy - 34], fill=(255, 230, 150), width=1)


def illus_poland(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(232, 226, 200))
    bx = x0 + int((x1 - x0) * 0.55)
    draw.rectangle([bx, y0 + 3, x1 - 4, y1 - 3], fill=(240, 200, 190))  # zone side
    for yy in range(y0 + 6, y1 - 4, 6):
        draw.line([bx + 2, yy, x1 - 6, yy - 3], fill=(200, 120, 110), width=1)
    for yy in range(y0 + 4, y1 - 2, 7):  # dashed border
        draw.line([bx, yy, bx, yy + 4], fill=RED, width=2)
    # jet
    jx, jy = x0 + 34, y0 + 16
    draw.polygon([(jx, jy), (jx + 26, jy + 4), (jx + 8, jy + 6), (jx + 12, jy + 11),
                  (jx + 4, jy + 7)], fill=NAVY)
    draw.text((x0 + 6, y1 - 12), "NO-FLY ZONE", font=font(SANS_B, 8), fill=RED)
    draw.text((bx + 6, y0 + 5), "UKRAINE →", font=font(SANS_B, 7), fill=SOFT_INK)


def illus_fedex(draw, box):
    x0, y0, x1, y1 = box
    gradient(draw, box, (40, 50, 80), (90, 100, 130))
    ry = y1 - 14
    draw.rectangle([x0 + 4, ry, x1 - 4, ry + 9], fill=(40, 40, 46))
    for i in range(6):
        sx = x0 + 12 + i * 26
        draw.rectangle([sx, ry + 3, sx + 14, ry + 5], fill=(245, 240, 220))
    draw.rectangle([x1 - 16, ry, x1 - 13, ry + 9], fill=(250, 200, 60))  # runway end
    # cargo jet past the end, nose down
    px, py = x1 - 58, ry - 16
    draw.polygon([(px, py + 8), (px + 44, py + 2), (px + 52, py + 6), (px + 44, py + 10),
                  (px + 8, py + 12)], fill=(225, 228, 235))
    draw.polygon([(px + 6, py + 8), (px - 2, py - 4), (px + 6, py - 4)], fill=(225, 228, 235))
    draw.polygon([(px + 26, py + 9), (px + 34, py + 17), (px + 40, py + 17),
                  (px + 34, py + 8)], fill=(200, 205, 215))
    draw.text((x0 + 30, y0 + 4), "RWY 26R · MIA", font=font(SANS_B, 8),
              fill=(235, 240, 250))


def illus_missile(draw, box):
    x0, y0, x1, y1 = box
    gradient(draw, box, (46, 54, 78), (24, 28, 44))
    cx = x0 + 52
    draw.polygon([(cx - 7, y1 - 12), (cx - 7, y0 + 14), (cx, y0 + 4), (cx + 7, y0 + 14),
                  (cx + 7, y1 - 12)], fill=(210, 214, 224))
    draw.polygon([(cx - 7, y1 - 12), (cx - 15, y1 - 4), (cx - 7, y1 - 4)], fill=RED)
    draw.polygon([(cx + 7, y1 - 12), (cx + 15, y1 - 4), (cx + 7, y1 - 4)], fill=RED)
    draw.rectangle([cx - 7, y0 + 20, cx + 7, y0 + 24], fill=RED)
    flame(draw, cx, y1 - 2, 6)
    # radiation trefoil
    tx, ty, r = x1 - 36, (y0 + y1) // 2, 13
    draw.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(250, 205, 40))
    for a in (90, 210, 330):
        pts = [(tx, ty)]
        for da in (-30, 30):
            pts.append((tx + (r - 2) * math.cos(math.radians(a + da)),
                        ty - (r - 2) * math.sin(math.radians(a + da))))
        draw.polygon(pts, fill=(30, 30, 30))
    draw.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=(30, 30, 30))


def illus_towers(draw, box):
    x0, y0, x1, y1 = box
    gradient(draw, box, (70, 76, 100), (40, 44, 60))
    gy = y1 - 6
    rng = random.Random(11)
    for i, tw in enumerate([26, 22]):
        tx = x0 + 26 + i * 40
        draw.rectangle([tx, y0 + 6, tx + tw, gy], fill=(52, 54, 66))
        for wy in range(y0 + 10, gy - 4, 6):
            for wx in range(tx + 3, tx + tw - 3, 6):
                if rng.random() < 0.45:
                    draw.rectangle([wx, wy, wx + 3, wy + 3], fill=(250, 215, 130))
    # candle
    cx = x1 - 34
    draw.rectangle([cx - 4, gy - 12, cx + 4, gy], fill=(245, 240, 225))
    flame(draw, cx, gy - 12, 5)
    draw.text((x0 + 30, y0 + 4), "168 LIVES", font=font(SANS_B, 8), fill=(240, 235, 220))


def illus_satellites(draw, box):
    x0, y0, x1, y1 = box
    gradient(draw, box, (14, 20, 44), (30, 46, 84))
    # earth arc: shallow dome clipped inside the box
    cx_e = (x0 + x1) / 2
    radius = (x1 - x0) * 0.9
    cy_e = y1 + radius - 12
    arc = []
    for i in range(21):
        px = x0 + (i / 20) * (x1 - x0)
        py = cy_e - math.sqrt(max(0.0, radius * radius - (px - cx_e) ** 2))
        arc.append((px, min(py, y1)))
    draw.polygon(arc + [(x1, y1), (x0, y1)], fill=(70, 130, 200))
    draw.line(arc, fill=(150, 200, 240), width=1)
    rng = random.Random(3)
    for _ in range(18):
        sx, sy = rng.randint(x0 + 4, x1 - 4), rng.randint(y0 + 3, y0 + 20)
        draw.rectangle([sx, sy, sx + 1, sy + 1], fill=(255, 255, 255))
    for i, ry in enumerate([y0 + 10, y0 + 18, y0 + 26]):
        draw.arc([x0 + 14, ry - 8, x1 - 14, ry + 14], 180, 360, fill=(120, 170, 230), width=1)
        sx = x0 + 34 + i * 52
        draw.rectangle([sx - 3, ry - 3, sx + 3, ry + 3], fill=(240, 240, 240))
        draw.rectangle([sx - 11, ry - 2, sx - 4, ry + 2], fill=(90, 140, 220))
        draw.rectangle([sx + 4, ry - 2, sx + 11, ry + 2], fill=(90, 140, 220))
    draw.text((x0 + 30, y0 + 3), "STARMIND · 1,000,000 SATS", font=font(SANS_B, 7.5),
              fill=(220, 235, 255))


# ------------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-85, 66), (-80, 62),
     (-78, 58), (-65, 50), (-60, 46), (-70, 44), (-75, 40), (-76, 35), (-80, 32),
     (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18),
     (-90, 20), (-87, 21), (-88, 16), (-83, 9), (-79, 9), (-77, 7), (-80, 9),
     (-83, 15), (-87, 13), (-92, 15), (-97, 16), (-102, 18), (-105, 20), (-110, 23),
     (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-128, 51), (-133, 56),
     (-140, 60), (-152, 60), (-158, 58), (-165, 60)],
    [(-77, 7), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -22), (-48, -26), (-52, -33), (-58, -39), (-65, -41),
     (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-74, -50), (-74, -44),
     (-73, -37), (-71, -30), (-70, -20), (-70, -18), (-75, -15), (-77, -12),
     (-80, -5), (-80, 1), (-77, 4)],
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28),
     (35, 24), (37, 22), (38, 20), (40, 15), (43, 12), (48, 11), (51, 12), (51, 10),
     (48, 5), (42, -2), (40, -8), (39, -15), (37, -20), (35, -24), (33, -27),
     (30, -31), (27, -34), (20, -35), (17, -32), (15, -27), (13, -20), (12, -15),
     (13, -10), (9, -1), (9, 4), (6, 4), (3, 6), (-2, 5), (-7, 4), (-12, 8),
     (-15, 11), (-17, 15), (-17, 20), (-16, 24), (-15, 27), (-10, 29), (-9, 31)],
    [(-9, 43), (-9, 48), (-5, 48), (0, 49), (2, 51), (5, 53), (8, 55), (8, 57),
     (12, 56), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60), (28, 66), (25, 66),
     (22, 70), (30, 70), (40, 67), (50, 68), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 70),
     (170, 67), (178, 66), (178, 64), (170, 60), (162, 58), (158, 52), (156, 50),
     (150, 59), (142, 54), (141, 50), (140, 46), (138, 44), (135, 40), (132, 43),
     (130, 42), (127, 40), (126, 38), (122, 38), (120, 34), (121, 31), (120, 27),
     (118, 25), (115, 23), (110, 20), (108, 15), (109, 12), (107, 9), (104, 8),
     (103, 2), (100, 6), (98, 10), (97, 15), (94, 17), (92, 16), (91, 22), (88, 22),
     (86, 20), (82, 16), (80, 13), (77, 8), (72, 20), (70, 21), (68, 23), (66, 25),
     (61, 25), (57, 26), (56, 27), (54, 26), (52, 25), (50, 26), (48, 28), (50, 29),
     (48, 30), (47, 29), (49, 27), (50, 25), (52, 24), (55, 24), (57, 24), (59, 22),
     (58, 20), (55, 17), (52, 15), (48, 14), (44, 12), (43, 12), (40, 15), (38, 20),
     (35, 28), (34, 31), (36, 36), (30, 36), (27, 37), (23, 36), (22, 37), (19, 40),
     (18, 40), (16, 38), (16, 40), (18, 42), (14, 45), (12, 44), (10, 44), (8, 44),
     (7, 44), (6, 43), (3, 43), (3, 42), (0, 40), (-1, 38), (-2, 37), (-4, 36),
     (-5, 36), (-6, 36), (-7, 37), (-9, 37), (-9, 38)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (136, -35), (138, -35), (140, -38), (145, -38),
     (147, -38), (150, -37), (153, -32), (153, -27), (151, -24), (149, -20),
     (146, -19), (143, -15), (142, -11), (142, -14), (141, -17), (140, -18),
     (136, -15), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
     (118, -20), (114, -21)],
]

ISLANDS = [  # (lon, lat, rx, ry) rough blobs
    (-3, 54, 4, 5), (138, 37, 6, 4), (141, 40, 4, 5), (47, -19, 3, 6),
    (102, 0, 7, 3), (114, 1, 6, 5), (107, -7, 7, 2), (120, -2, 4, 3),
    (138, -4, 8, 3), (122, 13, 3, 5), (172, -42, 3, 4), (-19, 65, 4, 3),
]

PINS = [  # story number -> (lon, lat)
    (1, 50, 27),    # Ras Tanura / Hormuz
    (2, -78, 36),   # Washington (tariffs)
    (3, -30, 30),   # global markets (mid-Atlantic)
    (4, -71, 44),   # Huang / Nvidia (US East, spread from 2 and 6)
    (5, 31, 30),    # Cairo
    (6, -68, 39),   # New York (Macy's)
    (7, 107, -7),   # Bogor, Indonesia
    (8, 50, 53),    # Samara, Russia
    (9, 20, 52),    # Poland
    (10, -80, 26),  # Miami
    (11, 127, 40),  # North Korea
    (12, 114, 22),  # Hong Kong
    (13, -95, 29),  # SpaceX (Texas coast)
]


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(196, 216, 236), outline=RULE, width=1)
    mx0, my0, mx1, my1 = x0 + 6, y0 + 6, x1 - 6, y1 - 20

    def proj(lon, lat):
        px = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        py = my0 + (75 - lat) / 135 * (my1 - my0)
        return (px, py)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for lon, lat, rx, ry in ISLANDS:
        cx, cy = proj(lon, lat)
        sx = rx / 360 * (mx1 - mx0)
        sy = ry / 135 * (my1 - my0)
        draw.ellipse([cx - sx, cy - sy, cx + sx, cy + sy], fill=LAND, outline=LAND_EDGE)
    for n, lon, lat in PINS:
        px, py = proj(lon, lat)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255))
        f = font(SANS_B, 9 if n < 10 else 8)
        s = str(n)
        draw.text((px - text_w(draw, s, f) / 2, py - 5), s, font=f, fill=(255, 255, 255))
    draw.text((x0 + 8, y1 - 15), "Pins 1–13 mark the drawn stories — pin number = story number on this page.",
              font=font(SANS_I, 9), fill=SOFT_INK)


# ---------------------------------------------------------------- content
FEATURES = [
    dict(n=1, illus=illus_oil, badge="CLAIM",
         head="Houthis claim hit on Saudi refinery; tankers mined in Hormuz",
         text="Houthis said they attacked Ras Tanura, Saudi Arabia's largest "
              "refinery and export terminal. Iran said two tankers hit mines "
              "in the Strait of Hormuz and exploded; a third caught fire. "
              "No Saudi confirmation. (Reuters)"),
    dict(n=2, illus=illus_tariff, badge="OFFICIAL",
         head="US proposes tariffs up to 35% on 14 trading partners",
         text="After an 8-month probe, Washington proposed Section 301 duties: "
              "15% EU, Japan, Korea, Switzerland, Taiwan; up to 18% five SE "
              "Asian states; 20% Singapore and China; 25% India; 35% Vietnam. "
              "Comments due Jan 5. (Reuters, BBC)"),
    dict(n=3, illus=illus_markets, badge="CONFIRMED",
         head="Markets claw back; Asia bounces, oil near $95, gold surges",
         text="Wall Street erased deep Wednesday losses: S&P −0.25%, Dow +0.33% "
              "after a 1,100-point fall. Thursday: Nikkei +1.6%, Kospi +1.9%, "
              "Taiwan +2.0%. Brent $94.81, gold above $3,600, Bitcoin ~$61,000. "
              "US markets closed Thursday. (Reuters)"),
]

MEDIUMS = [
    dict(n=4, illus=illus_chip, badge="REPORTED",
         head="Spy or not? FBI, CIA split on Nvidia chief's ex-lover",
         text="Agencies split on spy claim; no DOJ probe into Jensen Huang. (Reuters)"),
    dict(n=5, illus=illus_cairo, badge="CONFIRMED",
         head="Tanker inferno on Cairo highway kills 31",
         text="Fuel tanker burned on Ring Road, Giza: 27 vehicles, 21 hurt. (AP, BBC)"),
    dict(n=6, illus=illus_balloon, badge="OFFICIAL",
         head="Macy's parade postponed first time in 100 years",
         text="100th parade moves to Sat Nov 28 ahead of 50–60 mph gusts. (Reuters, AP)"),
    dict(n=7, illus=illus_mine, badge="CONFIRMED",
         head="Indonesia mine rescue: 13 dead, 13 trapped",
         text="Search resumes at flooded Bogor gold pits; 26 trapped ~100 m down. (Reuters)"),
    dict(n=8, illus=illus_strike, badge="CONFIRMED",
         head="Ukraine hits two Russian refineries",
         text="Drones hit Kuibyshev, Syzran refineries; 15 hit in November. (Reuters)"),
    dict(n=9, illus=illus_poland, badge="OFFICIAL",
         head="Poland to set no-fly zone on Ukraine border",
         text="Zone up to ~50 km deep after Russian missiles, drone crossed over. (DW)"),
    dict(n=10, illus=illus_fedex, badge="CONFIRMED",
         head="FedEx jet overruns Miami runway",
         text="MD-11 crew unhurt; delays averaged 214 min into Thanksgiving. (AP, BBC)"),
    dict(n=11, illus=illus_missile, badge="CLAIM",
         head="Kim inspects nuclear sites, vows wider deployment",
         text="KCNA: nuclear status an 'irreversible reality.' Date not given. (KCNA)"),
    dict(n=12, illus=illus_towers, badge="CONFIRMED",
         head="Hong Kong marks year since fire that killed 168",
         text="Survivors returned to Wang Fuk Court; report blamed a cigarette. (BBC)"),
    dict(n=13, illus=illus_satellites, badge="OFFICIAL",
         head="FCC OKs SpaceX plan for 1 million satellites",
         text="'Starmind' data centres at 500–1,002 km; first by 2033. (Reuters, AP)"),
]

BRIEFS = [
    "Washington: Judge blocks FCC early review of ABC as retaliation (Reuters)",
    "California: King tides near 1983 record; Pacifica Pier collapses (CNN)",
    "Washington: Trump portfolios traded Nvidia 44 times this year (BBC)",
    "Cartagena: Forces storm supermarket, free all 76 hostages (BBC)",
    "Caracas: Venezuela signs $400M oil deal with Shell (PDVSA)",
    "Brasília: Lula bars Milei from inauguration, recalls ambassador (UOL)",
    "Kyiv: Ukraine says 5 Russian warplanes damaged at Savasleyka (BBC)",
    "London: RAF moving jets into hangars at night over drone fears (The Times)",
    "London: Poundland in administration — 11,000 jobs at risk (BBC)",
    "London: Duran Duran guitarist Andy Taylor dies at 65 (Reuters)",
    "London: UK to publish new treaties agreed with the EU (BBC)",
    "Gaza City: Israeli strike kills Hamas security chief, wife, daughters (Reuters)",
    "Jerusalem: Judges urge dropping bribery case against Netanyahu (Reuters)",
    "Washington: Kushner confirms direct talks with Iranian officials (Al Jazeera)",
    "Beirut: Lebanon to open second airport at Kleiat next month (Reuters)",
    "Damazin: RSF drones kill 19 civilians in Blue Nile state (Reuters)",
    "Abuja: Nigeria seizes $227M of meth, arrests 5 Mexicans (Reuters)",
    "Cape Town: Court clears Ramaphosa — impeachment collapses (Reuters)",
    "Pyongyang: North Korea expels Swiss diplomat, closes office (BBC)",
    "Dhaka: Garment wage up 36% — smallest rise in decades; clashes (Reuters)",
    "Beijing: China presses Netherlands over Nexperia chip row (Reuters)",
    "Washington: GDP revised up to 4.3%; core inflation stuck at 3.3% (Reuters)",
    "New York: Nvidia −3.9% — $2.3T below October peak (Reuters)",
    "Vienna: OPEC+ to set 2027 output policy Nov 29, UAE gone (Reuters)",
]

STATS = [
    ("31", "dead in Cairo tanker fire"),
    ("$94.81", "Brent crude (+3.5% Wed)"),
    ("14", "economies face new US tariffs"),
    ("100 yrs", "first Macy's parade postponement"),
    ("1,000,000", "satellites FCC OKs for SpaceX"),
    ("76", "hostages freed unharmed, Cartagena"),
]


# ------------------------------------------------------------------ page
def build():
    W = H = 1024
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M, X1 = 18, W - 18
    CW = X1 - M

    # masthead
    d.text((M, 8), "THE WORLD TODAY", font=font(SERIF_B, 31), fill=INK)
    date_s = "THURSDAY 26 NOVEMBER 2026"
    d.text((X1 - text_w(d, date_s, font(SANS_B, 15)), 10), date_s,
           font=font(SANS_B, 15), fill=RED)
    sub = "No. 330 · One day's world news on one page"
    d.text((X1 - text_w(d, sub, font(SANS, 10.5)), 30), sub,
           font=font(SANS, 10.5), fill=SOFT_INK)
    rule(d, M, X1, 47, 2, INK)
    rule(d, M, X1, 51, 1, INK)

    # headline + deck
    d.text((M, 56), "GULF OIL SHOCK", font=font(SERIF_B, 46), fill=INK)
    deck = ("Houthis say they struck Saudi Arabia's Ras Tanura refinery and Iran says tankers hit mines "
            "in the Strait of Hormuz — claims unconfirmed by Riyadh, but Brent crude jumped to $94.81. "
            "Plus: US tariffs on 14 partners, a spy row over Nvidia's chief, and markets clawing back.")
    block(d, M, 108, deck, font(SANS, 11.5), SOFT_INK, CW, 14, max_lines=2)

    # stat band
    sy = 138
    sw = int((CW - 5 * 8) / 6)
    for i, (num, lab) in enumerate(STATS):
        x = M + i * (sw + 8)
        card(d, x, sy, sw, 38)
        d.text((x + 6, sy + 3), num, font=font(SERIF_B, 17), fill=RED)
        block(d, x + 6, sy + 23, lab, font(SANS, 8), SOFT_INK, sw - 10, 9, max_lines=2)

    # region bar
    ry = 184
    region = ("NORTH AMERICA 8 · LATIN AMERICA 3 · EUROPE 7 · MIDDLE EAST 7 · "
              "AFRICA 3 · ASIA-PACIFIC 6 · MARKETS & GLOBAL 4 — 38 REPORTS IN ALL")
    d.text((M + (CW - text_w(d, region, font(SANS_B, 10.5))) / 2, ry), region,
           font=font(SANS_B, 10.5), fill=NAVY)
    rule(d, M, X1, ry - 4)
    rule(d, M, X1, ry + 16)

    # features (3 across)
    fy, fh = 208, 262
    fw = int((CW - 2 * 10) / 3)
    for i, f in enumerate(FEATURES):
        x = M + i * (fw + 10)
        card(d, x, fy, fw, fh)
        f["illus"](d, (x + 6, fy + 6, x + fw - 6, fy + 132))
        num_chip(d, x + 18, fy + 18, f["n"])
        hy = block(d, x + 8, fy + 138, f["head"], font(SERIF_B, 16.5), INK,
                   fw - 16, 19, max_lines=2)
        block(d, x + 8, hy + 2, f["text"], font(SANS, 10.5), SOFT_INK,
              fw - 16, 13, max_lines=5)
        badge(d, x + 8, fy + fh - 20, f["badge"])

    # mediums (5 x 2)
    my = 478
    mw = int((CW - 4 * 8) / 5)
    mh = 112
    for i, m in enumerate(MEDIUMS):
        col, row = i % 5, i // 5
        x = M + col * (mw + 8)
        y = my + row * (mh + 8)
        card(d, x, y, mw, mh)
        m["illus"](d, (x + 4, y + 4, x + mw - 4, y + 46))
        num_chip(d, x + 14, y + 14, m["n"], r=8)
        hy = block(d, x + 6, y + 50, m["head"], font(SANS_B, 10), INK,
                   mw - 12, 12, max_lines=2)
        block(d, x + 6, hy + 1, m["text"], font(SANS, 8.5), SOFT_INK,
              mw - 12, 10.5, max_lines=2)
        badge(d, x + 6, y + mh - 17, m["badge"])

    # map + DATE CHECK
    mapy = 718
    draw_map(d, (M, mapy, M + 682, mapy + 116))
    dx = M + 692
    dw = X1 - dx
    card(d, dx, mapy, dw, 116, fill=(250, 244, 224))
    d.text((dx + 8, mapy + 6), "DATE CHECK", font=font(SANS_B, 12), fill=RED)
    block(d, dx + 8, mapy + 24,
          "Every story on this page happened, or was first reported, on "
          "Thursday 26 November 2026 in some time zone. Late-Wednesday US "
          "announcements are included where the reaction ran on the 26th.",
          font(SANS, 9.5), INK, dw - 16, 12)
    ly = mapy + 76
    d.text((dx + 8, ly), "HOW SURE ARE WE?", font=font(SANS_B, 9.5), fill=NAVY)
    block(d, dx + 8, ly + 13,
          "CONFIRMED 2+ outlets · OFFICIAL on the record · REPORTED one "
          "outlet · CLAIM one side only",
          font(SANS, 8.5), SOFT_INK, dw - 16, 10.5)

    # briefs (2 columns)
    by = 842
    d.text((M, by), "MORE OF THE DAY — 24 BRIEFS", font=font(SANS_B, 12), fill=INK)
    rule(d, M, X1, by + 17)
    colw = int((CW - 16) / 2)
    f_brief = font(SANS, 9.5)
    f_num = font(SANS_B, 8.5)
    for i, b in enumerate(BRIEFS):
        col, row = divmod(i, 12)
        x = M + col * (colw + 16)
        y = by + 22 + row * 10.6
        d.text((x, y), f"{14 + i}.", font=f_num, fill=RED)
        d.text((x + 20, y), b, font=f_brief, fill=INK)

    # footer
    rule(d, M, X1, 992)
    foot = ("Compiled from Reuters · AP · BBC · CNN · Al Jazeera · DW · France 24 · KCNA · PDVSA · "
            "UOL · The Times · market data — Thursday 26 November 2026. One page, one day.")
    d.text((M + (CW - text_w(d, foot, font(SANS, 9))) / 2, 998), foot,
           font=font(SANS, 9), fill=SOFT_INK)

    # paper grain (deterministic) for a printed feel + file richness
    rng = random.Random(20261126)
    grain = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(grain)
    for _ in range(26000):
        gx, gy = rng.randint(0, W - 1), rng.randint(0, H - 1)
        gd.point((gx, gy), fill=rng.randint(0, 60))
    img = Image.composite(Image.new("RGB", (W, H), (240, 232, 210)), img, grain)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    img = build()
    out = os.path.join(here, "entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}, {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
