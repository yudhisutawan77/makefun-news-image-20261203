#!/usr/bin/env python3
"""News-image entry for make.fun competition news-image-20261203.

Draws a one-page newspaper front page summing up Thursday
3 December 2026, using only the Python standard library
(no Pillow, no network). Writes a deterministic 1024x1024 PNG.

Stories used (all happened or first reported on 3 Dec 2026):
  - Kim Jong Un arrives in Beijing, first state visit to China,
    the first by a North Korean leader since 1982, meets Xi
    Jinping (BBC / Reuters / AP).
  - India's Lok Sabha passes the Delimitation Bill: 850 seats,
    33% quota for women (The Hindu / Times of India).
  - UN report says Israel committed war crimes in Lebanon (UN).
  - Russian strikes kill 24 across Ukraine; German embassy in
    Kyiv damaged (BBC).
  - US Senate passes the Epstein files bill; it heads to
    President Trump (US Congress reporting).
  - Israeli strike kills two MSF aid workers at a Gaza clinic.
  - Pantone names 'Aqua Splash' its 2027 Colour of the Year.
  - Papua New Guinea MPs reject Bougainville independence bid.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)   # newsprint cream
INK = (22, 22, 20)        # near-black ink
RED = (176, 32, 32)       # masthead red
BLUE = (31, 78, 121)      # kicker blue
TEAL = (8, 122, 116)      # aqua accent
GREY = (112, 108, 98)     # muted grey
LIGHT = (233, 227, 211)   # light panel fill
GOLD = (176, 138, 28)     # thin gold rule

# ---------------------------------------------------------------- font
# 5x7 bitmap font, '#' = ink. All-caps rendering; only the glyphs
# used by this entry are defined.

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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
}

# ---------------------------------------------------------------- canvas


class Canvas:
    """A plain RGB canvas with rectangle / text drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.px[o:o + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(color)
        for yy in range(y0, y1):
            o = self._off(x0, yy)
            self.px[o:o + (x1 - x0) * 3] = row * (x1 - x0)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=3):
        for t in range(thick):
            rr = r - t
            for yy in range(cy - rr, cy + rr + 1):
                dy = yy - cy
                dx = int((rr * rr - dy * dy) ** 0.5)
                self.set(cx - dx, yy, color)
                self.set(cx + dx, yy, color)

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, color):
        """Draw uppercase text; unknown glyphs render as space."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[' '])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_right(self, x_right, y, s, scale, color):
        return self.text(x_right - self.text_width(s, scale), y,
                         s, scale, color)

    def text_centre(self, cx, y, s, scale, color):
        return self.text(cx - self.text_width(s, scale) // 2, y,
                         s, scale, color)

    def para(self, x, y, s, scale, color, max_w, leading=None):
        """Word-wrap a paragraph; returns the y after the last line."""
        if leading is None:
            leading = 7 * scale + 6
        words = s.split(' ')
        lines = []
        cur = ''
        for word in words:
            trial = (cur + ' ' + word).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        yy = y
        for line in lines:
            self.text(x, yy, line, scale, color)
            yy += leading
        return yy


# ---------------------------------------------------------------- png


def png_bytes(cv):
    """Encode the canvas as a deterministic PNG (no ancillary chunks)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 6))
            + chunk(b'IEND', b''))


# ---------------------------------------------------------------- output


def resolve_output():
    """ENTRY_OUT (file or dir) -> MAKEFUN_OUTPUT_DIR -> /output/entry.png
    -> ./entry.png. Mirrors the grader's expectations."""
    entry_out = os.environ.get('ENTRY_OUT')
    if entry_out:
        if os.path.isdir(entry_out) or not entry_out.endswith('.png'):
            return os.path.join(entry_out, 'entry.png')
        return entry_out
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if out_dir:
        if out_dir.endswith('.png'):
            return out_dir
        return os.path.join(out_dir, 'entry.png')
    if os.path.isdir('/output'):
        return '/output/entry.png'
    return os.path.join(os.getcwd(), 'entry.png')


# ---------------------------------------------------------------- pictograms


def draw_train(cv, x, y, w, h):
    """Armoured train arriving: body, windows, wheels, smoke."""
    cv.rect(x, y + h // 3, w, h // 2, BLUE)
    cv.rect(x, y + h // 3 - 14, w // 2, 14, BLUE)
    cv.rect(x + 8, y + h // 3 + 10, w // 5, h // 5, PAPER)
    cv.rect(x + w // 3 + 6, y + h // 3 + 10, w // 5, h // 5, PAPER)
    cv.rect(x + 2 * w // 3 + 4, y + h // 3 + 10, w // 5, h // 5, PAPER)
    cv.hline(x, y + h - 12, w, INK, 4)
    for wx in (x + 22, x + w // 2, x + w - 26):
        cv.disc(wx, y + h - 8, 9, INK)
        cv.disc(wx, y + h - 8, 4, PAPER)
    cv.disc(x + w - 20, y + 6, 6, GREY)
    cv.disc(x + w - 42, y - 2, 7, GREY)


def draw_parliament(cv, x, y, w, h):
    """Parliament house: pediment, columns, steps."""
    cv.rect(x + w // 2 - 4, y, 8, 10, INK)
    cv.disc(x + w // 2, y + 2, 5, GOLD)
    for i in range(5):  # pediment rows, narrowing upward
        ww = w - i * (w // 6)
        cv.rect(x + (w - ww) // 2, y + 12 + i * 9, ww, 9, RED)
    for i in range(4):
        cx = x + 14 + i * (w - 28) // 3
        cv.rect(cx - 5, y + 58, 10, h - 78, INK)
    cv.rect(x, y + h - 20, w, 8, INK)
    cv.rect(x - 6, y + h - 10, w + 12, 8, INK)


def draw_globe(cv, x, y, w, h):
    """Globe: circle, meridians, two land blobs."""
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 2 - 4
    cv.disc(cx, cy, r, BLUE)
    cv.ring(cx, cy, r, INK, 3)
    cv.disc(cx - r // 3, cy - r // 4, r // 4, TEAL)
    cv.disc(cx + r // 3, cy + r // 5, r // 5, TEAL)
    cv.rect(cx - 2, cy - r, 4, 2 * r, PAPER)
    cv.hline(cx - r, cy, 2 * r, PAPER, 3)


def draw_burst(cv, x, y, w, h):
    """Strike burst: radiating shards over a skyline."""
    cx, cy = x + w // 2, y + h // 2 - 6
    for k in range(10):
        ang = k * 36
        dx = int(34 * _cos(ang))
        dy = int(34 * _sin(ang))
        cv.rect(cx - 2, cy - 2, 5, 5, RED)
        cv.rect(cx + dx - 3, cy + dy - 3, 7, 7, RED if k % 2 else GOLD)
    cv.rect(x + 6, y + h - 26, 18, 26, INK)
    cv.rect(x + 30, y + h - 18, 14, 18, INK)
    cv.rect(x + 50, y + h - 30, 20, 30, INK)


def _cos(deg):
    import math
    return math.cos(math.radians(deg))


def _sin(deg):
    import math
    return math.sin(math.radians(deg))


def draw_dome(cv, x, y, w, h):
    """Capitol dome: dome, drum, columns, steps."""
    cx = x + w // 2
    for r in range(4, w // 2, 6):
        cv.rect(cx - r, y + 26 - r // 2, 2 * r, 4, INK)
    cv.rect(cx - 3, y + 2, 6, 12, GOLD)
    cv.disc(cx, y + 4, 4, GOLD)
    cv.rect(x + 8, y + 34, w - 16, 10, INK)
    for i in range(4):
        ccx = x + 16 + i * (w - 32) // 3
        cv.rect(ccx - 4, y + 44, 8, h - 64, INK)
    cv.rect(x, y + h - 20, w, 8, INK)
    cv.rect(x - 6, y + h - 10, w + 12, 8, INK)


# ---------------------------------------------------------------- layout

MARGIN = 36
INNER = W - 2 * MARGIN  # 952


def draw_masthead(cv):
    cv.hline(MARGIN, 30, INNER, INK, 4)
    cv.text_centre(W // 2, 44, 'THE WORLD TODAY', 10, INK)
    cv.hline(MARGIN, 126, INNER, RED, 5)
    cv.hline(MARGIN, 134, INNER, INK, 2)
    cv.text(MARGIN, 146, 'THURSDAY, 3 DECEMBER 2026', 3, RED)
    cv.text_right(W - MARGIN, 146, 'THE DAY IN ONE PAGE', 3, INK)


def draw_lead(cv):
    y = 186
    cv.rect(MARGIN, y, INNER, 208, LIGHT)
    cv.rect(MARGIN, y, INNER, 208, INK)  # placeholder border pass
    cv.rect(MARGIN + 3, y + 3, INNER - 6, 202, LIGHT)
    cv.text(MARGIN + 24, y + 18, 'BEIJING  -  DIPLOMACY', 3, BLUE)
    cv.text(MARGIN + 24, y + 52, 'KIM MEETS XI IN BEIJING', 6, INK)
    cv.para(MARGIN + 24, y + 100,
            "Kim Jong Un arrives by armoured train for his first "
            "state visit to China, the first by a North Korean "
            "leader in 44 years.", 3, INK, 600)
    draw_train(cv, W - MARGIN - 250, y + 96, 226, 84)
    cv.text(W - MARGIN - 250, y + 182, 'FIRST STATE VISIT', 2, GREY)


def _story_block(cv, x, y, w, h, kicker, headline, deck, pictogram):
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x, y, w, 3, RED)
    cv.text(x + 18, y + 16, kicker, 2, BLUE)
    cv.text(x + 18, y + 40, headline, 4, INK)
    cv.hline(x + 18, y + 76, w - 36, GREY, 1)
    cv.para(x + 18, y + 88, deck, 3, INK, w - 178)
    pictogram(cv, x + w - 138, y + 82, 120, 104)


def draw_grid(cv):
    y0 = 410
    row_h = 200
    col_w = (INNER - 12) // 2
    stories = [
        ('INDIA  -  PARLIAMENT', 'PARLIAMENT GROWS',
         'Lok Sabha passes Delimitation Bill: 850 seats, 33% for women.',
         draw_parliament),
        ('LEBANON  -  UNITED NATIONS', 'UN: WAR CRIMES',
         'UN report says Israel committed war crimes in Lebanon.',
         draw_globe),
        ('UKRAINE  -  WAR', 'KYIV UNDER FIRE',
         'Russian strikes kill 24; German embassy in Kyiv damaged.',
         draw_burst),
        ('UNITED STATES  -  CONGRESS', 'FILES BILL PASSES',
         'Senate passes Epstein files bill; it heads to Trump.',
         draw_dome),
    ]
    for i, (kicker, headline, deck, pic) in enumerate(stories):
        x = MARGIN + (i % 2) * (col_w + 12)
        y = y0 + (i // 2) * (row_h + 12)
        _story_block(cv, x, y, col_w, row_h, kicker, headline, deck, pic)


def draw_bottom(cv):
    y = 838
    cv.hline(MARGIN, y, INNER, GOLD, 3)
    items = [
        ('GAZA  -  AID WORKERS',
         "Strike kills two MSF aid workers in Gaza."),
        ('CULTURE  -  PANTONE',
         "Pantone names 'Aqua Splash' its 2027 color."),
        ('PACIFIC  -  BOUGAINVILLE',
         'PNG MPs say no to Bougainville independence.'),
    ]
    col_w = INNER // 3
    for i, (kicker, text) in enumerate(items):
        x = MARGIN + i * col_w
        cv.text(x, y + 16, kicker, 2, RED)
        cv.para(x, y + 40, text, 3, INK, col_w - 24)
        if i == 1:
            cv.rect(x + 220, y + 12, 26, 26, INK)
            cv.rect(x + 222, y + 14, 22, 22, TEAL)


def draw_footer(cv):
    cv.hline(MARGIN, 962, INNER, INK, 2)
    cv.text_centre(W // 2, 974,
                   'REPORTED ON 3 DECEMBER 2026  -  SOURCES: BBC, REUTERS, AP',
                   2, GREY)


def main():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_grid(cv)
    draw_bottom(cv)
    draw_footer(cv)
    data = png_bytes(cv)
    out = resolve_output()
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out, 'wb') as fh:
        fh.write(data)
    print('wrote %s (%d bytes)' % (out, len(data)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
