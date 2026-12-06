#!/usr/bin/env python3
"""Draw the 6 December 2026 front-page image (entry.png) with pure stdlib.

Writes a 1024x1024 PNG: a newspaper front page with masthead naming the day
and six story panels, each with a flat illustration, a headline and a short
caption. Text is rendered with an embedded 5x7 bitmap font (all caps).
Only the standard library is used (zlib, struct).
"""

import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (20, 24, 34)
NAVY = (20, 33, 61)
GOLD = (242, 193, 78)
RED = (178, 34, 34)
WHITE = (255, 255, 255)
GREY = (90, 88, 82)
PANEL = (255, 255, 255)
BORDER = (200, 192, 175)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, '#' = ink, '.' = empty. Uppercase, digits, punctuation.
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".....", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".....", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".#...", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "%": ["#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"],
    "+": [".....", "..#..", "..#..", ".####", "..#..", "..#..", "....."],
    "=": [".....", ".....", ".####", ".....", ".####", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."],
    "#": ["#.#.#", "#.#.#", "#####", "#.#.#", "#####", "#.#.#", "#.#.#"],
    "—": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
}


def text_width(text, scale):
    """Pixel width of text at the given scale."""
    return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in text.split(" "):
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        elif cur:
            cur += " " + word
        else:
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centered(self, y, text, scale, color, x0=0, x1=None):
        x1 = x1 if x1 is not None else self.w
        x = x0 + (x1 - x0 - text_width(text, scale)) // 2
        self.draw_text(x, y, text, scale, color)


def png_bytes(canvas):
    """Encode the canvas as a PNG (filter 0 scanlines, zlib)."""
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# -------------------------------------------------------- illustrations ---
SKY = (196, 214, 232)
SAND = (232, 205, 150)


def ill_flag(c, x, y, w, h):
    """US flag at half-mast on a pole, over a pale sky."""
    c.rect(x, y, w, h, (228, 224, 214))
    c.rect(x + 18, y + 8, 6, h - 8, (60, 60, 60))            # pole
    c.circle(x + 21, y + 6, 5, GOLD)                          # finial
    fx, fy, fw, fh = x + 24, y + 26, w - 48, 64
    for i in range(13):                                        # stripes
        col = RED if i % 2 == 0 else WHITE
        c.rect(fx, fy + i * fh // 13, fw, fh // 13 + 1, col)
    c.rect(fx, fy, fw * 2 // 5, fh * 7 // 13, NAVY)            # canton
    for r in range(4):
        for col in range(5):
            c.set(fx + 6 + col * 16, fy + 5 + r * 8, WHITE)
    c.rect(x, y + h - 14, w, 14, (120, 116, 104))             # ground


def ill_tunnel(c, x, y, w, h):
    """Expressway tunnel mouth with flames inside."""
    c.rect(x, y, w, h, (52, 48, 44))
    c.rect(x + 14, y + 10, w - 28, h - 20, (18, 16, 14))      # mouth
    # flames
    for fx, fh_, col in ((x + w // 2 - 52, 58, (255, 140, 0)),
                         (x + w // 2 - 18, 74, (255, 200, 40)),
                         (x + w // 2 + 22, 52, (230, 80, 20))):
        c.triangle(fx, y + h - 30, fx + 14, y + h - 30 - fh_,
                   fx + 28, y + h - 30, col)
    c.rect(x, y + h - 22, w, 22, (90, 88, 84))                # road
    c.rect(x, y + h - 12, w, 3, (240, 220, 60))               # centre line


def ill_mine(c, x, y, w, h):
    """Rocky mountains, mine entrance, gold nuggets."""
    c.rect(x, y, w, h, SAND)
    c.triangle(x + 10, y + h - 30, x + w // 3, y + 18,
               x + 2 * w // 3, y + h - 30, (120, 96, 66))
    c.triangle(x + w // 3, y + h - 30, x + 2 * w // 3 + 30, y + 34,
               x + w - 10, y + h - 30, (96, 76, 52))
    c.triangle(x + w // 2 - 60, y + h - 30, x + w // 2 + 60, y + h - 30,
               x + w // 2, y + h - 66, (30, 26, 22))          # entrance
    c.rect(x + w // 2 - 60, y + h - 30, 120, 30, (30, 26, 22))
    for nx, ny, r in ((x + 52, y + h - 44, 10), (x + w - 62, y + h - 40, 12),
                      (x + w - 96, y + h - 52, 8)):
        c.circle(nx, ny, r, GOLD)
        c.circle(nx - 3, ny - 3, 3, (255, 230, 130))


def ill_jet(c, x, y, w, h):
    """Fighter jet over the sea, sun low on the horizon."""
    c.rect(x, y, w, h, SKY)
    c.circle(x + w - 60, y + 34, 22, GOLD)                    # sun
    # jet silhouette
    jx, jy = x + w // 2, y + 46
    c.triangle(jx - 70, jy, jx + 10, jy - 12, jx + 10, jy + 2, INK)
    c.triangle(jx + 10, jy - 12, jx + 78, jy - 2, jx + 10, jy + 2, INK)
    c.triangle(jx - 10, jy + 2, jx - 46, jy + 22, jx - 26, jy + 2, INK)
    c.triangle(jx - 10, jy - 12, jx - 40, jy - 30, jx - 22, jy - 12, INK)
    c.rect(x, y + h - 34, w, 34, (28, 78, 128))              # sea
    for wx in range(x + 10, x + w - 10, 46):
        c.rect(wx, y + h - 22, 26, 3, WHITE)


def ill_whitehouse(c, x, y, w, h):
    """White House facade with columns and dome, on navy."""
    c.rect(x, y, w, h, NAVY)
    bx, by = x + w // 2 - 130, y + h - 84
    c.rect(bx, by, 260, 84, WHITE)                            # main block
    c.rect(bx - 34, by + 22, 34, 62, WHITE)                   # wings
    c.rect(bx + 260, by + 22, 34, 62, WHITE)
    for cx in range(bx + 22, bx + 240, 34):                   # columns
        c.rect(cx, by + 18, 10, 66, (210, 214, 220))
    c.rect(bx - 8, by - 4, 276, 10, (210, 214, 220))          # entablature
    c.triangle(bx + 90, by - 4, bx + 170, by - 4, bx + 130, by - 34,
               (210, 214, 220))
    c.circle(bx + 130, by - 34, 6, GOLD)
    c.rect(x, y + h - 10, w, 10, (60, 90, 60))                # lawn


def ill_racecar(c, x, y, w, h):
    """Checkered flag and a race car on desert asphalt."""
    c.rect(x, y, w, h, (238, 226, 200))
    # checkered flag
    fx, fy = x + 16, y + 12
    c.rect(fx, fy, 6, 56, (60, 60, 60))
    for r in range(4):
        for col in range(6):
            colr = INK if (r + col) % 2 == 0 else WHITE
            c.rect(fx + 6 + col * 12, fy + r * 12, 12, 12, colr)
    # car
    cx, cy = x + w // 2 - 40, y + h - 74
    c.rect(cx, cy + 16, 190, 22, (200, 30, 30))
    c.triangle(cx + 40, cy + 16, cx + 80, cy - 14, cx + 130, cy + 16,
               (200, 30, 30))
    c.rect(cx + 84, cy - 8, 42, 24, (180, 220, 240))
    c.circle(cx + 36, cy + 42, 16, INK)
    c.circle(cx + 36, cy + 42, 7, (200, 200, 200))
    c.circle(cx + 154, cy + 42, 16, INK)
    c.circle(cx + 154, cy + 42, 7, (200, 200, 200))
    c.rect(x, y + h - 16, w, 16, (70, 70, 70))                # track


STORIES = [
    ("USA", "FORT HOOD GUNMAN EXECUTED",
     "NIDAL HASAN PUT TO DEATH BY FIRING SQUAD, THE US MILITARY'S FIRST "
     "EXECUTION IN 65 YEARS.", ill_flag),
    ("CHINA", "TUNNEL FIRE KILLS 26",
     "A TRUCK BLAZE TRAPS DRIVERS IN A FUJIAN EXPRESSWAY TUNNEL, 26 PEOPLE "
     "DIE IN THE SMOKE.", ill_tunnel),
    ("PAKISTAN", "EIGHT DEAD IN MINE ATTACK",
     "GUNMEN STORM THE REKO DIQ GOLD MINE IN BALOCHISTAN, AN AUSTRALIAN AND "
     "A SOUTH AFRICAN AMONG THE DEAD.", ill_mine),
    ("THE GULF", "US F-16 DOWN NEAR HORMUZ",
     "A US FIGHTER JET CRASHES BY THE STRAIT OF HORMUZ, THE PILOT IS "
     "RESCUED AS IRAN TENSIONS SIMMER.", ill_jet),
    ("WASHINGTON", "TRUMP NAMES WALTZ PRESS CHIEF",
     "PRESIDENT TRUMP PICKS UN AMBASSADOR MIKE WALTZ AS PRESS SECRETARY "
     "FROM 1 JANUARY.", ill_whitehouse),
    ("ABU DHABI", "HADJAR TAKES MAIDEN F1 POLE",
     "ISACK HADJAR CLAIMS HIS FIRST POLE AT THE ABU DHABI GRAND PRIX "
     "FINALE.", ill_racecar),
]


def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead ------------------------------------------------------
    c.rect(0, 0, W, 104, NAVY)
    c.text_centered(14, "THE WORLD IN ONE DAY", 4, WHITE)
    c.text_centered(58, "SUNDAY 6 DECEMBER 2026", 3, GOLD)
    c.rect(0, 104, W, 5, RED)
    c.text_centered(120, "SIX STORIES THAT DEFINED THE DAY, FROM FORT HOOD "
                          "TO FUJIAN", 2, GREY)

    # ---- story grid: 2 columns x 3 rows -------------------------------
    gx, gy = 16, 148
    pw, ph = 488, 268
    gutter = 16
    for i, (kicker, headline, caption, ill) in enumerate(STORIES):
        px = gx + (i % 2) * (pw + gutter)
        py = gy + (i // 2) * (ph + gutter)
        c.rect(px, py, pw, ph, PANEL)
        c.rect(px, py, pw, 2, BORDER)
        c.rect(px, py + ph - 2, pw, 2, BORDER)
        c.rect(px, py, 2, ph, BORDER)
        c.rect(px + pw - 2, py, 2, ph, BORDER)
        # kicker tag
        kw = text_width(kicker, 2) + 20
        c.rect(px + 12, py + 10, kw, 24, RED)
        c.draw_text(px + 22, py + 14, kicker, 2, WHITE)
        # illustration
        ill(c, px + 12, py + 42, pw - 24, 100)
        # headline (up to 2 lines)
        hlines = wrap(headline, 25)
        hy = py + 154
        for line in hlines[:2]:
            c.draw_text(px + 14, hy, line, 3, INK)
            hy += 26
        # caption (up to 3 lines)
        clines = wrap(caption, 38)
        cy = py + 154 + 26 * len(hlines[:2]) + 2
        for line in clines[:3]:
            c.draw_text(px + 14, cy, line, 2, GREY)
            cy += 18

    # ---- footer --------------------------------------------------------
    c.text_centered(992, "THE WORLD IN ONE DAY - SUNDAY 6 DECEMBER 2026 - "
                         "SIX STORIES", 2, GREY)
    return png_bytes(c)


if __name__ == "__main__":
    data = build()
    with open("entry.png", "wb") as f:
        f.write(data)
    print("wrote entry.png:", len(data), "bytes")
