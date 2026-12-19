#!/usr/bin/env python3
"""Night Shift Operator — retro mission patch, drawn fresh with stdlib only.

A giant cream operator head in profile under a clean crescent moon,
screen-print palette (deep teal / cream / signal red), stitched border,
bold two-line lettering readable at sleeve size.
"""
import math
import os
import struct
import zlib

SS = 2                      # supersample factor for anti-aliasing
W = H = 1024
SW, SH = W * SS, H * SS

INK = (8, 32, 40)           # deep teal-black ground
INK2 = (13, 52, 62)         # lighter teal for halftone / shade
CREAM = (246, 234, 205)
RED = (224, 74, 52)         # signal red-orange
TEAL = (64, 196, 182)       # glowing eye / accents
GOLD = (240, 178, 84)

buf = bytearray(SW * SH * 3)


def put(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    y = int(round(y))
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(round(x0)))
    x1 = min(SW - 1, int(round(x1)))
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * SS), int(y1 * SS)):
        span(y, x0 * SS, x1 * SS, c)


def circle(cx, cy, r, c):
    for yy in range(int((cy - r) * SS), int((cy + r) * SS) + 1):
        dy = yy / SS - cy
        dx = math.sqrt(max(0.0, r * r - dy * dy))
        span(yy, (cx - dx) * SS, (cx + dx) * SS, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        dy = (yy / SS - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        span(yy, (cx - dx) * SS, (cx + dx) * SS, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(yy, nodes[i] * SS, nodes[i + 1] * SS, c)


def disc(cx, cy, r, c):
    circle(cx, cy, r, c)


def line(x1, y1, x2, y2, w, c):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist * SS / max(1.0, w * SS * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * r * SS / 6))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        disc(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, c)


def ring(cx, cy, r, w, c):
    arc(cx, cy, r, 0, math.tau, w, c)


# ---- stroke lettering (grid 0..4 wide, 0..6 tall) -------------------------
GLYPH = {
    'N': [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    'I': [[(1, 0), (3, 0)], [(2, 0), (2, 6)], [(1, 6), (3, 6)]],
    'G': [[(4, 1.2), (3.2, 0), (1, 0), (0, 1.2), (0, 4.8), (1, 6), (3.4, 6),
           (4, 5.2), (4, 3.6), (2.4, 3.6)]],
    'H': [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    'T': [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    'S': [[(3.8, 1), (3, 0), (1, 0), (0.2, 1), (0.4, 2.4), (3.6, 3.6),
           (3.8, 5), (3, 6), (1, 6), (0.2, 5)]],
    'F': [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]],
    'O': [[(1, 0), (3, 0), (4, 1.2), (4, 4.8), (3, 6), (1, 6), (0, 4.8),
           (0, 1.2), (1, 0)]],
    'P': [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2.4), (3, 3.2), (0, 3.2)]],
    'E': [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    'R': [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2.4), (3, 3.2), (0, 3.2)],
          [(2.2, 3.2), (4, 6)]],
    'A': [[(0, 6), (2, 0), (4, 6)], [(0.8, 4), (3.2, 4)]],
    '0': [[(1, 0), (3, 0), (4, 1.2), (4, 4.8), (3, 6), (1, 6), (0, 4.8),
           (0, 1.2), (1, 0)]],
    '3': [[(0.4, 0.6), (1.4, 0), (3, 0), (3.8, 1), (3.2, 2.6), (1.8, 3)],
          [(1.8, 3), (3.2, 3.4), (3.8, 5), (3, 6), (1.2, 6), (0.4, 5.4)]],
    ':': [],
}


def text(s, cx, top, height, c, weight=None):
    unit = height / 6.0
    adv = 5.4 * unit
    total = adv * len(s) - 1.4 * unit
    x = cx - total / 2
    w = weight or height * 0.17
    for ch in s:
        if ch == ':':
            disc(x + 2 * unit, top + 1.8 * unit, w * 0.62, c)
            disc(x + 2 * unit, top + 4.2 * unit, w * 0.62, c)
        elif ch != ' ':
            for stroke in GLYPH[ch]:
                for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
                    line(x + ax * unit, top + ay * unit,
                         x + bx * unit, top + by * unit, w, c)
        x += adv
    return total


def star(cx, cy, r, c):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], c)


def draw():
    rect(0, 0, W, H, INK)
    # halftone field, denser toward the top
    for gy in range(28, 700, 34):
        for gx in range(28 + (gy // 34 % 2) * 17, 1000, 34):
            r = 3.2 * (1 - gy / 900)
            if r > 0.8:
                disc(gx, gy, r, INK2)
    # scattered stars
    for (sx, sy, sr) in [(120, 130, 13), (250, 84, 9), (905, 470, 11),
                         (130, 470, 9), (660, 110, 8), (940, 150, 8),
                         (84, 300, 8), (580, 600, 7)]:
        star(sx, sy, sr, GOLD)

    # crescent moon, clean negative-space bite
    circle(796, 252, 148, CREAM)
    circle(862, 208, 128, INK)
    star(742, 330, 17, RED)

    # shoulders / suit
    poly([(150, 768), (215, 648), (330, 596), (520, 596), (640, 652),
          (700, 768)], RED)
    poly([(150, 768), (215, 648), (330, 596), (400, 596), (400, 768)], (196, 58, 40))
    # collar
    poly([(330, 596), (520, 596), (472, 664), (378, 664)], CREAM)
    disc(425, 700, 17, GOLD)
    # chest mission tag: AI, worn like a name plate
    rect(520, 688, 612, 744, CREAM)
    text("AI", 566, 698, 36, INK, weight=7)
    # shoulder seams
    line(252, 660, 300, 768, 8, (196, 58, 40))

    # giant operator head (helmet dome in cream)
    circle(425, 408, 252, CREAM)
    # shade crescent on the left of the dome
    arc(425, 408, 232, math.radians(105), math.radians(255), 34, (226, 208, 170))
    # face visor: deep teal shield on the right of the dome
    ellipse(512, 428, 148, 178, INK)
    ellipse(512, 428, 148, 178, INK)
    arc(512, 428, 160, math.radians(-70), math.radians(70), 10, TEAL)
    # glowing eye slit + star pupil
    line(486, 398, 596, 398, 17, TEAL)
    star(541, 398, 21, CREAM)
    # voice-waveform mouth: the operator is always on the line
    for i, bh in enumerate([16, 34, 52, 34, 16]):
        bx = 492 + i * 26
        line(bx, 528 - bh / 2, bx, 528 + bh / 2, 13, TEAL)
    # cheek light
    disc(458, 472, 12, RED)

    # headset band over the dome + ear cup + mic boom
    arc(425, 408, 272, math.radians(168), math.radians(352), 30, RED)
    circle(196, 452, 62, RED)
    circle(196, 452, 40, INK)
    disc(196, 452, 16, TEAL)
    line(228, 512, 420, 596, 17, RED)
    disc(438, 602, 24, INK)
    ring(438, 602, 24, 8, CREAM)

    # 03:00 badge, top left
    rect(60, 72, 268, 152, RED)
    text("03:00", 164, 90, 44, CREAM, weight=8)

    # lettering block
    rect(64, 768, 960, 776, RED)
    text("NIGHT SHIFT", 512, 792, 84, CREAM)
    text("OPERATOR", 512, 896, 72, GOLD)
    star(112, 930, 15, RED)
    star(912, 930, 15, RED)

    # stitched patch border (dashed, inset)
    dash, gap, inset, w = 30, 18, 34, 7
    x = inset
    while x < W - inset:
        line(x, inset, min(x + dash, W - inset), inset, w, CREAM)
        line(x, H - inset, min(x + dash, W - inset), H - inset, w, CREAM)
        x += dash + gap
    y = inset
    while y < H - inset:
        line(inset, y, inset, min(y + dash, H - inset), w, CREAM)
        line(W - inset, y, W - inset, min(y + dash, H - inset), w, CREAM)
        y += dash + gap


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(encode_png())


if __name__ == "__main__":
    main()
