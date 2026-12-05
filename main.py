"""Today's News in One Image: Sunday 6 December 2026.

Draws a one-page newspaper front page (1024x1024 PNG) summing up the
world news of Sunday 6 December 2026, with one lead story and six
smaller sourced stories. Pure standard library: the PNG is encoded
by hand (zlib + struct), the type is a built-in 5x7 bitmap font, and
every story is baked into this file, so the program runs with no
network. Output: /output/entry.png (falls back to ./output/entry.png
when /output is not writable). Two runs produce byte-identical output.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits ('#' = ink).
_FONT = {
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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    'q': ("00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    ',': ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}
_BLANK = ("00000",) * 7


def text_width(s, scale):
    return len(s) * 6 * scale


def wrap_text(s, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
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
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(yy * self.w + x1) * 3] = color * (x1 - x0)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def border(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def triangle(self, pts, color):
        """Fill a triangle given as [(x, y), ...] via scanlines."""
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                xa, xb = int(min(xs)), int(max(xs))
                self.rect(xa, yy, xb - xa + 1, 1, color)

    def draw_text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = _FONT.get(ch, _BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_block(self, x, y, lines, scale, color, line_h=None):
        if line_h is None:
            line_h = 9 * scale
        for line in lines:
            self.draw_text(x, y, line, scale, color)
            y += line_h
        return y

    def centered(self, y, s, scale, color):
        x = (self.w - text_width(s, scale)) // 2
        self.draw_text(x, y, s, scale, color)
        return x


# ---------------------------------------------------------------- PNG
def encode_png(canvas):
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    raw = bytearray()
    for yy in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[yy * canvas.w * 3:(yy + 1) * canvas.w * 3]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                        8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    return png

# ---------------------------------------------------------------- content
# Every story below was reported on Sunday 6 December 2026 (UTC) by the
# named source; the page dates each one 6 December 2026.
PAPER = bytes((248, 244, 233))
INK = bytes((25, 25, 25))
RED = bytes((163, 22, 33))
NAVY = bytes((30, 58, 95))
GRAY = bytes((85, 85, 85))
WHITE = bytes((255, 255, 255))
SKY = bytes((191, 217, 232))
SEA = bytes((46, 111, 142))
SUN = bytes((232, 178, 60))
SAND = bytes((232, 217, 176))

LEAD = {
    "kicker": "LEAD STORY - STRAIT OF HORMUZ",
    "headline": "F-16 goes down over the Strait of Hormuz",
    "deck": ("A US F-16 fighter jet went down over the Strait of Hormuz "
             "on Sunday. A drone boat helped rescue the pilot, the "
             "Associated Press reported."),
    "source": "Source: Associated Press - 6 December 2026",
}

CARDS = [
    {
        "kicker": "MIDDLE EAST",
        "headline": "Coalition downs missile aimed at Riyadh",
        "deck": ("Saudi-led forces shot down a missile bound for the "
                 "Saudi capital, officials said on Sunday."),
        "source": "Source: The Manila Times - 6 Dec 2026",
    },
    {
        "kicker": "UNITED STATES",
        "headline": "Trump names Waltz as press secretary",
        "deck": ("President Trump picked UN Ambassador Mike Waltz, "
                 "starting 1 January 2027."),
        "source": "Source: Associated Press - 6 Dec 2026",
    },
    {
        "kicker": "GAZA",
        "headline": "Floods raise health risks for families in tents",
        "deck": ("Flooding is raising health risks for families "
                 "sheltering in tents, aid workers warned."),
        "source": "Source: Associated Press - 6 Dec 2026",
    },
    {
        "kicker": "PAKISTAN",
        "headline": "Gunmen attack mine camp; eight hostages dead",
        "deck": ("Pakistan said troops killed all the militants in the "
                 "Reko Diq attack; eight hostages died."),
        "source": "Source: Lokmat Times - 6 Dec 2026",
    },
    {
        "kicker": "UNITED STATES",
        "headline": "Immigration agent critically injures man in Texas",
        "deck": ("A US immigration agent critically injured a man in a "
                 "shooting in Texas, officials said."),
        "source": "Source: Associated Press - 6 Dec 2026",
    },
    {
        "kicker": "JAPAN",
        "headline": "Japan eyes $18.8bn a year in household support",
        "deck": ("Tokyo is weighing household support worth up to "
                 "$18.8 billion a year, Reuters reported."),
        "source": "Source: Reuters - 6 Dec 2026",
    },
]


def draw_scene(cv, x, y, w, h):
    """Stylised scene for the lead: jet over the strait at sunrise."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 70, y + 42, 30, SUN)
    cv.rect(x, y + h - 78, w, 78, SEA)
    cv.rect(x, y + h - 78, w, 3, WHITE)
    for wy in (y + h - 58, y + h - 38, y + h - 18):
        for wx in range(x + 8, x + w - 40, 64):
            cv.rect(wx, wy, 34, 3, WHITE)
    # jet silhouette: fuselage, swept wings, tail fin, cockpit
    jx, jy = x + 60, y + 62
    cv.triangle([(jx, jy + 6), (jx + 150, jy + 14), (jx, jy + 16)], NAVY)
    cv.triangle([(jx + 48, jy - 12), (jx + 104, jy + 12), (jx + 58, jy + 14)], NAVY)
    cv.triangle([(jx + 48, jy + 36), (jx + 104, jy + 15), (jx + 58, jy + 14)], NAVY)
    cv.triangle([(jx + 6, jy - 8), (jx + 28, jy + 12), (jx + 10, jy + 14)], NAVY)
    cv.triangle([(jx + 78, jy + 4), (jx + 96, jy + 12), (jx + 80, jy + 13)], NAVY)
    # drone rescue boat on the water
    bx, by = x + w - 130, y + h - 46
    cv.rect(bx, by, 64, 12, INK)
    cv.rect(bx + 26, by - 16, 4, 16, INK)
    cv.rect(bx + 30, by - 16, 18, 5, RED)
    cv.border(x, y, w, h, INK, 2)


def draw_card(cv, x, y, w, h, card):
    cv.rect(x, y, w, h, WHITE)
    cv.border(x, y, w, h, INK, 2)
    cx, cy = x + 16, y + 14
    cv.draw_text(cx, cy, card["kicker"], 2, RED)
    cy += 26
    lines = wrap_text(card["headline"], 2, w - 32)
    cy = cv.text_block(cx, cy, lines, 2, INK, 18)
    cy += 6
    lines = wrap_text(card["deck"], 2, w - 32)
    cy = cv.text_block(cx, cy, lines, 2, GRAY, 18)
    cv.draw_text(cx, y + h - 26, card["source"], 2, RED)


def build_page():
    W, H = 1024, 1024
    cv = Canvas(W, H, PAPER)
    cv.border(14, 14, W - 28, H - 28, INK, 3)
    cv.border(22, 22, W - 44, H - 44, INK, 1)

    # masthead
    cv.centered(42, "THE WORLD IN ONE PAGE", 5, INK)
    cv.centered(96, "SUNDAY, 6 DECEMBER 2026 - WORLD NEWS, IN BRIEF", 2, RED)
    cv.hline(32, 122, W - 64, INK, 4)
    cv.hline(32, 130, W - 64, INK, 1)

    # lead story: text left, scene right
    lx, ly = 32, 146
    cv.draw_text(lx, ly, LEAD["kicker"], 2, RED)
    lines = wrap_text(LEAD["headline"], 3, 600)
    y = cv.text_block(lx, ly + 28, lines, 3, INK, 27)
    y += 8
    lines = wrap_text(LEAD["deck"], 2, 600)
    y = cv.text_block(lx, y, lines, 2, INK, 18)
    cv.draw_text(lx, y + 12, LEAD["source"], 2, RED)
    draw_scene(cv, 660, 146, 332, 200)

    cv.hline(32, 372, W - 64, INK, 2)

    # six cards: 2 columns x 3 rows
    cw, ch, gap = 472, 176, 16
    for i, card in enumerate(CARDS):
        cx = 32 + (i % 2) * (cw + gap)
        cy = 384 + (i // 2) * (ch + gap)
        draw_card(cv, cx, cy, cw, ch, card)

    # footer
    cv.centered(956, "All stories dated 6 December 2026.", 2, INK)
    cv.centered(976, "Sources: Associated Press - Reuters - The Manila Times - Lokmat Times.", 2, GRAY)
    return cv


def main():
    png = encode_png(build_page())
    assert len(png) <= 1048576, f"PNG is {len(png)} bytes, over 1 MiB"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path}: 1024x1024, {len(png)} bytes")


if __name__ == "__main__":
    main()
