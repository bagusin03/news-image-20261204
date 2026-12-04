#!/usr/bin/env python3
"""news-image-20261204 — "The World in One Day".

Draws a one-page newspaper front page summing up Friday 4 December
2026 world news, using only the Python 3.13 standard library.

The image is drawn entirely in code: a 5x7 bitmap font (capitals only,
newspaper-headline style), flat vector icons, and a hand-rolled PNG
encoder (zlib + struct). No network, no randomness, no clock: two runs
write byte-identical files.

Stories (all happened / first reported on Friday 4 December 2026,
verified against news reports — see RESEARCH.md):
  0. Kyiv holds a day of mourning after a Russian strike hits a
     shopping mall (third straight day of attacks on the capital).
  1. Kim Jong Un returns home after his first state visit to China.
  2. India's Parliament passes the women's-reservation and
     delimitation bills.
  3. Nepal's August-flood death toll reaches 5,366 as 3,915 missing
     people are declared dead.
  4. The UN appeals for $2.8bn against hunger in the Horn of Africa.
  5. The UN says the strongest El Nino on record is set to peak in
     December-January.
  6. D Gukesh draws game 7 of the World Chess Championship in Geneva.

Usage:  MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes <output dir>/entry.png (1024x1024, PNG, < 1 MiB).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # warm newsprint cream
INK = (20, 33, 61)        # deep navy ink
RED = (193, 39, 45)       # masthead red
CARD = (255, 255, 255)    # story card white
CARD_LINE = (216, 210, 196)
MUTED = (92, 96, 110)     # grey-blue for sub-labels
GOLD = (217, 164, 65)

ACCENTS = [
    (14, 124, 123),   # teal    — Kim / China
    (46, 95, 163),    # blue    — India
    (217, 108, 46),   # orange  — Nepal floods
    (62, 122, 58),    # green   — UN hunger appeal
    (193, 39, 45),    # red     — El Nino
    (107, 78, 158),   # purple  — chess
]

# ------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, written as strings of '1'/'0'.
# Capitals, digits and the punctuation this page needs.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (6 units per glyph)."""
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap into lines no wider than max_width pixels."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        """Bresenham line with square thickness t."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        half = t // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        """Filled circle (midpoint, scanline fill)."""
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - half, cy + dy, half * 2 + 1, 1, color)

    def ring(self, cx, cy, r, color, t=3):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            inner = int(((r - t) * (r - t) - dy * dy) ** 0.5) \
                if abs(dy) < r - t else 0
            self.fill_rect(cx - half, cy + dy, half - inner, 1, color)
            self.fill_rect(cx + inner, cy + dy, half - inner + 1, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle, scanline fill."""
        ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        for y in range(ay, cy + 1):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) / max(1, by - ay)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            else:
                xa = bx + (cx - bx) * (y - by) / max(1, cy - by)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            lo, hi = sorted((int(round(xa)), int(round(xb))))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    def text(self, x, y, s, scale, color, align='l'):
        """Draw text; align 'l' (left at x), 'c' (centred on x)."""
        s = s.upper()
        if align == 'c':
            x -= text_width(s, scale) // 2
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_block(self, x, y, lines, scale, color, leading=None, align='l'):
        """Draw several lines; leading defaults to 9*scale."""
        step = leading if leading is not None else 9 * scale
        for ln in lines:
            self.text(x, y, ln, scale, color, align)
            y += step
        return y


# ------------------------------------------------------------------ icons
def icon_train(c, x, y, s, color):
    # armoured train, side view: long body, three windows, wheels, rails
    u = s  # unit
    c.fill_rect(x + 1 * u, y + 2 * u, 12 * u, 7 * u, color)
    c.fill_rect(x + 2 * u, y + 1 * u, 10 * u, 2 * u, color)
    for wx in (3, 6, 9):
        c.fill_rect(x + wx * u, y + 4 * u, 2 * u, 2 * u, PAPER)
    c.circle(x + 4 * u, y + 10 * u, u, INK)
    c.circle(x + 10 * u, y + 10 * u, u, INK)
    c.hline(x, y + 12 * u, 14 * u, color, u)
    c.hline(x, y + 14 * u, 14 * u, color, u)


def icon_parliament(c, x, y, s, color):
    u = s
    c.triangle(x + 2 * u, y + 4 * u, x + 12 * u, y + 4 * u,
               x + 7 * u, y + 1 * u, color)
    c.circle(x + 7 * u, y + 2 * u, 2 * u, PAPER)
    for cx in (3, 5, 8, 10):
        c.fill_rect(x + cx * u, y + 5 * u, u, 6 * u, color)
    c.fill_rect(x + 2 * u, y + 11 * u, 10 * u, u, color)
    c.fill_rect(x + 1 * u, y + 12 * u, 12 * u, 2 * u, color)


def icon_flood(c, x, y, s, color):
    u = s
    # Himalayan peaks above flood water: two mountains, waves at the base
    c.triangle(x + 1 * u, y + 9 * u, x + 9 * u, y + 9 * u,
               x + 5 * u, y + 1 * u, color)
    c.triangle(x + 8 * u, y + 9 * u, x + 14 * u, y + 9 * u,
               x + 11 * u, y + 4 * u, color)
    # snow cap on the main peak
    c.triangle(x + 4 * u, y + 3 * u, x + 6 * u, y + 3 * u,
               x + 5 * u, y + 1 * u, PAPER)
    # two waves
    for wy, off in ((11, 0), (14, 2)):
        for k in range(3):
            xx = x + (off + k * 5) * u
            c.fill_rect(xx, y + wy * u, 3 * u, u, color)
            c.fill_rect(xx + u, y + (wy + 1) * u, u, u, color)


def icon_wheat(c, x, y, s, color):
    u = s
    c.fill_rect(x + 7 * u, y + 6 * u, u, 9 * u, color)
    for row in range(4):
        yy = y + (1 + row * 2) * u
        c.circle(x + 4 * u, yy, u, color)
        c.circle(x + 10 * u, yy, u, color)
        c.line(x + 4 * u, yy, x + 7 * u, yy + u, color, 1)
        c.line(x + 10 * u, yy, x + 7 * u, yy + u, color, 1)
    c.circle(x + 7 * u, y, u, color)


def icon_sun(c, x, y, s, color):
    u = s
    c.circle(x + 7 * u, y + 7 * u, 4 * u, color)
    c.circle(x + 7 * u, y + 7 * u, 2 * u, PAPER)
    for dx, dy in ((0, -6), (0, 6), (-6, 0), (6, 0),
                   (-4, -4), (4, -4), (-4, 4), (4, 4)):
        c.line(x + 7 * u, y + 7 * u,
               x + (7 + dx) * u, y + (7 + dy) * u, color, u)
    for wy, off in ((14, 0), (16, 2)):
        for k in range(3):
            xx = x + (off + k * 5) * u
            c.fill_rect(xx, y + wy * u, 3 * u, u, color)


def icon_chess(c, x, y, s, color):
    u = s
    # pawn: ball head, collar, tapering body, base
    c.circle(x + 7 * u, y + 2 * u, 2 * u, color)
    c.fill_rect(x + 4 * u, y + 5 * u, 6 * u, u, color)
    c.triangle(x + 5 * u, y + 6 * u, x + 9 * u, y + 6 * u,
               x + 11 * u, y + 12 * u, color)
    c.triangle(x + 9 * u, y + 6 * u, x + 5 * u, y + 6 * u,
               x + 3 * u, y + 12 * u, color)
    c.fill_rect(x + 2 * u, y + 12 * u, 10 * u, 2 * u, color)


ICONS = [icon_train, icon_parliament, icon_flood,
         icon_wheat, icon_sun, icon_chess]

STORIES = [
    ("KIM HEADS HOME",
     "After first state visit to China",
     "ASIA - DIPLOMACY"),
    ("INDIA PASSES WOMEN BILL",
     "Quota + maps redrawn",
     "NEW DELHI - POLITICS"),
    ("NEPAL FLOOD TOLL 5,366",
     "3,915 missing declared dead",
     "KATHMANDU - DISASTER"),
    ("UN: $2.8BN FOR HUNGER",
     "Famine risk in Horn of Africa",
     "UNITED NATIONS - AID"),
    ("STRONGEST EL NINO EVER",
     "UN: set to peak Dec-Jan",
     "GLOBAL - CLIMATE"),
    ("GUKESH DRAWS GAME 7",
     "World Chess Championship, Geneva",
     "GENEVA - SPORT"),
]


# ------------------------------------------------------------------ image
def draw_page():
    c = Canvas(W, H, PAPER)

    # --- masthead: navy band, cream title, gold date ----------------
    c.fill_rect(0, 0, W, 150, INK)
    c.text(512, 32, "THE WORLD IN ONE DAY", 7, PAPER, align='c')
    c.text(512, 92, "FRIDAY, 4 DECEMBER 2026", 4, GOLD, align='c')
    c.text(512, 126, "SEVEN STORIES THAT DEFINED THE DAY", 2,
           (176, 182, 196), align='c')
    c.hline(0, 150, W, RED, 4)

    # --- lead story: Kyiv day of mourning (the day's biggest story) --
    lx, ly, lw, lh = 24, 160, W - 48, 96
    c.fill_rect(lx, ly, lw, lh, CARD)
    c.rect(lx, ly, lw, lh, CARD_LINE, 2)
    c.fill_rect(lx, ly, 10, lh, RED)
    c.text(lx + 28, ly + 12, "UKRAINE - LEAD STORY", 2, RED)
    c.text(lx + 28, ly + 34, "KYIV DAY OF MOURNING", 5, INK)
    c.text(lx + 28, ly + 72,
           "FRIDAY DECLARED DAY OF MOURNING AFTER MALL STRIKE", 2, MUTED)
    # starburst mark at the right end of the lead strip
    bx, by = lx + lw - 78, ly + 48
    c.circle(bx, by, 22, RED)
    c.circle(bx, by, 12, GOLD)
    for dx, dy in ((0, -30), (0, 30), (-30, 0), (30, 0),
                   (-21, -21), (21, -21), (-21, 21), (21, 21)):
        c.line(bx, by, bx + dx, by + dy, RED, 4)

    # --- story grid: 2 cols x 3 rows -------------------------------
    gx, gy = 24, 268
    pw, ph, gap = 488, 220, 12
    for idx, (head, sub, tag) in enumerate(STORIES):
        col, row = idx % 2, idx // 2
        x = gx + col * (pw + gap)
        y = gy + row * (ph + gap)
        accent = ACCENTS[idx]

        c.fill_rect(x, y, pw, ph, CARD)
        c.rect(x, y, pw, ph, CARD_LINE, 2)
        c.fill_rect(x, y, pw, 8, accent)

        # tag line
        c.text(x + 150, y + 20, tag, 2, accent)
        # icon zone (left)
        ICONS[idx](c, x + 22, y + 56, 7, accent)
        # headline (right of icon), up to 2 lines
        lines = wrap_text(head, 4, pw - 170)
        c.text_block(x + 150, y + 52, lines, 4, INK, leading=38)
        # sub-label under headline
        sub_y = y + 52 + len(lines) * 38 + 10
        sub_lines = wrap_text(sub, 3, pw - 170)
        c.text_block(x + 150, sub_y, sub_lines, 3, MUTED, leading=26)
        # story number
        c.text(x + pw - 34, y + 16, str(idx + 2), 3, accent)

    # --- footer ------------------------------------------------------
    fy = gy + 3 * ph + 2 * gap + 10
    c.hline(24, fy, W - 48, INK, 3)
    c.text(512, fy + 12, "ALL EVENTS OF FRIDAY 4 DECEMBER 2026", 3, INK,
           align='c')
    c.text(512, fy + 40,
           "SOURCES: REUTERS - BBC - JAGRAN JOSH - UNITED NATIONS", 2,
           MUTED, align='c')
    return c


# -------------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(c):
    raw = bytearray()
    for yy in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[yy * c.w * 3:(yy + 1) * c.w * 3]
    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(draw_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    print(f"wrote {path} ({len(png)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
