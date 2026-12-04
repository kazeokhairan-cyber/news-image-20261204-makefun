#!/usr/bin/env python3
"""Build the 4 December 2026 world-news infographic (1024x1024 PNG).

Draws a newspaper-style one-page summary with PIL only. Deterministic:
same fonts, same text, same PNG encoder settings -> byte-identical output.
Run:  python3 build.py   (writes entry.png next to this file)
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (244, 239, 230)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
GOLD = (245, 176, 65)
RED = (185, 28, 28)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning lines that fit `width` pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, text, fnt, width, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.22)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rounded_rect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- icons
def icon_burst(d, x, y, s, color):
    # explosion starburst
    cx, cy = x + s // 2, y + s // 2
    pts = []
    import math
    for i in range(16):
        ang = i * math.pi / 8
        r = s // 2 if i % 2 == 0 else s // 4
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=color)
    d.ellipse([cx - s // 6, cy - s // 6, cx + s // 6, cy + s // 6], fill=WHITE)


def icon_bank(d, x, y, s, color):
    d.polygon([(x, y + s // 3), (x + s // 2, y), (x + s, y + s // 3)], fill=color)
    for i in range(3):
        bx = x + s // 8 + i * s // 3
        d.rectangle([bx, y + s // 2, bx + s // 9, y + s * 5 // 6], fill=color)
    d.rectangle([x, y + s * 5 // 6, x + s, y + s], fill=color)


def icon_ballot(d, x, y, s, color):
    d.rectangle([x, y + s // 4, x + s, y + s], fill=color)
    d.rectangle([x + s // 4, y + s // 4, x + s * 3 // 4, y + s // 2], fill=WHITE)
    d.line([(x + s // 5, y + s // 5), (x + s // 2, y - 2), (x + s * 4 // 5, y - 2)],
           fill=color, width=3)


def icon_stars(d, x, y, s, color):
    import math
    cx, cy = x + s // 2, y + s // 2
    for i in range(8):
        ang = i * math.pi / 4 - math.pi / 2
        px, py = cx + (s // 3) * math.cos(ang), cy + (s // 3) * math.sin(ang)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=color)


def icon_globe(d, x, y, s, color):
    d.ellipse([x, y, x + s, y + s], outline=color, width=3)
    d.ellipse([x + s // 4, y, x + s * 3 // 4, y + s], outline=color, width=2)
    d.line([(x, y + s // 2), (x + s, y + s // 2)], fill=color, width=2)


def icon_quake(d, x, y, s, color):
    pts = [(x, y + s // 5), (x + s // 4, y + s // 2), (x + s // 2, y + s // 4),
           (x + s * 3 // 4, y + s * 3 // 5), (x + s, y + s // 3)]
    d.line(pts, fill=color, width=4, joint="curve")
    d.line([(x, y + s * 4 // 5), (x + s, y + s * 4 // 5)], fill=color, width=3)


def draw_plane_scene(d, x, y, w, h):
    """Stylised homecoming: dusk sky, sun, plane, runway."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.ellipse([x + w - 78, y + 18, x + w - 18, y + 78], fill=GOLD)
    # clouds
    for cx, cy, cw in [(x + 20, y + 30, 90), (x + 150, y + 90, 70), (x + 60, y + 120, 60)]:
        d.ellipse([cx, cy, cx + cw, cy + 22], fill=(255, 255, 255))
    # plane (white silhouette, nose to the right)
    px, py = x + 30, y + h // 2 - 10
    d.ellipse([px, py, px + 190, py + 34], fill=WHITE)               # fuselage
    d.polygon([(px + 70, py + 26), (px + 120, py + 70), (px + 150, py + 70),
               (px + 130, py + 28)], fill=WHITE)                      # wing
    d.polygon([(px + 150, py + 6), (px + 185, py - 26), (px + 200, py - 26),
               (px + 185, py + 8)], fill=WHITE)                       # tail
    d.polygon([(px + 185, py + 4), (px + 215, py + 12), (px + 185, py + 22)],
              fill=WHITE)                                            # nose
    for wx in (px + 40, px + 80, px + 120):
        d.ellipse([wx, py + 10, wx + 10, py + 20], fill=NAVY)         # windows
    # runway
    d.rectangle([x, y + h - 26, x + w, y + h - 14], fill=(60, 70, 95))
    for i in range(6):
        rx = x + 12 + i * 48
        d.rectangle([rx, y + h - 22, rx + 26, y + h - 18], fill=GOLD)


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 16  # outer margin

    # --- masthead ------------------------------------------------------
    d.rectangle([m, m, W - m, m + 150], fill=NAVY)
    d.text((W // 2, m + 18), "THE WORLD IN ONE DAY",
           font=font(F_SANSB, 26), fill=GOLD, anchor="ma")
    d.text((W // 2, m + 48), "World News in One Picture",
           font=font(F_SERIF, 56), fill=WHITE, anchor="ma")
    d.text((W // 2, m + 112), "FRIDAY   4 DECEMBER 2026",
           font=font(F_SANSB, 36), fill=GOLD, anchor="ma")
    d.rectangle([m, m + 150, W - m, m + 156], fill=GOLD)

    # --- lead story: Venezuela -----------------------------------------
    ly, lh = m + 168, 224
    d.rectangle([m, ly, W - m, ly + lh], fill=CARD, outline=(200, 192, 175), width=1)
    d.rectangle([m, ly, m + 8, ly + lh], fill=RED)
    tx = m + 28
    d.text((tx, ly + 14), "LEAD STORY  —  VENEZUELA",
           font=font(F_SANSB, 22), fill=RED)
    y = draw_text_block(d, tx, ly + 44,
                        "González comes home after two years in exile",
                        font(F_SANSB, 40), 640)
    draw_text_block(d, tx, y + 6,
                    "González, 77, returns to Caracas after 27 months in "
                    "exile, greeted by Machado and crowds chanting "
                    "“elections now”.",
                    font(F_SANS, 22), 640)
    draw_plane_scene(d, W - m - 300, ly + 12, 288, lh - 24)

    # --- grid of six stories -------------------------------------------
    cards = [
        ("UKRAINE · WAR", "Kyiv mourns three days of strikes",
         "Kyiv marks a day of mourning for strike victims; Germany pledges "
         "more missiles.",
         (201, 42, 42), icon_burst),
        ("INDIA · ECONOMY", "India’s central bank lifts rates to 6%",
         "The Reserve Bank hikes its repo rate by 50 basis points, a second "
         "rise in a row.",
         (0, 110, 80), icon_bank),
        ("SERBIA · POLITICS", "Ruling party to boycott Serbia vote",
         "Vučić’s party pulls out of the 27 December vote, clearing the way "
         "for the Student List.",
         (150, 70, 20), icon_ballot),
        ("EUROPE · MIGRATION", "EU agrees smaller relocation pool",
         "States agree a pool of 30,000 relocations or €600m for 2027 — below "
         "the original plan.",
         (30, 90, 160), icon_stars),
        ("SUDAN · DIPLOMACY", "UAE quits the group on Sudan",
         "The UAE quits the Quad on Sudan’s war; the UN seeks $2.8bn for "
         "hunger relief.",
         (110, 60, 140), icon_globe),
        ("TURKEY · DISASTER", "5.5 quake shakes central Turkey",
         "A magnitude 5.5 earthquake strikes Çorum province, the disaster "
         "agency reports.",
         (160, 40, 40), icon_quake),
    ]
    gx, gy = m, ly + lh + 12
    cw = (W - 2 * m - 2 * 12) // 3
    ch = 232
    # overflow guard: every card body must fit 3 lines, headline 2 lines
    for tag, head, body, _accent, _icon in cards:
        assert len(wrap(d, head, font(F_SANSB, 25), cw - 32)) <= 2, tag
        assert len(wrap(d, body, font(F_SANS, 19), cw - 32)) <= 3, tag
    for i, (tag, head, body, accent, icon) in enumerate(cards):
        cx = gx + (i % 3) * (cw + 12)
        cy = gy + (i // 3) * (ch + 12)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD,
                    outline=(200, 192, 175), width=1)
        d.rectangle([cx, cy, cx + cw, cy + 6], fill=accent)
        icon(d, cx + 16, cy + 22, 30, accent)
        d.text((cx + 56, cy + 26), tag, font=font(F_SANSB, 19), fill=GREY)
        y = draw_text_block(d, cx + 16, cy + 62, head, font(F_SANSB, 25), cw - 32)
        draw_text_block(d, cx + 16, y + 8, body, font(F_SANS, 19), cw - 32)

    # --- also today ------------------------------------------------------
    ay = gy + 2 * ch + 12 + 12
    d.rectangle([m, ay, W - m, ay + 62], fill=NAVY)
    also = ("ALSO TODAY — Sara Duterte testifies at her trial · Oil slides as "
            "Brent falls to $92.94 · India passes women’s reservation bills · "
            "Gaia maps the Milky Way")
    assert len(wrap(d, also, font(F_SANSB, 19), W - 2 * m - 36)) <= 2
    draw_text_block(d, m + 18, ay + 9, also,
                    font(F_SANSB, 19), W - 2 * m - 36, fill=WHITE)
    d.text((W // 2, ay + 72),
           "All events reported on 4 December 2026  ·  Sources: BBC, Reuters, "
           "AFP, AP, Al Jazeera, ANI",
           font=font(F_SANS, 17), fill=GREY, anchor="ma")

    img.save("entry.png", format="PNG", optimize=False)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    build()
