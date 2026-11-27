#!/usr/bin/env python3
"""Sum 26 R6 rank-1-match revision: rebuild the 1024x1024 broadsheet front page
so its LOOK matches the current rank-1 page, keeping our own 48 stories.
Drawn entirely with Pillow primitives + DejaVu TrueType fonts. No images pasted."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

CREAM = (248, 243, 230)
INK = (20, 20, 20)
GREY = (90, 90, 90)
RED = (200, 16, 46)
NAVY = (22, 35, 63)
YELLOW = (255, 213, 79)
GREEN = (46, 125, 50)
BLUE = (21, 101, 192)
AMBER = (230, 81, 0)
TEAL = (14, 124, 123)
PURPLE = (106, 76, 147)
ORANGE = (230, 126, 34)
BROWN = (141, 110, 99)
DARKRED = (183, 28, 28)

FDIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = os.path.join(FDIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FDIR, "DejaVuSerif.ttf")
SANS_B = os.path.join(FDIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FDIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, width, max_lines):
    """Wrap, then shorten with ellipsis so it fits max_lines."""
    lines = wrap(draw, text, fnt, width)
    while len(lines) > max_lines:
        merged = " ".join(lines)
        words = merged.split()
        while words:
            cand = " ".join(words) + " ..."
            if len(wrap(draw, cand, fnt, width)) <= max_lines:
                return wrap(draw, cand, fnt, width)
            words = words[:-1]
        return [""]
    return lines


def one_line(draw, text, fnt, width):
    """Truncate with ellipsis to a single line of at most width px."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    words = text.split()
    while words:
        cand = " ".join(words) + " ..."
        if draw.textlength(cand, font=fnt) <= width:
            return cand
        words = words[:-1]
    return "..."


def badge(draw, x, y, text, fnt, fill, fg=(255, 255, 255), pad=4, h=None):
    w = draw.textlength(text, font=fnt) + pad * 2
    hh = h if h else fnt.size + pad
    draw.rounded_rectangle([x, y, x + w, y + hh], radius=2, fill=fill)
    draw.text((x + pad, y + (hh - fnt.size) / 2 - 1), text, font=fnt, fill=fg)
    return w, hh


def status_fill(status):
    return {"CONFIRMED": BLUE, "REPORTED": AMBER, "OFFICIAL": GREEN}.get(status, GREY)


REGION_FILL = {
    "N. AMERICA": PURPLE, "EUROPE": GREEN, "MIDDLE EAST": ORANGE,
    "ASIA": TEAL, "AFRICA": BROWN, "OCEANIA": BLUE, "S. AMERICA": DARKRED,
}

# ---------------- Our stories (facts unchanged from the current page) ----------------
HEROES = [
    dict(n=1, place="NEW YORK", topic="PARADE", status="CONFIRMED", source="AP",
         label="NEW YORK · THANKSGIVING", stat="60 MPH",
         head="Nor'easter grounds Macy's 100th parade",
         deck="60 mph gusts hit New York on Thanksgiving; the parade moves to Saturday, its first weather delay in 100 years.",
         why="The centennial parade is delayed a day.",
         scene="macys"),
    dict(n=2, place="BRUSSELS", topic="SUMMIT", status="CONFIRMED", source="Reuters",
         label="BRUSSELS · EU SUMMIT", stat="€45bn",
         head="EU summit splits over Kyiv's billions",
         deck="Leaders open a two-day Brussels summit on the €45bn Ukraine loan and the 2028–34 budget; day one ends with no deal.",
         why="No money for Ukraine until a deal is struck.",
         scene="eu"),
    dict(n=3, place="GENEVA", topic="CHESS", status="CONFIRMED", source="FIDE",
         label="GENEVA · WORLD CHESS", stat="60 MOVES",
         head="Gukesh v Sindarov: Game 3 ends in a third straight draw",
         deck="60 moves in Geneva, level 1½–1½; Sindarov had White in a Berlin Defence. Friday is a rest day, Game 4 is Saturday.",
         why="The title race stays dead level at 1.5-1.5.",
         scene="chess"),
]

MEDIUMS = [
    dict(n=4, place="KYIV", topic="WAR", status="CONFIRMED", source="Reuters", stat="4 HURT",
         head="Missiles hit Kyiv shopping mall overnight",
         deck="Four hurt, two critical; mall and two buildings hit.", scene="kyiv"),
    dict(n=5, place="BANGKOK", topic="DISASTER", status="CONFIRMED", source="AP", stat="9 INJURED",
         head="Blast at Bangkok refinery injures nine",
         deck="Nine hurt, three critical after Bangkok blast; production halted.", scene="refinery"),
    dict(n=6, place="BOGOR", topic="RESCUE", status="CONFIRMED", source="AP", stat="13 DEAD",
         head="Bogor mine flood toll reaches 13 dead",
         deck="13 dead, 13 still missing in two flooded shafts.", scene="mine"),
    dict(n=7, place="DR CONGO", topic="HEALTH", status="CONFIRMED", source="Reuters", stat="12,021 CASES",
         head="Congo Ebola cases pass 12,000",
         deck="12,021 cases, 5,904 dead — second-largest on record.", scene="ebola"),
    dict(n=8, place="RIYADH", topic="DEFENCE", status="CONFIRMED", source="Reuters", stat="2 DOWNED",
         head="Saudi defences down two Houthi missiles",
         deck="Two missiles downed over Riyadh; one dead at Jazan.", scene="riyadh"),
    dict(n=9, place="KUWAIT", topic="CONFLICT", status="CONFIRMED", source="Italy FM", stat="2 KILLED",
         head="Two Italians killed in drone attack on Kuwait",
         deck="Two Italian technicians die; Iran denies any role.", scene="kuwait"),
    dict(n=10, place="SEOUL", topic="ECONOMY", status="OFFICIAL", source="Reuters", stat="3.25%",
         head="Bank of Korea hikes rate to 3.25%",
         deck="25bp hike to 3.25% as chip exports rally; growth lifted.", scene="chart"),
    dict(n=11, place="NAIROBI", topic="JUSTICE", status="CONFIRMED", source="Reuters", stat="200 YEARS",
         head="Kenya convicts Paul Mackenzie on terror counts",
         deck="Guilty on all five counts; already serving 200 years.", scene="court"),
    dict(n=12, place="WARSAW", topic="NATO", status="REPORTED", source="Reuters", stat="WEIGH INTERCEPTS",
         head="Poland urges NATO to weigh downing missiles",
         deck="Warsaw asks allies to weigh intercepts over Ukraine.", scene="nato"),
    dict(n=13, place="JERUSALEM", topic="COURT", status="REPORTED", source="Reuters", stat="CASE 4000",
         head="Court urges dropping bribery charge vs Netanyahu",
         deck="Case 4000 conviction unlikely; other counts remain.", scene="court2"),
    dict(n=14, place="PYONGYANG", topic="DIPLOMACY", status="REPORTED", source="Reuters", stat="48 HOURS",
         head="North Korea orders Switzerland to shut its office",
         deck="Envoy gets 48 hours to leave after a sanctions row.", scene="office"),
    dict(n=15, place="TAIPEI", topic="TRADE", status="REPORTED", source="Reuters", stat="15% TARIFF",
         head="Taiwan confident of keeping 15% US tariff",
         deck="Taipei defends 15% ceiling; servers and chips exempt.", scene="chip"),
    dict(n=16, place="TOKYO", topic="MARKETS", status="REPORTED", source="Yonhap", stat="NIKKEI +0.9%",
         head="Asian stocks bounce back",
         deck="Kospi +0.9%, Nikkei +0.9%; chip shares lead rebound.", scene="stocks"),
    dict(n=17, place="MUMBAI", topic="MEMORIAL", status="OFFICIAL", source="PTI", stat="18 YEARS",
         head="India marks 18 years since 26/11",
         deck="Tributes for 166 killed in 2008; Constitution turns 77.", scene="memorial"),
]

# (number, city, headline, source, region)
BRIEFS = [
    (18, "MURMANSK", "Governor held in graft probe", "Reuters", "EUROPE"),
    (19, "WASHINGTON", "CDC reports nine measles deaths", "Reuters", "N. AMERICA"),
    (20, "CHICAGO", "Radar fault delays flights at O'Hare", "Reuters", "N. AMERICA"),
    (21, "MADRID", "Abrego Garcia lands in Spain", "Reuters", "EUROPE"),
    (22, "FORT HOOD", "Nidal Hasan seeks stay of execution", "Reuters", "N. AMERICA"),
    (23, "BERLIN", "Merz threatens EU budget veto", "Guardian", "EUROPE"),
    (24, "MADRID", "Sanchez defends housing, migration", "EFE", "EUROPE"),
    (25, "DHAKA", "Court jails three Hasina aides", "Daily Star", "ASIA"),
    (26, "LIMA", "Peru shuts dozens of ports as swells hit", "Reuters", "S. AMERICA"),
    (27, "VILLAVICENCIO", "Car bomb wounds 23 as unrest spreads", "Reuters", "S. AMERICA"),
    (28, "LONDON", "UK publishes post-Brexit treaty texts", "BBC", "EUROPE"),
    (29, "CARTAGENA", "Two dozen hostages seized in market", "AP", "S. AMERICA"),
    (30, "ASTANA", "Kazakhstan seeks secret extradition", "Lawyers", "ASIA"),
    (31, "CHENNAI", "Cabinet clears Rs 4,288-cr port terminal", "PTI", "ASIA"),
    (32, "NEW DELHI", "India adds 6,000 IIT seats for AI", "PTI", "ASIA"),
    (33, "TOKYO", "Kioxia jumps 12.6% on Nvidia tie-up", "AP", "ASIA"),
    (34, "CAPE TOWN", "South Africa sweep Bangladesh", "AFP", "AFRICA"),
    (35, "SOFIA", "Bulgaria joins Ukraine loans", "Guardian", "EUROPE"),
    (36, "WASHINGTON", "Trump adds sweeping tariffs", "Reuters", "N. AMERICA"),
    (37, "BRASILIA", "US plans surprise Brazil tariffs", "Reuters", "S. AMERICA"),
    (38, "HONG KONG", "Flowers laid a year after fire", "AP", "ASIA"),
    (39, "GENEVA", "Hera reveals DART crater on Dimorphos", "ESA", "EUROPE"),
    (40, "NAIROBI", "Kenya secures 293,600 jobs in Saudi Arabia", "Reuters", "AFRICA"),
    (41, "KATHMANDU", "India-Nepal aid Rs 15,000 crore agreed", "PTI", "ASIA"),
    (42, "NEW DELHI", "IPL 2027 auction pool: 1,220 players", "PTI", "ASIA"),
    (43, "BRUSSELS", "EU backs Hernandez de Cos as ECB chief", "AP", "EUROPE"),
    (44, "IBIZA", "Diesel tanker capsizes; one crew dies", "Reuters", "EUROPE"),
    (45, "SYDNEY", "Virgin staff strike at four airports", "ASU", "OCEANIA"),
    (46, "NEW YORK", "US markets shut for Thanksgiving", "NYSE", "N. AMERICA"),
    (47, "PARIS", "Students march from Bastille", "FranceInfo", "EUROPE"),
    (48, "LONDON", "Tube drivers begin eight-strike campaign", "RMT", "EUROPE"),
]

NUMBERS = [
    ("60 MPH", "gusts ground Macy's parade", INK),
    ("€45bn", "Kyiv loan on the table", INK),
    ("3.25%", "Bank of Korea's new rate", INK),
    ("18", "years since the 26/11 Mumbai", INK),
    ("77", "years of India's Constitution", INK),
    ("12,021", "Ebola cases in DR Congo", RED),
]

REGIONS = [
    ("N. AMERICA", 6, PURPLE), ("EUROPE", 15, GREEN), ("MIDDLE EAST", 3, ORANGE),
    ("ASIA", 15, TEAL), ("AFRICA", 4, BROWN), ("OCEANIA", 1, BLUE), ("S. AMERICA", 4, DARKRED),
]

UTC_ENTRIES = ("00:51 Kyiv hit, 4 hurt", "01:00 Korea hikes 3.25%",
               "06:50 HK silent for 168", "07:45 Bangkok blast, 9 hurt",
               "12:00 Tube walkout", "13:00 Paris march", "14:00 Game 3 begins")

DATE_CHECK = [
    "Macy's parade postponement ANNOUNCED",
    "Cairo Ring Road tanker fire kills 31",
    "Shenzhou-24 launches and docks, first Pakistani in orbit",
    "Solomon Islands signs security pact with Australia",
    "UK energy cap and Dhaka wage announcements",
    "Gukesh-Sindarov Game 2 ends in a 20-move draw",
]

# ---------------- Drawn scenes (all Pillow primitives, original) ----------------

def scene_macys(d, x, y, w, h):
    # dusk storm sky over an empty avenue, giant red balloon seen from below
    d.rectangle([x, y, x + w, y + h], fill=(30, 42, 74))
    for i in range(0, w, 26):
        d.rectangle([x + i, y + 18, x + i + 18, y + 30], fill=(58, 74, 107))
    # rain diagonals
    for i in range(0, w + h, 14):
        d.line([x + i, y + 4, x + i - 10, y + 26], fill=(140, 160, 200), width=1)
        d.line([x + i + 30, y + 40, x + i + 20, y + 62], fill=(120, 140, 185), width=1)
    # buildings with lit windows, left and right
    for bx, bw, bh in [(0, 34, 62), (w - 36, 36, 70)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(16, 22, 40))
        for wy in range(y + h - bh + 6, y + h - 6, 10):
            for wx in range(x + bx + 5, x + bx + bw - 5, 10):
                if (wx + wy) % 20 == 0:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 214, 120))
    # avenue + reflections
    d.rectangle([x + 34, y + h - 16, x + w - 36, y + h], fill=(12, 16, 30))
    d.rectangle([x + 120, y + h - 16, x + 208, y + h - 12], fill=(90, 110, 160))
    # giant red balloon, low angle
    cx, cy = x + w // 2, y + 52
    d.ellipse([cx - 52, cy - 34, cx + 52, cy + 30], fill=(214, 48, 49))
    d.ellipse([cx - 52, cy - 34, cx + 52, cy + 30], outline=(150, 20, 30), width=2)
    d.ellipse([cx - 30, cy - 26, cx - 8, cy - 12], fill=(255, 255, 255))
    d.ellipse([cx + 8, cy - 26, cx + 30, cy - 12], fill=(255, 255, 255))
    d.ellipse([cx - 24, cy - 22, cx - 14, cy - 12], fill=(20, 20, 20))
    d.ellipse([cx + 14, cy - 22, cx + 24, cy - 12], fill=(20, 20, 20))
    d.arc([cx - 20, cy - 4, cx + 20, cy + 18], 20, 160, fill=(20, 20, 20), width=3)
    d.ellipse([cx - 40, cy + 2, cx - 28, cy + 12], fill=(255, 150, 150))
    d.ellipse([cx + 28, cy + 2, cx + 40, cy + 12], fill=(255, 150, 150))
    # tethers
    d.line([cx - 30, cy + 28, cx - 44, y + h - 16], fill=(220, 220, 220), width=1)
    d.line([cx + 30, cy + 28, cx + 44, y + h - 16], fill=(220, 220, 220), width=1)


def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(31, 58, 110))
    # flags row at the bottom
    flag_cols = [(0, 51, 153), (200, 16, 46), (255, 255, 255), (46, 125, 50),
                 (255, 213, 79), (106, 76, 147), (14, 124, 123)]
    fw = w // 7
    for i, c in enumerate(flag_cols):
        d.rectangle([x + i * fw + 3, y + h - 16, x + (i + 1) * fw - 3, y + h - 4], fill=c)
        d.line([x + i * fw + 3, y + h - 16, x + i * fw + 3, y + h - 4], fill=(255, 255, 255), width=1)
    # gold star circle, top-down
    cx, cy = x + w // 2, y + 42
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(38, 74, 140))
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], outline=(255, 213, 79), width=2)
    import math
    for k in range(12):
        a = math.radians(k * 30 - 90)
        sx, sy = cx + 30 * math.cos(a), cy + 30 * math.sin(a)
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(255, 213, 79))
    d.ellipse([cx - 19, cy - 19, cx + 19, cy + 19], fill=(255, 213, 79))
    f = font(SANS_B, 11)
    t = "EU 27"
    d.text((cx - d.textlength(t, font=f) / 2, cy - 7), t, font=f, fill=(31, 58, 110))


def scene_chess(d, x, y, w, h):
    # warm chess hall, board seen low, two big clocks
    d.rectangle([x, y, x + w, y + h], fill=(138, 90, 43))
    d.rectangle([x, y, x + w, y + 12], fill=(90, 58, 26))
    # side flags: India (left) and Uzbekistan (right), top corners
    for fy, fc in [(0, (255, 153, 51)), (4, (255, 255, 255)), (8, (19, 136, 8))]:
        d.rectangle([x + 8, y + 18 + fy, x + 34, y + 18 + fy + 4], fill=fc)
    for fy, fc in [(0, (0, 150, 200)), (4, (255, 255, 255)), (8, (30, 170, 60))]:
        d.rectangle([x + w - 34, y + 18 + fy, x + w - 8, y + 18 + fy + 4], fill=fc)
    # board, centred, fits the scene
    bx, by, bs = x + w // 2 - 40, y + 6, 10
    for r in range(8):
        for c in range(8):
            col = (240, 217, 181) if (r + c) % 2 == 0 else (120, 72, 30)
            d.rectangle([bx + c * bs, by + r * bs, bx + (c + 1) * bs, by + (r + 1) * bs], fill=col)
    # pieces: towering kings and pawns
    for px, py, col in [(bx + 3 * bs, by + 7 * bs, (255, 255, 255)),
                        (bx + 4 * bs, by + 0 * bs, (30, 30, 30)),
                        (bx + 1 * bs, by + 6 * bs, (255, 255, 255)),
                        (bx + 5 * bs, by + 1 * bs, (30, 30, 30))]:
        d.ellipse([px + 1, py - 5, px + bs - 1, py + 3], fill=col)
        d.rectangle([px + 2, py + 1, px + bs - 2, py + bs - 2], fill=col)
    # two clocks, large, at the sides
    for cx in (x + 30, x + w - 30):
        d.ellipse([cx - 20, y + 46, cx + 20, y + 86], fill=(245, 240, 225))
        d.ellipse([cx - 20, y + 46, cx + 20, y + 86], outline=(40, 40, 40), width=2)
        f = font(SANS_B, 12)
        t = "1:32"
        d.text((cx - d.textlength(t, font=f) / 2, y + 60), t, font=f, fill=(20, 20, 20))
        d.line([cx, y + 66, cx, y + 54], fill=(20, 20, 20), width=2)
        d.line([cx, y + 66, cx + 8, y + 70], fill=(20, 20, 20), width=2)


def mini_scene(d, kind, x, y, w, h):
    """Small drawn strip for a medium card (138x34)."""
    if kind == "kyiv":
        d.rectangle([x, y, x + w, y + h], fill=(18, 26, 48))
        for bx, bw, bh in [(0, 22, 18), (30, 16, 24), (110, 26, 16)]:
            d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(8, 12, 26))
        d.line([x + 20, y + 6, x + 60, y + 26], fill=(255, 170, 60), width=2)
        d.line([x + 90, y + 4, x + 70, y + 24], fill=(255, 200, 100), width=2)
        d.ellipse([x + 56, y + 22, x + 64, y + 30], fill=(255, 220, 120))
        d.ellipse([x + 66, y + 20, x + 74, y + 28], fill=(255, 170, 60))
    elif kind == "refinery":
        d.rectangle([x, y, x + w, y + h], fill=(52, 44, 40))
        for tx in (8, 40, 72):
            d.rectangle([x + tx, y + 14, x + tx + 24, y + h], fill=(140, 140, 140))
            d.ellipse([x + tx, y + 10, x + tx + 24, y + 18], fill=(180, 180, 180))
        d.ellipse([x + 100, y + 2, x + 132, y + 30], fill=(255, 140, 30))
        d.ellipse([x + 108, y + 8, x + 124, y + 24], fill=(255, 220, 80))
        d.ellipse([x + 96, y + 12, x + 110, y + 26], fill=(255, 90, 20))
    elif kind == "mine":
        d.rectangle([x, y, x + w, y + h], fill=(30, 26, 22))
        d.rectangle([x + 8, y + 6, x + 60, y + h], fill=(12, 12, 12))
        d.rectangle([x + 8, y + 22, x + 60, y + h], fill=(30, 90, 140))
        d.rectangle([x + 66, y + 8, x + 130, y + 20], fill=(90, 70, 40))
        d.ellipse([x + 96, y + 24, x + 106, y + 32], fill=(255, 213, 79))
        d.line([x + 70, y + 28, x + 92, y + 28], fill=(200, 200, 200), width=2)
    elif kind == "ebola":
        d.rectangle([x, y, x + w, y + h], fill=(240, 235, 225))
        d.rectangle([x + 52, y + 4, x + 62, y + 30], fill=(200, 16, 46))
        d.rectangle([x + 42, y + 12, x + 72, y + 22], fill=(200, 16, 46))
        for px, py in [(12, 8), (22, 22), (96, 10), (112, 24), (124, 8)]:
            d.ellipse([x + px, y + py, x + px + 6, y + py + 6], fill=(120, 30, 30))
        d.line([x + 8, y + 30, x + 30, y + 30], fill=(150, 150, 150), width=1)
    elif kind == "riyadh":
        d.rectangle([x, y, x + w, y + h], fill=(14, 22, 44))
        for bx, bw, bh in [(0, 18, 20), (24, 12, 28), (110, 22, 18)]:
            d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(6, 10, 24))
        d.polygon([(x + 50, y + h), (x + 70, y + 4), (x + 90, y + h)], fill=(255, 240, 180))
        d.line([x + 30, y + 4, x + 66, y + 26], fill=(255, 255, 255), width=2)
        d.line([x + 120, y + 6, x + 84, y + 26], fill=(200, 220, 255), width=2)
        d.ellipse([x + 62, y + 22, x + 70, y + 30], fill=(255, 220, 120))
    elif kind == "kuwait":
        d.rectangle([x, y, x + w, y + h], fill=(70, 60, 50))
        d.rectangle([x + 8, y + 16, x + 50, y + h], fill=(40, 36, 32))
        for wy in range(y + 20, y + h - 4, 6):
            d.rectangle([x + 12, wy, x + 16, wy + 3], fill=(255, 214, 120))
        d.ellipse([x + 96, y + 6, x + 126, y + 30], fill=(255, 120, 20))
        d.ellipse([x + 104, y + 12, x + 118, y + 26], fill=(255, 200, 60))
        d.line([x + 70, y + 16, x + 78, y + 16], fill=(30, 30, 30), width=3)
        d.ellipse([x + 66, y + 12, x + 82, y + 20], fill=(30, 30, 30))
    elif kind == "chart":
        d.rectangle([x, y, x + w, y + h], fill=(16, 40, 34))
        for i, bh in enumerate([8, 12, 10, 16, 14, 20, 26]):
            d.rectangle([x + 10 + i * 17, y + h - 4 - bh, x + 22 + i * 17, y + h - 4],
                        fill=(60, 160, 110))
        d.line([x + 8, y + 26, x + 40, y + 20, x + 72, y + 22, x + 104, y + 12, x + 130, y + 6],
               fill=(120, 230, 160), width=2)
    elif kind in ("court", "court2"):
        bg = (90, 80, 70) if kind == "court" else (60, 70, 90)
        d.rectangle([x, y, x + w, y + h], fill=bg)
        d.rectangle([x + 30, y + 4, x + 108, y + 10], fill=(220, 215, 200))
        for cx in (40, 62, 84, 100):
            d.rectangle([x + cx, y + 10, x + cx + 7, y + 28], fill=(230, 225, 210))
        d.rectangle([x + 26, y + 28, x + 112, y + 32], fill=(220, 215, 200))
        # gavel
        d.rectangle([x + 112, y + 12, x + 128, y + 18], fill=(120, 70, 30))
        d.line([x + 120, y + 18, x + 126, y + 30], fill=(120, 70, 30), width=3)
    elif kind == "nato":
        d.rectangle([x, y, x + w, y + h], fill=(20, 40, 90))
        d.ellipse([x + 44, y + 2, x + 76, y + 32], fill=(255, 255, 255))
        d.polygon([(x + 60, y + 6), (x + 63, y + 14), (x + 71, y + 15), (x + 65, y + 20),
                   (x + 67, y + 28), (x + 60, y + 23), (x + 53, y + 28), (x + 55, y + 20),
                   (x + 49, y + 15), (x + 57, y + 14)], fill=(20, 40, 90))
        d.line([x + 96, y + 28, x + 128, y + 8], fill=(255, 200, 60), width=3)
        d.polygon([(x + 128, y + 8), (x + 118, y + 8), (x + 122, y + 16)], fill=(255, 200, 60))
    elif kind == "office":
        d.rectangle([x, y, x + w, y + h], fill=(70, 80, 90))
        d.rectangle([x + 40, y + 4, x + 96, y + h], fill=(50, 55, 65))
        for wy in range(y + 8, y + h - 4, 8):
            for wx in range(x + 46, x + 92, 12):
                d.rectangle([wx, wy, wx + 6, wy + 4], fill=(255, 220, 130))
        d.line([x + 100, y + 18, x + 128, y + 18], fill=(255, 255, 255), width=2)
        d.polygon([(x + 128, y + 18), (x + 120, y + 14), (x + 120, y + 22)], fill=(255, 255, 255))
    elif kind == "chip":
        d.rectangle([x, y, x + w, y + h], fill=(24, 60, 60))
        d.rectangle([x + 52, y + 6, x + 86, y + 28], fill=(20, 20, 20))
        d.rectangle([x + 52, y + 6, x + 86, y + 28], outline=(120, 220, 200), width=2)
        for px in range(56, 84, 8):
            d.line([x + px, y + 2, x + px, y + 6], fill=(200, 200, 200), width=1)
            d.line([x + px, y + 28, x + px, y + 32], fill=(200, 200, 200), width=1)
        d.rectangle([x + 62, y + 12, x + 76, y + 22], fill=(14, 124, 123))
        d.line([x + 8, y + 26, x + 40, y + 14], fill=(120, 230, 160), width=2)
    elif kind == "stocks":
        d.rectangle([x, y, x + w, y + h], fill=(245, 240, 225))
        d.line([x + 6, y + 28, x + 34, y + 20, x + 62, y + 24, x + 90, y + 12, x + 130, y + 6],
               fill=(30, 140, 60), width=3)
        for px, py in [(34, 20), (62, 24), (90, 12)]:
            d.ellipse([x + px - 2, y + py - 2, x + px + 2, y + py + 2], fill=(30, 140, 60))
        d.line([x + 6, y + 30, x + 132, y + 30], fill=(150, 150, 150), width=1)
    elif kind == "memorial":
        d.rectangle([x, y, x + w, y + h], fill=(40, 30, 50))
        for cx in (24, 58, 92, 120):
            d.rectangle([x + cx, y + 20, x + cx + 8, y + h], fill=(240, 235, 220))
            d.ellipse([x + cx + 1, y + 8, x + cx + 7, y + 18], fill=(255, 180, 40))
            d.ellipse([x + cx + 3, y + 12, x + cx + 5, y + 17], fill=(255, 230, 120))
        d.rectangle([x, y + 30, x + w, y + h], fill=(24, 18, 32))

# ---------------- Page layout (rank-1 pattern, our content) ----------------
MX = 12
CW = W - 2 * MX  # 1000


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # (1) slim masthead strip on cream + thin black rule
    f_mast = font(SANS_B, 13)
    f_mast_r = font(SANS_B, 10)
    d.text((MX, 9), "THE WORLD IN ONE DAY", font=f_mast, fill=INK)
    right = "48 STORIES · 7 REGIONS · EVERY ONE FIRST REPORTED THU 26 NOV 2026"
    d.text((W - MX - d.textlength(right, font=f_mast_r), 11), right, font=f_mast_r, fill=INK)
    d.line([MX, 30, W - MX, 30], fill=INK, width=2)

    # (2) GIANT black serif date, centred + centred strapline
    date_txt = "Thursday 26 November 2026"
    size = 62
    while size > 40:
        f_date = font(SERIF_B, size)
        if d.textlength(date_txt, font=f_date) <= CW:
            break
        size -= 1
    d.text(((W - d.textlength(date_txt, font=f_date)) / 2, 34), date_txt,
           font=f_date, fill=INK)
    f_strap = font(SERIF, 14)
    strap = "Nor'easter grounds Macy's 100th parade · EU splits over Kyiv's billions · Chess dead level in Geneva"
    d.text(((W - d.textlength(strap, font=f_strap)) / 2, 100), strap, font=f_strap, fill=INK)
    d.line([MX, 120, W - MX, 120], fill=(120, 120, 120), width=1)

    # (3) numbers band: six big bold-serif numbers, small-cap labels, red Ebola
    y0, y1 = 124, 168
    col_w = CW / 6
    f_num = font(SERIF_B, 27)
    f_lab = font(SANS, 9)
    for i, (num, lab, col) in enumerate(NUMBERS):
        cx = MX + col_w * i + col_w / 2
        d.text((cx - d.textlength(num, font=f_num) / 2, y0), num, font=f_num, fill=col)
        lab_lines = wrap(d, lab, f_lab, col_w - 12)
        ly = y0 + 34
        for ln in lab_lines[:2]:
            d.text((cx - d.textlength(ln, font=f_lab) / 2, ly), ln, font=f_lab, fill=GREY)
            ly += 11
        if i < 5:
            d.line([MX + col_w * (i + 1), y0 + 4, MX + col_w * (i + 1), y1 - 6],
                   fill=(180, 180, 180), width=1)
    d.line([MX, y1, W - MX, y1], fill=(120, 120, 120), width=1)

    # (4) single row of flat coloured region blocks, white bold text
    y0 = 172
    gap = 4
    bw = (CW - gap * (len(REGIONS) - 1)) / len(REGIONS)
    f_reg = font(SANS_B, 10)
    for i, (name, count, col) in enumerate(REGIONS):
        x = MX + i * (bw + gap)
        d.rectangle([x, y0, x + bw, y0 + 22], fill=col)
        t = "%s %d" % (name, count)
        d.text((x + (bw - d.textlength(t, font=f_reg)) / 2, y0 + 5), t, font=f_reg,
               fill=(255, 255, 255))

    # (5) dark navy UTC bar, yellow label, white entries separated by dots
    y0 = 198
    d.rectangle([MX, y0, W - MX, y0 + 20], fill=NAVY)
    f_utc_lab = font(SANS_B, 10)
    lab = "THE DAY IN UTC"
    d.text((MX + 8, y0 + 4), lab, font=f_utc_lab, fill=YELLOW)
    f_utc = font(SANS, 10)
    entries = "  ·  ".join(UTC_ENTRIES)
    d.text((MX + 8 + d.textlength(lab, font=f_utc_lab) + 12, y0 + 4), entries,
           font=f_utc, fill=(255, 255, 255))

    # (6) THREE hero cards
    hy, hh = 222, 244
    hw = int((CW - 16) / 3)
    f_kick = font(SANS_B, 10)
    f_head = font(SERIF_B, 18)
    f_deck = font(SANS, 11)
    f_why = font(SANS, 10)
    f_why_b = font(SANS_B, 10)
    f_src = font(SANS, 9)
    f_stat = font(SANS_B, 10)
    f_labbar = font(SANS_B, 9)
    for i, hero in enumerate(HEROES):
        x = MX + i * (hw + 8)
        # scene on top
        sy = hy
        if hero["scene"] == "macys":
            scene_macys(d, x, sy, hw, 92)
        elif hero["scene"] == "eu":
            scene_eu(d, x, sy, hw, 92)
        else:
            scene_chess(d, x, sy, hw, 92)
        # top label bar on the scene image
        lw = d.textlength(hero["label"], font=f_labbar) + 12
        d.rectangle([x, sy, x + lw, sy + 15], fill=(20, 20, 20))
        d.text((x + 6, sy + 2), hero["label"], font=f_labbar, fill=(255, 255, 255))
        # stat badge top-right of the scene
        sw = d.textlength(hero["stat"], font=f_stat) + 10
        d.rectangle([x + hw - sw - 4, sy + 4, x + hw - 4, sy + 21], fill=RED)
        d.text((x + hw - sw + 1, sy + 6), hero["stat"], font=f_stat, fill=(255, 255, 255))
        # kicker line: red number circle + coloured kicker + status badge right
        ky = sy + 98
        d.ellipse([x, ky, x + 15, ky + 15], fill=RED)
        fn = font(SANS_B, 10)
        nt = str(hero["n"])
        d.text((x + 7.5 - d.textlength(nt, font=fn) / 2, ky + 2), nt, font=fn,
               fill=(255, 255, 255))
        kick = "%s · %s" % (hero["place"], hero["topic"])
        d.text((x + 20, ky + 2), kick, font=f_kick, fill=RED)
        bw2, _ = badge(d, x + hw - 62, ky, hero["status"], font(SANS_B, 8),
                        status_fill(hero["status"]), h=15)
        # headline, 2-3 lines
        lines = fit_lines(d, hero["head"], f_head, hw, 3)
        ly = ky + 20
        for ln in lines:
            d.text((x, ly), ln, font=f_head, fill=INK)
            ly += 21
        # deck, up to 3 lines
        dlines = fit_lines(d, hero["deck"], f_deck, hw, 3)
        for ln in dlines:
            d.text((x, ly), ln, font=f_deck, fill=(40, 40, 40))
            ly += 13
        # WHY IT MATTERS, red label + black text
        why_txt = hero["why"]
        wlines = wrap(d, why_txt, f_why, hw - d.textlength("WHY IT MATTERS — ", font=f_why_b))
        d.text((x, ly + 2), "WHY IT MATTERS — ", font=f_why_b, fill=RED)
        wly = ly + 2
        for j, ln in enumerate(wlines[:2]):
            if j == 0:
                d.text((x + d.textlength("WHY IT MATTERS — ", font=f_why_b), wly), ln,
                       font=f_why, fill=INK)
            else:
                d.text((x, wly), ln, font=f_why, fill=INK)
            wly += 12
        # source line at the bottom of the card
        d.text((x, hy + hh - 13), "No. %d · %s" % (hero["n"], hero["source"]),
               font=f_src, fill=GREY)
        d.line([x, hy + hh + 2, x + hw, hy + hh + 2], fill=(200, 200, 200), width=1)

    # (7) TWO rows of medium cards
    my = 470
    mh = 128
    mgap = 5
    mw = int((CW - mgap * 6) / 7)
    f_mk = font(SANS_B, 8)
    f_mh = font(SERIF_B, 11)
    f_md = font(SANS, 9)
    f_ms = font(SANS, 8)
    for row in range(2):
        for col in range(7):
            m = MEDIUMS[row * 7 + col]
            x = MX + col * (mw + mgap)
            y = my + row * (mh + 6)
            # small drawn scene strip on top
            mini_scene(d, m["scene"], x, y, mw, 30)
            # coloured stat badge overlaid top-right of the scene
            sw = d.textlength(m["stat"], font(SANS_B, 8)) + 8
            d.rectangle([x + mw - sw - 2, y + 2, x + mw - 2, y + 15], fill=RED)
            d.text((x + mw - sw + 2, y + 4), m["stat"], font=font(SANS_B, 8),
                   fill=(255, 255, 255))
            # kicker: number + place + topic, coloured
            ky = y + 33
            d.text((x, ky), "%d · %s · %s" % (m["n"], m["place"], m["topic"]),
                   font=f_mk, fill=REGION_FILL.get(
                       {"KYIV": "EUROPE", "BANGKOK": "ASIA", "BOGOR": "ASIA",
                        "DR CONGO": "AFRICA", "RIYADH": "MIDDLE EAST",
                        "KUWAIT": "MIDDLE EAST", "SEOUL": "ASIA",
                        "NAIROBI": "AFRICA", "WARSAW": "EUROPE",
                        "JERUSALEM": "MIDDLE EAST", "PYONGYANG": "ASIA",
                        "TAIPEI": "ASIA", "TOKYO": "ASIA",
                        "MUMBAI": "ASIA"}[m["place"]], INK))
            # headline up to 3 lines
            lines = fit_lines(d, m["head"], f_mh, mw, 3)
            ly = ky + 10
            for ln in lines:
                d.text((x, ly), ln, font=f_mh, fill=INK)
                ly += 12
            # deck up to 3 lines
            dlines = fit_lines(d, m["deck"], f_md, mw, 3)
            for ln in dlines:
                d.text((x, ly), ln, font=f_md, fill=(40, 40, 40))
                ly += 10
            # source line + status badge bottom-right
            d.text((x, y + mh - 12), m["source"], font=f_ms, fill=GREY)
            badge(d, x + mw - 52, y + mh - 13, m["status"], font(SANS_B, 7),
                  status_fill(m["status"]), h=12)

    # (8) ALSO section: header, dotted map + HOW SURE legend, 3-column briefs
    ay = 736
    f_also = font(SANS_B, 12)
    d.text((MX, ay), "ALSO ON THURSDAY — 31 MORE STORIES, NUMBERED AND COLOUR-MATCHED BY REGION",
           font=f_also, fill=INK)
    # left column: dotted world map
    map_x, map_y, map_w, map_h = MX, ay + 16, 288, 96
    f_maph = font(SANS_B, 10)
    d.text((map_x, ay + 16), "WHERE IT HAPPENED — the 17 pictured stories",
           font=f_maph, fill=INK)
    my0 = ay + 30
    d.rectangle([map_x, my0, map_x + map_w, my0 + map_h], fill=(237, 241, 242))
    d.rectangle([map_x, my0, map_x + map_w, my0 + map_h], outline=(150, 150, 150), width=1)
    # dotted continents (ellipse blobs in panel coords)
    blobs = [(58, 26, 40, 16), (52, 52, 16, 10), (88, 12, 10, 6),
             (78, 74, 16, 20), (148, 24, 14, 8), (150, 58, 18, 22),
             (205, 26, 48, 16), (218, 52, 14, 12), (248, 82, 14, 8)]
    overlay = Image.new("RGBA", (map_w, map_h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([165 - 16, 30 - 10, 165 + 16, 30 + 10], fill=(229, 115, 115, 110))
    od.ellipse([180 - 12, 50 - 8, 180 + 12, 50 + 8], fill=(229, 115, 115, 110))
    img.paste(Image.alpha_composite(img.crop((map_x, my0, map_x + map_w, my0 + map_h)).convert("RGBA"), overlay).convert("RGB"),
              (map_x, my0))
    d = ImageDraw.Draw(img)
    for (bcx, bcy, brx, bry) in blobs:
        gx, gy = map_x + bcx - brx, my0 + bcy - bry
        while gy <= my0 + bcy + bry:
            x = gx
            while x <= map_x + bcx + brx:
                nx, ny = (x - (map_x + bcx)) / brx, (y if False else (gy - (my0 + bcy)) / bry)
                if nx * nx + ny * ny <= 1.0:
                    d.ellipse([x - 1, gy - 1, x + 1, gy + 1], fill=(147, 161, 173))
                x += 5
            gy += 5
    # numbered red pins (positions kept from the current page)
    pins = {1: (46, 33), 2: (135, 27), 3: (135, 44), 4: (168, 28), 5: (233, 58),
            6: (251, 66), 7: (144, 77), 8: (164, 58), 9: (176, 58), 10: (245, 42),
            11: (150, 91), 12: (253, 25), 13: (172, 44), 14: (232, 28),
            15: (219, 56), 16: (259, 44), 17: (150, 23)}
    f_pin = font(SANS_B, 8)
    for n, (px, py) in pins.items():
        cx, cy = map_x + px, my0 + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 255, 255))
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
        t = str(n)
        d.text((cx - d.textlength(t, font=f_pin) / 2, cy - 5), t, font=f_pin,
               fill=(255, 255, 255))
    # HOW SURE legend box under the map (two columns x two rows)
    ly0 = my0 + map_h + 4
    d.rectangle([map_x, ly0, map_x + map_w, ly0 + 32], outline=(150, 150, 150), width=1)
    f_how = font(SANS_B, 9)
    d.text((map_x + 6, ly0 + 2), "HOW SURE", font=f_how, fill=INK)
    f_leg = font(SANS, 8)
    f_legb = font(SANS_B, 8)
    legend = [[("OFFICIAL", GREEN, "authority's own word"),
               ("CONFIRMED", BLUE, "2+ major outlets")],
              [("REPORTED", AMBER, "one outlet so far"),
               ("CLAIM", GREY, "one side, unverified")]]
    for ri, row in enumerate(legend):
        lyy = ly0 + 14 + ri * 9
        for ci, (lab, col, expl) in enumerate(row):
            lx = map_x + 6 + ci * 144
            lw = d.textlength(lab, font=f_legb) + 8
            d.rectangle([lx, lyy, lx + lw, lyy + 8], fill=col)
            d.text((lx + 4, lyy), lab, font=f_legb, fill=(255, 255, 255))
            d.text((lx + 4 + lw, lyy), expl, font=f_leg, fill=(60, 60, 60))
    # briefs in three columns
    bx0 = MX + 300
    col_w = (W - MX - bx0 - 4) / 3
    f_br = font(SANS, 9)
    f_brb = font(SANS_B, 9)
    f_num2 = font(SANS_B, 8)
    for ci in range(3):
        col_items = BRIEFS[ci * 11:(ci + 1) * 11] if ci < 2 else BRIEFS[22:]
        cx0 = bx0 + ci * (col_w + 4)
        by = ay + 16
        for (n, city, head, src, region) in col_items:
            # coloured number badge
            d.rectangle([cx0, by, cx0 + 14, by + 13], fill=REGION_FILL[region])
            t = str(n)
            d.text((cx0 + 7 - d.textlength(t, font=f_num2) / 2, by + 2), t,
                   font=f_num2, fill=(255, 255, 255))
            # headline first, truncated only if needed; source always kept
            src_txt = " — " + src
            head_txt = one_line(d, "%s — %s" % (city, head), f_br,
                                col_w - 18 - d.textlength(src_txt, font=f_br))
            txt = head_txt + src_txt
            d.text((cx0 + 18, by + 1), txt, font=f_br, fill=INK)
            by += 14

    # (9) DATE CHECK — round-3 thin-box form: thin red border, red header,
    #     three columns, two rows, six items, small tidy text
    dy = 906
    d.rectangle([MX, dy, W - MX, dy + 56], outline=RED, width=1)
    f_dc = font(SANS_B, 10)
    d.text((MX + 8, dy + 4), "DATE CHECK — NOT 26 NOVEMBER, EXCLUDED:",
           font=f_dc, fill=RED)
    f_dci = font(SANS, 9)
    f_dcid = font(SANS_B, 9)
    dcw = (CW - 16) / 3
    for i, item in enumerate(DATE_CHECK):
        col, row = i % 3, i // 3
        ix = MX + 8 + col * dcw
        iy = dy + 22 + row * 14
        d.text((ix, iy), "25 Nov — ", font=f_dcid, fill=RED)
        d.text((ix + d.textlength("25 Nov — ", font=f_dcid), iy), item,
               font=f_dci, fill=INK)

    # (10) footer: sources + date assurance, then the drawings note
    f_ft = font(SANS, 10)
    f1 = "Sources: Reuters, AP, AFP, BBC, Al Jazeera, Euronews, Yonhap, USTR. Every story happened, or was first reported, on Thursday 26 November 2026 — no speculation shown as fact."
    d.text(((W - d.textlength(f1, font=f_ft)) / 2, dy + 64), f1, font=f_ft, fill=(60, 60, 60))
    f2 = "Drawings original, made for this page."
    d.text(((W - d.textlength(f2, font=f_ft)) / 2, dy + 79), f2, font=f_ft, fill=(60, 60, 60))

    img.save(OUT, optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
