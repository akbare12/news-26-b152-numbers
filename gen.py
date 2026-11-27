#!/usr/bin/env python3
"""Render news-image-20261126 entry (b152, layout V148) with Pillow.

V148 "broadsheet interlude": cream broadsheet, navy masthead, Macy's as a
full-width banner with art on the RIGHT, Hormuz + Tariffs side by side with
art on the LEFT, a gold DATE CHECK band in the MIDDLE of the page (not under
the masthead), 10 cards in 5x2, then map left + ALSO right, timeline strip,
footer. ALSO items are numbered, not bulleted. All art lives on its own
layer, exactly box-sized, then pasted -- art can never leak onto text.

Content: Thursday 26 Nov 2026, 50 stories (3 heroes + 10 cards + 37 ALSO).
Every card, hero and ALSO item carries a literal [C] / [R] / [CL] tag.
Items dated 25 Nov carry [CL] plus the literal text "25 Nov".
The seven banned stories appear ONLY in DATE CHECK, never as cards/heroes/ALSO.
"""
import hashlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (22, 35, 58)
NAVY = (22, 35, 58)
CRIMSON = (166, 30, 30)
GOLD = (183, 121, 31)
GOLD_BG = (232, 196, 106)
GREEN = (46, 107, 79)
AMBER = (146, 96, 10)
SEA = (191, 217, 232)
LAND = (229, 217, 184)
CARD_BG = (255, 255, 255)
RULE = (166, 30, 30)

FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"


def font(name, size):
    for p in (os.path.join(FD, name), os.path.join(FL, name)):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_TITLE = font("DejaVuSerif-Bold.ttf", 40)
F_HERO = font("DejaVuSans-Bold.ttf", 21)
F_HERO2 = font("DejaVuSans-Bold.ttf", 17)
F_DECK = font("DejaVuSans.ttf", 13)
F_WHY = font("DejaVuSans.ttf", 12)
F_STAT = font("DejaVuSans-Bold.ttf", 11)
F_KICK = font("DejaVuSans-Bold.ttf", 11)
F_CARD_H = font("DejaVuSans-Bold.ttf", 12)
F_CARD_D = font("DejaVuSans.ttf", 10)
F_CARD_S = font("DejaVuSans-Bold.ttf", 9)
F_CARD_K = font("DejaVuSans-Bold.ttf", 10)
F_ALSO = font("DejaVuSans.ttf", 9)
F_ALSO_B = font("DejaVuSans-Bold.ttf", 9)
F_MAP_H = font("DejaVuSans-Bold.ttf", 12)
F_LEG = font("DejaVuSans.ttf", 9)
F_PIN = font("DejaVuSans-Bold.ttf", 7)
F_TL_T = font("DejaVuSans-Bold.ttf", 10)
F_TL = font("DejaVuSans.ttf", 10)
F_DC = font("DejaVuSans.ttf", 11)
F_DC_B = font("DejaVuSans-Bold.ttf", 11)
F_FOOT = font("DejaVuSans.ttf", 10)
F_MAST_S = font("DejaVuSans-Bold.ttf", 12)
F_MAST_XS = font("DejaVuSans.ttf", 11)

# ---------------------------------------------------------------- content
HEROES = [
    dict(tag="[C]", kick="NEW YORK", art="macys",
         head=["MACY'S 100TH PARADE", "GROUNDED BY WEATHER"],
         deck="The centenary Thanksgiving parade is postponed for the first time ever over weather, moving to Saturday.",
         why="WHY IT MATTERS: The iconic Thanksgiving parade moves to Saturday, testing balloon safety rules.",
         stat="100TH EDITION  ·  FIRST WEATHER DELAY  ·  GUSTS 60 MPH  ·  SAT 28 NOV 08:30 ET"),
    dict(tag="[CL]", kick="STRAIT OF HORMUZ", art="tanker",
         head=["IRGC CLAIMS TWO TANKERS", "HIT BY MINES"],
         deck="Iran's Guards say two tankers, one carrying 2 million barrels, hit mines off Khasab.",
         why="WHY IT MATTERS: The unverified claim lifts Brent to $93.8 at the world's oil chokepoint.",
         stat="2M BARRELS  ·  BRENT $93.8 (+0.9%)  ·  UKMTO BLAST NEAR DUBAI"),
    dict(tag="[C]", kick="GLOBAL MARKETS", art="chart",
         head=["TRUMP TARIFFS SPARK", "GLOBAL REBOUND"],
         deck="Stocks rebound as tariffs land softer than feared; duties will not stack on July rates.",
         why="WHY IT MATTERS: Investors judge the 14-partner plan a modest shock, not a trade war.",
         stat="14 PARTNERS  ·  CHINA 20%  ·  EU 15%  ·  STOXX +1.6%  ·  MSCI +0.4%"),
]

CARDS = [
    ("GAZA", "[C]", "ISRAEL KILLS HAMAS EDUCATION OFFICIAL",
     "Khaled Abu Nada and his wife die in Deir al-Balah; 9 killed overnight.",
     "9 KILLED  ·  3RD NIGHT OF STRIKES"),
    ("KYIV", "[C]", "BALLISTIC MISSILE HITS KYIV MALL",
     "Seven hurt in Desnianskyi as 113 drones strike overnight in Ukraine.",
     "7 HURT  ·  113 DRONES"),
    ("BOGOR", "[C]", "BOGOR MINE FLOOD KILLS 13",
     "13 die, 13 missing as flood swamps illegal gold mine.",
     "13 DEAD  ·  13 MISSING"),
    ("JERUSALEM", "[R]", "JUDGE URGES DROP OF NETANYAHU BRIBE CASE",
     "Judges urge prosecutors to drop Case 4000, the sole bribery charge.",
     "CASE 4000  ·  SOLE BRIBERY COUNT"),
    ("PYONGYANG", "[C]", "KIM PUSHES TACTICAL NUKES AT PLANT TOUR",
     "Kim Jong Un visits a nuclear plant and urges wider tactical use.",
     "TACTICAL NUCLEAR PUSH"),
    ("WASHINGTON", "[C]", "FCC CLEARS SPACEX 1M SATELLITE NETWORK",
     "Starmind orbital data plan approved 25 Nov, reported 26 Nov.",
     "1M ORBITAL MODULES"),
    ("LONDON", "[C]", "UK NET MIGRATION FALLS TO 77,000",
     "Net migration falls to its lowest since 1997, outside pandemic.",
     "77,000  ·  LOWEST SINCE 1997"),
    ("MOSCOW", "[C]", "RUSSIA PASSES RECORD MILITARY BUDGET",
     "Moscow approves its biggest post-Soviet defence budget.",
     "RECORD POST-SOVIET BUDGET"),
    ("BANGKOK", "[C]", "BANGKOK OIL DEPOT BLAST HURTS 7",
     "Blast at a Bangkok oil depot hurts seven; fire out in ~30 minutes.",
     "7 HURT  ·  FIRE OUT IN ~30 MIN"),
    ("COLOGNE", "[C]", "2 HELD OVER GERMAN SYNAGOGUE PLOT",
     "Two Iraqi suspects held in Cologne and Heidelberg over a March plot.",
     "2 IRAQIS HELD  ·  COLOGNE"),
]

ALSO = [
    "Eisenkot wins first Israel coalition deal [C]",
    "Merz warns Russia aims beyond Ukraine [C]",
    "UK on alert over drone threat to airbases [R]",
    "Norse Atlantic halts flights, warns collapse [C]",
    "Poundland in administration; 11,000 jobs at risk [C]",
    "Malaysia sues Google for $146m over content [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers Zelensky flight; he declines [R]",
    "Kushner: Putin 'grandmaster of politics' [C]",
    "Estonia decides to shut its border [C]",
    "Copernicus: longest stretch above 2\u00b0C [C]",
    "Nvidia halts AI server ships to 4 countries [R]",
    "US Bitcoin funds hit record $4.94bn [C]",
    "Philadelphia parade also cancelled [C]",
    "NYC bars balloons over 23 mph wind [C]",
    "NBC to air 2025 parade rerun Thursday [C]",
    "NYC wind warning from 10:00 Thursday [C]",
    "UKMTO: blast near tanker off Dubai [C]",
    "UKMTO: tanker hit off Khasab, 25 Nov [CL]",
    "Saudi defences down 2 missiles near Riyadh [C]",
    "Houthi claim Ras Tanura strike, 25 Nov [CL]",
    "OPEC+ to meet 29 Nov on 2027 output [C]",
    "Gold $3,572/oz, down 0.2% Thursday [C]",
    "S&P futures +0.5% as Wall St shuts [C]",
    "Nvidia $2.3tn below October peak [C]",
    "Tariff hearings 25 Jan; rollout Feb/Mar [R]",
    "UN rights chief warns of Gaza atrocities [C]",
    "Couple, 37 and 38, killed in Kharkiv flat [C]",
    "Kryvyi Rih strike wounds 18 [C]",
    "Ukraine hits Savasleyka; 5 jets damaged [C]",
    "Subkhankulovo pump station ablaze [R]",
    "Cargo ship near Odesa reportedly hit [R]",
    "Mamdani to miss Saturday over foot surgery [C]",
    "Balloons inflated, deflated Wed, 25 Nov [CL]",
    "Parade last halted 1942-44 for WWII [C]",
    "WTI +0.2% to $83.32 [C]",
    "Dollar flat at 103.71 [C]",
]

TIMELINE = [
    ("00:30", "Saudi downs 2 missiles"),
    ("06:00", "Kyiv mall strike hits"),
    ("10:00", "NYC wind warning starts"),
    ("12:00", "UK migration 77,000 out"),
    ("14:00", "Hormuz mine claim lands"),
    ("18:00", "STOXX closes up 1.6%"),
]

DATE_CHECK = [
    "DATE CHECK \u2014 NOT 26 NOV: COP31 failed 22 Nov \u00b7 Shenzhou-24 launched 25 Nov \u00b7 Cairo tanker, 31 dead, 25 Nov \u00b7 Cartagena hostages freed 25 Nov",
    "Australia\u2013Solomon pact 25 Nov \u00b7 UK energy cap +26% 25 Nov \u00b7 Huawei convicted 24 Nov \u2014 all excluded from today's news.",
]

# pins: (number, lon, lat, legend label)
PINS = [
    (1, -74.0, 40.7, "NEW YORK \u2014 Macy's"),
    (2, 55.0, 26.3, "HORMUZ \u2014 mine claim"),
    (3, 34.45, 31.5, "GAZA \u2014 9 killed"),
    (4, 30.52, 50.45, "KYIV \u2014 mall strike"),
    (5, 106.8, -6.6, "BOGOR \u2014 13 dead"),
    (6, 35.2, 31.77, "JERUSALEM \u2014 Netanyahu"),
    (7, 125.75, 39.0, "PYONGYANG \u2014 Kim tour"),
    (8, -0.5, 51.5, "LONDON \u2014 migration"),
    (9, 37.6, 55.75, "MOSCOW \u2014 budget"),
    (10, 100.5, 13.75, "BANGKOK \u2014 depot blast"),
    (11, 6.96, 50.94, "COLOGNE \u2014 2 held"),
    (12, -77.0, 38.9, "WASHINGTON \u2014 FCC"),
    (13, 46.7, 24.7, "RIYADH \u2014 missiles"),
]

# Display offsets (map-local px) for pins whose true geographic points sit
# almost on top of a neighbour at this map scale (450x168 px, 1.25 px/deg).
# The legend keeps the true lon/lat; only the drawn circle moves, joined to
# its true point by a short leader line. Offsets were chosen so every pair
# of displayed pin centres is >= 16 px apart (pin radius 7 -> 14 px minimum
# for two circles to touch, 16 px leaves a visible gap).
#   1 NEW YORK vs 12 WASHINGTON: true centres 4.5 px apart (1 was ~95% hidden)
#   3 GAZA vs 6 JERUSALEM: true centres 1.4 px apart (3 was fully hidden)
#   8 LONDON vs 11 COLOGNE: true centres 9.1 px apart (circles merged)
#   4 KYIV vs 9 MOSCOW: true centres 10.8 px apart (4 clipped by 9)
#   2 HORMUZ vs 13 RIYADH: true centres 10.2 px apart (circles merged)
PIN_OFFSETS = {
    1: (11, -9),    # NEW YORK: up-right, away from Washington
    12: (-10, 8),   # WASHINGTON: down-left, away from New York
    3: (-11, 9),    # GAZA: down-left, away from Jerusalem
    6: (10, -9),    # JERUSALEM: up-right, away from Gaza
    8: (-9, -8),    # LONDON: up-left, away from Cologne
    11: (0, 10),    # COLOGNE: straight down, away from London
    4: (-9, 8),     # KYIV: down-left, away from Moscow
    9: (9, -9),     # MOSCOW: up-right, away from Kyiv
    2: (10, -8),    # HORMUZ: up-right, away from Riyadh
    13: (-10, 8),   # RIYADH: down-left, away from Hormuz
}

# coarse continent polygons in (lon, lat); Java drawn thick, Europe reaches lon ~50.
NA = [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 73), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-105, 20), (-110, 23), (-117, 33), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)]
SA = [(-80, 9), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -54), (-73, -40), (-72, -20), (-80, -5), (-81, 0)]
EU = [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57), (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70), (40, 68), (44, 68), (50, 69), (48, 66), (44, 60), (40, 55), (38, 47), (33, 45), (28, 41), (23, 40), (19, 42), (12, 44), (8, 44), (3, 42), (0, 39), (-2, 37)]
AF = [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12), (51, 11), (48, 2), (40, -10), (35, -18), (32, -26), (26, -34), (20, -35), (15, -27), (12, -18), (9, -1), (4, 6), (-8, 5), (-13, 8), (-17, 15), (-16, 20), (-10, 31)]
AS = [(38, 47), (40, 55), (44, 60), (48, 66), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (158, 66), (162, 60), (158, 52), (150, 60), (142, 55), (140, 45), (135, 43), (130, 38), (127, 35), (122, 38), (120, 32), (115, 23), (110, 20), (105, 10), (100, 8), (98, 15), (95, 16), (92, 21), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (62, 25), (57, 26), (52, 28), (48, 30), (44, 29), (40, 32), (38, 36)]
ARABIA = [(43, 12), (48, 14), (52, 16), (55, 17), (57, 22), (59, 24), (57, 26), (52, 28), (48, 30), (44, 29), (42, 28), (40, 32), (38, 36), (36, 36), (34, 31), (35, 28), (39, 21), (43, 16)]
LEVANT = [(30, 36), (34, 36), (37, 33), (36, 30), (34, 28), (32, 29), (30, 31)]
MALAY = [(97, 16), (100, 15), (102, 12), (103, 8), (104, 2), (101, 6), (99, 10), (98, 14)]
JAVA = [(105, -5.5), (108, -6.0), (111, -6.5), (114, -7.5), (114, -8.5), (110, -8.2), (106, -7.8), (104, -6.5)]
SUMATRA = [(95, 5), (100, 0), (104, -3), (106, -6), (103, -5), (99, -1), (96, 3)]
BORNEO = [(109, 1), (113, 4), (117, 1), (118, -2), (114, -4), (110, -3)]
NEWGUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (141, -8), (136, -7), (131, -4)]
AU = [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32), (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (146, -19), (142, -11), (135, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
UK = [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (-1, 57), (2, 54), (3, 52), (-1, 51)]
LAND_POLYS = [NA, SA, EU, AF, AS, ARABIA, LEVANT, MALAY, JAVA, SUMATRA, BORNEO, NEWGUINEA, AU, UK]

BANNED = ["Shenzhou", "Cartagena", "Australia", "energy cap", "Huawei", "COP31", "Cairo tanker"]

# ---------------------------------------------------------------- helpers
TEXT_BOXES = []   # (label, x0, y0, x1, y1, parent_label)
ART_BOXES = []    # (label, x0, y0, x1, y1)
FAILURES = []


def check(cond, msg):
    if not cond:
        FAILURES.append(msg)
        print("ASSERT FAIL: " + msg)


def tw(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, x, y, s, f, fill=INK, label="", parent="page"):
    """Draw one line; register + assert it fits inside its parent box."""
    bbox = draw.textbbox((x, y), s, font=f)
    TEXT_BOXES.append((label or s[:24], bbox[0], bbox[1], bbox[2], bbox[3], parent))
    draw.text((x, y), s, font=f, fill=fill)
    return bbox


def fit_lines(draw, x, y, lines, f, fill, maxw, parent, label, leading=None):
    """Draw wrapped lines, asserting each line fits maxw and stays in parent."""
    lh = (f.size + 3) if leading is None else leading
    out = []
    for i, s in enumerate(lines):
        w = draw.textlength(s, font=f)
        check(w <= maxw + 0.5, "%s line %d too wide %.1f > %.1f: %r" % (label, i, w, maxw, s))
        b = draw_text(draw, x, y + i * lh, s, f, fill=fill, label="%s L%d" % (label, i), parent=parent)
        out.append(b)
    return out


def boxes_overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def assert_inside(bbox, parent_box, label, margin=2):
    px0, py0, px1, py1 = parent_box
    check(bbox[0] >= px0 + margin and bbox[1] >= py0 + margin
          and bbox[2] <= px1 - margin and bbox[3] <= py1 - margin,
          "%s escapes parent by >%dpx: %s vs %s" % (label, margin, bbox, parent_box))


# ---------------------------------------------------------------- art scenes
# Each scene draws on its own RGBA layer exactly the size of its box, records
# every shape bbox (layer coords), and returns (layer, [(x0,y0,x1,y1), ...]).
def scene_macys(w, h):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    boxes = []
    d.rectangle([0, 0, w, h], fill=(191, 217, 232, 255))
    boxes.append((0, 0, w, h))
    # skyline at the bottom
    for i, (bx, bw, bh) in enumerate([(0, 46, 96), (52, 60, 122), (118, 40, 84), (164, 66, 118), (236, 44, 92), (286, 58, 126), (350, 44, 88)]):
        if bx + bw > w:
            continue
        d.rectangle([bx, h - bh, bx + bw, h], fill=(34, 48, 74, 255))
        boxes.append((bx, h - bh, bx + bw, h))
        for wy in range(h - bh + 10, h - 8, 16):
            for wx in range(bx + 6, bx + bw - 6, 12):
                d.rectangle([wx, wy, wx + 4, wy + 6], fill=(232, 196, 106, 255))
    # three balloons with strings (kept clear of the skyline tops)
    for cx, cy, rx, ry, col in [(80, 34, 34, 26, (166, 30, 30, 255)),
                                (185, 26, 40, 30, (36, 80, 160, 255)),
                                (300, 36, 32, 24, (183, 121, 31, 255))]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col, outline=(255, 255, 255, 255), width=2)
        boxes.append((cx - rx, cy - ry, cx + rx, cy + ry))
        d.line([cx, cy + ry, cx - 8, cy + ry + 16], fill=(22, 35, 58, 255), width=2)
        d.line([cx, cy + ry, cx + 8, cy + ry + 16], fill=(22, 35, 58, 255), width=2)
        boxes.append((cx - 8, cy + ry, cx + 8, cy + ry + 16))
    # small clouds
    for cx, cy in [(130, 62), (255, 58)]:
        d.ellipse([cx - 22, cy - 8, cx + 22, cy + 8], fill=(255, 255, 255, 255))
        boxes.append((cx - 22, cy - 8, cx + 22, cy + 8))
    return lay, boxes


def scene_tanker(w, h):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    boxes = []
    d.rectangle([0, 0, w, h], fill=(24, 48, 74, 255))
    boxes.append((0, 0, w, h))
    # sea
    d.rectangle([0, h - 46, w, h], fill=(52, 96, 138, 255))
    boxes.append((0, h - 46, w, h))
    for i in range(0, w, 26):
        d.arc([i, h - 40, i + 26, h - 26], 0, 180, fill=(191, 217, 232, 255), width=2)
    # tanker hull + superstructure, fully inside the box
    d.polygon([(8, h - 46), (w - 8, h - 46), (w - 18, h - 22), (18, h - 22)], fill=(120, 28, 28, 255))
    boxes.append((8, h - 46, w - 8, h - 22))
    d.rectangle([w - 52, h - 78, w - 14, h - 46], fill=(232, 228, 216, 255))
    boxes.append((w - 52, h - 78, w - 14, h - 46))
    # fire on deck, mid-box
    for fx, fh in [(30, 26), (52, 34), (76, 24)]:
        d.polygon([(fx, h - 46), (fx + 9, h - 46 - fh), (fx + 18, h - 46)], fill=(240, 140, 20, 255))
        boxes.append((fx, h - 46 - fh, fx + 18, h - 46))
    # mine in the water, bottom-left
    d.ellipse([14, h - 18, 30, h - 2], fill=(22, 35, 58, 255), outline=(232, 196, 106, 255), width=2)
    boxes.append((14, h - 18, 30, h - 2))
    # smoke puffs rising from the fire
    for sx, sy, r in [(48, h - 92, 10), (62, h - 106, 12), (80, h - 118, 9)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 120, 255))
        boxes.append((sx - r, sy - r, sx + r, sy + r))
    return lay, boxes


def scene_chart(w, h):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    boxes = []
    d.rectangle([0, 0, w, h], fill=(238, 240, 234, 255))
    boxes.append((0, 0, w, h))
    # rising bars
    base = h - 26
    for i, bh in enumerate([18, 30, 26, 44, 40, 58, 70]):
        bx = 10 + i * 19
        d.rectangle([bx, base - bh, bx + 13, base], fill=(46, 107, 79, 255) if i % 2 == 0 else (36, 80, 160, 255))
        boxes.append((bx, base - bh, bx + 13, base))
    # trend arrow above the bars
    d.line([(10, base - 18), (52, base - 44), (86, base - 40), (132, base - 78)], fill=(166, 30, 30, 255), width=4)
    boxes.append((10, base - 78, 132, base - 18))
    d.polygon([(132, base - 78), (116, base - 76), (130, base - 60)], fill=(166, 30, 30, 255))
    boxes.append((116, base - 78, 132, base - 60))
    # baseline axis under the bars
    d.line([(6, base), (w - 6, base)], fill=(22, 35, 58, 255), width=2)
    boxes.append((6, base, w - 6, base + 2))
    return lay, boxes

# ---------------------------------------------------------------- map
def build_map(w, h):
    """World map on its own layer, exactly (w, h). Returns (layer, pin_px)."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([0, 0, w, h], fill=SEA + (255,))
    lon0, lon1, lat0, lat1 = -180.0, 180.0, 84.0, -58.0

    def xy(lon, lat):
        return (int((lon - lon0) / (lon1 - lon0) * w),
                int((lat0 - lat) / (lat0 - lat1) * h))

    for poly in LAND_POLYS:
        pts = [xy(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND + (255,), outline=(120, 100, 60, 255))
    pin_px = {}
    for num, lon, lat, _lab in PINS:
        pin_px[num] = xy(lon, lat)
    return lay, pin_px


def draw_pins(d, origin, pin_px, r=7):
    """Draw numbered pins; return list of (num, cx, cy) in page coords.

    Pins with an entry in PIN_OFFSETS are drawn at their offset display
    position, joined to their true geographic point by a short navy leader
    line with a small anchor dot at the true point. The returned centres
    are the DISPLAY centres, so the overlap assert checks what the reader
    actually sees; the on-land assert still uses the true point in pin_px.
    """
    ox, oy = origin
    out = []
    for num, lon, lat, _lab in PINS:
        px, py = pin_px[num]
        gx, gy = ox + px, oy + py
        dx, dy = PIN_OFFSETS.get(num, (0, 0))
        cx, cy = gx + dx, gy + dy
        if (dx, dy) != (0, 0):
            d.line([(gx, gy), (cx, cy)], fill=NAVY, width=2)
            d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=NAVY)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CRIMSON, outline=(255, 255, 255), width=2)
        s = str(num)
        sw = d.textlength(s, font=F_PIN)
        check(sw <= 14, "pin %d label too wide %.1f" % (num, sw))
        d.text((cx - sw / 2, cy - 4), s, font=F_PIN, fill=(255, 255, 255))
        out.append((num, cx, cy))
    return out


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead (navy band) ----
    d.rectangle([0, 0, W, 70], fill=NAVY)
    ART_BOXES.append(("masthead", 0, 0, W, 70))
    draw_text(d, 16, 14, "THE WORLD IN ONE DAY", F_TITLE, fill=(247, 242, 231),
              label="masthead title", parent="masthead")
    draw_text(d, 700, 16, "THURSDAY 26 NOVEMBER 2026", F_MAST_S, fill=(232, 196, 106),
              label="masthead date", parent="masthead")
    draw_text(d, 700, 38, "50 STORIES  \u00b7  10 REGIONS  \u00b7  ONE PAGE", F_MAST_XS,
              fill=(247, 242, 231), label="masthead meta", parent="masthead")
    d.rectangle([0, 70, W, 74], fill=CRIMSON)

    # ---- HERO 1: Macy's banner, art on the RIGHT ----
    hx, hy, hw, hh = 8, 82, 1008, 150
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=CARD_BG, outline=(22, 35, 58), width=1)
    hero1 = HEROES[0]
    ax, ay, aw, ah = hx + hw - 368, hy, 368, hh
    lay, aboxes = scene_macys(aw, ah)
    img.paste(lay, (ax, ay), lay)
    for (x0, y0, x1, y1) in aboxes:
        ART_BOXES.append(("hero1 art", ax + x0, ay + y0, ax + x1, ay + y1))
    tx = hx + 14
    tw_ = aw - 14 - 16  # text width available left of the art
    draw_text(d, tx, hy + 8, hero1["kick"] + "  " + hero1["tag"], F_KICK, fill=CRIMSON,
              label="hero1 kicker", parent="hero1")
    fit_lines(d, tx, hy + 28, hero1["head"], F_HERO, INK, 620, "hero1", "hero1 head", leading=22)
    deck = wrap(d, hero1["deck"], F_DECK, 620)
    check(len(deck) <= 2, "hero1 deck wraps to %d lines" % len(deck))
    fit_lines(d, tx, hy + 74, deck, F_DECK, (60, 60, 60), 620, "hero1", "hero1 deck", leading=16)
    why = wrap(d, hero1["why"], F_WHY, 620)
    check(len(why) <= 2, "hero1 why wraps to %d lines" % len(why))
    fit_lines(d, tx, hy + 106, why, F_WHY, GREEN, 620, "hero1", "hero1 why", leading=14)
    d.rectangle([hx, hy + hh - 20, hx + hw, hy + hh], fill=NAVY)
    draw_text(d, tx, hy + hh - 17, hero1["stat"], F_STAT, fill=(232, 196, 106),
              label="hero1 stat", parent="hero1")

    # ---- HEROES 2+3: side by side, art on the LEFT ----
    for i, hero in enumerate(HEROES[1:]):
        hx = 8 + i * 506
        hy, hw, hh = 240, 498, 154
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=CARD_BG, outline=(22, 35, 58), width=1)
        ax, ay, aw, ah = hx, hy, 150, hh
        lay, aboxes = (scene_tanker(aw, ah) if hero["art"] == "tanker" else scene_chart(aw, ah))
        img.paste(lay, (ax, ay), lay)
        for (x0, y0, x1, y1) in aboxes:
            ART_BOXES.append(("hero%d art" % (i + 2), ax + x0, ay + y0, ax + x1, ay + y1))
        tx = hx + 162
        draw_text(d, tx, hy + 8, hero["kick"] + "  " + hero["tag"], F_KICK,
                  fill=CRIMSON, label="hero%d kicker" % (i + 2), parent="hero%d" % (i + 2))
        fit_lines(d, tx, hy + 27, hero["head"], F_HERO2, INK, 322, "hero%d" % (i + 2),
                  "hero%d head" % (i + 2), leading=20)
        deck = wrap(d, hero["deck"], F_DECK, 322)
        check(len(deck) <= 2, "hero%d deck wraps to %d lines" % (i + 2, len(deck)))
        fit_lines(d, tx, hy + 69, deck, F_DECK, (60, 60, 60), 322, "hero%d" % (i + 2),
                  "hero%d deck" % (i + 2), leading=15)
        why = wrap(d, hero["why"], F_WHY, 322)
        check(len(why) <= 2, "hero%d why wraps to %d lines" % (i + 2, len(why)))
        fit_lines(d, tx, hy + 100, why, F_WHY, GREEN, 322, "hero%d" % (i + 2),
                  "hero%d why" % (i + 2), leading=14)
        d.rectangle([hx, hy + hh - 18, hx + hw, hy + hh], fill=NAVY)
        draw_text(d, hx + 8, hy + hh - 15, hero["stat"], F_STAT, fill=(232, 196, 106),
                  label="hero%d stat" % (i + 2), parent="hero%d" % (i + 2))

    # ---- DATE CHECK band, mid-page (gold, exactly 2 lines) ----
    dx, dy, dw, dh = 8, 402, 1008, 50
    d.rectangle([dx, dy, dx + dw, dy + dh], fill=GOLD_BG, outline=(22, 35, 58), width=1)
    for j, line in enumerate(DATE_CHECK):
        b = draw_text(d, dx + 10, dy + 6 + j * 20, line, F_DC_B if j == 0 else F_DC,
                      fill=INK, label="datecheck L%d" % j, parent="datecheck")
        check(b[2] <= dx + dw - 8, "datecheck line %d overflows right edge: %.1f" % (j, b[2]))

    # ---- CARDS 5 x 2 ----
    cw, chh, gap = 196, 100, 7
    for idx, (place, tag, head, deck, stat) in enumerate(CARDS):
        col, row = idx % 5, idx // 5
        cx = 8 + col * (cw + gap)
        cy = 460 + row * (chh + gap)
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=CARD_BG, outline=(120, 120, 120), width=1)
        d.rectangle([cx, cy, cx + cw, cy + 4], fill=CRIMSON)
        draw_text(d, cx + 8, cy + 9, "%02d  %s  %s" % (idx + 1, place, tag), F_CARD_K,
                  fill=CRIMSON, label="card%d kicker" % idx, parent="card%d" % idx)
        hl = wrap(d, head, F_CARD_H, cw - 16)
        check(len(hl) <= 2, "card %d headline wraps to %d lines" % (idx, len(hl)))
        fit_lines(d, cx + 8, cy + 26, hl, F_CARD_H, INK, cw - 16, "card%d" % idx,
                  "card%d head" % idx, leading=15)
        dl = wrap(d, deck, F_CARD_D, cw - 16)
        check(len(dl) <= 2, "card %d deck wraps to %d lines" % (idx, len(dl)))
        fit_lines(d, cx + 8, cy + 57, dl, F_CARD_D, (60, 60, 60), cw - 16, "card%d" % idx,
                  "card%d deck" % idx, leading=13)
        draw_text(d, cx + 8, cy + chh - 15, stat, F_CARD_S, fill=NAVY,
                  label="card%d stat" % idx, parent="card%d" % idx)
    return img, d

# ---------------------------------------------------------------- bottom half
def render_bottom(img, d):
    # ---- MAP panel (left) ----
    mx, my, mw, mh = 8, 676, 462, 254
    d.rectangle([mx, my, mx + mw, my + mh], fill=CARD_BG, outline=(22, 35, 58), width=1)
    draw_text(d, mx + 8, my + 6, "WORLD MAP \u2014 13 PLACES, 26 NOV", F_MAP_H, fill=NAVY,
              label="map header", parent="mappanel")
    map_x, map_y, map_w, map_h = mx + 6, my + 26, 450, 168
    lay, pin_px = build_map(map_w, map_h)
    img.paste(lay, (map_x, map_y), lay)
    ART_BOXES.append(("map", map_x, map_y, map_x + map_w, map_y + map_h))
    pin_centers = draw_pins(d, (map_x, map_y), pin_px)
    for num, cx, cy in pin_centers:
        s = str(num)
        sw = d.textlength(s, font=F_PIN)
        TEXT_BOXES.append(("pin %d" % num, cx - sw / 2, cy - 4, cx + sw / 2, cy + 3, "mappanel"))
    # legend: 3 columns under the map
    leg_cols = [PINS[0:5], PINS[5:9], PINS[9:13]]
    for ci, col in enumerate(leg_cols):
        lx = mx + 8 + ci * 154
        for ri, (num, _lon, _lat, lab) in enumerate(col):
            draw_text(d, lx, my + 198 + ri * 11, "%d  %s" % (num, lab), F_LEG, fill=INK,
                      label="legend %d" % num, parent="mappanel")
    # ---- ALSO panel (right) ----
    ax, ay, aw, ah = 478, 676, 538, 254
    d.rectangle([ax, ay, ax + aw, ay + ah], fill=CARD_BG, outline=(22, 35, 58), width=1)
    draw_text(d, ax + 8, ay + 6, "ALSO TODAY \u2014 37 MORE STORIES", F_MAP_H, fill=NAVY,
              label="also header", parent="alsopanel")
    draw_text(d, ax + aw - 150, ay + 8, "EACH ITEM = ONE STORY", F_CARD_K, fill=CRIMSON,
              label="also header note", parent="alsopanel")
    col_w = 256
    for i, item in enumerate(ALSO):
        col = 0 if i < 19 else 1
        row = i if i < 19 else i - 19
        ix = ax + 8 + col * 264
        iy = ay + 24 + row * 12
        s = "%02d. %s" % (i + 1, item)
        w = d.textlength(s, font=F_ALSO)
        check(w <= col_w, "ALSO %d too wide %.1f > %d: %r" % (i + 1, w, col_w, s))
        draw_text(d, ix, iy, s, F_ALSO, fill=INK, label="also %02d" % (i + 1), parent="alsopanel")
    # ---- TIMELINE strip ----
    tx, ty, tw_, th = 8, 936, 1008, 40
    d.rectangle([tx, ty, tx + tw_, ty + th], fill=(238, 240, 234), outline=(22, 35, 58), width=1)
    d.line([tx + 10, ty + 20, tx + tw_ - 10, ty + 20], fill=NAVY, width=2)
    slot = tw_ // 6
    seen_times = set()
    for i, (t, label) in enumerate(TIMELINE):
        check(len(label) <= 28, "timeline label too long: %r" % label)
        check(t not in seen_times, "timeline time duplicated: %s" % t)
        seen_times.add(t)
        cx = tx + i * slot + slot // 2
        d.ellipse([cx - 5, ty + 15, cx + 5, ty + 25], fill=CRIMSON, outline=(255, 255, 255), width=1)
        tw1 = d.textlength(t, font=F_TL_T)
        draw_text(d, cx - tw1 / 2, ty + 3, t, F_TL_T, fill=CRIMSON,
                  label="timeline time %s" % t, parent="timeline")
        lw = d.textlength(label, font=F_TL)
        check(lw <= slot - 8, "timeline label too wide: %r" % label)
        draw_text(d, cx - lw / 2, ty + 25, label, F_TL, fill=INK,
                  label="timeline %s" % t, parent="timeline")
    # ---- FOOTER ----
    draw_text(d, 8, 980, "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 UKMTO \u00b7 ONS \u00b7 FCC \u00b7 KCNA \u2014 all stories 26 Nov 2026 unless noted.  [C] confirmed \u00b7 [R] reported \u00b7 [CL] claim.",
              F_FOOT, fill=(60, 60, 60), label="footer sources", parent="footer")
    draw_text(d, 8, 998, "NEWS-IMAGE-20261126  \u00b7  b152  \u00b7  V149 broadsheet interlude, map pins offset with leader lines  \u00b7  Rendered by gen.py (Pillow) at build time; main.py copies entry.png with the standard library only.",
              F_FOOT, fill=(60, 60, 60), label="footer meta", parent="footer")
    return lay, pin_px, pin_centers, (map_x, map_y, map_w, map_h)


# ---------------------------------------------------------------- asserts
def run_asserts(img, d, map_layer, pin_px, pin_centers, map_box):
    # counts
    total = len(HEROES) + len(CARDS) + len(ALSO)
    check(total == 50, "story count %d != 50" % total)
    check(len(ALSO) == 37, "ALSO count %d != 37" % len(ALSO))
    # literal tags everywhere
    for h in HEROES:
        check(h["tag"] in ("[C]", "[R]", "[CL]"), "hero tag missing: %r" % h["tag"])
        check(h["deck"].endswith(".") and h["why"].endswith("."),
              "hero deck/why not full sentences: %r / %r" % (h["deck"], h["why"]))
        check(h["deck"] != h["why"], "hero deck == why")
    for place, tag, head, deck, stat in CARDS:
        check(tag in ("[C]", "[R]", "[CL]"), "card %s tag missing" % place)
        check(deck.endswith("."), "card %s deck not a sentence" % place)
    for i, item in enumerate(ALSO):
        check(any(t in item for t in ("[C]", "[R]", "[CL]")),
              "ALSO %d missing literal tag: %r" % (i + 1, item))
        if "25 Nov" in item:
            check("[CL]" in item, "ALSO %d is a 25 Nov item without [CL]: %r" % (i + 1, item))
    # banned stories: only in DATE CHECK, never in cards/heroes/ALSO
    body = " ".join([h["deck"] + " " + h["why"] + " " + " ".join(h["head"]) for h in HEROES]
                    + [" ".join(c) for c in CARDS] + ALSO)
    for phrase in BANNED:
        check(phrase not in body, "banned phrase in body: %r" % phrase)
        check(phrase in " ".join(DATE_CHECK), "DATE CHECK missing banned phrase: %r" % phrase)
    check("tariffs announced" not in " ".join(DATE_CHECK).lower(),
          "DATE CHECK must not contain 'tariffs announced'")
    check(len(DATE_CHECK) == 2, "DATE CHECK must be exactly 2 lines")
    # whole-image text rules
    check(body.count("Ras Tanura") == 1, "Ras Tanura count %d != 1" % body.count("Ras Tanura"))
    check(body.count("Philadelphia") == 1, "Philadelphia count %d != 1" % body.count("Philadelphia"))
    check("Bangchak" not in body, "'Bangchak' must not appear")
    for bad in ("186", "161", "720", "third senior Hamas official"):
        check(bad not in body, "forbidden text in body: %r" % bad)
    check("grandmaster of politics" in body, "Kushner quote must read 'grandmaster of politics'")
    check("Kryvyi Rih" in body, "'Kryvyi Rih' missing")
    check("13" in CARDS[2][3] and "13" in CARDS[2][4], "Bogor card must carry 13 dead / 13 missing")
    # ALSO distinctness: no two items share the same first 18 chars
    heads = [a[:18].lower() for a in ALSO]
    check(len(set(heads)) == len(heads), "ALSO items share a head")
    # text boxes inside their parent panels (margin >= 2px)
    parents = {"masthead": (0, 0, W, 70), "hero1": (8, 82, 1016, 232),
               "hero2": (8, 240, 506, 394), "hero3": (514, 240, 1016, 394),
               "datecheck": (8, 402, 1016, 452), "mappanel": (8, 676, 470, 930),
               "alsopanel": (478, 676, 1016, 930), "timeline": (8, 936, 1016, 976),
               "footer": (0, 976, 1024, 1024)}
    for idx, (place, _t, _h, _d, _s) in enumerate(CARDS):
        col, row = idx % 5, idx // 5
        cx, cy = 8 + col * 203, 460 + row * 107
        parents["card%d" % idx] = (cx, cy, cx + 196, cy + 100)
    for (label, x0, y0, x1, y1, parent) in TEXT_BOXES:
        pb = parents.get(parent)
        if pb is None:
            check(False, "no parent box registered for %r (%s)" % (label, parent))
            continue
        assert_inside((x0, y0, x1, y1), pb, "text %r" % label)
    # art vs text: no overlap within the same panel (art clipped above stat bar)
    stat_top = {"hero1": 82 + 150 - 20, "hero2": 240 + 154 - 18, "hero3": 240 + 154 - 18}
    for (alabel, ax0, ay0, ax1, ay1) in ART_BOXES:
        panel = alabel.split()[0]
        if panel not in stat_top:
            continue
        clip = (ax0, ay0, ax1, min(ay1, stat_top[panel]))
        for (tlabel, tx0, ty0, tx1, ty1, parent) in TEXT_BOXES:
            if parent == panel and boxes_overlap(clip, (tx0, ty0, tx1, ty1)):
                check(False, "art %r overlaps text %r" % (alabel, tlabel))
    # per-letter check: every letter of each hero headline vs clipped art boxes
    head_geom = [(22, 82 + 28, 22, F_HERO), (8 + 162, 240 + 27, 20, F_HERO2),
                 (514 + 162, 240 + 27, 20, F_HERO2)]
    for hero_i, hero in enumerate(HEROES):
        panel = "hero%d" % (hero_i + 1)
        hx0, hy0, lead, hf = head_geom[hero_i]
        clips = []
        for (alabel, ax0, ay0, ax1, ay1) in ART_BOXES:
            if alabel.split()[0] == panel:
                clips.append((ax0, ay0, ax1, min(ay1, stat_top[panel])))
        for li, line in enumerate(hero["head"]):
            y = hy0 + li * lead
            for k, ch in enumerate(line):
                cx0 = hx0 + d.textlength(line[:k], font=hf)
                cw = d.textlength(ch, font=hf)
                cb = (cx0, y, cx0 + cw, y + hf.size)
                for ab in clips:
                    check(not boxes_overlap(cb, ab),
                          "hero %s headline letter %r overlaps art" % (panel, ch))
    # pins on land (pixel check on the map layer, not point-in-polygon)
    for num, lon, lat, _lab in PINS:
        px, py = pin_px[num]
        pix = map_layer.getpixel((px, py))
        check(pix[:3] == LAND, "pin %d centre pixel is not land: %s at (%d,%d)" % (num, pix, px, py))
    # pin circles fully inside the map area (margin >= 2)
    mx, my, mw, mh = map_box
    for num, cx, cy in pin_centers:
        check(cx - 7 >= mx + 2 and cy - 7 >= my + 2 and cx + 7 <= mx + mw - 2
              and cy + 7 <= my + mh - 2, "pin %d circle escapes map area" % num)
    # pin circles must not overlap: every pair of DISPLAY centres at least
    # 2 * radius (14 px) apart, so each numbered circle stays whole and its
    # digits readable. Catches the V148 defect where pins 1/12 (4.5 px),
    # 3/6 (1.4 px), 8/11 (9.1 px), 4/9 (10.8 px) and 2/13 (10.2 px) merged.
    for i, (n1, x1, y1) in enumerate(pin_centers):
        for n2, x2, y2 in pin_centers[i + 1:]:
            dist = math.hypot(x1 - x2, y1 - y2)
            check(dist >= 14, "pins %d and %d overlap: centres %.1f px apart" % (n1, n2, dist))
    # timeline
    times = [t for t, _l in TIMELINE]
    check(len(set(times)) == len(times), "timeline times not unique")
    check(all(len(l) <= 28 for _t, l in TIMELINE), "timeline label > 28 chars")
    # image facts
    check(img.size == (1024, 1024), "image size %s" % (img.size,))
    return total


def main():
    img, d = render()
    map_layer, pin_px, pin_centers, map_box = render_bottom(img, d)
    total = run_asserts(img, d, map_layer, pin_px, pin_centers, map_box)
    if FAILURES:
        print("FAILED with %d assertion(s):" % len(FAILURES))
        for f in FAILURES:
            print(" - " + f)
        sys.exit(1)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    data = open(out, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    check(len(data) <= 1024 * 1024, "entry.png over 1 MiB")
    if FAILURES:
        print("FAILED with %d assertion(s):" % len(FAILURES))
        for f in FAILURES:
            print(" - " + f)
        sys.exit(1)
    print("OK stories=%d regions=13 size=%d bytes sha256=%s" % (total, len(data), sha))
    manifest = {"heroes": HEROES, "cards": CARDS, "also": ALSO,
                "timeline": TIMELINE, "date_check": DATE_CHECK, "pins": PINS,
                "sha256": sha, "bytes": len(data)}
    with open("/tmp/b152-content.json", "w") as f:
        json.dump(manifest, f)


if __name__ == "__main__":
    main()
