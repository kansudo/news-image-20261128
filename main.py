#!/usr/bin/env python3
"""news-image-20261128: draw one 1024x1024 PNG summing up the world news of
Saturday 28 November 2026, using only the Python standard library.

The image is a newspaper front page: a masthead naming the day, a lead story
(the strike at a Gaza clinic that killed two aid workers), and five more
verified stories from that day (Taiwan, Afghanistan, the Falklands, the US Air
Force cloud breach, and the Macy's parade), with sources in the footer.
Everything is drawn from primitives with a hand-written 5x7 bitmap font and a
hand-written PNG encoder (zlib). No network, no files read, no timestamps:
two runs write byte-identical output.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (20, 33, 61)
RED = (178, 34, 34)
TEAL = (0, 102, 102)
GOLD = (201, 162, 39)
CARD = (255, 255, 255)
GREY = (96, 96, 96)
LINE = (208, 202, 188)
SKY = (214, 230, 240)
SAND = (232, 214, 176)
ICON_BG = (232, 238, 240)


# ---------------------------------------------------------------- PNG encoder

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(rgb, width, height):
    """Encode raw RGB bytes as a PNG. Deterministic: fixed filter 0, level 9."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


# ------------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(width * height * 3)
        self.fill_rect(0, 0, width, height, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color, thick=1):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def filled_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def circle(self, cx, cy, r, color, thick=2):
        for t in range(thick):
            rr = r - t
            for deg in range(0, 360):
                a = math.radians(deg)
                self.set(int(cx + rr * math.cos(a)), int(cy + rr * math.sin(a)), color)

    def fill_poly(self, pts, color):
        """Scanline polygon fill for a simple polygon given as (x, y) points."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                x0 = int(math.ceil(xs[i]))
                x1 = int(math.floor(xs[i + 1]))
                if x1 >= x0:
                    self.fill_rect(x0, y, x1 - x0 + 1, 1, color)


# ------------------------------------------------------------- bitmap font
# 5x7 glyphs, '#' = ink. Written by hand for this entry.

FONT = {
    "A": ("..#..", ".#.#.", "#...#", "#...#", "#####", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
}

FONT.update({
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "#": ("#.#.#", "#.#.#", "#####", "#.#.#", "#####", "#.#.#", "#.#.#"),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#.#", ".#.#.", "..###", "....#", "####."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
})

UNKNOWN = ("#####", "#...#", "#.#.#", "#...#", "#####", ".....", ".....")


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(cv, text, x, y, scale, color):
    """Draw text left-aligned at (x, y); returns the width in pixels."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT.get(ch.upper(), UNKNOWN)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += 6 * scale
    return cx - x - scale


def draw_centered(cv, text, cx, y, scale, color):
    draw_text(cv, text, cx - text_width(text, scale) // 2, y, scale, color)


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = word if not cur else cur + " " + word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- icons
# Small pictograms drawn inside the 88x88 icon box (x, y = box top-left).

def icon_plane(cv, x, y):
    cv.fill_poly([(x + 14, y + 46), (x + 62, y + 40), (x + 74, y + 44),
                  (x + 70, y + 50), (x + 18, y + 54)], INK)
    cv.fill_poly([(x + 20, y + 46), (x + 26, y + 30), (x + 32, y + 46)], INK)
    cv.fill_poly([(x + 36, y + 48), (x + 48, y + 66), (x + 54, y + 66),
                  (x + 46, y + 48)], INK)
    cv.fill_poly([(x + 62, y + 20), (x + 66, y + 28), (x + 74, y + 28),
                  (x + 68, y + 34), (x + 60, y + 30)], RED)


def icon_ballot(cv, x, y):
    # Ballot paper sliding into a ballot box, with a check mark.
    cv.fill_rect(x + 32, y + 6, 24, 26, CARD)
    cv.rect(x + 32, y + 6, 24, 26, INK, 1)
    cv.line(x + 37, y + 20, x + 42, y + 25, TEAL)
    cv.line(x + 42, y + 25, x + 52, y + 12, TEAL)
    cv.line(x + 37, y + 21, x + 42, y + 26, TEAL)
    cv.line(x + 42, y + 26, x + 52, y + 13, TEAL)
    cv.fill_rect(x + 14, y + 30, 60, 8, RED)
    cv.fill_rect(x + 30, y + 32, 28, 4, CARD)
    cv.fill_rect(x + 18, y + 38, 52, 30, INK)
    cv.fill_rect(x + 38, y + 48, 12, 12, GOLD)


def icon_school(cv, x, y):
    cv.fill_poly([(x + 16, y + 34), (x + 44, y + 18), (x + 72, y + 34)], RED)
    cv.fill_rect(x + 20, y + 34, 48, 34, INK)
    cv.fill_rect(x + 28, y + 44, 8, 8, CARD)
    cv.fill_rect(x + 52, y + 44, 8, 8, CARD)
    cv.fill_rect(x + 40, y + 56, 8, 12, GOLD)
    cv.vline(x + 44, y + 6, 14, INK)
    cv.fill_poly([(x + 44, y + 6), (x + 60, y + 10), (x + 44, y + 14)], TEAL)


def icon_rig(cv, x, y):
    cv.fill_rect(x + 18, y + 26, 52, 8, INK)
    cv.fill_poly([(x + 52, y + 26), (x + 62, y + 8), (x + 68, y + 26)], INK)
    cv.fill_rect(x + 24, y + 34, 4, 26, INK)
    cv.fill_rect(x + 60, y + 34, 4, 26, INK)
    cv.fill_rect(x + 20, y + 60, 48, 4, TEAL)
    cv.hline(x + 10, y + 70, 68, TEAL)
    cv.hline(x + 16, y + 76, 56, TEAL)


def icon_cloud(cv, x, y):
    cv.filled_circle(x + 30, y + 40, 14, INK)
    cv.filled_circle(x + 48, y + 32, 16, INK)
    cv.filled_circle(x + 60, y + 44, 12, INK)
    cv.fill_rect(x + 18, y + 40, 54, 14, INK)
    cv.fill_rect(x + 38, y + 56, 14, 12, GOLD)
    cv.filled_circle(x + 45, y + 60, 3, INK)


def icon_balloon(cv, x, y):
    cv.filled_circle(x + 44, y + 30, 22, RED)
    cv.fill_poly([(x + 38, y + 50), (x + 50, y + 50), (x + 44, y + 58)], RED)
    cv.vline(x + 44, y + 58, 10, INK)
    cv.fill_rect(x + 38, y + 68, 12, 8, GOLD)
    cv.fill_rect(x + 30, y + 26, 6, 10, CARD)


def icon_globe(cv, cx, cy, r):
    cv.filled_circle(cx, cy, r, TEAL)
    cv.circle(cx, cy, r, INK, 3)
    cv.circle(cx, cy, r // 2, CARD, 2)
    cv.hline(cx - r, cy, 2 * r, CARD)
    cv.line(cx - r + 8, cy - r + 12, cx + r - 8, cy + r - 12, CARD)
    cv.line(cx - r + 8, cy + r - 12, cx + r - 8, cy - r + 12, CARD)
    for dx, dy in ((-22, -18), (18, -22), (26, 14), (-14, 20), (2, 2)):
        cv.filled_circle(cx + dx, cy + dy, 4, GOLD)


def draw_lead_scene(cv, x, y, w, h):
    """Clinic building with a red-cross sign, drawn in the lead panel."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_rect(x, y + h - 56, w, 56, SAND)
    cv.fill_rect(x + 44, y + 78, 128, h - 78 - 56, INK)
    for row in range(3):
        for col in range(3):
            cv.fill_rect(x + 58 + col * 36, y + 92 + row * 36, 16, 16, CARD)
    cv.fill_rect(x + 96, y + h - 84, 24, 28, GOLD)
    cv.fill_rect(x + 210, y + 34, 76, 76, CARD)
    cv.fill_rect(x + 238, y + 44, 20, 56, RED)
    cv.fill_rect(x + 220, y + 62, 56, 20, RED)
    cv.fill_poly([(x + 20, y + h - 56), (x + 44, y + h - 78),
                  (x + 68, y + h - 56)], GREY)
    cv.fill_poly([(x + 250, y + h - 56), (x + 272, y + h - 74),
                  (x + 296, y + h - 56)], GREY)
    draw_centered(cv, "GAZA CITY", x + w // 2, y + h - 34, 2, INK)


# ------------------------------------------------------------------ stories

LEAD_HEADLINE = ["STRIKE AT GAZA", "CLINIC KILLS 2", "AID WORKERS"]
LEAD_SUB = ("Doctors Without Borders condemns the attack on its Gaza City "
            "clinic. Israel says the two men were Hamas guards.")
LEAD_TAG = "GAZA CITY - A CLEARLY MARKED CLINIC"

# (tag, headline lines, summary, icon)
STORIES = [
    ("TAIWAN - ELECTION",
     ["CHIANG WINS TAIPEI", "DPP GAINS TO 10"],
     "Chiang re-elected mayor; KMT 11, DPP 10 of 22.",
     icon_ballot),
    ("AFGHANISTAN",
     ["SCHOOL BLAST", "KILLS 7 IN KUNAR"],
     "Blast at a Kunar school kills 7 and wounds 97.",
     icon_school),
    ("FALKLANDS",
     ["COURT REJECTS BID", "TO HALT OIL DRILLING"],
     "Tribunal votes 18-3 for drilling at Sea Lion.",
     icon_rig),
    ("UNITED STATES - REUTERS",
     ["HACKERS BREACH", "AIR FORCE CLOUD"],
     "Breach disrupted work; what was taken is unknown.",
     icon_cloud),
    ("NEW YORK",
     ["MACY'S PARADE", "MARCHES AT LAST"],
     "The 100th parade goes ahead after a storm delay.",
     icon_balloon),
]


def draw_card(cv, x, y, w, h, tag, headline, summary, icon):
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, INK, 2)
    cv.fill_rect(x + 14, y + 14, 88, 88, ICON_BG)
    cv.rect(x + 14, y + 14, 88, 88, LINE, 1)
    icon(cv, x + 14, y + 14)
    draw_text(cv, tag, x + 116, y + 16, 2, RED)
    ly = y + 38
    for line in headline:
        draw_text(cv, line, x + 116, ly, 3, INK)
        ly += 25
    sy = y + 92
    for line in wrap(summary, 28):
        draw_text(cv, line, x + 116, sy, 2, INK)
        sy += 17


def build_image():
    cv = Canvas(W, H, PAPER)

    # Masthead: the day, named large.
    cv.fill_rect(0, 0, W, 150, INK)
    cv.fill_rect(0, 150, W, 6, GOLD)
    draw_centered(cv, "THE WORLD IN ONE DAY", W // 2, 24, 3, GOLD)
    draw_centered(cv, "SATURDAY 28 NOVEMBER 2026", W // 2, 62, 5, CARD)
    draw_centered(cv, "SIX STORIES FROM AROUND THE WORLD", W // 2, 118, 2, CARD)

    # Lead story.
    cv.fill_rect(28, 170, 968, 296, CARD)
    cv.rect(28, 170, 968, 296, INK, 3)
    draw_text(cv, "LEAD STORY  -  MIDDLE EAST", 52, 192, 2, RED)
    ly = 224
    for line in LEAD_HEADLINE:
        draw_text(cv, line, 52, ly, 4, INK)
        ly += 34
    cv.hline(52, 330, 548, LINE)
    sy = 346
    for line in wrap(LEAD_SUB, 45):
        draw_text(cv, line, 52, sy, 2, INK)
        sy += 18
    draw_text(cv, LEAD_TAG, 52, 420, 2, GREY)
    draw_lead_scene(cv, 640, 190, 332, 256)

    # Five supporting stories, two columns.
    positions = [(28, 486), (520, 486), (28, 634), (520, 634), (28, 782)]
    for (tag, headline, summary, icon), (px, py) in zip(STORIES, positions):
        draw_card(cv, px, py, 476, 132, tag, headline, summary, icon)

    # Sixth cell: one day, six stories, drawn on a globe.
    gx, gy = 520, 782
    cv.fill_rect(gx, gy, 476, 132, INK)
    cv.rect(gx, gy, 476, 132, INK, 2)
    icon_globe(cv, gx + 80, gy + 66, 46)
    draw_text(cv, "ONE DAY", gx + 160, gy + 34, 3, CARD)
    draw_text(cv, "SIX STORIES", gx + 160, gy + 66, 3, GOLD)
    draw_text(cv, "28 NOVEMBER 2026", gx + 160, gy + 98, 2, CARD)

    # Footer: sources, and the day the stories belong to.
    cv.hline(28, 934, 968, LINE)
    draw_centered(cv, "SOURCES: AP - THE NEW YORK TIMES - THE WASHINGTON POST"
                  " - REUTERS - THE HINDU - CNA", W // 2, 948, 2, GREY)
    draw_centered(cv, "ALL STORIES HAPPENED OR WERE FIRST REPORTED ON "
                  "SATURDAY 28 NOVEMBER 2026", W // 2, 972, 2, INK)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build_image()
    data = encode_png(bytes(cv.px), W, H)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
