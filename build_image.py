#!/usr/bin/env python3
"""news-image-20261205 — fresh PIL generator (written 5 Dec 2026, post-opening).

Sums up 5 December 2026 world news in one 1024x1024 PNG.
Locked layout: 1 hero + 3 medium + 16 grid + 7 ticker = 27 stories.
Deterministic: no randomness, no timestamps, fixed fonts (DejaVu Sans).
Run: python3 build_image.py  ->  writes entry.png next to this file.
"""
import hashlib
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 16
GUT = 8

INK = (18, 22, 30)
PAPER = (250, 248, 243)
CARD = (255, 255, 255)
LINE = (210, 205, 195)
MUTED = (96, 100, 110)
RED = (178, 34, 28)
DARK = (24, 30, 48)
GOLD = (201, 162, 39)
TEAL = (14, 110, 110)
NAVY = (16, 26, 54)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 34)
F_SUB = font("DejaVuSans.ttf", 15)
F_HERO_KICK = font("DejaVuSans-Bold.ttf", 13)
F_HERO_HEAD = font("DejaVuSans-Bold.ttf", 40)
F_HERO_DECK = font("DejaVuSans.ttf", 16)
F_HERO_SRC = font("DejaVuSans-Bold.ttf", 12)
F_MED_KICK = font("DejaVuSans-Bold.ttf", 11)
F_MED_HEAD = font("DejaVuSans-Bold.ttf", 19)
F_MED_DECK = font("DejaVuSans.ttf", 13)
F_MED_SRC = font("DejaVuSans-Bold.ttf", 10)
F_GRID_NUM = font("DejaVuSans-Bold.ttf", 11)
F_GRID_HEAD = font("DejaVuSans-Bold.ttf", 14)
F_GRID_DECK = font("DejaVuSans.ttf", 12)
F_GRID_SRC = font("DejaVuSans-Bold.ttf", 9)
F_TICK_HEAD = font("DejaVuSans-Bold.ttf", 12)
F_TICK = font("DejaVuSans.ttf", 13)
F_FOOT = font("DejaVuSans.ttf", 10)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap and trim to max_lines with an ellipsis on the last line."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " …", font=fnt) > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
        lines[-1] = lines[-1] + " …"
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
HERO = {
    "kicker": "INDONESIA",
    "head": "PAPUA RIOTS:\n62 DEAD",
    "deck": ("Death toll jumps to 62 — 39 in Wamena — as unrest spreads "
             "across Papua. 69 hurt, 11,000+ displaced."),
    "src": "AP · REUTERS · GUARDIAN",
}

MEDIUMS = [
    {
        "kicker": "RUSSIA",
        "head": "SAROV BLAST KILLS FIVE",
        "deck": ("Blast at Russia's secret nuclear centre kills five. "
                 "No radiation released."),
        "src": "WSJ · CNN · REUTERS",
        "scene": "blast",
    },
    {
        "kicker": "INDIA · ECONOMY",
        "head": "RBI HIKES TO 6%",
        "deck": ("Shock 50bp hike as inflation breaches 6%; "
                 "GDP forecast raised to 7.5%."),
        "src": "WSJ · REUTERS",
        "scene": "chart",
    },
    {
        "kicker": "PHILIPPINES",
        "head": "DUTERTE TAKES THE STAND",
        "deck": ("VP Sara Duterte testifies for the first time at her "
                 "Senate impeachment trial."),
        "src": "REUTERS · AP",
        "scene": "stand",
    },
]

GRID = [
    ("Kyiv mall strike kills 4",
     "Russian strike hits a Kyiv shopping centre.",
     "REUTERS · AP"),
    ("Germany tables EU budget lock-in",
     "Unlocks budget headroom for Ukraine aid past €100bn.",
     "WIRE REPORTS"),
    ("Gaza force aims for 500 troops",
     "US commander plans a 500-strong force in 60 days, from a Rafah base.",
     "WIRE REPORTS"),
    ("González returns to Venezuela",
     "Opposition candidate back after 27 months in Spanish exile.",
     "EL PAÍS · MERCOPRESS"),
    ("Yoon sentence cut to 23 years",
     "Court cuts ex-president Yoon's term in the drone case.",
     "WIRE REPORTS"),
    ("Myanmar marches against ICJ ruling",
     "Nationalists incl. monks protest the Rohingya genocide ruling.",
     "WIRE REPORTS"),
    ("UN seeks $2.8bn for Horn famine",
     "Appeal to avert famine across the Horn of Africa.",
     "UN"),
    ("WORLD CUP DRAW DONE",
     "USA draw Paraguay and Australia in Group D; 48 teams drawn.",
     "FIFA"),
    ("IDF strikes kill two Oct 7 commanders",
     "Two Hamas commanders behind the Oct 7 attack killed.",
     "WIRE REPORTS"),
    ("Israel hits six near Syria buffer",
     "Strikes in the Daraa countryside kill four.",
     "WIRE REPORTS"),
    ("King Charles hosts AI summit",
     "Tech titans unveil responsible-AI principles at Buckingham Palace.",
     "REUTERS · AP"),
    ("Congo fighting rages on",
     "War grinds on a year after the Trump-brokered peace deal.",
     "AP"),
    ("US Forces Japan bans late drinking",
     "Curfew for troops nationwide after incidents; from Mon 7 Dec.",
     "WIRE REPORTS"),
    ("UN Council opposes UAE chief pick",
     "Members oppose the UAE candidate for secretary-general. (REPORTED)",
     "WIRE REPORTS"),
    ("Gukesh draws Game 8",
     "World Chess Championship stays level vs Sindarov.",
     "WIRE REPORTS"),
    ("Swimming worlds: 23 records",
     "23 records fall in four days at the short-course worlds.",
     "AP"),
]

TICKER = [
    "Bolton gets six months over classified files.",
    "Sanoja signs $65m, 7-year Marlins deal.",
    "Gagan Narang elected Indian Olympic chief unopposed.",
    "Botswana cheetah births 4 cubs at Kuno, India.",
    "NZ fast-tracks $4.4bn Otago gold mine.",
    "Football Ferns beat Philippines 3-0.",
    "IMO delays shipping emissions fee decision again.",
]


# ---------------------------------------------------------------- scenes
def hero_scene(d, x0, y0, x1, y1):
    """Jayapura street at night: burning buildings, smoke, street."""
    d.rectangle([x0, y0, x1, y1], fill=(13, 17, 34))
    # stars
    for sx, sy, r in [(30, 18, 1), (90, 32, 1), (150, 14, 2), (210, 26, 1),
                      (260, 12, 1), (320, 30, 1), (380, 16, 1), (440, 28, 2),
                      (60, 48, 1), (180, 44, 1), (300, 46, 1), (410, 44, 1)]:
        d.ellipse([x0 + sx - r, y0 + sy - r, x0 + sx + r, y0 + sy + r],
                  fill=(220, 220, 235))
    # moon
    d.ellipse([x0 + 470, y0 + 14, x0 + 500, y0 + 44], fill=(235, 228, 190))
    # far skyline
    d.rectangle([x0, y0 + 118, x1, y0 + 150], fill=(24, 30, 58))
    for bx, bw, bh in [(10, 46, 34), (66, 30, 52), (106, 52, 40), (170, 34, 60),
                       (214, 44, 44), (268, 30, 56), (308, 50, 38), (368, 36, 62),
                       (414, 46, 42), (470, 40, 56)]:
        d.rectangle([x0 + bx, y0 + 150 - bh, x0 + bx + bw, y0 + 150],
                    fill=(30, 38, 72))
    # burning buildings (foreground)
    for bx, bw, bh in [(0, 120, 92), (140, 110, 78), (270, 130, 96), (420, 110, 84)]:
        d.rectangle([x0 + bx, y1 - bh - 26, x0 + bx + bw, y1 - 26],
                    fill=(38, 26, 30))
        # lit windows
        for wx in range(bx + 10, bx + bw - 12, 22):
            for wy in range(y1 - bh - 14, y1 - 40, 24):
                d.rectangle([x0 + wx, wy, x0 + wx + 10, wy + 12],
                            fill=(255, 176, 66))
    # flames
    flame = [(255, 96, 0), (255, 140, 20), (255, 190, 60), (255, 220, 120)]
    for fx, fh, fw in [(30, 66, 54), (170, 54, 46), (300, 72, 58), (440, 58, 48)]:
        for i, c in enumerate(flame):
            inset = i * 5
            d.polygon([(x0 + fx + inset, y1 - 26),
                       (x0 + fx + fw // 2, y1 - 26 - fh + i * 12),
                       (x0 + fx + fw - inset, y1 - 26)],
                      fill=c)
    # smoke
    for cx, cy, r in [(70, 70, 16), (100, 52, 20), (200, 62, 18),
                      (330, 56, 20), (360, 74, 14), (460, 60, 18)]:
        d.ellipse([x0 + cx - r, y0 + cy - r, x0 + cx + r, y0 + cy + r],
                  fill=(70, 70, 86))
    # street
    d.rectangle([x0, y1 - 26, x1, y1], fill=(20, 20, 26))
    d.rectangle([x0, y1 - 14, x1, y1 - 11], fill=(200, 170, 60))


def mini_scene(d, kind, x0, y0, x1, y1):
    """Small scene strip at the top of a medium card."""
    if kind == "blast":
        d.rectangle([x0, y0, x1, y1], fill=(26, 20, 26))
        d.polygon([(x0 + 40, y1), (x0 + 120, y0 + 6), (x0 + 200, y1)], fill=(255, 140, 20))
        d.polygon([(x0 + 80, y1), (x0 + 150, y0 + 16), (x0 + 220, y1)], fill=(255, 200, 80))
        d.ellipse([x0 + 130, y0 + 8, x0 + 170, y0 + 48], fill=(255, 230, 150))
        d.rectangle([x0, y1 - 10, x1, y1], fill=(40, 30, 34))
    elif kind == "chart":
        d.rectangle([x0, y0, x1, y1], fill=(16, 40, 44))
        d.line([(x0 + 16, y1 - 14), (x0 + 70, y1 - 30), (x0 + 120, y1 - 24),
                (x0 + 175, y1 - 44), (x0 + 230, y1 - 20), (x0 + 290, y1 - 52)],
               fill=(255, 200, 60), width=4)
        for px, py in [(70, y1 - 30), (120, y1 - 24), (175, y1 - 44),
                       (230, y1 - 20), (290, y1 - 52)]:
            d.ellipse([x0 + px - 4, py - 4, x0 + px + 4, py + 4], fill=(255, 255, 255))
        d.text((x0 + 16, y0 + 6), "6.00%", font=F_MED_SRC, fill=(255, 200, 60))
    else:  # stand
        d.rectangle([x0, y0, x1, y1], fill=(30, 34, 58))
        d.rectangle([x0 + 120, y0 + 14, x0 + 200, y0 + 34], fill=(201, 162, 39))
        d.rectangle([x0 + 132, y0 + 34, x0 + 188, y1 - 8], fill=(90, 70, 40))
        d.ellipse([x0 + 148, y0 + 2, x0 + 172, y0 + 26], fill=(232, 190, 150))
        d.line([(x0 + 16, y1 - 8), (x0 + 300, y1 - 8)], fill=(255, 255, 255), width=2)


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- header
    d.rectangle([0, 0, W, 78], fill=DARK)
    d.text((MARGIN, 12), "THE WORLD ON 5 DECEMBER 2026",
           font=F_TITLE, fill=(255, 255, 255))
    d.text((MARGIN, 52), "27 stories · one page · times UTC · drawings made in code",
           font=F_SUB, fill=(200, 205, 220))
    badge = "27 STORIES"
    bw = d.textlength(badge, font=F_HERO_SRC) + 20
    d.rounded_rectangle([W - MARGIN - bw, 14, W - MARGIN, 40],
                        radius=12, fill=GOLD)
    d.text((W - MARGIN - bw + 10, 20), badge, font=F_HERO_SRC, fill=(20, 20, 20))

    # ---- hero  y 86..296
    hy0, hy1 = 86, 296
    hx0, hx1 = MARGIN, W - MARGIN
    d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=6, fill=CARD,
                        outline=LINE, width=1)
    scene_w = 530
    hero_scene(d, hx0 + 1, hy0 + 1, hx0 + scene_w, hy1 - 1)
    tx = hx0 + scene_w + 18
    tw = hx1 - tx - 14
    y = hy0 + 12
    d.text((tx, y), HERO["kicker"], font=F_HERO_KICK, fill=RED)
    y += 20
    for ln in HERO["head"].split("\n"):
        d.text((tx, y), ln, font=F_HERO_HEAD, fill=INK)
        y += 46
    deck = fit_lines(d, HERO["deck"], F_HERO_DECK, tw, 2)
    y = draw_lines(d, deck, tx, y + 4, F_HERO_DECK, (52, 56, 66), 21)
    d.text((tx, hy1 - 26), HERO["src"], font=F_HERO_SRC, fill=MUTED)

    # ---- mediums  y 304..448
    my0, my1 = 304, 448
    mw = (W - 2 * MARGIN - 2 * GUT) // 3
    for i, m in enumerate(MEDIUMS):
        x0 = MARGIN + i * (mw + GUT)
        x1 = x0 + mw
        d.rounded_rectangle([x0, my0, x1, my1], radius=6, fill=CARD,
                            outline=LINE, width=1)
        mini_scene(d, m["scene"], x0 + 1, my0 + 1, x1 - 1, my0 + 45)
        cx = x0 + 12
        cw = x1 - x0 - 24
        y = my0 + 53
        d.text((cx, y), m["kicker"], font=F_MED_KICK, fill=TEAL)
        y += 16
        head = fit_lines(d, m["head"], F_MED_HEAD, cw, 1)
        y = draw_lines(d, head, cx, y, F_MED_HEAD, INK, 22)
        deck = fit_lines(d, m["deck"], F_MED_DECK, cw, 2)
        y = draw_lines(d, deck, cx, y + 2, F_MED_DECK, (52, 56, 66), 16)
        d.text((cx, my1 - 18), m["src"], font=F_MED_SRC, fill=MUTED)

    # ---- grid  4x4, y 456..868
    gy0, gy1 = 456, 868
    gw = (W - 2 * MARGIN - 3 * GUT) // 4
    gh = (gy1 - gy0 - 3 * GUT) // 4
    for i, (head, deck, src) in enumerate(GRID):
        r, c = divmod(i, 4)
        x0 = MARGIN + c * (gw + GUT)
        y0 = gy0 + r * (gh + GUT)
        x1, y1 = x0 + gw, y0 + gh
        d.rounded_rectangle([x0, y0, x1, y1], radius=5, fill=CARD,
                            outline=LINE, width=1)
        cx = x0 + 10
        cw = x1 - x0 - 20
        num = "%02d" % (i + 5)
        d.text((cx, y0 + 8), num, font=F_GRID_NUM, fill=RED)
        d.text((cx + 26, y0 + 8), src, font=F_GRID_SRC, fill=MUTED)
        y = y0 + 26
        head_lines = fit_lines(d, head, F_GRID_HEAD, cw, 2)
        y = draw_lines(d, head_lines, cx, y, F_GRID_HEAD, INK, 17)
        deck_lines = fit_lines(d, deck, F_GRID_DECK, cw, 2)
        draw_lines(d, deck_lines, cx, y + 2, F_GRID_DECK, (52, 56, 66), 15)

    # ---- ticker  y 876..1008
    ty0, ty1 = 876, 1008
    d.rounded_rectangle([MARGIN, ty0, W - MARGIN, ty1], radius=6, fill=DARK)
    d.text((MARGIN + 12, ty0 + 8), "ALSO TODAY", font=F_TICK_HEAD, fill=GOLD)
    col_w = (W - 2 * MARGIN - 24 - 24) // 2
    left_x = MARGIN + 12
    right_x = MARGIN + 12 + col_w + 24
    # left column: items 1-4, right column: items 5-7
    y = ty0 + 30
    for j, item in enumerate(TICKER[:4]):
        d.text((left_x, y), "•  " + item, font=F_TICK, fill=(235, 238, 245))
        y += 21
    y = ty0 + 30
    for item in TICKER[4:]:
        d.text((right_x, y), "•  " + item, font=F_TICK, fill=(235, 238, 245))
        y += 21

    # ---- footer
    d.text((MARGIN, 1012),
           "Sources: AP, Reuters, AFP, WSJ, CNN, Guardian, FIFA, UN · "
           "Stories first reported 4–5 Dec 2026 · Drawings made in code",
           font=F_FOOT, fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()
    size = os.path.getsize(out)
    print("wrote %s  %d bytes  sha256=%s" % (out, size, sha))
    return sha


if __name__ == "__main__":
    build()
