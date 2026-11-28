#!/usr/bin/env python3
"""news-image-20261127: one image summing up the world's news of Friday 27 November 2026.

Draws a newspaper front page, "THE WORLD TODAY", entirely in code: a lead story
on the Kuwait drone strike, plus the Thanksgiving storm, the collapsed EU budget
talks and the SpaceX satellite approval, with an INSIDE TODAY strip of the rest
of the day's news. Python 3 standard library only; the PNG encoder is written
here (zlib + struct), the 5x7 bitmap font is defined here, and every picture is
drawn with rectangles, lines and circles. No network, no randomness, no clock:
two runs write byte-identical files.

Usage: MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 229)
INK = (20, 20, 20)
RED = (178, 34, 24)
BLUE = (29, 78, 216)
NAVY = (30, 58, 95)
SKY = (176, 205, 228)
GOLD = (201, 138, 20)
ORANGE = (224, 110, 20)
GREY = (96, 92, 82)
LIGHT = (233, 227, 211)
WHITE = (250, 250, 248)
DARK = (16, 20, 28)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 pixels, "#" on, "." off. Uppercase, digits and
# the punctuation this page uses. Everything on the page is uppercase.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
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
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    "*": (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
}


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.fill_rect(x - thick // 2, y - thick // 2, thick, thick, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def filled_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def circle(self, cx, cy, r, color, thick=1):
        for a in range(360):
            t = math.radians(a)
            self.fill_rect(int(cx + r * math.cos(t)) - thick // 2,
                           int(cy + r * math.sin(t)) - thick // 2,
                           thick, thick, color)

    def ellipse(self, cx, cy, rx, ry, color, thick=1):
        for a in range(360):
            t = math.radians(a)
            self.fill_rect(int(cx + rx * math.cos(t)) - thick // 2,
                           int(cy + ry * math.sin(t)) - thick // 2,
                           thick, thick, color)

    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            return
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "#":
                    self.fill_rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color):
        for ch in s:
            self.glyph(x, y, ch, scale, color)
            x += 6 * scale
        return x

    def text_center(self, cx, y, s, scale, color):
        return self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def paragraph(self, x, y, s, scale, max_w, color, leading=None):
        lh = leading if leading is not None else 9 * scale
        for line in wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------- pictures
def draw_drone_scene(cv, x, y, w, h):
    """Kuwait skyline at dusk: a drone above the rooftops, an explosion burst."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.filled_circle(x + w - 52, y + 30, 20, GOLD)  # low sun
    # skyline
    base = y + h - 46
    heights = [86, 60, 104, 72, 96, 56, 120, 66, 88, 62]
    bw = w // len(heights)
    for i, bh in enumerate(heights):
        bx = x + i * bw + 2
        cv.fill_rect(bx, base - bh, bw - 4, bh + 46, NAVY)
        for wy in range(base - bh + 10, base - 6, 16):
            for wx in range(bx + 5, bx + bw - 9, 12):
                cv.fill_rect(wx, wy, 4, 5, GOLD)
    cv.fill_rect(x, base + 44, w, 2, INK)
    # explosion burst over the middle rooftop
    ex, ey = x + w // 2 + 8, base - 118
    for k in range(12):
        t = math.radians(k * 30)
        cv.line(ex, ey, int(ex + 34 * math.cos(t)), int(ey + 34 * math.sin(t)),
                ORANGE, 3)
    cv.filled_circle(ex, ey, 16, ORANGE)
    cv.filled_circle(ex, ey, 10, RED)
    cv.filled_circle(ex, ey, 5, GOLD)
    # smoke puffs
    for sx, sy, sr in ((ex - 26, ey - 26, 9), (ex + 24, ey - 30, 8),
                       (ex - 8, ey - 40, 7)):
        cv.filled_circle(sx, sy, sr, GREY)
    # quadcopter drone, upper left
    dx, dy = x + 64, y + 44
    cv.fill_rect(dx - 16, dy - 5, 32, 10, INK)
    cv.line(dx - 26, dy - 12, dx - 6, dy - 4, INK, 2)
    cv.line(dx + 6, dy - 4, dx + 26, dy - 12, INK, 2)
    cv.line(dx - 26, dy + 12, dx - 6, dy + 4, INK, 2)
    cv.line(dx + 6, dy + 4, dx + 26, dy + 12, INK, 2)
    for rx, ry in ((dx - 28, dy - 14), (dx + 28, dy - 14),
                   (dx - 28, dy + 14), (dx + 28, dy + 14)):
        cv.circle(rx, ry, 7, INK, 2)
    cv.filled_circle(dx, dy + 1, 3, RED)
    # caption bar along the bottom, so the label stays readable
    cv.fill_rect(x, y + h - 24, w, 24, PAPER)
    cv.text(x + 8, y + h - 18, "DRONE STRIKE OVER KUWAIT", 1, INK)


def draw_storm(cv, x, y, w, h):
    """Storm cloud and rain on the left, a grounded plane on the right."""
    cv.fill_rect(x, y, w, h, LIGHT)
    # storm cloud, upper left
    cx, cy = x + 66, y + 34
    for ox, oy, r in ((-34, 8, 20), (0, -6, 27), (34, 8, 20), (-14, 12, 18),
                      (16, 12, 18)):
        cv.filled_circle(cx + ox, cy + oy, r, GREY)
    cv.fill_rect(cx - 52, cy + 8, 104, 16, GREY)
    # rain under the cloud
    for i in range(6):
        rx = x + 16 + i * 18
        cv.line(rx, y + 72, rx - 8, y + 92, BLUE, 2)
    # grounded plane, lower right
    py = y + h - 40
    cv.fill_rect(x + 150, py, 128, 9, NAVY)
    cv.line(x + 278, py + 4, x + 296, py + 4, NAVY, 4)
    cv.line(x + 168, py, x + 158, py - 24, NAVY, 4)
    cv.line(x + 226, py, x + 240, py - 20, NAVY, 4)
    cv.fill_rect(x + 160, py + 2, 9, 5, GOLD)
    cv.fill_rect(x + 184, py + 2, 9, 5, GOLD)
    cv.fill_rect(x + 208, py + 2, 9, 5, GOLD)


def draw_eu_flag(cv, x, y, w, h):
    """EU flag: ring of twelve gold stars on blue."""
    cv.fill_rect(x, y, w, h, BLUE)
    cx, cy = x + w // 2, y + h // 2 - 6
    for k in range(12):
        t = math.radians(k * 30 - 90)
        sx = int(cx + 52 * math.cos(t))
        sy = int(cy + 52 * math.sin(t))
        cv.filled_circle(sx, sy, 6, GOLD)
    cv.text(x + 8, y + h - 16, "NO DEAL IN BRUSSELS", 1, WHITE)


def draw_satellite(cv, x, y, w, h):
    """Night sky, an orbit, and a satellite with solar panels."""
    cv.fill_rect(x, y, w, h, DARK)
    for sx, sy in ((14, 18), (52, 44), (96, 14), (150, 38), (196, 20),
                   (30, 78), (120, 66), (180, 84), (70, 96), (210, 60)):
        cv.filled_circle(x + sx, y + sy, 2, WHITE)
    cv.ellipse(x + w // 2, y + h // 2 + 8, 96, 34, GOLD, 2)
    sx, sy = x + w // 2 + 44, y + h // 2 - 22
    cv.fill_rect(sx - 34, sy - 6, 22, 12, BLUE)
    cv.fill_rect(sx + 12, sy - 6, 22, 12, BLUE)
    cv.fill_rect(sx - 12, sy - 10, 24, 20, GOLD)
    cv.line(sx, sy - 10, sx, sy - 24, GOLD, 2)
    cv.filled_circle(sx, sy - 26, 3, RED)
    cv.text(x + 8, y + h - 16, "1,000,000 SATELLITES PLANNED", 1, WHITE)


# ---------------------------------------------------------------- the page
def build():
    cv = Canvas()
    MX = 36
    CW = W - 2 * MX

    # top line: volume + price
    cv.text(MX, 26, "VOL. I - NO. 331", 1, GREY)
    cv.text(W - MX - text_width("PRICE: FREE", 1), 26, "PRICE: FREE", 1, GREY)

    # masthead
    cv.text_center(W // 2, 46, "THE WORLD TODAY", 7, INK)
    cv.hline(MX, 112, CW, INK, 4)
    cv.hline(MX, 120, CW, INK, 1)
    cv.text_center(W // 2, 130, "FRIDAY, 27 NOVEMBER 2026", 2, RED)
    cv.hline(MX, 156, CW, INK, 1)

    # ---- lead story: Kuwait drone strike
    cv.text(MX, 172, "MIDDLE EAST - LEAD STORY", 2, RED)
    cv.text(MX, 200, "DRONES KILL TWO", 5, INK)
    cv.text(MX, 242, "ITALIANS IN KUWAIT", 5, INK)
    cv.paragraph(MX, 292,
                 "ITALY BLAMES IRAN FOR A STRIKE ON A GULF AIR-DEFENCE SITE. "
                 "TEHRAN DENIES ANY ROLE AS TENSIONS RISE ACROSS THE REGION.",
                 2, 560, INK, leading=18)
    cv.paragraph(MX, 352,
                 "TWO TECHNICIANS WITH RHEINMETALL ITALIA DIED WHEN DRONES HIT "
                 "THE SITE. KUWAIT BLAMES DEBRIS FROM INTERCEPTED IRANIAN DRONES. "
                 "OIL PRICES CLIMB AS MIDDLE EAST ENERGY SHIPPING GOES ON EDGE.",
                 1, 560, INK, leading=11)
    draw_drone_scene(cv, 640, 172, 348, 268)

    cv.hline(MX, 462, CW, INK, 2)

    # ---- three columns
    cols = [
        (MX, "UNITED STATES", "STORM GROUNDS", "THANKSGIVING",
         "THE 100TH MACY'S PARADE IS POSTPONED FOR THE FIRST TIME. MORE THAN "
         "500,000 HOMES LOSE POWER AND HUNDREDS OF FLIGHTS ARE CANCELLED AS "
         "80 MILLION PEOPLE TRAVEL FOR THE HOLIDAY.", draw_storm),
        (MX + 325, "EUROPE", "EU BUDGET TALKS", "COLLAPSE",
         "LEADERS FAIL TO AGREE A 1.6 TRILLION EURO PLAN FOR 2028-2034 AND CUT "
         "THE BRUSSELS SUMMIT SHORT. FRUGAL STATES BLOCK THE DEAL.",
         draw_eu_flag),
        (MX + 650, "TECHNOLOGY", "SPACEX WINS NOD", "FOR 1M SATELLITES",
         "THE FCC APPROVES AN ORBITAL FLEET OF AI DATA CENTRES IN SPACE. "
         "FIRST LAUNCHES COULD COME IN 2027.", draw_satellite),
    ]
    for cx, kicker, h1, h2, body, draw in cols:
        cv.text(cx, 480, kicker, 1, RED)
        cv.text(cx, 500, h1, 2, INK)
        cv.text(cx, 522, h2, 2, INK)
        cv.paragraph(cx, 552, body, 1, 302, INK, leading=11)
        draw(cv, cx, 648, 302, 132)
    cv.hline(MX, 800, CW, INK, 2)

    # ---- inside today
    cv.text(MX, 818, "INSIDE TODAY", 2, RED)
    items = [
        ("GAZA:", "16 SCHOOLCHILDREN KILLED IN NOVEMBER STRIKES."),
        ("BITCOIN:", "SLIDES TO $60,400 AS THE BEAR MARKET DEEPENS."),
        ("CHESS:", "GUKESH AND SINDAROV DRAW GAME 3 OF THE WORLD TITLE MATCH."),
        ("BANGKOK:", "REFINERY FIRE INJURES NINE; ALL UNITS SHUT."),
        ("TRUMP:", "TO END $4BN A YEAR IN ISRAEL AID."),
        ("BLACK FRIDAY:", "SHOPPERS HUNT DEALS AS SALES BEGIN."),
        ("NORTH KOREA:", "KIM VOWS MORE NUCLEAR WEAPONS."),
        ("WEST JAVA:", "16 MINERS DEAD AFTER A FLOODED PIT."),
    ]
    half = 4
    for col_i in range(2):
        ix = MX + col_i * 488
        yy = 848
        for topic, rest in items[col_i * half:(col_i + 1) * half]:
            x = ix
            x = cv.text(x, yy, topic, 1, RED)
            cv.text(x + 6, yy, rest, 1, INK)
            yy += 13
            # wrap long lines onto a second row
            full = topic + " " + rest
            if text_width(full, 1) > 470:
                words = rest.split(" ")
                # reflow: first line kept, overflow words to next line
                used = text_width(topic + " ", 1)
                line, rem = "", []
                for wd in words:
                    trial = wd if not line else line + " " + wd
                    if used + text_width(trial + " ", 1) <= 470:
                        line = trial
                    else:
                        rem.append(wd)
                if rem:
                    cv.text(ix, yy, " ".join(rem), 1, INK)
                    yy += 13
        # (rows are short enough that the loop above stays in bounds)

    cv.hline(MX, 958, CW, INK, 1)
    cv.text_center(W // 2, 972, "THE WORLD TODAY - FRIDAY 27 NOVEMBER 2026 - "
                 "NEWS OF THE DAY, IN ONE PAGE", 1, GREY)
    return cv.px


def png_bytes(rgb):
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * row:(y + 1) * row]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
