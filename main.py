"""Sum up 27 November 2026's world news in one image.

Writes a 1024x1024 broadsheet front page to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png). Pure Python 3.13 standard library,
no network, fully deterministic: two runs write identical bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
NAVY = (20, 33, 61)
GOLD = (232, 184, 75)
INK = (24, 24, 24)
RED = (180, 35, 24)
GRAY = (96, 96, 96)
WHITE = (255, 255, 255)
BLUE = (29, 78, 137)
TEAL = (14, 124, 123)
PURPLE = (91, 42, 134)
DARK = (20, 20, 20)

# 5x7 bitmap font: each glyph is 7 rows, bit 4 = leftmost pixel.
FONT = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "D": [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    "X": [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    "Y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F],
    "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    ".": [0, 0, 0, 0, 0, 0x0C, 0x0C],
    ",": [0, 0, 0, 0, 0x0C, 0x04, 0x08],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    ":": [0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0],
    ";": [0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08],
    "!": [0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04],
    "?": [0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04],
    "-": [0, 0, 0, 0x0E, 0, 0, 0],
    "/": [0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    "%": [0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13],
    "&": [0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D],
    "$": [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    '"': [0x0A, 0x0A, 0x0A, 0, 0, 0, 0],
    "+": [0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0],
    "=": [0, 0, 0x0E, 0, 0x0E, 0, 0],
    "|": [0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, color, align="left"):
        s = s.upper()  # the 5x7 font carries capitals only
        if align == "center":
            x -= self.text_width(s, scale) // 2
        elif align == "right":
            x -= self.text_width(s, scale)
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, FONT[" "])
            ox = x + ci * 6 * scale
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(ox + col * scale, y + row * scale,
                                  scale, scale, color)

    def wrap(self, s, scale, max_w):
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(typ, data):
            c = struct.pack(">I", len(data)) + typ + data
            c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
            return c

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", ihdr)
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


def draw_scene(cv):
    """Dusk over the Gulf: sky, sun, sea, Kuwait Towers, drone, blast glow."""
    top, bottom = 104, 400
    bands = [(30, 42, 82), (58, 52, 94), (122, 59, 92),
             (178, 80, 58), (232, 114, 42)]
    band_h = (330 - top) // len(bands) + 1  # sky 104..330; sea covers overlap
    for i, color in enumerate(bands):
        cv.rect(0, top + i * band_h, W, band_h, color)
    # sun with glow, low over the water
    cv.circle(700, 302, 58, (244, 140, 46))
    cv.circle(700, 302, 40, (255, 209, 102))
    # sea
    cv.rect(0, 330, W, 70, (18, 53, 91))
    for yy, x0, ln in [(338, 60, 180), (350, 700, 220), (362, 200, 260),
                       (374, 560, 300), (386, 120, 200), (392, 760, 180)]:
        cv.rect(x0, yy, ln, 2, (46, 94, 140))
    # sun reflection column on the water
    for yy in range(332, 398, 6):
        cv.rect(688, yy, 26, 3, (232, 184, 75))
    # Kuwait Towers silhouette (three needle towers with spheres)
    for tx, base, top_y, r in [(150, 360, 205, 16), (205, 360, 245, 12),
                               (255, 360, 265, 10)]:
        cv.rect(tx - 3, top_y, 6, base - top_y, (20, 20, 31))
        cv.circle(tx, top_y, r, (20, 20, 31))
        cv.circle(tx, top_y, r - 5, (58, 52, 94))
    cv.rect(120, 348, 180, 12, (20, 20, 31))
    # blast glow on the horizon, right of the towers
    cv.circle(340, 344, 26, (255, 158, 0))
    cv.circle(340, 344, 16, (255, 209, 102))
    cv.circle(340, 344, 8, (255, 243, 176))
    # drone silhouette high in the dusk sky
    dx, dy = 830, 195
    cv.rect(dx - 12, dy - 4, 24, 8, (20, 20, 31))
    cv.rect(dx - 20, dy - 10, 40, 2, (20, 20, 31))
    for rx in (dx - 20, dx + 18):
        cv.circle(rx, dy - 11, 4, (20, 20, 31))
    cv.set(dx + 15, dy + 1, (255, 60, 60))


CARDS = [
    ("GAZA", RED, "HAMAS WEIGHS REPLY AS ISRAEL KILLS 10",
     "Ten dead in Gaza; ceasefire talks hang in the balance."),
    ("USA", BLUE, "STORMS WRECK THANKSGIVING TRAVEL",
     "Macy's 100th parade postponed; 500,000 homes lose power."),
    ("BRITAIN", TEAL, "UK MIGRATION LOWEST SINCE 1997",
     "Net migration falls to its lowest level in nearly three decades."),
    ("CHESS", PURPLE, "GUKESH, SINDAROV DRAW GAME 3",
     "World title match still level after three games."),
    ("USA", BLUE, "TRUMP SEEKS PROBE INTO 'FAKE' GDP",
     "US growth revised up to 4.3%; president calls figures fake."),
    ("FRANCE", DARK, "DEPARDIEU TO FACE RAPE TRIAL",
     "French court orders trial over a 2018 allegation."),
]


def draw_card(cv, x, y, w, h, kicker, color, head, summary):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 6, color)
    cv.text(x + 12, y + 16, kicker, 2, color)
    lines = cv.wrap(head, 2, w - 24)
    for i, ln in enumerate(lines[:2]):
        cv.text(x + 12, y + 42 + i * 18, ln, 2, INK)
    slines = cv.wrap(summary, 2, w - 24)
    for i, ln in enumerate(slines[:3]):
        cv.text(x + 12, y + 86 + i * 18, ln, 2, GRAY)


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.rect(0, 0, W, 104, NAVY)
    cv.text(W // 2, 18, "THE WORLD IN ONE IMAGE", 5, WHITE, "center")
    cv.text(W // 2, 66, "FRIDAY 27 NOVEMBER 2026", 3, GOLD, "center")
    # lead scene
    draw_scene(cv)
    # lead headline
    cv.text(W // 2, 414, "IRAN DRONE STRIKE HITS KUWAIT", 4, INK, "center")
    cv.text(W // 2, 456, "TWO ITALIANS KILLED - TEHRAN DENIES IT", 3, RED,
            "center")
    for i, ln in enumerate(cv.wrap(
            "Two Italian workers were killed in a drone attack on Kuwait. "
            "Officials blame Iran; Tehran denies responsibility.",
            2, 900)):
        cv.text(W // 2, 500 + i * 18, ln, 2, (60, 60, 60), "center")
    cv.rect(48, 548, W - 96, 3, GOLD)
    # six story cards, 2 rows x 3 cols
    for idx, (kicker, color, head, summary) in enumerate(CARDS):
        cx = 32 + (idx % 3) * 328
        cy = 568 + (idx // 3) * 192
        draw_card(cv, cx, cy, 304, 176, kicker, color, head, summary)
    # ticker strip
    cv.rect(0, 944, W, 52, NAVY)
    cv.text(W // 2, 952,
            "EBOLA IN CONGO TOPS 12,000 CASES | EU DEBATES UKRAINE AID",
            2, GOLD, "center")
    cv.text(W // 2, 974,
            "TANKER CAPSIZES OFF IBIZA, ONE DEAD | MUSK: SPACEX SHARES "
            "FOR US KIDS", 2, GOLD, "center")
    # footer
    cv.text(W // 2, 1004, "THE WORLD IN ONE IMAGE - FRIDAY 27 NOVEMBER 2026",
            2, GRAY, "center")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    size = cv.save_png(path)
    print("wrote %s (%d bytes)" % (path, size))
    return path


if __name__ == "__main__":
    build()
