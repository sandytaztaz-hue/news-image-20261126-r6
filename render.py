#!/usr/bin/env python3
"""Render the R6 news broadsheet: Thursday 26 November 2026 in one image.
Build-time only. Draws entry.png (1024x1024) with Pillow + DejaVu fonts.
main.py is stdlib-only and just copies this pre-rendered file.
Section K (Sand, 14:55 WIT): hottest stories first, maximum detail,
good colours, unique scenes shot from different angles than the leaders.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

CREAM = (248, 244, 233)
PAPER = (255, 253, 246)
INK = (17, 17, 17)
GREEN = (20, 83, 45)
DARK = (31, 41, 55)
NAVY = (23, 37, 84)
RED = (185, 28, 28)
BLUE = (29, 78, 216)
AMBER = (180, 83, 9)
GOLD = (212, 160, 23)
GREY = (107, 114, 128)
LIGHTGREY = (156, 163, 175)
RULE = (60, 60, 60)
EU_BLUE = (0, 51, 153)

FDIR = "/usr/share/fonts/truetype/dejavu"
_FONT_CACHE = {}


def F(name, size):
    key = (name, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    try:
        font = ImageFont.truetype(os.path.join(FDIR, name), size)
    except OSError:
        font = ImageFont.load_default()
    _FONT_CACHE[key] = font
    return font


SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F("DejaVuSerif.ttf", s)
SERIF_I = lambda s: F("DejaVuSerif-Italic.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)


def tw(draw, text, font):
    return draw.textlength(text, font=font)


def wrap(draw, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, font, maxw, lh, fill=INK, align="left"):
    lines = wrap(draw, text, font, maxw)
    for ln in lines:
        if align == "center":
            draw.text((x + (maxw - draw.textlength(ln, font=font)) / 2, y), ln,
                      font=font, fill=fill)
        else:
            draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def badge(draw, x, y, label):
    col = {"OFFICIAL": (21, 101, 52), "CONFIRMED": BLUE,
           "REPORTED": AMBER, "CLAIM": RED}[label]
    f = SANS_B(8)
    w = int(draw.textlength(label, font=f)) + 8
    draw.rounded_rectangle([x, y, x + w, y + 12], radius=2, fill=col)
    draw.text((x + 4, y + 1), label, font=f, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- scenes
def scene_macy(d, x, y, w, h):
    """Low street-level angle: looking UP at the balloon over an empty
    avenue that stretches away below, storm clouds, diagonal rain."""
    d.rectangle([x, y, x + w, y + h], fill=(43, 58, 96))
    # storm clouds
    for cx, cy, rx, ry in [(x + 40, y + 10, 70, 12), (x + 190, y + 4, 80, 12),
                           (x + 280, y + 14, 60, 10), (x + 120, y + 2, 60, 9)]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(24, 32, 56))
    # converging avenue: buildings lean in, street narrows to the balloon
    d.polygon([(x, y + h), (x + 74, y + 8), (x + 108, y + 8), (x + 46, y + h)],
              fill=(16, 22, 40))
    d.polygon([(x + w, y + h), (x + w - 74, y + 8), (x + w - 108, y + 8),
               (x + w - 46, y + h)], fill=(16, 22, 40))
    for bx, by in [(x + 12, y + 40), (x + 20, y + 58), (x + 26, y + 66),
                   (x + w - 22, y + 40), (x + w - 30, y + 58), (x + w - 36, y + 66)]:
        d.rectangle([bx, by, bx + 6, by + 7], fill=(250, 204, 21))
    # street floor + converging kerb lines
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(24, 32, 56))
    d.line([x + 46, y + h, x + 108, y + 8], fill=(250, 204, 21), width=1)
    d.line([x + w - 46, y + h, x + w - 108, y + 8], fill=(250, 204, 21), width=1)
    for i in range(5):
        yy = y + h - 14 + i * 2
        d.line([x + w // 2 - 2, yy, x + w // 2 + 2, yy], fill=(250, 204, 21), width=1)
    # giant red balloon, low-angle: big, high, seen from below
    cx, cy, rx, ry = x + w // 2, y + 36, 54, 32
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(220, 38, 38),
              outline=(127, 29, 29), width=2)
    d.ellipse([cx - 26, cy - 14, cx - 12, cy + 2], fill=(255, 255, 255))
    d.ellipse([cx + 12, cy - 14, cx + 26, cy + 2], fill=(255, 255, 255))
    d.ellipse([cx - 21, cy - 10, cx - 16, cy - 3], fill=INK)
    d.ellipse([cx + 16, cy - 10, cx + 21, cy - 3], fill=INK)
    d.arc([cx - 18, cy - 2, cx + 18, cy + 22], 20, 160, fill=INK, width=2)
    d.ellipse([cx - 34, cy + 2, cx - 20, cy + 10], fill=(252, 165, 165))
    d.ellipse([cx + 20, cy + 2, cx + 34, cy + 10], fill=(252, 165, 165))
    # ropes fanning down to the street
    for dx in (-34, -12, 12, 34):
        d.line([cx + dx, cy + ry - 2, cx + dx // 3, y + h - 10],
               fill=(200, 200, 200), width=1)
    # diagonal rain
    for i in range(30):
        rx0 = x + (i * 41) % w
        ry0 = y + (i * 29) % (h - 16)
        d.line([rx0, ry0, rx0 - 5, ry0 + 10], fill=(147, 197, 253), width=1)
    # street lamps at the bottom (kept clear of the badges, bottom-left)
    for lx in (x + 100, x + w - 52):
        d.line([lx, y + h - 16, lx, y + h - 30], fill=(200, 200, 200), width=2)
        d.ellipse([lx - 4, y + h - 34, lx + 4, y + h - 26], fill=(250, 204, 21))
    # badges, stacked vertically at the BOTTOM-LEFT so they never cover
    # the balloon's face
    f = SANS_B(10)
    for by, label, col in [(y + h - 32, "60 MPH", RED),
                           (y + h - 18, "MOVED TO SATURDAY", GREEN)]:
        bw = int(d.textlength(label, font=f)) + 10
        bx = x + 6
        d.rounded_rectangle([bx, by, bx + bw, by + 14], radius=3, fill=col)
        d.text((bx + 5, by + 2), label, font=f, fill=(255, 255, 255))
    f2 = SANS_B(9)
    d.rounded_rectangle([x + 6, y + 4, x + 46, y + 17], radius=3, fill=GOLD)
    d.text((x + 10, y + 6), "100th", font=f2, fill=INK)


def scene_eu(d, x, y, w, h):
    """Top-down: a round table seen from above, gold stars ringing it,
    leaders seated around the edge."""
    d.rectangle([x, y, x + w, y + h], fill=(8, 38, 110))
    cx, cy, r = x + w // 2, y + 36, 30
    # table seen from above
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 230, 210),
              outline=GOLD, width=2)
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        sx, sy = cx + int(24 * math.cos(a)), cy + int(24 * math.sin(a))
        d.polygon([(sx, sy - 3), (sx + 1, sy - 1), (sx + 3, sy), (sx + 1, sy + 1),
                   (sx, sy + 3), (sx - 1, sy + 1), (sx - 3, sy), (sx - 1, sy - 1)],
                  fill=GOLD)
    f = SANS_B(12)
    t = "EU 27"
    d.text((cx - d.textlength(t, font=f) / 2, cy - 7), t, font=f, fill=INK)
    # leaders seated around the table, seen from above
    cols = [(185, 28, 28), (255, 255, 255), (20, 83, 45), (250, 204, 21),
            (29, 78, 216), (255, 255, 255), (185, 28, 28), (20, 83, 45),
            (250, 204, 21), (29, 78, 216), (255, 255, 255), (185, 28, 28)]
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        sx = cx + int(40 * math.cos(a))
        sy = cy + int(40 * math.sin(a))
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=cols[i],
                  outline=(255, 255, 255), width=1)
    # flags row at the foot of the table
    for i, c in enumerate(cols[:8]):
        fx = x + 8 + i * 40
        d.rectangle([fx, y + h - 20, fx + 30, y + h - 8], fill=c,
                    outline=(255, 255, 255), width=1)


def scene_chess(d, x, y, w, h):
    """Low board-level angle: towering pieces in the foreground, big
    clock faces up top, board stretching back into the hall."""
    d.rectangle([x, y, x + w, y + h], fill=(120, 72, 20))
    d.rectangle([x, y, x + w, y + 12], fill=(90, 50, 12))
    for lx in range(x + 20, x + w - 10, 60):
        d.ellipse([lx, y + 3, lx + 12, y + 8], fill=(250, 204, 21))
    # board in perspective: narrow at the back, wide at the front
    top_y, bot_y = y + 18, y + h - 8
    top_w, bot_w = 150, 260
    tx0, bx0 = x + w // 2 - top_w // 2, x + w // 2 - bot_w // 2
    for r in range(8):
        fy0 = top_y + (bot_y - top_y) * r / 8
        fy1 = top_y + (bot_y - top_y) * (r + 1) / 8
        lw0 = top_w + (bot_w - top_w) * r / 8
        lw1 = top_w + (bot_w - top_w) * (r + 1) / 8
        lx0 = x + w // 2 - lw0 // 2
        lx1 = x + w // 2 - lw1 // 2
        for c in range(8):
            col = (240, 217, 181) if (r + c) % 2 == 0 else (120, 72, 20)
            px0 = lx0 + (lw0 * c / 8)
            px1 = lx0 + (lw0 * (c + 1) / 8)
            qx0 = lx1 + (lw1 * c / 8)
            qx1 = lx1 + (lw1 * (c + 1) / 8)
            d.polygon([(px0, fy0), (px1, fy0), (qx1, fy1), (qx0, fy1)], fill=col)
    # towering pieces in the foreground (kept clear of the clocks)
    for px, col, tall in [(x + 70, (255, 255, 255), True),
                          (x + w - 90, (20, 20, 20), True),
                          (x + w // 2 + 6, (255, 255, 255), False)]:
        ph = 34 if tall else 24
        pw = 14 if tall else 11
        d.ellipse([px, y + h - 8 - ph - 8, px + pw, y + h - 8 - ph + 4],
                  fill=col, outline=INK)
        d.rectangle([px + 2, y + h - 8 - ph + 4, px + pw - 2, y + h - 8],
                    fill=col, outline=INK)
        d.rectangle([px - 2, y + h - 10, px + pw + 2, y + h - 6], fill=col, outline=INK)
    # two big clocks reading 1:32, labels under the time
    for i, cx in enumerate((x + 8, x + w - 56)):
        d.rectangle([cx, y + 14, cx + 48, y + 50], fill=(245, 245, 220),
                    outline=INK, width=2)
        f = SANS_B(12)
        d.text((cx + 9, y + 18), "1:32", font=f, fill=INK)
        f2 = SANS_B(7)
        lab = "GUKESH" if i == 0 else "SINDAROV"
        d.text((cx + (48 - d.textlength(lab, font=f2)) / 2, y + 36), lab,
               font=f2, fill=INK)
    # crowd silhouettes at the very foot of the board
    for i, sx in enumerate(range(x + 10, x + w - 10, 30)):
        d.ellipse([sx, y + h - 12, sx + 9, y + h - 4], fill=(40, 25, 8))


def mini(d, x, y, w, h, kind):
    """Small flat scene for a medium card."""
    bg = {"missile": (15, 23, 42), "memorial": (68, 64, 60), "chart": (6, 78, 59),
          "chip": (30, 58, 138), "gavel": (88, 28, 28), "shield": (30, 58, 138),
          "scales": (120, 53, 15), "flag": (15, 23, 42), "blast": (69, 26, 3),
          "refinery": (69, 26, 3), "mine": (41, 37, 36), "clinic": (6, 78, 59),
          "tanker": (8, 47, 73), "plane": (12, 74, 110), "closed": (55, 65, 81),
          "march": (101, 28, 28), "tube": (133, 77, 14)}[kind]
    d.rectangle([x, y, x + w, y + h], fill=bg)
    cx, cy = x + w // 2, y + h // 2
    if kind == "missile":
        for i, mx in enumerate((x + 14, x + 60, x + 104)):
            d.line([mx, y + h - 6, mx + 16, y + 8], fill=(251, 191, 36), width=2)
            d.ellipse([mx + 12, y + 4, mx + 20, y + 12], fill=(255, 255, 255))
        for bx in range(x + 6, x + w - 6, 18):
            d.rectangle([bx, y + h - 8, bx + 10, y + h - 2], fill=(30, 41, 59))
    elif kind == "refinery":
        # storage tanks with a flame column and black smoke
        for tx in (x + 8, x + 52, x + 96):
            d.rectangle([tx, y + h - 20, tx + 34, y + h - 4], fill=(148, 163, 184))
            d.ellipse([tx, y + h - 26, tx + 34, y + h - 14], fill=(203, 213, 225))
        d.polygon([(cx - 10, y + h - 22), (cx, y + 4), (cx + 10, y + h - 22)],
                  fill=(249, 115, 22))
        d.polygon([(cx - 5, y + h - 22), (cx, y + 12), (cx + 5, y + h - 22)],
                  fill=(250, 204, 21))
        for sx, sy, sr in [(cx - 16, y + 8, 5), (cx + 14, y + 4, 6), (cx + 4, y + 2, 4)]:
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(31, 41, 55))
    elif kind == "mine":
        # flooded shaft: dark mouth, blue water, ropes, rescue lamps
        d.rectangle([cx - 18, y + 4, cx + 18, y + h - 6], fill=(12, 10, 9))
        d.rectangle([cx - 18, y + h - 14, cx + 18, y + h - 6], fill=(37, 99, 235))
        for rx in (cx - 12, cx + 12):
            d.line([rx, y + 4, rx, y + h - 14], fill=(250, 204, 21), width=2)
        for lx in (x + 10, x + w - 14):
            d.ellipse([lx, y + 6, lx + 8, y + 14], fill=(250, 204, 21))
            d.rectangle([lx + 3, y + 14, lx + 5, y + 24], fill=(148, 163, 184))
        d.line([x + 4, y + h - 4, x + w - 4, y + h - 4], fill=(120, 113, 108), width=2)
    elif kind == "clinic":
        # red cross + rising case curve
        d.rectangle([cx - 16, cy - 16, cx + 16, cy + 16], fill=(255, 255, 255))
        d.rectangle([cx - 4, cy - 13, cx + 4, cy + 13], fill=RED)
        d.rectangle([cx - 13, cy - 4, cx + 13, cy + 4], fill=RED)
        pts = [(x + 6, y + h - 8), (x + 34, y + h - 14), (x + 62, y + 18),
               (x + 90, y + 10), (x + w - 8, y + 4)]
        d.line(pts, fill=(252, 165, 165), width=2)
    elif kind == "memorial":
        d.ellipse([cx - 14, cy - 10, cx + 14, cy + 12], fill=(250, 204, 21))
        d.rectangle([cx - 2, cy - 18, cx + 2, cy - 8], fill=(255, 255, 255))
        d.rectangle([cx - 8, cy + 12, cx + 8, y + h - 2], fill=(120, 113, 108))
    elif kind == "chart":
        pts = [(x + 6, y + h - 8), (x + 30, y + h - 20), (x + 54, y + h - 12),
               (x + 78, y + 14), (x + 104, y + 6), (x + w - 8, y + 4)]
        d.line(pts, fill=(52, 211, 153), width=3)
        for px, py in pts:
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
    elif kind == "chip":
        d.rectangle([cx - 16, cy - 12, cx + 16, cy + 12], fill=(30, 41, 59),
                    outline=(147, 197, 253), width=2)
        d.rectangle([cx - 7, cy - 5, cx + 7, cy + 5], fill=(147, 197, 253))
        for i in range(3):
            d.line([cx - 16, cy - 7 + i * 7, cx - 24, cy - 7 + i * 7], fill=(147, 197, 253), width=2)
            d.line([cx + 16, cy - 7 + i * 7, cx + 24, cy - 7 + i * 7], fill=(147, 197, 253), width=2)
    elif kind == "gavel":
        d.line([cx - 16, cy + 10, cx + 16, cy - 12], fill=(210, 180, 140), width=4)
        d.rectangle([cx - 2, cy - 16, cx + 22, cy - 6], fill=(120, 72, 20))
        d.rectangle([cx - 14, cy + 12, cx + 14, y + h - 4], fill=(180, 140, 90))
    elif kind == "shield":
        d.polygon([(cx, cy - 14), (cx + 14, cy - 8), (cx + 14, cy + 4),
                   (cx, cy + 16), (cx - 14, cy + 4), (cx - 14, cy - 8)], fill=(255, 255, 255))
        d.polygon([(cx, cy - 9), (cx + 8, cy - 5), (cx + 8, cy + 3),
                   (cx, cy + 10), (cx - 8, cy + 3), (cx - 8, cy - 5)], fill=BLUE)
    elif kind == "scales":
        d.line([cx, cy - 14, cx, cy + 12], fill=(255, 255, 255), width=2)
        d.line([cx - 16, cy - 10, cx + 16, cy - 10], fill=(255, 255, 255), width=2)
        d.polygon([(cx - 20, cy - 8), (cx - 12, cy - 8), (cx - 16, cy + 2)], fill=(250, 204, 21))
        d.polygon([(cx + 12, cy - 8), (cx + 20, cy - 8), (cx + 16, cy + 2)], fill=(250, 204, 21))
    elif kind == "flag":
        d.line([cx - 14, cy - 14, cx - 14, cy + 14], fill=(255, 255, 255), width=2)
        d.polygon([(cx - 14, cy - 14), (cx + 16, cy - 10), (cx - 14, cy - 4)], fill=(185, 28, 28))
        d.rectangle([cx - 2, cy + 6, cx + 20, y + h - 6], fill=(100, 116, 139))
    elif kind == "blast":
        for a in range(8):
            ang = math.pi * 2 * a / 8
            d.line([cx, cy, cx + int(18 * math.cos(ang)), cy + int(14 * math.sin(ang))],
                   fill=(251, 191, 36), width=3)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(255, 255, 255))
    elif kind == "tanker":
        d.rectangle([x + 10, y + h - 16, x + w - 10, y + h - 8], fill=(185, 28, 28))
        d.rectangle([x + w - 34, y + h - 28, x + w - 12, y + h - 16], fill=(255, 255, 255))
        d.line([x + 4, y + h - 4, x + w - 4, y + h - 4], fill=(56, 189, 248), width=2)
        d.line([x + 20, y + 6, x + 30, y + h - 18], fill=(148, 163, 184), width=2)
    elif kind == "plane":
        d.polygon([(cx - 22, cy), (cx - 4, cy - 6), (cx + 20, cy - 2), (cx - 4, cy + 4)],
                  fill=(255, 255, 255))
        d.polygon([(cx - 6, cy - 2), (cx - 2, cy - 14), (cx + 4, cy - 2)], fill=(255, 255, 255))
        d.polygon([(cx - 6, cy + 2), (cx - 2, cy + 12), (cx + 4, cy + 2)], fill=(255, 255, 255))
    elif kind == "closed":
        d.rectangle([cx - 20, cy - 12, cx + 20, cy + 12], fill=(255, 255, 255))
        d.line([cx - 14, cy - 6, cx + 14, cy + 6], fill=RED, width=3)
        d.line([cx - 14, cy + 6, cx + 14, cy - 6], fill=RED, width=3)
    elif kind == "march":
        for i, sx in enumerate(range(x + 10, x + w - 10, 20)):
            d.ellipse([sx, cy - 8, sx + 8, cy], fill=(255, 255, 255))
            d.rectangle([sx, cy, sx + 8, cy + 12], fill=(255, 255, 255))
            d.rectangle([sx + 3, cy - 16, sx + 5, cy - 6], fill=(250, 204, 21))
            d.rectangle([sx + 5, cy - 16, sx + 15, cy - 10], fill=(250, 204, 21))
    elif kind == "tube":
        d.rounded_rectangle([x + 14, cy - 12, x + w - 14, cy + 12], radius=6,
                            fill=(185, 28, 28))
        d.rectangle([x + 22, cy - 7, x + w - 40, cy + 1], fill=(186, 230, 253))
        d.ellipse([cx - 3, cy + 4, cx + 3, cy + 10], fill=(255, 255, 255))


# ---------------------------------------------------------------- content
HEROES = [
    dict(num=1, badge="CONFIRMED", src="AP",
         head="Nor'easter grounds Macy's 100th parade",
         deck="60 mph gusts hit New York on Thanksgiving; the parade moves to Saturday, its first weather delay in 100 years.",
         why="The centennial parade is delayed a day.",
         scene="macy"),
    dict(num=2, badge="CONFIRMED", src="Reuters",
         head="EU summit splits over Kyiv's billions",
         deck="Leaders open a two-day Brussels summit on the \u20ac45bn Ukraine loan and the 2028\u201334 budget; day one ends with no deal.",
         why="No money for Ukraine until a deal is struck.",
         scene="eu"),
    dict(num=3, badge="CONFIRMED", src="FIDE",
         head="Gukesh v Sindarov: Game 3 ends in a third straight draw",
         deck="60 moves in Geneva, level 1\u00bd\u20131\u00bd; Sindarov had White in a Berlin Defence. Friday is a rest day; Game 4 is Saturday.",
         why="The title race stays dead level at 1\u00bd\u20131\u00bd.",
         scene="chess"),
]

# Ordered by HEAT: overnight breaking stories first, routine last.
MEDIUMS = [
    dict(num=4, tag="KYIV", badge="CONFIRMED", src="Reuters",
         head="Missiles hit Kyiv shopping mall overnight",
         deck="Four hurt, two critical; mall and two buildings hit.",
         stat="4 HURT", scene="missile"),
    dict(num=5, tag="BANGKOK", badge="CONFIRMED", src="AP",
         head="Blast at Bangkok refinery injures nine",
         deck="Nine hurt, three critical at Bangchak; production halted.",
         stat="9 INJURED", scene="refinery"),
    dict(num=6, tag="BOGOR", badge="CONFIRMED", src="AP",
         head="Bogor mine flood toll reaches 13 dead",
         deck="13 dead, 13 still missing in two flooded shafts.",
         stat="13 DEAD", scene="mine"),
    dict(num=7, tag="DR CONGO", badge="CONFIRMED", src="Reuters",
         head="Congo Ebola cases pass 12,000",
         deck="12,021 cases, 5,904 dead \u2014 second-largest on record.",
         stat="12,021 CASES", scene="clinic"),
    dict(num=8, tag="RIYADH", badge="CONFIRMED", src="Reuters",
         head="Saudi defences down two Houthi missiles",
         deck="Two missiles downed over Riyadh; one dead at Jazan.",
         stat="2 DOWNED", scene="missile"),
    dict(num=9, tag="KUWAIT", badge="CONFIRMED", src="Italy FM",
         head="Two Italians killed in drone attack on Kuwait",
         deck="Two Italian technicians die; Iran denies any role.",
         stat="2 KILLED", scene="blast"),
    dict(num=10, tag="SEOUL", badge="OFFICIAL", src="Reuters",
         head="Bank of Korea hikes rate to 3.25%",
         deck="25bp hike to 3.25% as chip exports rally; growth lifted.",
         stat="3.25%", scene="chart"),
    dict(num=11, tag="NAIROBI", badge="CONFIRMED", src="Reuters",
         head="Kenya convicts Paul Mackenzie on terror counts",
         deck="Guilty on all five counts; already serving 200 years.",
         stat="200 YEARS", scene="gavel"),
    dict(num=12, tag="WARSAW", badge="REPORTED", src="Reuters",
         head="Poland urges NATO to weigh downing missiles",
         deck="Warsaw asks allies to weigh intercepts over Ukraine.",
         stat="WEIGH INTERCEPTS", scene="shield"),
    dict(num=13, tag="JERUSALEM", badge="REPORTED", src="Reuters",
         head="Court urges dropping bribery charge vs Netanyahu",
         deck="Case 4000 conviction unlikely; two other cases remain.",
         stat="CASE 4000", scene="scales"),
    dict(num=14, tag="PYONGYANG", badge="REPORTED", src="Reuters",
         head="North Korea orders Switzerland to shut its office",
         deck="Envoy gets 48 hours to leave after a sanctions row.",
         stat="48 HOURS", scene="flag"),
    dict(num=15, tag="TAIPEI", badge="REPORTED", src="Reuters",
         head="Taiwan confident of keeping 15% US tariff",
         deck="Taipei defends 15% ceiling; servers and chips exempt.",
         stat="15% TARIFF", scene="chip"),
    dict(num=16, tag="TOKYO", badge="REPORTED", src="Yonhap",
         head="Asian stocks bounce back",
         deck="Kospi +0.3%, Nikkei +0.9%; chip shares lead rebound.",
         stat="NIKKEI +0.9%", scene="chart"),
    dict(num=17, tag="MUMBAI", badge="OFFICIAL", src="PTI",
         head="India marks 18 years since 26/11",
         deck="Tributes for 166 killed in 2008; Constitution turns 77.",
         stat="18 YEARS", scene="memorial"),
]

BRIEFS = [
    (18, "MURMANSK", "Governor held in graft probe", "Reuters"),
    (19, "WASHINGTON", "CDC reports nine measles deaths in 2026", "Reuters"),
    (20, "CHICAGO", "Radar fault delays flights at O'Hare", "Reuters"),
    (21, "MADRID", "Abrego Garcia lands in Spain after US deal", "Reuters"),
    (22, "FORT HOOD", "Nidal Hasan seeks stay of execution", "Reuters"),
    (23, "BERLIN", "Merz threatens EU budget veto over Kyiv loan", "Guardian"),
    (24, "MADRID", "Sanchez defends housing, migration record", "EFE"),
    (25, "DHAKA", "Court jails three Hasina aides in terror case", "Daily Star"),
    (26, "LIMA", "Peru shuts dozens of ports as swells batter coast", "Reuters"),
    (27, "VILLAVICENCIO", "Car bomb wounds 23 as unrest spreads", "Reuters"),
    (28, "LONDON", "UK publishes post-Brexit treaty texts", "BBC"),
    (29, "CARTAGENA", "Two dozen hostages seized in supermarket", "AP"),
    (30, "ASTANA", "Kazakhstan seeks secret extradition of activist", "Lawyers"),
    (31, "CHENNAI", "Cabinet clears Rs 4,288-cr port terminal", "PTI"),
    (32, "NEW DELHI", "India adds 6,000 IIT seats for AI, space", "PTI"),
    (33, "TOKYO", "Kioxia jumps 12.6% on Nvidia tie-up", "AP"),
    (34, "CAPE TOWN", "South Africa sweep Bangladesh 2\u20130", "AFP"),
    (35, "SOFIA", "Bulgaria joins Ukraine loan's civilian part", "Guardian"),
    (36, "WASHINGTON", "Trump adds sweeping tariffs, unfazed", "Reuters"),
    (37, "BRAS\u00cdLIA", "US plans surprise Brazil tariffs, 10% on jets", "Reuters"),
    (38, "HONG KONG", "Flowers laid a year after fire killed 168", "AP"),
    (39, "GENEVA", "Hera reveals DART crater on Dimorphos", "ESA"),
    (40, "NAIROBI", "Kenya secures 293,600 jobs in Saudi Arabia", "Reuters"),
    (41, "KATHMANDU", "India\u2013Nepal aid \u20b915,000 crore agreed", "PTI"),
    (42, "NEW DELHI", "IPL 2027 auction pool: 1,220 players", "PTI"),
    (43, "BRUSSELS", "EU backs Hern\u00e1ndez de Cos as next ECB chief", "AP"),
    (44, "IBIZA", "Diesel tanker capsizes; one crew dies", "Reuters"),
    (45, "SYDNEY", "Virgin staff strike at four airports", "ASU"),
    (46, "NEW YORK", "US markets shut for Thanksgiving", "NYSE"),
    (47, "PARIS", "Students march from Bastille to Panth\u00e9on", "Franceinfo"),
    (48, "LONDON", "Tube drivers begin eight-strike campaign", "RMT"),
]

DATE_CHECK = [
    "25 Nov \u2014 Macy's parade postponement ANNOUNCED",
    "25 Nov \u2014 Shenzhou-24 launches and docks; first Pakistani in orbit",
    "25 Nov \u2014 Cairo Ring Road tanker fire kills 31",
    "25 Nov \u2014 Solomon Islands signs security treaty with Australia",
    "25 Nov \u2014 Leaked data put Russian war dead near 500,000",
    "25 Nov \u2014 US proposes tariffs on 14 trading partners",
    "25 Nov \u2014 Russian strikes cut power in five Ukraine regions, 5 killed",
    "25 Nov \u2014 Gukesh\u2013Sindarov Game 2 ends in a 20-move draw",
    "25 Nov \u2014 Houthis claim Ras Tanura hit; coalition: 4 drones downed",
    "25 Nov \u2014 Real Madrid 5\u20131 PSV; PSG 2\u20132 Roma (Champions League)",
    "24 Nov \u2014 24 Kebbi schoolgirls freed",
    "24 Nov \u2014 Sooryavanshi's 204 off 53 v UAE",
]

UTC = [
    ("00:51", "Kyiv hit, 4 hurt"),
    ("01:00", "Korea hikes 3.25%"),
    ("06:50", "HK silent for 168"),
    ("07:45", "Bangkok blast, 9 hurt"),
    ("12:00", "Tube walkout"),
    ("13:00", "Paris march"),
    ("14:00", "Game 3 begins"),
]

NUMBERS = [
    ("60 MPH", "gusts ground Macy's parade"),
    ("\u20ac45bn", "Kyiv loan on the table"),
    ("3.25%", "Bank of Korea's new rate"),
    ("18", "years since the 26/11 Mumbai attacks"),
    ("77", "years of India's Constitution"),
    ("12,021", "Ebola cases in DR Congo"),
]

# Recounted: NA 6, Europe 15, Middle East 3, Asia 15, Africa 4, Oceania 1, S. America 4
REGIONS = [
    ("N. AMERICA", 6, (29, 78, 216)), ("EUROPE", 15, (20, 83, 45)),
    ("MIDDLE EAST", 3, (180, 83, 9)), ("ASIA", 15, (185, 28, 28)),
    ("AFRICA", 4, (120, 53, 15)), ("OCEANIA", 1, (6, 78, 59)),
    ("S. AMERICA", 4, (101, 28, 28)),
]

PINS = {1: (62, 52), 2: (166, 36), 3: (176, 56), 4: (206, 44), 5: (282, 92),
        6: (288, 106), 7: (178, 116), 8: (212, 82), 9: (230, 80), 10: (296, 62),
        11: (210, 122), 12: (188, 30), 13: (224, 62), 14: (306, 48),
        15: (296, 84), 16: (308, 74), 17: (258, 90)}


def fit_brief(draw, n, city, head, src, maxw):
    """One brief line, GUARANTEED to fit inside maxw pixels (measured with
    the real font). Score every (size, keep-source?, words-kept) candidate
    that fits and take the best: keep the source if possible, keep as many
    headline words as possible, then the largest size. Trimmed headlines
    get an ellipsis. Absolute fallback hard-truncates with an ellipsis,
    so the returned line always measures <= maxw -- text can never run
    into the next column or past the panel edge."""
    prefix = "%d. %s \u2014 " % (n, city)
    words = head.split()
    best = None
    for fs in (9, 8, 7):
        ff = SANS(fs)
        for with_src in (True, False):
            for k in range(len(words), 0, -1):
                cand = " ".join(words[:k])
                if k < len(words):
                    cand += " \u2026"
                line = prefix + cand + (" \u2014 " + src if with_src else "")
                if draw.textlength(line, font=ff) <= maxw:
                    score = (1 if with_src else 0, k, fs)
                    if best is None or score > best[0]:
                        best = (score, line, ff)
    if best is not None:
        return best[1], best[2]
    # Absolute fallback: hard character truncation at 7px, measured.
    ff = SANS(7)
    line = prefix + head + " \u2014 " + src
    while len(line) > 4 and draw.textlength(line + "\u2026", font=ff) > maxw:
        line = line[:-1]
    return line.rstrip() + "\u2026", ff


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # thin outer frame
    d.rectangle([4, 4, W - 5, H - 5], outline=INK, width=1)

    # 1. kicker band — NEAT FIX: slim text masthead (no heavy band),
    # one thin deep-green rule under it, green identity kept.
    f = SANS_B(11)
    d.text((12, 14), "THE WORLD IN ONE DAY", font=f, fill=INK)
    rt = "48 STORIES \u00b7 7 REGIONS \u00b7 EVERY ONE FIRST REPORTED THU 26 NOV 2026"
    d.text((1012 - d.textlength(rt, font=f), 14), rt, font=f, fill=INK)
    d.line([12, 32, 1012, 32], fill=GREEN, width=2)

    # 2. giant date headline — "26 November 2026" in crimson red,
    # "Thursday" in black (reference model).
    f = SERIF_B(46)
    t1, t2 = "Thursday ", "26 November 2026"
    x0 = (W - d.textlength(t1 + t2, font=f)) / 2
    d.text((x0, 36), t1, font=f, fill=INK)
    d.text((x0 + d.textlength(t1, font=f), 36), t2, font=f, fill=RED)

    # 3. strapline — red, like the reference.
    f = SERIF_I(13)
    t = "Nor'easter grounds Macy's 100th parade \u00b7 EU splits over Kyiv's billions \u00b7 Chess dead level in Geneva"
    d.text(((W - d.textlength(t, font=f)) / 2, 88), t, font=f, fill=RED)

    # 4. numbers band
    d.line([12, 106, 1012, 106], fill=RULE, width=1)
    d.line([12, 146, 1012, 146], fill=RULE, width=1)
    colw = 1000 / 6
    for i, (num, cap) in enumerate(NUMBERS):
        cx = 12 + i * colw
        fn = SERIF_B(24)
        d.text((cx + (colw - d.textlength(num, font=fn)) / 2, 110), num, font=fn, fill=INK)
        fc = SANS(9)
        lines = wrap(d, cap, fc, colw - 10)
        yy = 136 if len(lines) == 1 else 132
        for ln in lines:
            d.text((cx + (colw - d.textlength(ln, font=fc)) / 2, yy), ln, font=fc, fill=(60, 60, 60))
            yy += 10
        if i:
            d.line([cx, 110, cx, 144], fill=(200, 200, 190), width=1)

    # 5. UTC strip (7 timed entries, navy)
    d.rectangle([12, 150, 1012, 170], fill=NAVY)
    x = 20
    f = SANS_B(9)
    d.text((x, 155), "THE DAY IN UTC", font=f, fill=(251, 191, 36))
    x += d.textlength("THE DAY IN UTC", font=f) + 12
    f2 = SANS(9)
    for idx, (tm, label) in enumerate(UTC):
        ft = SANS_B(9)
        d.text((x, 155), tm, font=ft, fill=(248, 113, 113))
        x += d.textlength(tm, font=ft) + 4
        d.text((x, 155), label, font=f2, fill=(255, 255, 255))
        x += d.textlength(label, font=f2) + 5
        if idx < len(UTC) - 1:
            d.text((x, 155), "\u00b7", font=f2, fill=(251, 191, 36))
            x += 9

    # 6. region strip: equal-width segments so no label can crowd another
    segw = 1000 / len(REGIONS)
    for i, (name, count, col) in enumerate(REGIONS):
        x = 12 + i * segw
        d.rectangle([x, 174, x + segw - 2, 192], fill=col)
        f = SANS_B(9)
        t = "%s %d" % (name, count)
        d.text((x + (segw - 2 - d.textlength(t, font=f)) / 2, 178), t, font=f,
               fill=(255, 255, 255))

    # 7. heroes
    hy, hh, hw, gap = 196, 172, 328, 8
    for i, h in enumerate(HEROES):
        x = 12 + i * (hw + gap)
        d.rectangle([x, hy, x + hw, hy + hh], fill=PAPER, outline=(180, 170, 150), width=1)
        sy = hy + 1
        {"macy": scene_macy, "eu": scene_eu, "chess": scene_chess}[h["scene"]](
            d, x + 1, sy, hw - 2, 76)
        yy = sy + 80
        # number disc
        d.ellipse([x + 6, yy, x + 20, yy + 14], fill=GREEN)
        f = SANS_B(9)
        d.text((x + 10, yy + 2), str(h["num"]), font=f, fill=(255, 255, 255))
        bw = badge(d, x + 24, yy + 1, h["badge"])
        f2 = SANS(9)
        d.text((x + 24 + bw + 6, yy + 2), "No. %d \u00b7 %s" % (h["num"], h["src"]),
               font=f2, fill=GREY)
        yy += 18
        fh = SERIF_B(15)
        yy = para(d, x + 6, yy, h["head"], fh, hw - 12, 17)
        fd = SANS(9)
        yy = para(d, x + 6, yy + 1, h["deck"], fd, hw - 12, 11)
        # WHY IT MATTERS — one measured line, red label + black text.
        fl, ft = SANS_B(8), SANS(8)
        lab = "WHY IT MATTERS: "
        d.text((x + 6, yy + 1), lab, font=fl, fill=RED)
        d.text((x + 6 + d.textlength(lab, font=fl), yy + 1), h["why"],
               font=ft, fill=INK)

    # 8. mediums: 2 rows of 7
    mw, mh, mgap = 138, 128, 6
    for r in range(2):
        for c in range(7):
            m = MEDIUMS[r * 7 + c]
            x = 11 + c * (mw + mgap)
            y = 372 + r * (mh + 4)
            d.rectangle([x, y, x + mw, y + mh], fill=PAPER, outline=(180, 170, 150), width=1)
            mini(d, x + 1, y + 1, mw - 2, 40, m["scene"])
            # red stat badge, same corner on every card: top-right of the
            # mini scene, solid red so it reads on any scene background.
            fs = SANS_B(8)
            sw = int(d.textlength(m["stat"], font=fs)) + 10
            d.rounded_rectangle([x + mw - sw - 4, y + 4, x + mw - 4, y + 17],
                                radius=3, fill=RED)
            d.text((x + mw - sw + 1, y + 6), m["stat"], font=fs, fill=(255, 255, 255))
            yy = y + 44
            d.ellipse([x + 5, yy, x + 17, yy + 12], fill=GREEN)
            f = SANS_B(8)
            d.text((x + 8, yy + 1), str(m["num"]), font=f, fill=(255, 255, 255))
            bw = badge(d, x + 20, yy, m["badge"])
            yy += 15
            f2 = SANS_B(8)
            d.text((x + 5, yy), m["tag"], font=f2, fill=RED)
            f3 = SANS(8)
            d.text((x + 5 + d.textlength(m["tag"], font=f2) + 4, yy),
                   "\u00b7 " + m["src"], font=f3, fill=GREY)
            yy += 11
            fh = SERIF_B(11)
            yy = para(d, x + 5, yy, m["head"], fh, mw - 10, 12)
            fd = SANS(8)
            para(d, x + 5, yy + 1, m["deck"], fd, mw - 10, 10)

    # 9. map panel (bottom-left)
    mx, my, mw2, mh2 = 12, 636, 320, 202
    d.rectangle([mx, my, mx + mw2, my + mh2], fill=PAPER, outline=(180, 170, 150), width=1)
    f = SANS_B(10)
    d.text((mx + 8, my + 6), "WHERE IT HAPPENED \u2014 PINS 1\u201317", font=f, fill=INK)
    # Map fix (NEAT revision): reference model — clear medium-blue sea,
    # muted tan/khaki land, soft red tint on the conflict-zone patches
    # (Kyiv area, Kuwait/Jazan area), red pins with white numbers.
    # Same continent outlines and pin positions as before.
    SEA = (74, 134, 199)
    GRAT = (60, 115, 180)
    LAND = (198, 172, 122)
    LAND_EDGE = (168, 138, 88)
    CONFLICT = (206, 128, 100)
    d.rectangle([mx + 1, my + 24, mx + mw2 - 1, my + mh2 - 20], fill=SEA)
    for _gy in range(my + 46, my + mh2 - 20, 22):
        d.line([mx + 1, _gy, mx + mw2 - 1, _gy], fill=GRAT, width=1)
    # solid continents (same outlines as the old dot grid)
    blobs = [(70, 45, 55, 28), (55, 75, 30, 18), (95, 115, 28, 30),
             (168, 38, 28, 16), (172, 95, 26, 32), (255, 55, 55, 32),
             (285, 95, 30, 20), (295, 135, 18, 10)]
    ox, oy = mx, my + 24
    for bx, by, brx, bry in blobs:
        d.ellipse([ox + bx - brx, oy + by - bry, ox + bx + brx, oy + by + bry],
                  fill=LAND, outline=LAND_EDGE, width=1)
    for gy in range(oy + 4, oy + 158, 7):
        for gx in range(ox + 6, ox + mw2 - 6, 7):
            lx, ly = gx - ox, gy - oy
            if any(((lx - bx) / brx) ** 2 + ((ly - by) / bry) ** 2 <= 1
                   for bx, by, brx, bry in blobs):
                d.ellipse([gx - 4, gy - 4, gx + 4, gy + 4], fill=LAND)
    # soft red tint on the conflict zones, centred on the remapped pin
    # positions: Kyiv (pin 4 -> ~197,53) and Kuwait/Jazan (pins 8/9 ->
    # ~210,89). Drawn under the pins so every pin stays legible.
    for _cx, _cy, _rx, _ry in [(197, 53, 20, 13), (210, 89, 22, 13)]:
        d.ellipse([ox + _cx - _rx, oy + _cy - _ry, ox + _cx + _rx, oy + _cy + _ry],
                  fill=CONFLICT)
    # Plot pins inside a shrunken plotting box so every pin disc (radius 6)
    # stays at least one full radius clear of the panel border on all
    # sides: raw offsets are remapped into x 56..296, y 40..128 (offsets
    # from the map origin) and clamped there. Centres end up x 68..308,
    # y 700..788, i.e. disc edges >= 18px from every border, clear of
    # the title above and the caption below.
    _pxs = [p[0] for p in PINS.values()]
    _pys = [p[1] for p in PINS.values()]
    _rx0, _rx1, _ry0, _ry1 = min(_pxs), max(_pxs), min(_pys), max(_pys)
    _bx0, _by0, _bx1, _by1 = 56, 40, 296, 128
    for n, (px, py) in PINS.items():
        qx = _bx0 + (px - _rx0) * (_bx1 - _bx0) / (_rx1 - _rx0)
        qy = _by0 + (py - _ry0) * (_by1 - _by0) / (_ry1 - _ry0)
        gx = ox + max(_bx0, min(_bx1, int(round(qx))))
        gy = oy + max(_by0, min(_by1, int(round(qy))))
        d.ellipse([gx - 6, gy - 6, gx + 6, gy + 6], fill=RED, outline=(255, 255, 255), width=2)
        f = SANS_B(8)
        t = str(n)
        d.text((gx - d.textlength(t, font=f) / 2, gy - 4), t, font=f, fill=(255, 255, 255))
    f = SANS(8)
    d.text((mx + 8, my + mh2 - 16), "Pins 1\u201317: the pictured stories. Red pins mark each place.",
           font=f, fill=GREY)

    # 10. briefs (3 columns beside the map)
    bx0, by0 = 340, 636
    d.rectangle([bx0, by0, 1012, by0 + 202], fill=PAPER, outline=(180, 170, 150), width=1)
    f = SANS_B(10)
    d.text((bx0 + 8, by0 + 6), "AND ALSO \u2014 STORIES 18\u201348", font=f, fill=INK)
    cols = [BRIEFS[0:11], BRIEFS[11:21], BRIEFS[21:31]]
    # Hard column boxes: 8px gutter before the next column's first glyph,
    # and the last column ends 8px inside the panel edge (x=1012), i.e.
    # 20px before the page's right edge. fit_brief guarantees every line
    # measures within its column's width.
    col_x = [bx0 + 8 + ci * 224 for ci in range(3)]
    col_w = [216, 216, 208]
    for ci, col in enumerate(cols):
        cx = col_x[ci]
        yy = by0 + 26
        for n, city, head, src in col:
            line, ff = fit_brief(d, n, city, head, src, col_w[ci])
            d.text((cx, yy), line, font=ff, fill=INK)
            yy += 17

    # 11. DATE CHECK
    dx, dy, dw, dh = 12, 842, 1000, 88
    d.rectangle([dx, dy, dx + dw, dy + dh], fill=(255, 251, 235),
                outline=RED, width=1)
    f = SANS_B(10)
    t = "DATE CHECK \u2014 THESE ARE NOT 26 NOVEMBER"
    d.text(((W - d.textlength(t, font=f)) / 2, dy + 5), t, font=f, fill=INK)
    f2 = SANS(9)
    for i, item in enumerate(DATE_CHECK):
        col = i % 2
        row = i // 2
        cx = dx + (dw / 2) * col
        yy = dy + 22 + row * 11
        d.text((cx + (dw / 2 - d.textlength(item, font=f2)) / 2, yy), item,
               font=f2, fill=INK)

    # 12. footer
    f = SANS(9)
    lines = [
        "Every story here happened or was first reported on Thursday 26 November 2026. Sources are named on each story.",
        "OFFICIAL = government or institution \u00b7 CONFIRMED = wire or two sources \u00b7 REPORTED = one named outlet \u00b7 CLAIM = one side's account \u00b7 Scenes are drawn illustrations, not photographs.",
        "Drawn by an AI agent for make.fun \u2014 news-image-20261126 \u00b7 48 stories, 7 regions",
    ]
    yy = 938
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, yy), ln, font=f, fill=(60, 60, 60))
        yy += 13

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
