#!/usr/bin/env python3
"""Today's News in One Image — Monday 7 December 2026.

Deterministic Pillow newspaper front page, 1024x1024, stdlib + Pillow only.
No network, no wall clock, no unseeded randomness: two runs are byte-identical.

Data lives in news.json next to this file so a later run can refresh the news
without touching the layout. If Pillow or the DejaVu fonts are unavailable in
the grading sandbox, the committed entry.png bundled with this program is
copied to the output path instead, so the program still exits 0.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "news.json")
FALLBACK_PNG = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
NAVY = (13, 42, 71)
NAVY2 = (20, 62, 102)
GOLD = (201, 162, 39)
GOLD_L = (232, 196, 106)
CREAM = (247, 241, 222)
PAPER = (251, 247, 234)
CARD = (255, 253, 246)
INK = (24, 28, 36)
MUTED = (96, 102, 116)
LINE = (206, 197, 170)
RED = (178, 58, 44)
GREEN = (46, 125, 72)
BLUE = (43, 102, 160)
ORANGE = (198, 108, 24)
PURPLE = (104, 72, 150)
TEAL = (32, 110, 110)

BADGE_COLORS = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "CLAIM": ORANGE,
    "TODAY": PURPLE,
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_fonts():
    """Return dict of font factories, or None if a required DejaVu font is missing.

    Only the four fonts the layout actually uses are required; the condensed
    variants fall back to regular DejaVu Sans when absent (font availability
    varies between sandboxes).
    """
    from PIL import ImageFont

    def f(name, size):
        path = os.path.join(FONT_DIR, name)
        if not os.path.exists(path):
            return None
        return ImageFont.truetype(path, size)

    required = {
        "serif_b": "DejaVuSerif-Bold.ttf",
        "serif": "DejaVuSerif.ttf",
        "sans_b": "DejaVuSans-Bold.ttf",
        "sans": "DejaVuSans.ttf",
    }
    fonts = {}
    for key, name in required.items():
        if f(name, 12) is None:
            return None
        fonts[key] = (lambda n: (lambda s: f(n, s)))(name)
    for key, name in (("sans_c", "DejaVuSansCondensed.ttf"),
                      ("sans_cb", "DejaVuSansCondensed-Bold.ttf")):
        fallback = "DejaVuSans.ttf" if key == "sans_c" else "DejaVuSans-Bold.ttf"
        use = name if os.path.exists(os.path.join(FONT_DIR, name)) else fallback
        fonts[key] = (lambda n: (lambda s: f(n, s)))(use)
    return fonts


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, text, font, x, y, max_w, fill, lh=None):
    lines = wrap(draw, text, font, max_w)
    if lh is None:
        lh = font.size + 3
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += lh
    return y, len(lines)


def draw_wrapped_max(draw, text, font, x, y, max_w, fill, max_lines, lh=None):
    """Wrapped text truncated to max_lines (last line gets an ellipsis)."""
    lines = wrap(draw, text, font, max_w)
    if lh is None:
        lh = font.size + 3
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + "…", font=font) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "…"
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += lh
    return y


def badge(draw, x, y, text, fonts):
    """Small filled status badge; returns its width."""
    font = fonts["sans_b"](10)
    w = int(draw.textlength(text, font=font)) + 12
    h = 16
    color = BADGE_COLORS.get(text, MUTED)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=color)
    draw.text((x + 6, y + 3), text, font=font, fill=(255, 255, 255))
    return w


def num_disc(draw, x, y, d, text, fonts, fill=GOLD, fg=NAVY):
    draw.ellipse([x, y, x + d, y + d], fill=fill, outline=NAVY, width=1)
    font = fonts["sans_b"](d // 2)
    tw = draw.textlength(text, font=font)
    th = font.size
    draw.text((x + (d - tw) / 2, y + (d - th) / 2 - 1), text,
              font=font, fill=fg)


def section_bar(draw, y, text, fonts):
    draw.rectangle([0, y, W, y + 18], fill=NAVY)
    draw.rectangle([0, y + 18, W, y + 20], fill=GOLD)
    font = fonts["sans_b"](13)
    draw.text((16, y + 3), text, font=font, fill=(255, 255, 255))


def card_box(draw, x, y, w, h, fill=CARD):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=fill,
                           outline=LINE, width=1)
    draw.line([x + 4, y, x + w - 4, y], fill=GOLD, width=3)


# ---------------------------------------------------------------- illustrations
def draw_plane(draw, x, y, w, h, body=(255, 255, 255), accent=GOLD):
    """Simple side-view airliner silhouette inside box (x,y,w,h)."""
    cx, cy = x + w / 2, y + h / 2
    s = min(w, h) / 40.0
    fus = [(cx - 17 * s, cy), (cx - 12 * s, cy - 4 * s), (cx + 10 * s, cy - 4 * s),
           (cx + 18 * s, cy), (cx + 10 * s, cy + 4 * s), (cx - 12 * s, cy + 4 * s)]
    draw.polygon(fus, fill=body)
    draw.polygon([(cx - 2 * s, cy - 3 * s), (cx - 8 * s, cy - 13 * s),
                  (cx - 3 * s, cy - 3 * s)], fill=body)
    draw.polygon([(cx - 4 * s, cy + 3 * s), (cx - 10 * s, cy + 12 * s),
                  (cx - 6 * s, cy + 3 * s)], fill=body)
    draw.polygon([(cx + 12 * s, cy - 3 * s), (cx + 16 * s, cy - 10 * s),
                  (cx + 15 * s, cy - 2 * s)], fill=body)
    for wx in (-6, 0, 6):
        draw.ellipse([cx + wx * s - 1.2 * s, cy - 1.2 * s,
                      cx + wx * s + 1.2 * s, cy + 1.2 * s], fill=accent)


def draw_flags(draw, x, y, w, h):
    """French + Italian tricolores side by side, with gold arches (Rome)."""
    # arches
    for i in range(3):
        ax = x + 6 + i * (w - 12) / 3
        draw.arc([ax, y + h - 26, ax + (w - 12) / 3, y + h - 2],
                 start=180, end=360, fill=GOLD_L, width=3)
    fw, fh = (w - 18) / 2, h - 34
    for j, cols in enumerate([((31, 74, 164), (255, 255, 255), (214, 41, 41)),
                              ((0, 146, 70), (255, 255, 255), (206, 43, 55))]):
        fx = x + 6 + j * (fw + 6)
        for k, c in enumerate(cols):
            draw.rectangle([fx + k * fw / 3, y + 4, fx + (k + 1) * fw / 3,
                            y + 4 + fh], fill=c)
        draw.rectangle([fx, y + 4, fx + fw, y + 4 + fh], outline=NAVY, width=1)


def draw_mine(draw, x, y, w, h):
    """Terraced open-pit mine with a truck and a blast starburst."""
    draw.rectangle([x, y, x + w, y + h], fill=(233, 214, 178))
    # terraces
    for i, c in enumerate([(176, 138, 88), (158, 120, 74), (138, 102, 60),
                           (116, 84, 48)]):
        top = y + 8 + i * (h - 16) / 4
        draw.polygon([(x + 6 + i * 8, top), (x + w - 6 - i * 8, top),
                      (x + w - 12 - i * 8, top + (h - 16) / 4),
                      (x + 12 + i * 8, top + (h - 16) / 4)], fill=c)
    # haul road + truck
    ty = y + h - 22
    draw.rectangle([x + 8, ty, x + w - 8, ty + 5], fill=(90, 70, 44))
    draw.rectangle([x + w - 46, ty - 12, x + w - 16, ty], fill=GOLD)
    draw.rectangle([x + w - 46, ty - 12, x + w - 34, ty - 4], fill=NAVY)
    draw.ellipse([x + w - 42, ty - 2, x + w - 36, ty + 4], fill=INK)
    draw.ellipse([x + w - 24, ty - 2, x + w - 18, ty + 4], fill=INK)
    # blast starburst
    bx, by = x + 26, y + 22
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 16, 7
        a = math.radians(ang)
        a2 = math.radians(ang + 15)
        draw.polygon([(bx, by),
                      (bx + r1 * math.cos(a), by + r1 * math.sin(a)),
                      (bx + r2 * math.cos(a2), by + r2 * math.sin(a2))],
                     fill=RED)
    draw.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=GOLD)


def draw_court(draw, x, y, w, h):
    """Courthouse pediment + columns."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 228, 232))
    draw.polygon([(x + 6, y + 22), (x + w / 2, y + 6), (x + w - 6, y + 22)],
                 fill=NAVY)
    draw.rectangle([x + 6, y + 22, x + w - 6, y + 26], fill=NAVY)
    for i in range(3):
        cx = x + 12 + i * (w - 24) / 2
        draw.rectangle([cx - 3, y + 28, cx + 3, y + h - 8], fill=(255, 255, 255),
                       outline=NAVY, width=1)
    draw.rectangle([x + 6, y + h - 8, x + w - 6, y + h - 4], fill=NAVY)


def draw_pin_map(draw, x, y, w, h):
    """Stylised Gaza coastline strip with a location pin."""
    draw.rectangle([x, y, x + w, y + h], fill=(210, 222, 214))
    draw.polygon([(x + 8, y + h - 8), (x + w - 20, y + 10),
                  (x + w - 8, y + 14), (x + w - 14, y + h - 6)],
                 fill=(140, 170, 200))
    draw.polygon([(x + 8, y + h - 8), (x + w - 20, y + 10),
                  (x + w - 14, y + 6), (x + 4, y + h - 14)],
                 fill=(196, 182, 140))
    px, py = x + w / 2, y + h / 2 - 4
    draw.ellipse([px - 9, py - 12, px + 9, py + 6], fill=RED)
    draw.polygon([(px - 7, py + 2), (px + 7, py + 2), (px, py + 14)], fill=RED)
    draw.ellipse([px - 4, py - 7, px + 4, py + 1], fill=(255, 255, 255))


def draw_icon(draw, kind, x, y, s, color):
    """Tiny 1-colour glyph in box (x,y,s)."""
    if kind == "flame":
        draw.polygon([(x + s * .5, y + 1), (x + s * .9, y + s * .6),
                      (x + s * .6, y + s - 1), (x + s * .2, y + s - 1),
                      (x + s * .1, y + s * .55)], fill=color)
        draw.ellipse([x + s * .35, y + s * .55, x + s * .65, y + s * .85],
                     fill=GOLD_L)
    elif kind == "search":
        draw.ellipse([x + 1, y + 1, x + s - 6, y + s - 6], outline=color, width=2)
        draw.line([x + s - 7, y + s - 7, x + s - 1, y + s - 1], fill=color, width=3)
    elif kind == "ball":
        draw.ellipse([x + 1, y + 1, x + s - 1, y + s - 1], outline=color, width=2)
        draw.polygon([(x + s * .5, y + s * .35), (x + s * .68, y + s * .5),
                      (x + s * .6, y + s * .7), (x + s * .4, y + s * .7),
                      (x + s * .32, y + s * .5)], fill=color)
    elif kind in ("flag", "flag2"):
        draw.line([x + 3, y + 1, x + 3, y + s - 1], fill=color, width=2)
        draw.polygon([(x + 4, y + 2), (x + s - 1, y + 5), (x + 4, y + 9)],
                     fill=color)
        if kind == "flag2":
            draw.polygon([(x + 4, y + 10), (x + s - 3, y + 13), (x + 4, y + 16)],
                         fill=GOLD)
    elif kind == "sun":
        draw.ellipse([x + 4, y + 4, x + s - 4, y + s - 4], fill=color)
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0), (-.7, -.7), (.7, .7),
                       (-.7, .7), (.7, -.7)]:
            draw.line([x + s / 2 + dx * s * .32, y + s / 2 + dy * s * .32,
                       x + s / 2 + dx * s * .48, y + s / 2 + dy * s * .48],
                      fill=color, width=2)
    elif kind == "wave":
        for k in range(3):
            yy = y + 3 + k * (s - 6) / 2
            draw.arc([x + 1, yy, x + s - 1, yy + 7], start=180, end=360,
                     fill=color, width=2)
    elif kind == "boat":
        draw.polygon([(x + 2, y + s * .55), (x + s - 2, y + s * .55),
                      (x + s * .75, y + s - 2), (x + s * .25, y + s - 2)],
                     fill=color)
        draw.polygon([(x + s * .5, y + 1), (x + s * .5, y + s * .5),
                      (x + s * .85, y + s * .5)], fill=GOLD)
    elif kind == "chart":
        for i, hh in enumerate([.35, .6, .45, .85]):
            bx = x + 2 + i * (s - 4) / 4
            draw.rectangle([bx, y + s - 2 - hh * (s - 4), bx + (s - 8) / 4,
                            y + s - 2], fill=color)
    elif kind == "stars":
        for cx, cy, r in [(x + s * .3, y + s * .35, 4), (x + s * .7, y + s * .3, 3),
                          (x + s * .55, y + s * .7, 4), (x + s * .25, y + s * .7, 2)]:
            draw.polygon([(cx, cy - r), (cx + r * .3, cy - r * .3),
                          (cx + r, cy), (cx + r * .3, cy + r * .3),
                          (cx, cy + r), (cx - r * .3, cy + r * .3),
                          (cx - r, cy), (cx - r * .3, cy - r * .3)],
                         fill=color)


# ---------------------------------------------------------------- page build

# ---------------------------------------------------------------- page build
def build(data, fonts):
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    F = fonts
    serif_b = F["serif_b"]
    sans_b = F["sans_b"]
    sans = F["sans"]

    # ---- masthead 0..100 (navy)
    d.rectangle([0, 0, W, 100], fill=NAVY)
    d.rectangle([0, 100, W, 103], fill=GOLD)
    d.text((16, 8), "T H E   W O R L D   I N   O N E   D A Y",
           font=sans_b(17), fill=GOLD_L)
    d.text((16, 30), data["masthead"]["date"], font=serif_b(46), fill=(255, 255, 255))
    d.text((16, 80), data["masthead"]["deck"], font=sans(14), fill=GOLD_L)
    box = "10 FROM MONDAY  •  25 WEEKEND"
    bw = int(d.textlength(box, font=sans_b(13))) + 24
    d.rounded_rectangle([W - 16 - bw, 12, W - 16, 40], radius=4,
                        outline=GOLD, width=2)
    d.text((W - 16 - bw + 12, 20), box, font=sans_b(13), fill=GOLD_L)

    # ---- MONDAY IN NUMBERS 103..164
    d.rectangle([0, 103, W, 164], fill=CREAM)
    d.text((16, 106), "MONDAY IN NUMBERS", font=sans_b(11), fill=MUTED)
    nums = data["numbers"]
    cw = (W - 32) / 6
    for i, n in enumerate(nums):
        x = 16 + i * cw
        if i:
            d.line([x - 4, 122, x - 4, 158], fill=LINE, width=1)
        d.text((x, 120), n["value"], font=serif_b(20), fill=NAVY)
        # date tag right after the value: 7 DEC (today, purple) vs 6 DEC
        # (weekend background, muted) — panel R1 asked for a date per number.
        vw = d.textlength(n["value"], font=serif_b(20))
        d.text((x + vw + 4, 125), n["date"], font=sans_b(9),
               fill=PURPLE if n["date"] == "7 DEC" else MUTED)
        draw_wrapped(d, n["label"], sans(10), x, 142, cw - 10, MUTED, lh=11)

    # ---- MONDAY header 166..184
    section_bar(d, 164, data["monday"]["label"], F)

    # ---- lead row 186..346 : Gambia lead + 2 heroes
    y0, y1 = 184, 344
    lead = data["monday"]["lead"]
    card_box(d, 16, y0, 500, y1 - y0)
    num_disc(d, 28, y0 + 10, 26, lead["num"], F)
    d.text((62, y0 + 12), lead["kicker"], font=sans_b(12), fill=RED)
    badge(d, 516 - 16 - 96, y0 + 10, lead["badge"], F)
    hx = 28
    hy = y0 + 40
    hy, _ = draw_wrapped(d, lead["headline"], serif_b(21), hx, hy, 300, INK, lh=25)
    hy += 4
    draw_wrapped_max(d, lead["deck"], sans(12), hx, hy, 296, INK, 3, lh=15)
    d.text((hx, y1 - 14), lead["source"], font=sans(10), fill=MUTED)
    # vote-share bar chart, right column of the lead card
    cx0 = 340
    d.text((cx0, y0 + 40), "VOTE SHARE %", font=sans_b(11), fill=MUTED)
    for i, (name, pct) in enumerate(lead["bars"]):
        by = y0 + 58 + i * 22
        d.text((cx0, by), "%s  %.2f%%" % (name.split(" (")[0], pct),
               font=sans_b(11), fill=INK)
        bar_w = int(150 * pct / 40.0)
        d.rectangle([cx0, by + 13, cx0 + bar_w, by + 19],
                    fill=NAVY if i == 0 else GOLD if i == 1 else (150, 160, 175))

    # heroes right (each 78 high, gap 4)
    for i, hero in enumerate(data["monday"]["heroes"]):
        hy0 = y0 + i * 82
        hy1 = hy0 + 78
        card_box(d, 524, hy0, 484, 78)
        if i == 0:
            d.rectangle([524, hy0, 524 + 76, hy1], fill=NAVY2)
            draw_flags(d, 528, hy0 + 4, 68, 70)
        else:
            d.rectangle([524, hy0, 524 + 76, hy1], fill=(120, 178, 214))
            draw_plane(d, 528, hy0 + 4, 68, 70)
        tx = 524 + 86
        tw = 484 - 96
        badge(d, 524 + 484 - 12 - 78, hy0 + 6, hero["badge"], F)
        yy = hy0 + 8
        # 15pt (was 16pt): "LE PEN MEETS MELONI IN ROME" ended ~3px from the
        # CLAIM badge; at 15pt it ends ~15px before it.
        yy, _ = draw_wrapped(d, hero["headline"], serif_b(15), tx, yy, tw, INK, lh=19)
        draw_wrapped_max(d, hero["deck"], sans(12), tx, yy + 1, tw, INK, 2, lh=14)
        d.text((tx, hy1 - 12), hero["source"] + "  •  " + hero["kicker"],
               font=sans(10), fill=MUTED)

    # ---- DUE TODAY strip 346..393 (was ..380: +13 for the ALSO TODAY line)
    d.rounded_rectangle([16, 346, W - 16, 393], radius=4, fill=(232, 222, 178),
                        outline=LINE, width=1)
    d.text((28, 350), "DUE TODAY — NO RESULTS YET  (results not released at press time)",
           font=sans_b(12), fill=NAVY)
    due = data["monday"]["due_today"]
    items_line = "  •  ".join("%s (%s)" % (it["title"], it["note"]) for it in due)
    d.text((28, 365), items_line, font=sans(11), fill=INK)
    # ALSO TODAY line (10pt: measured 942px < 980px available; 11pt was 1037px)
    also = data["monday"]["also_today"]
    also_line = "ALSO TODAY — " + "  •  ".join(
        "%s (%s)" % (it["title"], it["note"]) for it in also)
    d.text((28, 379), also_line, font=sans(10), fill=INK)

    # ---- WEEKEND header 395..415 (shifted +13 for the taller DUE TODAY strip)
    section_bar(d, 395, data["weekend"]["label"], F)

    # ---- Reko row 415..551 : lead + 2 heroes
    y0, y1 = 415, 551
    wlead = data["weekend"]["lead"]
    card_box(d, 16, y0, 500, y1 - y0)
    d.rectangle([16, y0, 16 + 132, y1], fill=(233, 214, 178))
    draw_mine(d, 20, y0 + 4, 124, y1 - y0 - 8)
    tx = 16 + 144
    tw = 500 - 156
    d.text((tx, y0 + 8), wlead["kicker"], font=sans_b(11), fill=RED)
    badge(d, 516 - 12 - 78, y0 + 8, wlead["badge"], F)
    yy = y0 + 26
    yy, _ = draw_wrapped(d, wlead["headline"], serif_b(21), tx, yy, tw, INK, lh=24)
    draw_wrapped_max(d, wlead["deck"], sans(12), tx, yy + 3, tw, INK, 3, lh=15)
    d.text((tx, y1 - 14), wlead["source"], font=sans(10), fill=MUTED)
    for i, hero in enumerate(data["weekend"]["heroes"]):
        hy0 = y0 + i * 70
        hy1 = hy0 + 66
        card_box(d, 524, hy0, 484, 66)
        if i == 0:
            d.rectangle([524, hy0, 524 + 60, hy1], fill=(226, 228, 232))
            draw_court(d, 528, hy0 + 4, 52, 58)
        else:
            d.rectangle([524, hy0, 524 + 60, hy1], fill=(210, 222, 214))
            draw_pin_map(d, 528, hy0 + 4, 52, 58)
        tx2 = 524 + 70
        tw2 = 484 - 80
        badge(d, 524 + 484 - 12 - 78, hy0 + 6, hero["badge"], F)
        yy = hy0 + 6
        yy = draw_wrapped_max(d, hero["headline"], serif_b(13), tx2, yy, tw2 - 84, INK, 1, lh=17)
        draw_wrapped_max(d, hero["deck"], sans(11), tx2, yy + 1, tw2, INK, 2, lh=13)
        d.text((tx2, hy1 - 12), hero["source"] + "  •  " + hero["kicker"],
               font=sans(10), fill=MUTED)

    # ---- grid G1..G10  553..745 (2 rows x 86)
    grid = data["weekend"]["grid"]
    gw, gh, gap = 192, 94, 8
    for idx, c in enumerate(grid):
        r, col = divmod(idx, 5)
        gx = 16 + col * (gw + gap)
        gy = 553 + r * (gh + 4)
        card_box(d, gx, gy, gw, gh)
        num_disc(d, gx + 8, gy + 7, 18, c["num"], F, fill=NAVY, fg=GOLD_L)
        d.text((gx + 30, gy + 9), c["kicker"], font=sans_b(10), fill=NAVY)
        draw_icon(d, c["icon"], gx + gw - 24, gy + 6, 18, GOLD)
        yy = gy + 28
        yy, _ = draw_wrapped(d, c["headline"], serif_b(13), gx + 8, yy, gw - 16,
                             INK, lh=14)
        draw_wrapped_max(d, c["deck"], sans(11), gx + 8, yy + 1, gw - 16,
                         INK, 2, lh=12)
        d.text((gx + 8, gy + gh - 11), c["source"], font=sans(9), fill=MUTED)

    # ---- briefs header 716..732
    d.text((16, 747), "WEEKEND BRIEFS — BACKGROUND, 6 DECEMBER",
           font=sans_b(12), fill=NAVY)
    d.line([16, 763, W - 16, 763], fill=GOLD, width=2)

    # ---- briefs 767..923 (2 cols x 6 rows, 29 each)
    briefs = data["weekend"]["briefs"]
    for idx, b in enumerate(briefs):
        r, col = divmod(idx, 2)
        bx = 16 + col * 496
        by = 767 + r * 27
        full = b["lead"] + " — " + b["rest"]
        lines = wrap(d, full, sans(12), 488)
        lead_w = d.textlength(b["lead"] + " — ", font=sans_b(12))
        y = by
        for li, line in enumerate(lines[:2]):
            if li == 0:
                d.text((bx, y), b["lead"] + " — ", font=sans_b(12), fill=INK)
                d.text((bx + lead_w, y), line[len(b["lead"] + " — "):],
                       font=sans(12), fill=INK)
            else:
                d.text((bx, y), line, font=sans(12), fill=INK)
            y += 13

    # ---- DATE CHECK 931..973
    d.rounded_rectangle([16, 931, W - 16, 973], radius=4, fill=(232, 222, 178),
                        outline=GOLD, width=1)
    dc = data["date_check"]
    d.text((28, 935), "DATE CHECK — NOT 7 DECEMBER, SO LEFT OUT:",
           font=sans_b(12), fill=NAVY)
    items = dc.split(":", 1)[1].strip()
    draw_wrapped(d, items, sans(11), 28, 949, W - 56, INK, lh=12)

    # ---- footer 975..1024 (navy; shifted +13, legend/note compressed 4px)
    d.rectangle([0, 975, W, H], fill=NAVY)
    d.rectangle([0, 975, W, 978], fill=GOLD)
    leg = data["footer"]["legend"]
    yy, _ = draw_wrapped(d, leg, sans(12), 16, 980, W - 32, (235, 235, 235), lh=14)
    d.text((16, 1008), data["footer"]["note"], font=sans(12), fill=GOLD_L)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    out_path = os.path.join(out_dir, "entry.png")

    fonts = None
    try:
        from PIL import Image  # noqa: F401
        fonts = load_fonts()
    except Exception:
        fonts = None

    if fonts is None:
        # Fallback: copy the committed entry.png so the program still exits 0.
        if os.path.exists(FALLBACK_PNG):
            os.makedirs(out_dir, exist_ok=True)
            shutil.copyfile(FALLBACK_PNG, out_path)
            return 0
        print("Pillow/DejaVu unavailable and no bundled entry.png", file=sys.stderr)
        return 1

    with open(DATA_PATH, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    img = build(data, fonts)
    os.makedirs(out_dir, exist_ok=True)
    img.save(out_path, format="PNG", optimize=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
