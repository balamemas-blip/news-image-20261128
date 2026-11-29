#!/usr/bin/env python3
"""Draw the front page of THE DAILY GLOBE for Saturday 28 November 2026.

A single-file newspaper renderer: it lays out a masthead, a UTC timeline
strip, three hero stories with small drawn scenes, ten medium stories, a
numbered schematic world map, twenty-three one-line briefs, a numbers
strip and a date-check footer, then saves a 1024x1024 PNG.

Only Pillow is used beyond the standard library. All copy comes from the
verified 28 Nov 2026 source list (36 stories, 7 regions). Run it with:

    python3 draw_frontpage.py            # writes entry.png next to itself
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Canvas and palette
# ---------------------------------------------------------------------------

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 26
CONTENT_W = PAGE_W - 2 * MARGIN

PAPER = (247, 241, 227)      # warm newsprint
INK = (20, 18, 16)           # near-black
RED = (163, 22, 33)          # accent red
GREY = (110, 104, 92)        # muted grey
RULE = (60, 54, 46)          # rule lines
LAND = (217, 196, 154)       # map land fill
LAND_EDGE = (150, 128, 92)   # map land outline
SKY_DUSK = (58, 44, 52)      # hero 1 sky
SKY_NIGHT = (24, 38, 66)     # hero 2 sky
SKY_VOTE = (30, 58, 96)      # hero 3 sky

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_fonts():
    """Return a dict of the typefaces this page uses."""
    def f(name, size):
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

    return {
        "masthead": f("DejaVuSerif-Bold.ttf", 60),
        "serif_b": f("DejaVuSerif-Bold.ttf", 27),
        "serif_b19": f("DejaVuSerif-Bold.ttf", 19),
        "serif": f("DejaVuSerif.ttf", 12),
        "sans_b": f("DejaVuSans-Bold.ttf", 11),
        "sans_b10": f("DejaVuSans-Bold.ttf", 10),
        "sans_b13": f("DejaVuSans-Bold.ttf", 13),
        "sans": f("DejaVuSans.ttf", 11),
        "sans10": f("DejaVuSans.ttf", 10),
        "sans10b": f("DejaVuSans-Bold.ttf", 10),
        "small": f("DejaVuSans.ttf", 9),
        "small_b": f("DejaVuSans-Bold.ttf", 9),
        "num_b": f("DejaVuSans-Bold.ttf", 19),
        "tile": f("DejaVuSans-Bold.ttf", 15),
    }


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def wrap_text(text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if font.getlength(trial) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, lines, font, fill, leading):
    """Draw pre-wrapped lines starting at (x, y); return y after last line."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def text_w(font, text):
    return font.getlength(text)


# ---------------------------------------------------------------------------
# Small drawn scenes for the three heroes
# ---------------------------------------------------------------------------

def burst(draw, cx, cy, outer, inner, colour):
    """A jagged starburst (explosion flash) centred on (cx, cy)."""
    import math

    points = []
    spikes = 12
    for i in range(spikes * 2):
        ang = math.pi * i / spikes
        r = outer if i % 2 == 0 else inner
        points.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(points, fill=colour)


def draw_school_scene(draw, box, fonts):
    """Hero 1 art: dusk sky, explosion over a schoolhouse silhouette."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY_DUSK)
    # faint stars
    for sx, sy in [(30, 14), (90, 26), (150, 10), (210, 22), (260, 12),
                   (330, 26), (400, 12), (470, 24), (520, 14)]:
        draw.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1],
                     fill=(240, 230, 200))
    # ground
    draw.rectangle([x0, y1 - 26, x1, y1], fill=(38, 30, 34))
    # schoolhouse: long block with a red roof
    hx0, hy0 = x0 + 46, y1 - 78
    hx1, hy1 = x0 + 330, y1 - 26
    draw.rectangle([hx0, hy0, hx1, hy1], fill=(214, 186, 138))
    draw.polygon([(hx0 - 8, hy0), (hx1 + 8, hy0),
                  (hx1 - 30, hy0 - 22), (hx0 + 30, hy0 - 22)],
                 fill=(140, 40, 32))
    for wx in range(hx0 + 18, hx1 - 18, 44):
        draw.rectangle([wx, hy0 + 16, wx + 24, hy0 + 36], fill=(70, 58, 40))
    # explosion above the roof
    burst(draw, x0 + 400, y0 + 52, 46, 20, (255, 176, 32))
    burst(draw, x0 + 400, y0 + 52, 30, 13, (255, 226, 120))
    burst(draw, x0 + 400, y0 + 52, 15, 7, (255, 244, 200))
    # smoke puffs
    for px, py, pr in [(360, 34, 9), (438, 30, 11), (452, 52, 8), (352, 56, 7)]:
        draw.ellipse([x0 + px - pr, y0 + py - pr, x0 + px + pr, y0 + py + pr],
                     fill=(120, 112, 108))


def draw_drone(draw, x, y, scale=1.0):
    """A tiny quad-rotor drone: body dot plus four rotor arms."""
    s = scale
    draw.ellipse([x - 3 * s, y - 2 * s, x + 3 * s, y + 2 * s], fill=(240, 240, 235))
    for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        draw.line([x, y, x + 9 * s * dx, y + 6 * s * dy],
                  fill=(200, 200, 190), width=1)
        draw.ellipse([x + 9 * s * dx - 3 * s, y + 6 * s * dy - 1 * s,
                      x + 9 * s * dx + 3 * s, y + 6 * s * dy + 1 * s],
                     fill=(255, 220, 120))


def draw_drone_sky(draw, box, fonts):
    """Hero 2 art: night sky, radar arcs and drones, one red flash."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY_NIGHT)
    # radar arcs bottom-left
    for r in (14, 26, 38):
        draw.arc([x0 + 8 - r, y1 - 6 - r, x0 + 8 + r, y1 - 6 + r],
                 start=270, end=360, fill=(90, 200, 120), width=2)
    for sx, sy in [(60, 12), (140, 20), (230, 10), (310, 18), (350, 8)]:
        draw.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1],
                     fill=(220, 225, 240))
    for dx, dy in [(120, 26), (210, 34), (280, 22), (330, 36)]:
        draw_drone(draw, x0 + dx, y0 + dy, scale=0.9)
    # intercepted drone flash, top right
    burst(draw, x1 - 26, y0 + 20, 13, 6, (230, 60, 50))
    draw.line([x0 + 40, y1 - 12, x1 - 30, y0 + 24], fill=(120, 130, 160), width=1)


def draw_vote_scene(draw, box, fonts):
    """Hero 3 art: ballot box, ballot paper and a small flag motif.

    Drawn relative to the box height so it works in a short strip.
    """
    x0, y0, x1, y1 = box
    h = y1 - y0
    draw.rectangle(box, fill=SKY_VOTE)
    # flag stripes on the left edge
    for i, col in enumerate([(200, 40, 40), (240, 240, 240), (40, 80, 160)]):
        draw.rectangle([x0 + 10 + i * 12, y0 + 6, x0 + 18 + i * 12, y0 + 22],
                       fill=col)
    # ballot box: occupies the lower two-thirds of the strip
    bx0, by0, bx1, by1 = x0 + 150, y0 + 10, x0 + 250, y1 - 3
    draw.rectangle([bx0, by0, bx1, by1], fill=(245, 240, 225))
    draw.rectangle([bx0, by0, bx1, by0 + 4], fill=(163, 22, 33))
    draw.rectangle([bx0 + 38, by0 + 1, bx1 - 38, by0 + 3], fill=(20, 18, 16))
    # small paper tab sticking up through the slot
    draw.rectangle([bx0 + 46, by0 - 4, bx1 - 46, by0], fill=(255, 255, 250))
    draw.text((bx0 + 46, by0 + 7), "VOTE", font=fonts["small_b"], fill=RED)
    # three small jets as chevrons, top right
    for jx, jy in [(290, 6), (315, 12), (340, 5)]:
        draw.polygon([(x0 + jx, y0 + jy), (x0 + jx + 14, y0 + jy + 4),
                      (x0 + jx, y0 + jy + 8)], fill=(210, 215, 225))


# ---------------------------------------------------------------------------
# Page data (verified 28 Nov 2026; see sources-2026-11-28.md)
# ---------------------------------------------------------------------------

UTC_STRIP = [
    ("OVERNIGHT", "Russia claims 1,246 Ukrainian drones downed"),
    ("MORNING", "Kunar blast kills 7 pupils in Asadabad"),
    ("MIDDAY", "Germany passes record \u20ac556bn budget"),
    ("AFTERNOON", "Brentford stun Man Utd 4\u20130; Forest edge Chelsea 3\u20132"),
    ("EVENING", "Taiwan votes as China sends 33 jets around island"),
    ("LATE", "Victoria conservatives end 12 years of Labor rule"),
]

HEROES = [
    {
        "num": 1, "tag": "BLAST", "region": "ASIA",
        "headline": "Blast beside Afghan school kills 7",
        "deck": ("Mine depot explodes beside a secondary school in "
                 "Asadabad, Kunar, as the school day begins; up to 99 hurt."),
        "scene": draw_school_scene,
    },
    {
        "num": 2, "tag": "DRONE WAR", "region": "EUROPE",
        "headline": "Russia claims 1,246 drones downed in a night",
        "deck": "Kyiv proposes a Black Sea ceasefire; Moscow has not replied.",
        "scene": draw_drone_sky,
    },
    {
        "num": 3, "tag": "VOTE", "region": "ASIA",
        "headline": "Taiwan votes as China circles",
        "deck": "33 jets and 8 warships; nuclear vote too.",
        "scene": draw_vote_scene,
    },
]

# (number, region, tile colour, tile glyph, headline, deck)
MEDIUM = [
    (4, "MIDDLE EAST", (138, 90, 29), "\u25b2",
     "Saudi stops Houthi missile aimed at Riyadh",
     "Third such weapon in 72 hours, coalition says."),
    (5, "MIDDLE EAST", (120, 70, 20), "\u271a",
     "Gaza strike kills 2 MSF staff at clinic",
     "MSF death toll in Gaza reaches 17."),
    (6, "OCEANIA", (15, 118, 110), "\u2605",
     "Victoria conservatives end 12 years of Labor rule",
     "Landslide win in the Australian state election."),
    (7, "EUROPE", (22, 101, 52), "\u2605",
     "Spain votes Sunday; final polls favour the right",
     "People\u2019s Party ahead of S\u00e1nchez\u2019s Socialists; Vox third."),
    (8, "EUROPE", (22, 101, 52), "\u20ac",
     "Germany passes record \u20ac556bn 2027 budget",
     "317\u2013260; new debt \u20ac210.4bn, 2nd-highest since WWII."),
    (9, "AFRICA", (127, 29, 29), "\u2715",
     "Kenya cult pastor guilty over 123 deaths",
     "Mackenzie told followers to fast until death in Shakahola."),
    (10, "AMERICAS", (30, 58, 95), "\u2715",
     "Peru air force helicopter crashes, 8 killed",
     "Went down in the VRAEM valley on a rescue mission."),
    (11, "EUROPE", (22, 101, 52), "\u25cf",
     "Italy reach Davis Cup final in Bologna",
     "Beat Czechia 2\u20131 to book a place in the final."),
    (12, "GLOBAL", (31, 41, 55), "\u25cf",
     "Football: Brentford 4\u20130 Man Utd, Real 1\u20132 Alav\u00e9s",
     "Forest 3\u20132 Chelsea; Inter 4\u20130 Genoa; Bayern held 0\u20130."),
    (13, "GLOBAL", (31, 41, 55), "$",
     "Markets rally as Brent slides to $90.84",
     "S&P +1.60%, Nasdaq +2.31%; gold $3,668.5, up 3.75%."),
]

BRIEFS = [
    (14, "EUROPE", "Kyiv without power, heating or water after Russian energy strikes."),
    (15, "EUROPE", "EU delays \u20ac45bn Ukraine aid decision to year-end; 3 states refuse."),
    (16, "EUROPE", "Russia rejects NATO-style security guarantees for Ukraine."),
    (17, "EUROPE", "Zelenskyy orders Kerch bridge destroyed; drone attack injures 16."),
    (18, "EUROPE", "Estonia closes its border with Russia, effective 1 December."),
    (19, "MIDDLE EAST", "Iran digs at underground site as nuclear inspections stay blocked."),
    (20, "MIDDLE EAST", "US blocks Iranian sanctions-enforcement ship; Tehran vows defiance."),
    (21, "MIDDLE EAST", "US base in Bahrain at minimal staffing after Tehran attack."),
    (22, "EUROPE", "France launches 4th Suffren-class nuclear submarine, De Grasse."),
    (23, "GLOBAL", "OpenAI claims 9 maths breakthroughs; full proof still awaited."),
    (24, "EUROPE", "Russian strike on Kyiv destroys official building; 1 killed, 5 hurt."),
    (25, "MIDDLE EAST", "Netanyahu ready to let Eisenkot become PM first under rotation."),
    (26, "AMERICAS", "El Ni\u00f1o-linked floods hit Peru and Ecuador."),
    (27, "EUROPE", "8 bodies found on migrant boat off the Canary Islands."),
    (28, "AMERICAS", "Haiti: Bukele hailed as hero, sends 2,500 troops to fight gangs."),
    (29, "AMERICAS", "Argentina: offer to halt Falklands oil drilling rejected."),
    (30, "AMERICAS", "Quebec keeps ban on religious symbols for public workers."),
    (31, "AMERICAS", "Puerto Rico: \u201cDay of National Outrage\u201d protests."),
    (32, "AMERICAS", "Trump unsure Putin will attend G20 summit in Florida."),
    (33, "ASIA", "Japan plans \u00a556.3tn defence spending over five years."),
    (34, "ASIA", "China calls latest US import tariff regime \u201cdisruptive\u201d."),
    (35, "ASIA", "Meituan returns to profit in Q3 as delivery war eases."),
    (36, "GLOBAL", "Adobe: Black Friday sales hit $13.1bn."),
]

NUMBERS = [
    ("1,246", "drones Russia claims downed overnight"),
    ("7", "pupils killed in the Kunar blast"),
    ("\u20ac556bn", "Germany\u2019s record 2027 budget"),
    ("$90.84", "Brent crude, down 3.98%"),
    ("$13.1bn", "Adobe Black Friday sales"),
    ("123", "Shakahola followers in the verdict"),
]

# Schematic continents, drawn inside a 620 x 112 box (own rough outlines).
CONTINENTS = [
    [(20, 30), (55, 14), (105, 18), (125, 34), (110, 52), (88, 46),
     (72, 60), (48, 56), (30, 44)],                       # North America
    [(92, 66), (120, 64), (138, 82), (122, 112), (102, 102),
     (90, 82)],                                            # South America
    [(282, 22), (325, 10), (355, 20), (345, 42), (318, 44),
     (298, 34)],                                            # Europe
    [(298, 52), (338, 46), (362, 66), (348, 100), (320, 106),
     (300, 82)],                                            # Africa
    [(362, 12), (465, 6), (555, 16), (598, 32), (575, 58), (515, 66),
     (465, 56), (415, 50), (378, 36)],                     # Asia
    [(515, 92), (560, 86), (578, 100), (542, 110), (516, 104)],  # Australia
]

# (number, place, map x, map y) inside the same 620 x 112 box.
MAP_PINS = [
    (1, "Asadabad", 468, 40),
    (2, "Kyiv", 350, 30),
    (3, "Taipei", 560, 52),
    (4, "Riyadh", 412, 60),
    (5, "Gaza City", 382, 56),
    (6, "Melbourne", 556, 100),
    (7, "Madrid", 298, 40),
    (8, "Berlin", 328, 16),
    (9, "Shakahola", 342, 90),
    (10, "VRAEM", 102, 86),
    (11, "Bologna", 320, 38),
    (12, "Moscow", 374, 18),
]


# ---------------------------------------------------------------------------
# Sections — each draws into the page and returns the y below it
# ---------------------------------------------------------------------------

def section_rule(draw, y):
    draw.line([(MARGIN, y), (PAGE_W - MARGIN, y)], fill=RULE, width=1)
    return y + 1


def section_head(draw, y, title, note=None):
    draw.text((MARGIN, y), title, font=FONTS["sans_b"], fill=RED)
    if note:
        nw = text_w(FONTS["small"], note)
        draw.text((PAGE_W - MARGIN - nw, y + 1), note,
                  font=FONTS["small"], fill=GREY)
    return y + 15


def draw_masthead(draw, y):
    draw.text((MARGIN, y - 4), "THE DAILY GLOBE",
              font=FONTS["masthead"], fill=INK)
    right = [
        ("SATURDAY", FONTS["sans_b"], RED),
        ("28 NOVEMBER 2026", FONTS["sans_b13"], INK),
        ("36 STORIES \u00b7 7 REGIONS \u00b7 ONE DAY", FONTS["small"], GREY),
    ]
    ry = y + 2
    for text, font, colour in right:
        tw = text_w(font, text)
        draw.text((PAGE_W - MARGIN - tw, ry), text, font=font, fill=colour)
        ry += 17 if font is FONTS["sans_b"] else 16
    y += 56
    draw.line([(MARGIN, y), (PAGE_W - MARGIN, y)], fill=INK, width=3)
    draw.line([(MARGIN, y + 5), (PAGE_W - MARGIN, y + 5)], fill=INK, width=1)
    y += 11
    tag = ("THE WORLD IN ONE PAGE \u2014 EVERY STORY BELOW HAPPENED OR WAS "
           "FIRST REPORTED ON THIS DAY")
    tw = text_w(FONTS["sans_b10"], tag)
    draw.text(((PAGE_W - tw) / 2, y), tag, font=FONTS["sans_b10"], fill=INK)
    return y + 15


def draw_utc_strip(draw, y):
    y = section_head(draw, y, "THE DAY IN UTC")
    col_w = CONTENT_W // 3
    row_h = 22
    for idx, (label, text) in enumerate(UTC_STRIP):
        col = idx % 3
        row = idx // 3
        cx = MARGIN + col * col_w
        cy = y + row * row_h
        head = label + "  "
        head_w = text_w(FONTS["sans_b10"], head)
        draw.text((cx, cy), head, font=FONTS["sans_b10"], fill=RED)
        lines = wrap_text(text, FONTS["sans10"], col_w - head_w - 6)
        ly = cy
        for ln in lines[:2]:
            draw.text((cx + head_w, ly), ln, font=FONTS["sans10"], fill=INK)
            ly += 11
    return y + 2 * row_h + 3


def draw_heroes(draw, y):
    left_w = 566
    right_w = CONTENT_W - left_w - 24
    right_x = MARGIN + left_w + 24

    # --- hero 1, left column ---
    h1 = HEROES[0]
    art_h = 100
    h1["scene"](draw, (MARGIN, y, MARGIN + left_w, y + art_h), FONTS)
    ty = y + art_h + 6
    draw.text((MARGIN, ty),
              "%d \u00b7 %s \u00b7 %s" % (h1["num"], h1["tag"], h1["region"]),
              font=FONTS["sans_b10"], fill=RED)
    ty += 14
    ty = draw_wrapped(draw, MARGIN, ty,
                      wrap_text(h1["headline"], FONTS["serif_b"], left_w),
                      FONTS["serif_b"], INK, 31)
    ty = draw_wrapped(draw, MARGIN, ty + 3,
                      wrap_text(h1["deck"], FONTS["sans"], left_w),
                      FONTS["sans"], INK, 14)
    left_bottom = ty

    # --- heroes 2 and 3, right column ---
    ry = y
    for hero in HEROES[1:]:
        art_h2 = 34
        hero["scene"](draw, (right_x, ry, right_x + right_w, ry + art_h2),
                      FONTS)
        ry += art_h2 + 5
        draw.text((right_x, ry),
                  "%d \u00b7 %s \u00b7 %s" % (hero["num"], hero["tag"],
                                              hero["region"]),
                  font=FONTS["sans_b10"], fill=RED)
        ry += 13
        ry = draw_wrapped(draw, right_x, ry,
                          wrap_text(hero["headline"], FONTS["serif_b19"],
                                    right_w),
                          FONTS["serif_b19"], INK, 22)
        ry = draw_wrapped(draw, right_x, ry + 2,
                          wrap_text(hero["deck"], FONTS["sans10"], right_w),
                          FONTS["sans10"], INK, 13)
        ry += 4
    return max(left_bottom, ry) + 2


def draw_medium_grid(draw, y):
    y = section_head(draw, y, "ALSO TODAY")
    col_w = CONTENT_W // 2
    row_h = 46
    for idx, (num, region, colour, glyph, headline, deck) in enumerate(MEDIUM):
        col = idx % 2
        row = idx // 2
        cx = MARGIN + col * col_w
        cy = y + row * row_h
        # coloured tile with a white glyph
        draw.rectangle([cx, cy, cx + 32, cy + 32], fill=colour)
        gw = text_w(FONTS["tile"], glyph)
        draw.text((cx + (32 - gw) / 2, cy + 7), glyph,
                  font=FONTS["tile"], fill=(255, 255, 255))
        tx = cx + 40
        tw = col_w - 40 - 10
        draw.text((tx, cy),
                  "%d \u00b7 %s" % (num, region),
                  font=FONTS["sans_b10"], fill=RED)
        hl = wrap_text(headline, FONTS["sans_b"], tw)
        hy = cy + 12
        for ln in hl[:2]:
            draw.text((tx, hy), ln, font=FONTS["sans_b"], fill=INK)
            hy += 12
        draw.text((tx, hy), deck, font=FONTS["sans10"], fill=GREY)
    return y + 5 * row_h + 2


def draw_world_map(draw, y):
    y = section_head(draw, y, "WHERE IT HAPPENED",
                     note="SCHEMATIC \u2014 NOT TO SCALE")
    map_w, map_h = 620, 106
    mx, my = MARGIN, y
    sy = map_h / 112.0  # continents/pins were sketched in a 112-tall box
    draw.rectangle([mx, my, mx + map_w, my + map_h],
                   fill=(238, 232, 214), outline=RULE)
    for poly in CONTINENTS:
        shifted = [(mx + px, my + py * sy) for px, py in poly]
        draw.polygon(shifted, fill=LAND, outline=LAND_EDGE)
    for num, _place, px, py in MAP_PINS:
        cx, cy = mx + px, my + py * sy
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8],
                     fill=RED, outline=(255, 255, 255), width=1)
        label = str(num)
        lw = text_w(FONTS["small_b"], label)
        draw.text((cx - lw / 2, cy - 5), label,
                  font=FONTS["small_b"], fill=(255, 255, 255))
    # key to the numbers, two columns to the right of the map
    kx = MARGIN + map_w + 18
    draw.text((kx, my), "KEY TO THE NUMBERS",
              font=FONTS["sans_b10"], fill=INK)
    key_col_w = (PAGE_W - MARGIN - kx) // 2
    for i, (num, place, _px, _py) in enumerate(MAP_PINS):
        col = i // 6
        row = i % 6
        ex = kx + col * key_col_w
        ey = my + 18 + row * 15
        draw.text((ex, ey), str(num), font=FONTS["sans_b10"], fill=RED)
        draw.text((ex + 20, ey), place, font=FONTS["sans10"], fill=INK)
    return my + map_h + 4


def draw_briefs(draw, y):
    y = section_head(draw, y, "THE REST OF THE DAY")
    col_w = CONTENT_W // 2
    line_h = 10.5
    left = BRIEFS[:12]
    right = BRIEFS[12:]
    for row in range(12):
        for col, item in ((0, left[row] if row < len(left) else None),
                          (1, right[row] if row < len(right) else None)):
            if item is None:
                continue
            num, region, text = item
            cx = MARGIN + col * col_w
            cy = y + row * line_h
            prefix = "%d. %s \u2014 " % (num, region)
            pw = text_w(FONTS["sans10b"], prefix)
            draw.text((cx, cy), prefix, font=FONTS["sans10b"], fill=INK)
            draw.text((cx + pw, cy), text, font=FONTS["sans10"], fill=INK)
    return y + 12 * line_h + 2


def draw_numbers(draw, y):
    y = section_head(draw, y, "THE DAY IN NUMBERS")
    cell_w = CONTENT_W // 6
    for i, (big, caption) in enumerate(NUMBERS):
        cx = MARGIN + i * cell_w
        draw.text((cx, y), big, font=FONTS["num_b"], fill=RED)
        cap = wrap_text(caption, FONTS["small"], cell_w - 12)
        draw_wrapped(draw, cx, y + 21, cap[:2], FONTS["small"], INK, 10)
    return y + 43


def draw_footer(draw, y):
    draw.line([(MARGIN, y), (PAGE_W - MARGIN, y)], fill=INK, width=2)
    y += 6
    line1 = ("DATE CHECK \u2014 Every story on this page happened, or was "
             "first reported, on Saturday 28 November 2026.")
    draw.text((MARGIN, y), line1, font=FONTS["sans_b10"], fill=INK)
    y += 13
    line2 = ("Drawn entirely by code for make.fun bounty news-image-20261128 "
             "\u00b7 $100 in USDC \u00b7 Sources verified 29 Nov 2026 "
             "\u00b7 THE DAILY GLOBE")
    draw.text((MARGIN, y), line2, font=FONTS["small"], fill=GREY)
    return y + 12


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

FONTS = None


def build_page():
    global FONTS
    FONTS = load_fonts()
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)

    y = 18
    y = draw_masthead(draw, y)
    y = section_rule(draw, y + 1)
    y = draw_utc_strip(draw, y + 3)
    y = section_rule(draw, y + 2)
    y = draw_heroes(draw, y + 4)
    y = section_rule(draw, y + 3)
    y = draw_medium_grid(draw, y + 3)
    y = section_rule(draw, y + 2)
    y = draw_world_map(draw, y + 3)
    y = section_rule(draw, y + 2)
    y = draw_briefs(draw, y + 3)
    y = section_rule(draw, y + 2)
    y = draw_numbers(draw, y + 3)
    y = draw_footer(draw, y + 3)
    print("page bottom y =", y, "(canvas", PAGE_H, ")")
    if y > PAGE_H - 6:
        print("WARNING: content runs past the bottom margin", file=sys.stderr)
    return page


def main():
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "entry.png")
    page = build_page()
    page.save(out_path, format="PNG", optimize=True)
    size = os.path.getsize(out_path)
    print("wrote", out_path, size, "bytes")
    if size > 1_048_576:
        print("ERROR: entry.png exceeds 1 MiB", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
