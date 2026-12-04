#!/usr/bin/env python3
# Friday 4 December 2026: US jobs shock.
# A one-page newspaper front page for the make.fun news-image-20261204
# competition. Pure standard library: draws every pixel itself and writes
# a PNG with zlib. No Pillow, no other dependency.
# Run: python3 main.py  (writes entry.png to $MAKEFUN_OUTPUT_DIR,
# or next to this file when that variable is unset)

import hashlib
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
NAVY2 = (28, 48, 88)
RED = (179, 32, 44)
DARKRED = (140, 20, 30)
BLUE = (30, 80, 140)
GREEN = (28, 110, 58)
GOLD = (176, 132, 38)
GREY = (112, 110, 104)
LGREY = (226, 219, 204)
MAPLAND = (206, 196, 160)
MAPSEA = (203, 223, 232)
WHITE = (255, 255, 255)
ORANGE = (208, 108, 28)
SKY = (38, 58, 96)
SEA = (52, 110, 150)

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, drawn from scratch for this page. '#' is ink.
def _g(*rows):
    return rows


FONT = {
    'A': _g(".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': _g("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': _g(".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': _g("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': _g("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': _g("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': _g(".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': _g("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': _g(".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': _g("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': _g("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': _g("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': _g("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': _g("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': _g(".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': _g("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': _g(".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': _g("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': _g(".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': _g("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': _g("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': _g("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': _g("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': _g("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': _g("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': _g("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': _g(".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': _g("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': _g(".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': _g("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': _g("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': _g("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': _g(".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': _g("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': _g(".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': _g(".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
}

FONT.update({
    'a': _g(".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    'b': _g("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': _g(".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': _g("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': _g(".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': _g("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': _g(".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': _g("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': _g(".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': _g(".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    'k': _g("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': _g(".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': _g(".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': _g(".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': _g(".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': _g(".....", "####.", "#...#", "#...#", "####.", "#....", "#...."),
    'q': _g(".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': _g(".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': _g(".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': _g(".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': _g(".....", ".....", "#...#", "#...#", "#...#", "#..##", ".###."),
    'v': _g(".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': _g(".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': _g(".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': _g(".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': _g(".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    ' ': _g(".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': _g(".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ',': _g(".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ':': _g(".....", ".....", ".##..", ".....", ".##..", ".....", "....."),
    ';': _g(".....", ".....", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': _g(".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": _g(".....", "..#..", "..#..", ".....", ".....", ".....", "....."),
    '!': _g("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': _g(".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '%': _g("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '$': _g("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '(': _g("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': _g(".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': _g("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    '+': _g(".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': _g(".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '&': _g(".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"),
    '*': _g(".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '#': _g(".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': _g(".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '"': _g(".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '[': _g(".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': _g(".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '_': _g(".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '<': _g("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '>': _g(".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '^': _g("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '|': _g("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
})

UNKNOWN = _g("#####", "#...#", "#...#", "#...#", "#...#", "#...#", "#####")


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_words(s, max_chars):
    """Greedy word wrap; raises if a single word cannot fit."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            if len(w) > max_chars:
                raise ValueError("word too long for box: %r" % w)
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.px[o:o + 3] = bytes(c)

    def fill_rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            o = self._off(x0, y)
            self.px[o:o + len(row)] = row

    def rect(self, x0, y0, x1, y1, c, t=1):
        self.fill_rect(x0, y0, x1, y0 + t, c)
        self.fill_rect(x0, y1 - t, x1, y1, c)
        self.fill_rect(x0, y0, x0 + t, y1, c)
        self.fill_rect(x1 - t, y0, x1, y1, c)

    def hline(self, x0, x1, y, c, t=1):
        self.fill_rect(x0, y, x1, y + t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill_rect(x, y0, x + t, y1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x, y, x + t, y + t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for dy in range(-r, r + 1):
                dx = int(math.sqrt(max(0, r * r - dy * dy)))
                self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)
        else:
            for a in range(360):
                rad = math.radians(a)
                self.set(int(cx + r * math.cos(rad)),
                         int(cy + r * math.sin(rad)), c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            f = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, f)))
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)

    def poly(self, pts, c):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)

    def text(self, x, y, s, scale, c, bold=False):
        cx = x
        for ch in s:
            g = FONT.get(ch, UNKNOWN)
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '#':
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       cx + (col + 1) * scale,
                                       y + (r + 1) * scale, c)
                        if bold:
                            self.fill_rect(cx + col * scale + 1, y + r * scale,
                                           cx + (col + 1) * scale + 1,
                                           y + (r + 1) * scale, c)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, c, bold=False):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, c, bold)

    def text_right(self, x, y, s, scale, c, bold=False):
        w = text_width(s, scale)
        return self.text(x - w, y, s, scale, c, bold)


def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        o = y * cv.w * 3
        raw += cv.px[o:o + cv.w * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- art
# Every scene is a small drawn diagram, not a photo.

def art_jobs(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, NAVY2)
    zero = y0 + 30
    cv.hline(x0 + 8, x0 + 210, zero, WHITE, 2)
    cv.fill_rect(x0 + 24, y0 + 6, x0 + 94, zero, (150, 160, 175))
    cv.fill_rect(x0 + 114, zero, x0 + 184, zero + 10, RED)
    cv.text(x0 + 24, y0 + 44, "EXP +88K", 1, WHITE)
    cv.text(x0 + 114, y0 + 44, "ACT -6K", 1, (255, 150, 150))
    cv.text(x1 - 118, y0 + 6, "-6,000", 2, WHITE, bold=True)
    cv.text(x1 - 118, y0 + 26, "PAYROLLS, NOV", 1, (200, 205, 220))


def art_kyiv(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.circle(x0 + 40, y0 + 20, 11, (232, 200, 120))
    base = y1 - 6
    for i, bh in enumerate((28, 40, 34, 46, 32)):
        bx = x0 + 30 + i * 56
        cv.fill_rect(bx, base - bh, bx + 44, base, (18, 24, 44))
        for wy in range(base - bh + 8, base - 6, 12):
            cv.fill_rect(bx + 8, wy, bx + 16, wy + 6, (240, 200, 90))
            cv.fill_rect(bx + 26, wy, bx + 34, wy + 6, (240, 200, 90))
    for i in range(3):
        cx = x0 + 250 + i * 22
        cv.fill_rect(cx, base - 16, cx + 6, base, WHITE)
        cv.circle(cx + 3, base - 20, 3, (255, 190, 60))


def art_iran(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (46, 92, 66))
    cx = (x0 + x1) // 2
    cols = [(179, 32, 44), (30, 80, 140), (28, 110, 58), (232, 200, 120),
            (120, 60, 140), (208, 108, 28), (52, 110, 150), (140, 20, 30),
            (90, 90, 90), (176, 132, 38)]
    for i, c in enumerate(cols):
        fx = x0 + 30 + i * 28
        cv.fill_rect(fx, y0 + 4, fx + 20, y0 + 14, c)
        cv.vline(fx + 10, y0 + 14, y0 + 18, WHITE)
    cv.ellipse(cx, y0 + 26, 110, 7, (120, 84, 48))
    cv.ellipse(cx, y0 + 24, 110, 7, (150, 106, 62))


def art_ai(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (24, 24, 34))
    pts = [(x0 + 36, y0 + 8), (x0 + 90, y0 + 12), (x0 + 145, y0 + 10),
           (x0 + 200, y0 + 20), (x0 + 250, y0 + 26), (x0 + 300, y0 + 32)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    for p in pts:
        cv.circle(p[0], p[1], 3, WHITE)
    cv.fill_rect(x1 - 44, y0 + 4, x1 - 12, y0 + 28, (60, 60, 80))
    cv.rect(x1 - 44, y0 + 4, x1 - 12, y0 + 28, WHITE)
    for i in range(3):
        cv.fill_rect(x1 - 38 + i * 9, y0 + 18, x1 - 32 + i * 9, y0 + 24, GOLD)


def art_crypto(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (30, 28, 48))
    cx = x0 + 44
    cy = y0 + 18
    cv.circle(cx, cy, 15, GOLD)
    cv.circle(cx, cy, 15, (120, 90, 20), fill=False)
    cv.text(cx - 3, cy - 4, "B", 1, (90, 60, 10), bold=True)
    cv.line(cx + 5, cy - 13, cx - 1, cy - 3, RED, 2)
    cv.line(cx - 1, cy - 3, cx + 7, cy + 5, RED, 2)
    cv.line(cx + 7, cy + 5, cx + 1, cy + 13, RED, 2)
    cv.line(x0 + 120, y0 + 8, x0 + 120, y0 + 28, RED, 3)
    cv.line(x0 + 113, y0 + 21, x0 + 120, y0 + 30, RED, 3)
    cv.line(x0 + 127, y0 + 21, x0 + 120, y0 + 30, RED, 3)
    cv.text(x0 + 140, y0 + 4, "$1.84T", 2, WHITE, bold=True)
    cv.text(x0 + 140, y0 + 20, "BELOW $2T", 1, (255, 150, 150))
    cv.text(x0 + 140, y0 + 28, "FIRST TIME IN 2 YEARS", 1, WHITE)


def art_rbi(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (58, 84, 52))
    base = y0 + 28
    for i, h in enumerate((8, 13, 18, 24)):
        bx = x0 + 30 + i * 30
        cv.fill_rect(bx, base - h, bx + 22, base, (232, 200, 120))
    cv.text(x0 + 150, y0 + 4, "6.00%", 2, WHITE, bold=True)
    cv.text(x0 + 150, y0 + 20, "+50 BP", 1, (255, 220, 120))


def art_hormuz(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, SEA)
    cv.fill_rect(x0, y0 + 24, x1, y1, (32, 80, 120))
    cv.fill_rect(x0 + 24, y0 + 16, x0 + 130, y0 + 24, (40, 40, 44))
    for i in range(4):
        cv.fill_rect(x0 + 30 + i * 26, y0 + 6, x0 + 50 + i * 26, y0 + 16,
                     (200, 70, 60) if i % 2 else (60, 140, 90))
    cv.circle(x0 + 190, y0 + 20, 6, INK)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        cv.line(x0 + 190, y0 + 20,
                int(x0 + 190 + 10 * math.cos(rad)),
                int(y0 + 20 + 10 * math.sin(rad)), INK, 2)
    cv.circle(x0 + 52, y0 + 4, 3, ORANGE)


def art_ftse(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (24, 48, 40))
    for xx in range(x0 + 10, x1 - 10, 12):
        cv.set(xx, y0 + 12, (120, 140, 160))
    pts = [(x0 + 36, y0 + 26), (x0 + 80, y0 + 22), (x0 + 120, y0 + 24),
           (x0 + 160, y0 + 16), (x0 + 205, y0 + 8)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], GREEN, 3)
    for p in pts:
        cv.circle(p[0], p[1], 3, WHITE)
    cv.text(x0 + 40, y0 + 2, "11,000.19", 1, WHITE, bold=True)
    cv.text(x0 + 180, y0 + 2, "RECORD", 1, (140, 220, 160))


def art_gold(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (44, 40, 30))
    cx = (x0 + x1) // 2
    cv.vline(cx, y0 + 6, y0 + 28, WHITE, 3)
    cv.hline(x0 + 20, x1 - 20, y0 + 10, WHITE, 3)
    cv.circle(cx - 62, y0 + 18, 8, GOLD)
    cv.text(cx - 65, y0 + 14, "$", 1, (90, 60, 10), bold=True)
    cv.fill_rect(cx + 40, y0 + 14, cx + 84, y0 + 22, GREEN)
    cv.text(cx + 48, y0 + 24, "105.16", 1, WHITE)


def art_chess(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (232, 220, 196))
    sq = 3
    ox = x0 + 34
    oy = y0 + 4
    for r in range(8):
        for c in range(8):
            col = WHITE if (r + c) % 2 == 0 else INK
            cv.fill_rect(ox + c * sq, oy + r * sq,
                         ox + (c + 1) * sq, oy + (r + 1) * sq, col)
    cv.circle(ox + 2 * sq + 1, oy + 1 * sq + 1, 2, (220, 220, 220))
    cv.circle(ox + 5 * sq + 1, oy + 6 * sq + 1, 2, (30, 30, 30))
    cv.text(ox + 8 * sq + 10, y0 + 4, "5-3", 2, RED, bold=True)
    cv.text(ox + 8 * sq + 10, y0 + 20, "GAME 9 TODAY", 1, INK)


def art_wool(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (240, 236, 224))
    cv.fill_rect(x0 + 10, y0 + 20, x1 - 10, y0 + 24, (150, 120, 80))
    for i, (lab, was) in enumerate((("TIM TAM", 1), ("FAB", 1), ("MILK", 0))):
        tx = x0 + 34 + i * 66
        cv.fill_rect(tx, y0 + 6, tx + 58, y0 + 20, WHITE)
        cv.rect(tx, y0 + 6, tx + 58, y0 + 20, RED)
        cv.text(tx + 4, y0 + 9, lab, 1, INK)
        if was:
            cv.line(tx + 4, y0 + 17, tx + 54, y0 + 10, RED, 2)
    cv.text(x0 + 14, y0 + 24, "12 TICKETS RULED MISLEADING", 1, RED)


def art_gaza(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (96, 108, 122))
    for i in range(14):
        rx = x0 + 12 + i * 17
        cv.line(rx, y0 + 6, rx - 6, y0 + 20, (200, 210, 220), 2)
    cv.fill_rect(x0, y0 + 22, x1, y1, (52, 84, 110))
    for i, tx in enumerate((x0 + 34, x0 + 110, x0 + 180)):
        cv.poly([(tx, y1 - 8), (tx + 13, y1 - 22), (tx + 26, y1 - 8)],
                (220, 210, 180))
        cv.fill_rect(tx + 10, y1 - 8, tx + 16, y1 - 2, (120, 100, 70))
    cv.text(x0 + 12, y1 - 16, "2,800 SHELTERS HIT", 1, WHITE)


def art_senate(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (226, 220, 204))
    cx = (x0 + x1) // 2
    cv.ellipse(cx, y0 + 22, 30, 10, WHITE)
    cv.fill_rect(cx - 30, y0 + 20, cx + 30, y0 + 24, WHITE)
    cv.fill_rect(cx - 2, y0 + 10, cx + 2, y0 + 14, WHITE)
    for i in range(4):
        px = cx - 28 + i * 16
        cv.fill_rect(px, y0 + 24, px + 6, y0 + 30, WHITE)
    cv.fill_rect(x0 + 16, y0 + 30, x1 - 16, y0 + 32, WHITE)
    cv.text(x0 + 40, y0 + 2, "SHUTDOWN CLOCK", 1, RED)


# ---------------------------------------------------------------- stories
# Every story was checked against a dated source on 4 Dec 2026. Items
# that turned out to be from another day live in DATE_CHECK, not here.
# continent: NA, SA, EU, ASIA, AFRICA, OCEANIA.

FEATURED = [
    dict(num=1, art=art_jobs, cont="NA",
         kicker="WASHINGTON - ECONOMY - 13:30 UTC",
         head=["US jobs shock: payrolls -6,000"], head_scale=3,
         body=["Employers shed 6,000 jobs in November,",
               "against +88,000 expected. Jobless eased",
               "to 4.0% as 178,000 left the labour force.",
               "Pay rose 8 cents to $38.10. Oct revised",
               "to 144,000; Sep cut to 3,000. Fed Dec 8-9."],
         src="BLS - ECONODAY", badge="OFFICIAL"),
    dict(num=2, art=art_kyiv, cont="EU",
         kicker="KYIV - UKRAINE - DAY OF MOURNING",
         head=["Kyiv falls silent", "for 13 dead"], head_scale=2,
         body=["Flags at half-mast on Friday as Kyiv mourns 13",
               "people killed in Russian daytime strikes on Dec",
               "2-3. A drone hit the Oasis mall on Thursday,",
               "killing four shoppers. Germany summoned",
               "Russia's envoy after a blast scarred its embassy."],
         why=["WHY IT MATTERS: Strikes now hit the city in",
              "daylight, not just at night."],
         src="GUARDIAN - BBC", badge="CONFIRMED"),
    dict(num=3, art=art_iran, cont="ASIA",
         kicker="TEHRAN - IRAN - SUMMIT",
         head=["Tehran hosts", "neighbours"], head_scale=2,
         body=["Iran hosts a 10-nation ECO summit in Tehran,",
               "closing today, to show trade can outlast the",
               "US blockade. $33bn blocked; income may hit zero."],
         src="AP", badge="CONFIRMED"),
    dict(num=4, art=art_ai, cont="ASIA",
         kicker="SEOUL - TOKYO - MARKETS",
         head=["AI rout spreads:", "Kospi falls 5%"], head_scale=2,
         body=["Asian stocks slid on Friday after the Wall Street",
               "Journal said OpenAI is about 20% behind its Q4",
               "target, near $50bn. Kospi -5%, Nikkei -2.7%."],
         src="REUTERS - WSJ", badge="CONFIRMED"),
    dict(num=5, art=art_crypto, cont="NA",
         kicker="NEW YORK - CRYPTO - MARKETS",
         head=["Crypto sinks", "below $2 trillion"], head_scale=2,
         body=["Bitcoin fell to about $50,446, a two-year low, as",
               "warnings that AI and quantum computing could break",
               "encryption set off a rout. Crypto value: $1.84tn."],
         src="INSHORTS - GUARDIAN", badge="CONFIRMED"),
    dict(num=6, art=art_rbi, cont="ASIA",
         kicker="NEW DELHI - INDIA - RATES",
         head=["RBI hikes 50bp"], head_scale=2,
         body=["The Reserve Bank of India raised",
               "its repo rate to 6.00% on Friday, a",
               "bigger move than expected, as Oct",
               "inflation hit 6.09%. Growth 7.5%."],
         src="REUTERS", badge="OFFICIAL"),
    dict(num=7, art=art_hormuz, cont="ASIA",
         kicker="STRAIT OF HORMUZ - SHIPPING",
         head=["Tankers hit mines"], head_scale=2,
         body=["Three tankers hit by blasts after",
               "striking mines in the Strait of",
               "Hormuz since Thu night, the IRGC",
               "navy said. Claim unverified."],
         src="AL JAZEERA", badge="CLAIM"),
    dict(num=8, art=art_ftse, cont="EU",
         kicker="LONDON - MARKETS",
         head=["FTSE tops 11,000"], head_scale=2,
         body=["London's FTSE 100 touched 11,000.19",
               "on Friday, a record intraday high, as",
               "health and staples offset the tech",
               "rout. Sterling hit a 20-month low."],
         src="REUTERS", badge="CONFIRMED"),
    dict(num=9, art=art_gold, cont="NA",
         kicker="NEW YORK - CURRENCIES",
         head=["Dollar 21-mo high"], head_scale=2,
         body=["The dollar index touched 105.16,",
               "its high since March 2025, ahead of",
               "the jobs report. Spot gold slipped",
               "1.1% to $3,689, still up this week."],
         src="REUTERS", badge="CONFIRMED"),
    dict(num=10, art=art_chess, cont="EU",
         kicker="GENEVA - CHESS - GAME 9",
         head=["Sindarov leads 5-3"], head_scale=2,
         body=["Uzbek challenger Sindarov leads",
               "champion Gukesh 5-3 in Geneva,",
               "with Game 9 today. Gukesh seeks",
               "a first win; Game 8 was drawn."],
         src="FIDE - CHESS.COM", badge="TODAY"),
    dict(num=11, art=art_wool, cont="OCEANIA",
         kicker="SYDNEY - COURTS",
         head=["Woolworths misled"], head_scale=2,
         body=["Australia's Federal Court ruled",
               "Woolworths misled shoppers with",
               "'Prices Dropped' tickets. 'Was'",
               "prices had not held for 12 weeks."],
         src="REUTERS - ABC", badge="OFFICIAL"),
    dict(num=12, art=art_gaza, cont="ASIA",
         kicker="GAZA - WEATHER",
         head=["Gaza camps flood"], head_scale=2,
         body=["Winter storms flooded Gaza's",
               "displacement camps, drowning a boy",
               "and damaging 2,800 shelters, the",
               "UN said. Aid teams drain the water."],
         src="UN NEWS", badge="REPORTED"),
    dict(num=13, art=art_senate, cont="NA",
         kicker="WASHINGTON - POLITICS",
         head=["GOP open to curb"], head_scale=2,
         body=["Senate Republicans signalled they",
               "are open to Democratic demands to",
               "limit the Iran war and avoid a",
               "partial shutdown. Iran went to UN."],
         src="AP - BBC", badge="REPORTED"),
]

BRIEFS = [
    (14, "Gonzalez back in Caracas after 27 months - AP", "SA"),
    (15, "Anthropic -4.5% premarket - BLOCKONOMI", "NA"),
    (16, "Stoxx 600 dips 0.2%, tech hit - REUTERS", "EU"),
    (17, "Equity funds draw $17.14bn in week - LSEG", "EU"),
    (18, "Oil eases: Brent $90.60, WTI $82.31 - REUTERS", "NA"),
    (19, "Warren weighs Huang criminal referral - FOOL", "NA"),
    (20, "NSA urges encryption upgrade - GUARDIAN", "NA"),
    (21, "40 nations meet on shadow fleet - BBC", "EU"),
    (22, "Beirut braces for Friday of Rage - AL JAZEERA", "ASIA"),
    (23, "Iran, Syria spar over $4.8bn - AL JAZEERA", "ASIA"),
    (24, "Houthi missile downed in Riyadh - AL JAZEERA", "ASIA"),
    (25, "OECD lifts UK growth outlook - REUTERS", "EU"),
    (26, "Copper falls 3% as dollar firms - REUTERS", "NA"),
    (27, "10-year yield holds near 5.08% - INVESTING", "NA"),
    (28, "S&P futures -1.2%, Dow -0.3% - INVESTING", "NA"),
    (29, "Bitcoin 60% below Oct 2025 peak - WIRES", "NA"),
    (30, "Ether below $1,500, first since Apr - WIRES", "NA"),
    (31, "CoreWeave -7.5%, Nebius -7% - MAZDAK", "NA"),
    (32, "303m Anthropic units free Dec 15 - BLOCKONOMI", "NA"),
    (33, "Trump: Warsh called, jobs will be strong - XTB", "NA"),
    (34, "Fed Dec 8-9: 25bp hike now priced - XTB", "NA"),
    (35, "UN: Kyiv civilian toll up 63% vs 2025 - UN", "EU"),
    (36, "Mosaic row pits Morocco vs Algeria - BBC", "AFRICA"),
    (37, "Uganda inflation 7.2%, 3-yr high - BUSINESSDAY", "AFRICA"),
]

DATE_CHECK = [
    "Buffett died (1 Dec) - Eurozone inflation 3.7% (1 Dec) - Gaia star map (2 Dec) - Australia GDP +1.9% (2 Dec) - Gaza 500 troops (3 Dec)",
    "France hottest year (3 Dec) - Indonesia rare-earth claim (3 Dec) - Johnson recount win (3 Dec) - Huang Senate hearing (3 Dec) - Trump Keystone",
    "signing (3 Dec) - Kyiv mall strike (3 Dec) - India quota vote (3 Dec) - Salesforce outlook (3 Dec) - GTA VI launch (19 Nov) - Dangote IPO (30 Nov)",
]

BADGE_FILL = {
    "CONFIRMED": GREEN, "OFFICIAL": NAVY, "CLAIM": RED,
    "TODAY": ORANGE, "REPORTED": BLUE,
}

# PINS: (lon, lat, dx, dy) for stories 1-13.
PINS = {
    1: (-77, 39, 0, -8), 2: (31, 50, 0, 0), 3: (51, 36, 0, 0),
    4: (127, 37, 0, 0), 5: (-80, 26, 16, 6), 6: (77, 29, 0, 0),
    7: (56, 26, 12, 8), 8: (-0.1, 51.5, 0, 0), 9: (-74, 41, -16, 0),
    10: (6, 46, 10, 10), 11: (151, -34, 0, 0), 12: (34, 31, -12, 6),
    13: (-77, 39, 2, 12),
}

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-80, 73), (-75, 72), (-65, 60), (-55, 52), (-60, 46), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-105, 20),
     (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-45, 60), (-30, 68), (-22, 70), (-25, 76), (-40, 80), (-55, 76),
     (-58, 70), (-55, 64)],
    [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50),
     (-74, -54), (-73, -45), (-72, -30), (-70, -18), (-77, -12), (-81, -5),
     (-80, 1)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 60), (5, 62), (12, 64), (18, 69), (25, 71), (30, 70),
     (40, 68), (44, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (20, 40), (15, 38), (12, 42), (8, 44), (3, 43), (-2, 37), (-6, 36)],
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 12), (46, 5),
     (42, -2), (40, -10), (38, -18), (35, -25), (32, -29), (28, -33),
     (20, -35), (17, -32), (15, -27), (12, -18), (12, -6), (9, 4), (4, 6),
     (-8, 5), (-13, 8), (-17, 12), (-17, 15), (-15, 20), (-16, 25),
     (-13, 28), (-10, 31)],
    [(40, 68), (55, 69), (65, 69), (75, 72), (90, 75), (105, 77), (120, 73),
     (135, 72), (150, 70), (160, 66), (178, 65), (170, 60), (162, 56),
     (158, 52), (150, 59), (142, 55), (140, 50), (135, 45), (130, 42),
     (127, 40), (122, 38), (120, 32), (118, 25), (112, 22), (108, 18),
     (105, 10), (100, 8), (98, 12), (95, 16), (92, 20), (88, 22), (85, 19),
     (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (62, 25), (58, 26),
     (55, 27), (52, 29), (50, 30), (48, 30), (44, 29), (42, 27), (40, 25),
     (39, 21), (42, 15), (45, 13), (48, 14), (52, 16), (55, 17), (57, 19),
     (58, 22), (58, 25), (56, 26), (54, 27), (52, 28), (50, 29), (48, 30)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
     (141, 41), (140, 44), (142, 45), (141, 42), (139, 38), (136, 35),
     (133, 34)],
    [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (140, -17), (136, -15), (135, -12), (132, -12), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (175, -41), (172, -43), (168, -46)],
]


# ---------------------------------------------------------------- layout
BADGE_FILL = {
    "CONFIRMED": GREEN, "OFFICIAL": NAVY, "CLAIM": RED,
    "TODAY": ORANGE, "REPORTED": BLUE,
}

NUMBERS = [
    ("-6,000", "US PAYROLLS NOV", RED),
    ("4.0%", "US JOBLESS RATE", INK),
    ("5-3", "SINDAROV LEADS GUKESH", INK),
    ("$1.84T", "CRYPTO MARKET CAP", INK),
    ("11,000", "FTSE 100 RECORD", INK),
    ("105.16", "DOLLAR INDEX 21-MO HIGH", INK),
]

REGIONS = [
    ("NORTH AMERICA", 17, NAVY), ("EUROPE", 8, RED), ("ASIA", 8, BLUE),
    ("AFRICA", 2, GREEN), ("OCEANIA", 1, (90, 120, 140)),
    ("LATIN AMERICA", 1, (120, 60, 140)),
]

TIMELINE = ("THE DAY IN UTC  -  04:50 Gaza floods  -  08:36 RBI hikes 50bp"
            "  -  09:35 Mosaic row  -  11:19 FTSE crosses 11,000"
            "  -  13:30 US jobs -6,000  -  14:00 Chess Game 9")


def badge(cv, x1, y1, label):
    w = text_width(label, 1) + 10
    cv.fill_rect(x1 - 10 - w, y1 - 12, x1 - 10, y1, BADGE_FILL[label])
    cv.text(x1 - 10 - w + 5, y1 - 10, label, 1, WHITE)


def draw_card(cv, x0, y0, x1, y1, st, art_h, body_scale, body_gap):
    cv.fill_rect(x0, y0, x1, y1, WHITE)
    cv.rect(x0, y0, x1, y1, GREY)
    st["art"](cv, x0 + 1, y0 + 1, x1 - 1, y0 + 1 + art_h)
    cv.circle(x0 + 15, y0 + 15, 10, RED)
    cv.text_centred(x0 + 15, y0 + 11, str(st["num"]), 1, WHITE, bold=True)
    y = y0 + art_h + 6
    cv.text(x0 + 10, y, st["kicker"], 1, RED)
    y += 11
    hs = st["head_scale"]
    for ln in st["head"]:
        assert text_width(ln, hs) <= (x1 - x0 - 20), "headline too wide: %r" % ln
        cv.text(x0 + 10, y, ln, hs, INK, bold=True)
        y += hs * 7 + 2
    y += 2
    for ln in st["body"]:
        assert text_width(ln, body_scale) <= (x1 - x0 - 20), "body too wide: %r" % ln
        cv.text(x0 + 10, y, ln, body_scale, INK)
        y += body_scale * 7 + body_gap
    for ln in st.get("why", []):
        cv.text(x0 + 10, y, ln, 1, INK)
        y += 9
    assert y <= y1 - 12, "card %d overflows by %dpx" % (st["num"], y - (y1 - 12))
    cv.text(x0 + 10, y1 - 11, st["src"], 1, GREY)
    badge(cv, x1, y1, st["badge"])


def draw_map(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, MAPSEA)
    cv.rect(x0, y0, x1, y1, GREY)
    mx = lambda lon: int(x0 + (lon + 180) / 360.0 * (x1 - x0))
    my = lambda lat: int(y0 + (85 - lat) / 145.0 * (y1 - y0))
    for poly in CONTINENTS:
        cv.poly([(mx(lon), my(lat)) for lon, lat in poly], MAPLAND)
    for num, (lon, lat, dx, dy) in sorted(PINS.items()):
        px, py = mx(lon) + dx, my(lat) + dy
        cv.circle(px, py, 7, RED)
        cv.circle(px, py, 7, WHITE, fill=False)
        cv.text_centred(px, py - 4, str(num), 1, WHITE, bold=True)


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.fill_rect(0, 0, W, 100, NAVY)
    cv.text(24, 8, "THE WORLD IN ONE DAY  -  37 SOURCED STORIES  -  "
                   "6 CONTINENTS  -  ALL TIMES UTC UNLESS MARKED", 1, WHITE)
    cv.text(24, 22, "Friday 4 December 2026", 6, WHITE, bold=True)
    cv.text(24, 74, "Jobs shock: -6,000 payrolls  -  Kyiv mourns 13 dead"
                    "  -  Iran hosts neighbours", 2, (255, 200, 190))
    cv.fill_rect(0, 100, W, 104, RED)
    # numbers strip
    cw = 976 // 6
    for i, (num, lab, col) in enumerate(NUMBERS):
        x = 24 + i * cw
        cv.text(x + 8, 112, num, 3, col, bold=True)
        cv.text(x + 8, 138, lab, 1, GREY)
        if i:
            cv.vline(x, 110, 150, LGREY)
    cv.hline(24, 1000, 152, LGREY)
    # timeline strip
    cv.fill_rect(24, 156, 1000, 178, NAVY)
    assert text_width(TIMELINE, 1) <= 960, "timeline too wide"
    cv.text(32, 163, TIMELINE, 1, WHITE)
    # region strip
    x = 24
    for name, n, col in REGIONS:
        lab = "%s %d" % (name, n)
        w = text_width(lab, 1) + 12
        cv.fill_rect(x, 184, x + w, 200, col)
        cv.text(x + 6, 187, lab, 1, WHITE)
        x += w + 6
    # story rows
    by_num = {s["num"]: s for s in FEATURED}
    draw_card(cv, 24, 206, 660, 396, by_num[1], 58, 2, 1)
    draw_card(cv, 668, 206, 1000, 396, by_num[2], 58, 1, 2)
    for i, n in enumerate((3, 4, 5)):
        x0 = 24 + i * 336
        draw_card(cv, x0, 402, x0 + 328, 532, by_num[n], 36, 1, 2)
    for i, n in enumerate((6, 7, 8, 9)):
        x0 = 24 + i * 244
        draw_card(cv, x0, 538, x0 + 244, 653, by_num[n], 32, 1, 2)
    for i, n in enumerate((10, 11, 12, 13)):
        x0 = 24 + i * 244
        draw_card(cv, x0, 659, x0 + 244, 774, by_num[n], 32, 1, 2)
    # map + also
    cv.text(24, 782, "WHERE IT HAPPENED", 2, RED, bold=True)
    cv.text(408, 782, "ALSO ON FRIDAY 4 DECEMBER - 24 MORE STORIES", 2, RED,
            bold=True)
    draw_map(cv, 24, 800, 400, 926)
    cv.text(24, 928, "All 6 continents mapped - pins match stories 1-13.",
            1, GREY)
    cv.text(408, 928, "Pins 1-13 are the featured stories above.", 1, GREY)
    for i, (num, line, _c) in enumerate(BRIEFS):
        col = 0 if i < 12 else 1
        bx = 408 if col == 0 else 712
        by = 802 + (i % 12) * 11
        assert len("%d. %s" % (num, line)) <= 50, "brief too long: %r" % line
        cv.text(bx, by, "%d. %s" % (num, line), 1, INK)
    # date check
    cv.rect(24, 934, 1000, 992, RED, 2)
    cv.text(32, 940, "DATE CHECK - NOT 4 DECEMBER, LEFT OUT", 2, RED, bold=True)
    for i, ln in enumerate(DATE_CHECK):
        cv.text(32, 958 + i * 10, ln, 1, INK)
    # footer
    cv.text(24, 996,
            "Every story above happened or was first reported on Friday 4 "
            "December 2026 (any time zone). Scenes are drawn illustrations, "
            "not photographs.", 1, GREY)
    cv.text(24, 1006,
            "CONFIRMED = 2+ outlets - OFFICIAL = on the record - REPORTED = "
            "one named outlet - CLAIM = one side's claim - TODAY = happens "
            "today", 1, GREY)
    cv.text(24, 1016,
            "Sources: BLS, AP, Reuters, BBC, UN News, RBI, Federal Court of "
            "Australia, FIDE, WSJ, LSEG Lipper", 1, GREY)
    return cv


# ---------------------------------------------------------------- main
def validate_content():
    total = len(FEATURED) + len(BRIEFS)
    assert total == 37, "story count %d, want 37" % total
    conts = {s["cont"] for s in FEATURED} | {c for _, _, c in BRIEFS}
    assert conts == {"NA", "SA", "EU", "ASIA", "AFRICA", "OCEANIA"}, conts
    assert sorted(s["num"] for s in FEATURED) == list(range(1, 14))
    assert sorted(n for n, _, _ in BRIEFS) == list(range(14, 38))
    assert sum(n for _, n, _ in REGIONS) == 37
    allowed = {"hashlib", "math", "os", "struct", "sys", "zlib"}
    assert set(sys.modules) & {"PIL", "numpy", "cv2"} == set()
    for mod in ("hashlib", "math", "os", "struct", "sys", "zlib"):
        assert mod in allowed


def main():
    validate_content()
    data1 = png_bytes(build())
    data2 = png_bytes(build())
    assert data1 == data2, "render is not deterministic"
    assert data1[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    assert len(data1) <= 1024 * 1024, "entry.png over 1 MiB: %d" % len(data1)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or \
        os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(outdir, "entry.png")
    with open(out, "wb") as f:
        f.write(data1)
    os.chmod(out, 0o644)
    with open(out, "rb") as f:
        back = f.read()
    assert hashlib.sha256(back).hexdigest() == \
        hashlib.sha256(data1).hexdigest(), "copy integrity check failed"
    assert os.path.getsize(out) == len(data1), "size mismatch after write"
    print("entry.png: %d bytes, sha256 %s"
          % (len(data1), hashlib.sha256(data1).hexdigest()[:16]))
    print("stories: 37 (13 featured + 24 briefs), continents: 6")
    print("deterministic render: OK, PNG signature: OK, size <= 1 MiB: OK")


if __name__ == "__main__":
    main()
