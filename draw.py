#!/usr/bin/env python3
"""Render the 4 December 2026 world-news poster (1024x1024 PNG).

Written from scratch in this build session for news-image-20261204.
Facts come from NEWS-RESEARCH-20261204.md. Pillow is needed only here;
the shipped main.py is pure stdlib and just copies the rendered entry.png.
Deterministic: no randomness, no clock reads, fixed layout.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))

PAPER = (247, 242, 232)
CARD = (255, 253, 247)
INK = (20, 24, 31)
INK_SOFT = (74, 80, 92)
RED = (178, 39, 30)
BLUE = (29, 78, 137)
GOLD = (176, 124, 24)
GREEN = (31, 111, 72)
LINE = (196, 186, 168)
BAND = (232, 224, 205)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_line(d, text, fnt, max_w):
    """Truncate text with an ellipsis so it fits max_w on one line."""
    if d.textlength(text, font=fnt) <= max_w:
        return text
    while text and d.textlength(text + "…", font=fnt) > max_w:
        text = text.rsplit(" ", 1)[0] if " " in text else text[:-1]
    return text + "…"


def para(d, xy, text, fnt, color, max_w, leading):
    """Draw wrapped paragraph; return y just below last line."""
    x, y = xy
    for ln in wrap(d, text, fnt, max_w):
        d.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def rule(d, x0, y, x1, color=INK, width=2):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


def draw_train(d, x, y, w, h, color):
    """Simple armoured-train pictogram inside box (x, y, w, h)."""
    d.rectangle([x, y + h * 0.25, x + w, y + h * 0.62], fill=color)
    for i in range(5):
        wx = x + w * (0.08 + i * 0.18)
        d.rectangle([wx, y + h * 0.33, wx + w * 0.10, y + h * 0.52],
                    fill=PAPER)
    d.rectangle([x + w * 0.02, y + h * 0.62, x + w * 0.98, y + h * 0.70],
                fill=color)
    for i in range(4):
        cx = x + w * (0.15 + i * 0.23)
        d.ellipse([cx - 7, y + h * 0.72, cx + 7, y + h * 0.86], fill=INK)
    d.line([(x, y + h * 0.92), (x + w, y + h * 0.92)], fill=INK, width=3)


def draw_parliament(d, x, y, w, h, color):
    """Simple parliament-dome pictogram inside box (x, y, w, h)."""
    d.polygon([(x + w * 0.5, y + h * 0.05), (x + w * 0.08, y + h * 0.42),
               (x + w * 0.92, y + h * 0.42)], fill=color)
    d.rectangle([x + w * 0.06, y + h * 0.42, x + w * 0.94, y + h * 0.50],
                fill=color)
    for i in range(6):
        cx = x + w * (0.10 + i * 0.16)
        d.rectangle([cx, y + h * 0.52, cx + w * 0.07, y + h * 0.86],
                    fill=color)
    d.rectangle([x + w * 0.04, y + h * 0.86, x + w * 0.96, y + h * 0.94],
                fill=color)


def draw_quake(d, x, y, w, h, color):
    """Seismic zigzag over waves, inside box (x, y, w, h)."""
    pts = []
    n = 9
    for i in range(n + 1):
        px = x + w * i / n
        py = y + h * (0.30 if i % 2 == 0 else 0.62)
        pts.append((px, py))
    d.line(pts, fill=color, width=4, joint="curve")
    for k in range(3):
        yy = y + h * (0.72 + k * 0.09)
        d.arc([x, yy - 8, x + w, yy + 26], start=200, end=340,
              fill=BLUE, width=3)


HEROES = [
    {
        "kicker": "ASIA  •  SUMMIT",
        "color": RED,
        "head": "Kim Jong Un arrives in Beijing by armoured train",
        "body": ("North Korea's leader begins his first state visit to "
                 "China, for a summit with President Xi Jinping."),
        "icon": "train",
    },
    {
        "kicker": "INDIA  •  PARLIAMENT",
        "color": BLUE,
        "head": "India passes women's reservation and delimitation bills",
        "body": ("Rajya Sabha clears the Constitution (132nd Amendment) "
                 "Bill 177–65; elected MPs set to rise from 543 to "
                 "about 850."),
        "icon": "parliament",
    },
    {
        "kicker": "ALASKA  •  TSUNAMI WARNING",
        "color": GOLD,
        "head": "Magnitude 7.5 quake off the Aleutians",
        "body": ("A magnitude 7.5 earthquake strikes near Alaska's "
                 "Aleutian Islands and a tsunami warning is issued "
                 "for the island chain."),
        "icon": "quake",
    },
]

# (kicker, colour, headline, body) — 24 cards, 4 columns x 6 rows.
CARDS = [
    ("SUDAN", RED, "UAE quits the Sudan Quad",
     "Abu Dhabi quits the Sudan group."),
    ("AFRICA", GOLD, "UN seeks $2.8bn for Horn of Africa",
     "Guterres appeals over famine risk."),
    ("TURKEY", RED, "Magnitude 5.5 quake in Corum",
     "Central Turkey shaken by tremor."),
    ("CHESS", BLUE, "Gukesh draws game 7 in Geneva",
     "Draw in Geneva with Sindarov."),
    ("USA", INK, "Fort Hood execution cleared",
     "Execution set for Saturday."),
    ("NATO", BLUE, "Rubio warns of war spillover",
     "Warns the Ukraine war could widen."),
    ("MYANMAR", RED, "Bus crash kills at least 24",
     "School bus plunges into a ravine."),
    ("MIGRATION", GOLD, "Boat capsizes off Mauritania",
     "Boat goes down off Mauritania."),
    ("MEXICO", RED, "Magnitude 6.8 rattles Mexico",
     "Quake felt in Mexico City."),
    ("WEST BANK", RED, "Settlers set fire to churches",
     "Churches torched in West Bank."),
    ("GAZA", BLUE, "Limited stabilisation force approved",
     "International force approved."),
    ("LEBANON", GOLD, "UN: likely war crimes in Lebanon",
     "UN report cites likely war crimes."),
    ("NEPAL", RED, "Flood toll now 5,366 dead",
     "3,915 missing declared dead."),
    ("RUSSIA • 3 DES", INK_SOFT, "Envoys summoned over fake call",
     "Moscow summons French, UK envoys."),
    ("SPACE", BLUE, "SpaceX flies twice on Friday",
     "Falcon 9 flies from both coasts."),
    ("SPORT", GREEN, "Addo-Carr joins Wests Tigers",
     "Winger signs two-year Tigers deal."),
    ("TECH", BLUE, "Nvidia chief grilled in Senate",
     "Huang grilled by US senators."),
    ("CLIMATE", GREEN, "Strongest El Nino on record",
     "Strongest El Nino peaks Dec–Jan."),
    ("NORWAY", INK, "Nobel Peace chief to be axed",
     "Ruling party axes prize chief."),
    ("ASIA", GOLD, "ADB approves $350m for Bangladesh",
     "$350m for Bangladesh schools."),
    ("EUROPE", BLUE, "Sweden stands by India partnership",
     "Backs continued India partnership."),
    ("NEPAL", GREEN, "Kathmandu Valley Vision 2040",
     "Plan for a cleaner, safer valley."),
    ("STREAMING", INK, "Netflix's first Pakistani series",
     "Global premiere — barred in India."),
    ("DIARY", INK_SOFT, "Friday diary: EU, Mercosur, Beirut",
     "EU, Mercosur, Beirut on the diary."),
]

STATS = [
    ("7.5", "Alaska"),
    ("177–65", "Delhi"),
    ("5,366", "Nepal"),
    ("$2.8bn", "UN appeal"),
    ("24", "Myanmar"),
    ("~850", "India MPs"),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28  # side margin

    # ---- Masthead -----------------------------------------------------
    y = 22
    d.text((mx, y), "THE DAILY ORBIT", font=font(SERIF, 62), fill=INK)
    y += 76
    rule(d, mx, y, W - mx, INK, 3)
    y += 10
    d.text((mx, y), "FRIDAY  •  4 DECEMBER 2026",
           font=font(SANS_B, 21), fill=RED)
    d.text((W - mx - d.textlength("WORLD NEWS IN ONE IMAGE",
                                  font=font(SANS_B, 21)), y),
           "WORLD NEWS IN ONE IMAGE", font=font(SANS_B, 21), fill=INK)
    y += 32
    rule(d, mx, y, W - mx, INK, 1)

    # ---- Hero row ------------------------------------------------------
    y += 14
    hero_h = 264
    col_w = (W - 2 * mx - 2 * 14) // 3
    icons = {"train": draw_train, "parliament": draw_parliament,
             "quake": draw_quake}
    for i, hero in enumerate(HEROES):
        x0 = mx + i * (col_w + 14)
        d.rectangle([x0, y, x0 + col_w, y + hero_h], fill=CARD,
                    outline=LINE, width=1)
        # pictogram band
        d.rectangle([x0 + 1, y + 1, x0 + col_w - 1, y + 96], fill=BAND)
        icons[hero["icon"]](d, x0 + 18, y + 10, col_w - 36, 76,
                            hero["color"])
        ty = y + 108
        d.text((x0 + 14, ty), hero["kicker"], font=font(SANS_B, 13),
               fill=hero["color"])
        ty += 22
        ty = para(d, (x0 + 14, ty), hero["head"], font(SANS_B, 22),
                  INK, col_w - 28, 25)
        ty += 4
        para(d, (x0 + 14, ty), hero["body"], font(SANS, 13), INK_SOFT,
             col_w - 28, 17)
    y += hero_h + 14

    # ---- Stats strip ----------------------------------------------------
    strip_h = 44
    d.rectangle([mx, y, W - mx, y + strip_h], fill=INK)
    seg = (W - 2 * mx) // len(STATS)
    for i, (num, label) in enumerate(STATS):
        cx = mx + i * seg + seg // 2
        txt = f"{num}  {label}"
        tw = d.textlength(txt, font=font(SANS_B, 15))
        d.text((cx - tw / 2, y + 13), txt, font=font(SANS_B, 13),
               fill=(247, 242, 232))
        if i:
            d.line([(mx + i * seg, y + 8), (mx + i * seg, y + strip_h - 8)],
                   fill=(120, 120, 120), width=1)
    y += strip_h + 12

    # ---- Cards grid: 4 cols x 6 rows ------------------------------------
    cols, rows = 4, 6
    gap = 10
    cw = (W - 2 * mx - (cols - 1) * gap) // cols
    ch = 68
    for r in range(rows):
        for c in range(cols):
            kicker, color, head, body = CARDS[r * cols + c]
            x0 = mx + c * (cw + gap)
            y0 = y + r * (ch + 8)
            d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=CARD,
                        outline=LINE, width=1)
            d.rectangle([x0, y0, x0 + 5, y0 + ch], fill=color)
            tx = x0 + 13
            d.text((tx, y0 + 6), kicker, font=font(SANS_B, 11),
                   fill=color)
            hy = para(d, (tx, y0 + 22), head, font(SANS_B, 13), INK,
                      cw - 20, 16)
            d.text((tx, hy + 1),
                   fit_line(d, body, font(SANS, 11), cw - 20),
                   font=font(SANS, 11), fill=INK_SOFT)
    y += rows * (ch + 8) - 8 + 12

    # ---- Date check + footer --------------------------------------------
    box_h = 48
    d.rectangle([mx, y, W - mx, y + box_h], fill=BAND, outline=LINE)
    d.text((mx + 12, y + 7), "DATE CHECK — built early Friday morning, "
           "07:30 WIB (00:30 UTC).",
           font=font(SANS_B, 13), fill=INK)
    para(d, (mx + 12, y + 25),
         "Every story above was reported on 4 December 2026, except the "
         "one card tagged 3 DES, which is 3 December context.",
         font(SANS, 12), INK_SOFT, W - 2 * mx - 24, 15)
    y += box_h + 10
    d.text((mx, y), "THE DAILY ORBIT — one image, one day's world news.",
           font=font(SERIF_R, 13), fill=INK_SOFT)
    d.text((W - mx - d.textlength("make.fun · news-image-20261204",
                                  font=font(SANS, 12)), y),
           "make.fun · news-image-20261204", font=font(SANS, 12),
           fill=INK_SOFT)

    assert y + 16 <= H, f"layout overflow: y={y}"
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes", img.size)


if __name__ == "__main__":
    main()
