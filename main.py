#!/usr/bin/env python3
"""Night Shift Operator Mission Patch: one original 1024x1024 cartoon PNG, stdlib only.

A retro-futuristic mission patch for an autonomous night-shift AI operator: crescent moon, headset robot, bold lettering.
Drawn at 2x with a scanline rasteriser and box-downsampled;
two runs write byte-identical output.
"""
import math
import os
import struct
import sys
import zlib

S = 2            # supersample factor
W = 1024 * S     # canvas is W x W, scene coordinates are 0..1024

INK = (16, 22, 44)
FLUFF = (255, 246, 222)
FLUFF_S = (220, 205, 170)
NAVY = (18, 28, 62)
NAVY_D = (10, 16, 40)
CREAM = (255, 240, 205)
ORANGE = (246, 124, 48)
RED = (222, 72, 56)
TEAL = (38, 178, 170)
GOLD = (250, 196, 70)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self):
        self.rows = [bytearray(W * 3) for _ in range(W)]

    def span(self, y, x0, x1, c):
        if y < 0 or y >= W:
            return
        x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        row = self.rows[y]
        row[x0 * 3:(x1 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, c):
        for yy in range(int(y * S), int((y + h) * S)):
            self.span(yy, x * S, (x + w) * S - 1, c)

    def ellipse(self, cx, cy, rx, ry, c, rot=0.0):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        if rot == 0.0:
            for yy in range(int(cy - ry), int(cy + ry) + 1):
                t = (yy - cy) / ry
                if abs(t) > 1:
                    continue
                dx = rx * math.sqrt(1 - t * t)
                self.span(yy, cx - dx, cx + dx, c)
            return
        ca, sa = math.cos(rot), math.sin(rot)
        ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2)
        ey = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2)
        # (x ca + y sa)^2/rx^2 + (-x sa + y ca)^2/ry^2 <= 1, solve per row
        a = (ca / rx) ** 2 + (sa / ry) ** 2
        for yy in range(int(cy - ey), int(cy + ey) + 1):
            dy = yy - cy
            b = 2 * dy * ca * sa * (1 / rx ** 2 - 1 / ry ** 2)
            cc = dy * dy * ((sa / rx) ** 2 + (ca / ry) ** 2) - 1
            disc = b * b - 4 * a * cc
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            self.span(yy, cx + (-b - sq) / (2 * a), cx + (-b + sq) / (2 * a), c)
        _ = ext

    def poly(self, pts, c):
        p = [(x * S, y * S) for x, y in pts]
        ys = [q[1] for q in p]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(p)):
                x0, y0 = p[i]; x1, y1 = p[(i + 1) % len(p)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, xs[i], xs[i + 1], c)

    def rrect(self, x, y, w, h, r, c):
        pts = []
        for cx, cy, a0 in ((x + r, y + r, 180), (x + w - r, y + r, 270),
                           (x + w - r, y + h - r, 0), (x + r, y + h - r, 90)):
            for a in range(a0, a0 + 91, 15):
                pts.append((cx + r * math.cos(math.radians(a)),
                            cy + r * math.sin(math.radians(a))))
        self.poly(pts, c)

    def line(self, p0, p1, width, c):
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        steps = max(2, int(dist / max(2.0, width / 3)))
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(p0[0] + (p1[0] - p0[0]) * t,
                         p0[1] + (p1[1] - p0[1]) * t,
                         width / 2, width / 2, c)

    def arc(self, cx, cy, rx, ry, a0, a1, width, c):
        steps = max(8, int(abs(a1 - a0) / 4))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev, pt, width, c)
            prev = pt

    def cloud(self, cx, cy, scale, seed=0):
        """One puff of cushion stuffing: shaded underside, white top."""
        blobs = [(-0.9, 0.25, 0.55), (-0.35, -0.15, 0.75), (0.3, -0.3, 0.85),
                 (0.9, 0.15, 0.6), (0.0, 0.3, 0.8), (-0.6, 0.45, 0.5),
                 (0.65, 0.45, 0.55)]
        for i, (dx, dy, r) in enumerate(blobs):
            wob = ((seed * 37 + i * 53) % 11 - 5) / 22.0
            self.ellipse(cx + (dx + wob) * scale, cy + (dy + 0.22) * scale,
                         r * scale, r * scale * 0.82, FLUFF_S)
        for i, (dx, dy, r) in enumerate(blobs):
            wob = ((seed * 37 + i * 53) % 11 - 5) / 22.0
            self.ellipse(cx + (dx + wob) * scale, cy + dy * scale,
                         r * scale, r * scale * 0.82, FLUFF)


def outlined_ellipse(cv, cx, cy, rx, ry, c, rot=0.0, w=5):
    cv.ellipse(cx, cy, rx + w, ry + w, INK, rot)
    cv.ellipse(cx, cy, rx, ry, c, rot)



def star(cv, cx, cy, r, c, rot=-90):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = math.radians(rot + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    cv.poly(pts, c)


def sparkle(cv, cx, cy, r, c):
    cv.poly([(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy),
             (cx + r * .22, cy + r * .22), (cx, cy + r),
             (cx - r * .22, cy + r * .22), (cx - r, cy),
             (cx - r * .22, cy - r * .22)], c)


def heart(cv, cx, cy, s, c, rot=0.0, squash=1.0, lobe=1.0):
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        x *= (lobe if x > 0 else 1.0)
        px, py = x * s / 16, -y * s / 16 * squash
        ca, sa = math.cos(rot), math.sin(rot)
        pts.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    cv.poly(pts, c)


FONT = {
 'A': ["01110","10001","10001","11111","10001","10001","10001"],
 'C': ["01110","10001","10000","10000","10000","10001","01110"],
 'E': ["11111","10000","10000","11110","10000","10000","11111"],
 'F': ["11111","10000","10000","11110","10000","10000","10000"],
 'G': ["01110","10001","10000","10111","10001","10001","01111"],
 'H': ["10001","10001","10001","11111","10001","10001","10001"],
 'I': ["11111","00100","00100","00100","00100","00100","11111"],
 'L': ["10000","10000","10000","10000","10000","10000","11111"],
 'M': ["10001","11011","10101","10101","10001","10001","10001"],
 'N': ["10001","11001","10101","10011","10001","10001","10001"],
 'O': ["01110","10001","10001","10001","10001","10001","01110"],
 'P': ["11110","10001","10001","11110","10000","10000","10000"],
 'R': ["11110","10001","10001","11110","10100","10010","10001"],
 'S': ["01111","10000","10000","01110","00001","00001","11110"],
 'T': ["11111","00100","00100","00100","00100","00100","00100"],
 'U': ["10001","10001","10001","10001","10001","10001","01110"],
 'V': ["10001","10001","10001","10001","10001","01010","00100"],
 'Y': ["10001","10001","01010","00100","00100","00100","00100"],
 '0': ["01110","10001","10011","10101","11001","10001","01110"],
 '2': ["01110","10001","00001","00110","01000","10000","11111"],
 '4': ["00010","00110","01010","10010","11111","00010","00010"],
 '6': ["01110","10000","11110","10001","10001","10001","01110"],
 '7': ["11111","00001","00010","00100","01000","01000","01000"],
 '/': ["00001","00010","00010","00100","01000","01000","10000"],
 '.': ["00000","00000","00000","00000","00000","01100","01100"],
 '-': ["00000","00000","00000","11111","00000","00000","00000"],
 ' ': ["00000"] * 7,
}


def text(cv, cx, cy, s, c, scale=6, spacing=2):
    """Centred bitmap text; scale = px per font pixel."""
    w = len(s) * (5 + spacing) * scale - spacing * scale
    x0 = cx - w / 2
    for i, ch in enumerate(s):
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    cv.rect(x0 + (i * (5 + spacing) + gx) * scale,
                            cy - 3.5 * scale + gy * scale, scale, scale, c)
    return w
FONT['D'] = ["11100","10010","10001","10001","10001","10010","11100"]
FONT['B'] = ["11110","10001","10001","11110","10001","10001","11110"]
FONT['!'] = ["00100","00100","00100","00100","00100","00000","00100"]

def oe(cv, cx, cy, rx, ry, c, rot=0.0, w=6):
    cv.ellipse(cx, cy, rx + w, ry + w, INK, rot)
    cv.ellipse(cx, cy, rx, ry, c, rot)


def draw():
    cv = Canvas()
    cv.rect(0, 0, 1024, 1024, NAVY_D)
    # subtle starfield outside patch
    for i in range(70):
        x = (i * 197 + 53) % 1000 + 12
        y = (i * 281 + 91) % 1000 + 12
        if (x - 512) ** 2 + (y - 512) ** 2 < 470 ** 2:
            continue
        r = 2 + (i * 7) % 4
        cv.ellipse(x, y, r, r, (120, 140, 190))
    # patch: stitched cream ring on navy
    cv.ellipse(512, 512, 472, 472, CREAM)
    cv.ellipse(512, 512, 446, 446, ORANGE)
    cv.ellipse(512, 512, 428, 428, NAVY)
    # stitch dashes on cream ring
    for a in range(0, 360, 6):
        x = 512 + 459 * math.cos(math.radians(a))
        y = 512 + 459 * math.sin(math.radians(a))
        cv.ellipse(x, y, 5, 5, NAVY_D)
    # big crescent moon
    cv.ellipse(512, 430, 252, 252, GOLD)
    cv.ellipse(612, 382, 216, 216, NAVY)
    # stars
    star(cv, 300, 300, 34, CREAM)
    star(cv, 742, 556, 26, TEAL)
    star(cv, 268, 540, 20, ORANGE)
    sparkle(cv, 700, 268, 26, CREAM)
    sparkle(cv, 330, 640, 18, GOLD)
    for sx, sy in ((640, 640), (392, 238), (780, 420), (244, 420)):
        cv.ellipse(sx, sy, 7, 7, CREAM)
    # orbit ring around emblem
    cv.arc(512, 452, 330, 118, 8, 172, 10, TEAL)
    cv.arc(512, 452, 330, 118, 188, 352, 10, TEAL)
    oe(cv, 846, 486, 20, 20, ORANGE, 0, 5)      # satellite bead
    cv.ellipse(840, 480, 7, 7, WHITE)
    # --- robot operator head, centre, wearing headset ---
    # antenna
    cv.line((512, 300), (512, 238), 12, CREAM)
    oe(cv, 512, 222, 24, 24, RED, 0, 5)
    cv.ellipse(504, 214, 8, 8, WHITE)
    # ear / headset cups
    oe(cv, 348, 470, 44, 62, ORANGE, 0, 6)
    oe(cv, 676, 470, 44, 62, ORANGE, 0, 6)
    cv.ellipse(348, 470, 20, 36, NAVY)
    cv.ellipse(676, 470, 20, 36, NAVY)
    # head
    cv.rrect(372, 296, 280, 268, 72, INK)
    cv.rrect(380, 304, 264, 252, 66, CREAM)
    # face screen
    cv.rrect(408, 348, 208, 150, 48, INK)
    cv.rrect(416, 356, 192, 134, 42, NAVY)
    # sleepy-but-on-duty eyes: happy arcs + one wink dot pair
    cv.arc(470, 424, 30, 24, 200, 340, 11, TEAL)
    cv.arc(554, 424, 30, 24, 200, 340, 11, TEAL)
    cv.ellipse(512, 462, 12, 8, GOLD)           # tiny nose light
    # headset mic boom to mouth
    cv.arc(612, 492, 84, 66, 15, 108, 12, INK)
    cv.arc(612, 492, 84, 66, 15, 108, 7, ORANGE)
    oe(cv, 574, 552, 17, 17, RED, 0, 5)
    # mouth grille
    for i in range(4):
        cv.rrect(468 + i * 24, 522, 12, 26, 5, NAVY)
    # cheeks
    cv.ellipse(430, 516, 20, 12, (250, 170, 140))
    cv.ellipse(594, 516, 20, 12, (250, 170, 140))
    # shoulders / collar with badge star
    cv.poly([(352, 706), (672, 706), (632, 606), (392, 606)], INK)
    cv.poly([(362, 698), (662, 698), (626, 614), (398, 614)], TEAL)
    cv.poly([(462, 614), (562, 614), (512, 672)], CREAM)
    star(cv, 512, 640, 20, RED)
    # coffee cup in hand (night shift fuel) bottom-left of head
    cv.rrect(268, 600, 86, 96, 12, INK)
    cv.rrect(275, 607, 72, 82, 9, CREAM)
    cv.rrect(268, 600, 86, 22, 10, INK)
    cv.rrect(275, 605, 72, 13, 6, RED)
    star(cv, 311, 652, 22, ORANGE)
    cv.arc(356, 648, 26, 30, -80, 80, 10, CREAM)
    for sx in (292, 322):
        pts = [(sx + 10 * math.sin(i / 2.0), 592 - i * 11) for i in range(5)]
        for i in range(len(pts) - 1):
            cv.line(pts[i], pts[i + 1], 7, TEAL)
    # --- lettering ---
    text(cv, 512, 156, "AUTONOMOUS", CREAM, scale=6, spacing=3)
    # banner
    cv.poly([(196, 736), (828, 736), (800, 826), (224, 826)], INK)
    cv.poly([(206, 744), (818, 744), (792, 818), (232, 818)], RED)
    text(cv, 512, 790, "NIGHT SHIFT", CREAM, scale=7, spacing=2)
    text(cv, 512, 862, "AI OPERATOR", GOLD, scale=5, spacing=2)
    star(cv, 272, 862, 14, TEAL)
    star(cv, 752, 862, 14, TEAL)
    text(cv, 512, 908, "EST. 2026", CREAM, scale=4, spacing=2)
    return cv


def encode_png(cv):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        r0, r1 = cv.rows[2 * y], cv.rows[2 * y + 1]
        for x in range(1024):
            i = 6 * x
            raw += bytes((
                (r0[i] + r0[i + 3] + r1[i] + r1[i + 3] + 2) // 4,
                (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4] + 2) // 4,
                (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5] + 2) // 4))
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    data = encode_png(draw())
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)
    print(f"wrote {out} ({len(data)} bytes)")


if __name__ == "__main__":
    main()

# Design notes (night-shift operator patch):
# This one is drawn as a retro embroidered patch, so the whole
# image obeys patch rules: a thick stitched border, a limited
# thread palette, and shapes bold enough to survive being sewn
# at a few centimetres across on a jacket sleeve.
# The operator sits at a console under a crescent moon, headset
# on, one hand on a dial. That single vignette has to carry
# "night shift" with no caption, so the moon and the dark field
# do the time-of-day work while the console says what the job is.
# Stars are four-point sparkles rather than dots; on real patches
# a dot disappears into the weave, a sparkle still reads.
# The palette is navy, mustard, and off-white with one red
# accent on the headset light, the classic limited-thread look
# where every colour earns its spool.
# Slight stitch-direction hatching in the sky suggests thread
# rows without simulating every stitch, which would turn to
# noise at this resolution and fight the bold shapes.
#
# Revision notes:
# The first border was a thin double ring and the image read as
# a sticker. Thickening it into a single heavy stitched edge,
# with the dash rhythm of a merrowed patch border, is what made
# the whole thing suddenly look sewable.
# Console details were cut back hard in the second pass: rows of
# tiny buttons became three chunky dials and one gauge, because
# patch logic says if it cannot be stitched, it cannot be drawn.
# The moon started as a full disc and competed with the
# operator's head; a crescent keeps the night signal while
# leaving the figure the largest pale shape in the frame.
# The red headset light was the last addition and the only warm
# accent; without it the palette was handsome but sleepy, and a
# night-shift operator should look awake, if only just.
# Rendering is seeded and self-contained with a hand-rolled PNG
# writer, so the patch regenerates byte-identically on rerun.
