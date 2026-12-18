#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread.

Draws one original picture with the Python standard library only:
a tiny, earnest kitchen robot, dusted in flour with its chef hat
knocked sideways, proudly holding a hilariously lopsided sourdough
loaf -- far bigger than itself -- high overhead on a tray.
Writes /output/entry.png (1024x1024), creating the directory if
needed, plus a copy under MAKEFUN_OUTPUT_DIR when that environment
variable is set, and falls back to ./entry.png when /output is not
writable.  Deterministic, no network, no embedded imagery: every
shape is drawn by this code.
"""

import math
import os
import struct
import zlib

SS = 2                      # supersampling factor
W = H = 1024
CW = W * SS

CREAM_BG = (168, 205, 196)
PEACH_BG = (244, 214, 168)
ARCH = (255, 243, 214)
ARCH_EDGE = (214, 138, 84)
FLOOR = (196, 120, 70)
FLOOR_D = (168, 96, 54)
COUNTER = (222, 152, 92)
SHADOW = (214, 154, 96)
TEAL = (64, 166, 160)
TEAL_D = (42, 128, 126)
TEAL_L = (120, 205, 196)
METAL = (238, 244, 240)
METAL_D = (196, 214, 210)
INK = (43, 46, 64)
EYE = (35, 40, 58)
CHEEK = (250, 150, 140)
HEART = (244, 96, 96)
HAT = (255, 253, 248)
HAT_D = (232, 226, 214)
CRUST = (214, 138, 62)
CRUST_D = (176, 102, 42)
CRUST_L = (238, 176, 96)
SCORE = (250, 226, 176)
TRAY = (150, 160, 172)
TRAY_D = (110, 120, 134)
WHITE = (255, 255, 255)
FLOUR = (255, 252, 244)
STEAM = (255, 255, 255)
SPARK = (255, 196, 64)
APRON = (255, 248, 232)
APRON_D = (240, 222, 192)
RED = (232, 84, 74)

canvas = bytearray(CW * CW * 3)


def _span(y, x0, x1, color):
    """Fill one supersampled scanline span, clipped to the canvas."""
    if y < 0 or y >= CW:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    base = (y * CW + x0) * 3
    row = bytes(color) * (x1 - x0 + 1)
    canvas[base:base + len(row)] = row


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _span(y, int(x0 * SS), int(x1 * SS), color)


def ellipse(cx, cy, rx, ry, color):
    y0 = int((cy - ry) * SS)
    y1 = int((cy + ry) * SS)
    for y in range(y0, y1 + 1):
        fy = (y / SS - cy) / ry
        if abs(fy) > 1:
            continue
        dx = rx * math.sqrt(1 - fy * fy)
        _span(y, int((cx - dx) * SS), int((cx + dx) * SS), color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    circle(x0 + r, y0 + r, r, color)
    circle(x1 - r, y0 + r, r, color)
    circle(x0 + r, y1 - r, r, color)
    circle(x1 - r, y1 - r, r, color)


def polygon(points, color):
    """Scanline fill of a simple polygon (output-pixel coordinates)."""
    ys = [p[1] for p in points]
    y0 = int(min(ys) * SS)
    y1 = int(max(ys) * SS)
    n = len(points)
    for y in range(y0, y1 + 1):
        fy = y / SS
        nodes = []
        for i in range(n):
            ax, ay = points[i]
            bx, by = points[(i + 1) % n]
            if (ay <= fy < by) or (by <= fy < ay):
                nodes.append(ax + (fy - ay) * (bx - ax) / (by - ay))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(y, int(nodes[i] * SS), int(nodes[i + 1] * SS), color)


def capsule(ax, ay, bx, by, r, color):
    """Thick round-capped line segment, stamped with small circles."""
    dist = math.hypot(bx - ax, by - ay)
    steps = max(2, int(dist / max(2.0, r * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        circle(ax + (bx - ax) * t, ay + (by - ay) * t, r, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, color)


def bezier(p0, p1, p2, p3, width, color):
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
             + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
        y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
             + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
        circle(x, y, width / 2, color)


def sparkle(cx, cy, r, color):
    polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22),
             (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
             (cx, cy + r), (cx - r * 0.22, cy + r * 0.22),
             (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)], color)


def heart(cx, cy, s, color):
    circle(cx - s * 0.42, cy - s * 0.25, s * 0.5, color)
    circle(cx + s * 0.42, cy - s * 0.25, s * 0.5, color)
    polygon([(cx - s * 0.88, cy - s * 0.05), (cx + s * 0.88, cy - s * 0.05),
             (cx, cy + s * 1.05)], color)


class Rng:
    """Tiny deterministic LCG so flour dust lands identically each run."""

    def __init__(self, seed):
        self.state = seed & 0x7FFFFFFF

    def next(self):
        self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
        return self.state / 0x7FFFFFFF

    def between(self, lo, hi):
        return lo + (hi - lo) * self.next()


def background():
    for y in range(H):
        t = y / (H - 1)
        color = tuple(int(CREAM_BG[i] + (PEACH_BG[i] - CREAM_BG[i]) * t)
                      for i in range(3))
        rect(0, y, W, y + 1, color)
    # Big soft kitchen arch / window glow behind the hero.
    ellipse(512, 470, 392, 420, ARCH_EDGE)
    ellipse(512, 470, 372, 400, ARCH)
    # Floor and the counter the robot stands on.
    rect(0, 884, W - 1, H - 1, FLOOR)
    for x in range(64, W, 128):
        rect(x, 884, x + 5, H - 1, FLOOR_D)
    rect(0, 884, W - 1, 894, FLOOR_D)
    ellipse(512, 906, 330, 42, COUNTER)
    ellipse(512, 898, 330, 42, (236, 174, 110))
    ellipse(512, 902, 210, 26, SHADOW)


def props():
    # Flour sack slumped at the left: folded cuff, heaped flour, and a
    # simple wheat stalk so it reads as a sack, not a jar.
    ellipse(148, 880, 92, 20, FLOUR)
    polygon([(92, 884), (102, 768), (198, 768), (208, 884)], (238, 224, 196))
    ellipse(150, 884, 58, 14, (238, 224, 196))
    rounded_rect(96, 742, 204, 786, 18, (222, 202, 168))
    ellipse(150, 744, 46, 18, FLOUR)
    circle(132, 732, 16, FLOUR)
    circle(162, 736, 13, FLOUR)
    capsule(150, 858, 150, 802, 4, CRUST_D)
    for dy in (0, 16, 32):
        capsule(150, 812 + dy, 132, 798 + dy, 5, SPARK)
        capsule(150, 812 + dy, 168, 798 + dy, 5, SPARK)
    # Rolling pin lying flat on the counter at the right.
    ellipse(862, 884, 104, 15, FLOUR)
    capsule(796, 856, 928, 856, 18, (206, 152, 92))
    capsule(796, 850, 928, 850, 7, (244, 204, 150))
    capsule(762, 856, 796, 856, 9, CRUST_D)
    capsule(928, 856, 962, 856, 9, CRUST_D)


def robot():
    # Little legs straining under the weight: left foot planted, right
    # foot up on tiptoe as the heavy side of the tray drags down.
    capsule(452, 828, 442, 878, 16, TEAL_D)
    capsule(572, 828, 596, 862, 16, TEAL_D)
    ellipse(434, 892, 54, 20, RED)
    ellipse(612, 876, 48, 18, RED)
    ellipse(420, 884, 26, 9, (250, 140, 128))
    ellipse(600, 868, 22, 8, (250, 140, 128))
    # Slim arms stretched high and wide, elbows clear of the body so the
    # silhouette stays readable; the right arm reaches lower, following
    # the tilting tray (mitts are re-drawn over the tray rim).
    capsule(402, 664, 286, 500, 20, TEAL)
    capsule(286, 500, 252, 356, 18, TEAL)
    capsule(622, 664, 738, 512, 20, TEAL)
    capsule(738, 512, 772, 392, 18, TEAL)
    circle(286, 500, 24, TEAL_D)
    circle(738, 512, 24, TEAL_D)
    circle(286, 500, 11, TEAL_L)
    circle(738, 512, 11, TEAL_L)
    # Body: round teal belly in a floury apron.
    ellipse(512, 724, 158, 138, TEAL)
    ellipse(512, 712, 158, 138, TEAL)
    polygon([(424, 648), (600, 648), (636, 842), (388, 842)], APRON)
    ellipse(512, 842, 124, 26, APRON)
    capsule(424, 648, 600, 648, 8, APRON_D)
    rounded_rect(462, 756, 562, 818, 14, APRON_D)
    rounded_rect(472, 766, 552, 808, 10, APRON)
    heart(512, 716, 28, HEART)
    # Red baker's neckerchief knotted over the apron bib.
    polygon([(452, 632), (572, 632), (512, 700)], RED)
    circle(512, 644, 16, (204, 62, 54))
    circle(452, 640, 12, SPARK)
    circle(572, 640, 12, SPARK)
    # Neck ring.
    rounded_rect(472, 596, 552, 636, 14, TEAL_D)
    # Head: wide cream dome, ear knobs, antenna heart.
    circle(330, 500, 34, TEAL)
    circle(694, 500, 34, TEAL)
    circle(330, 500, 17, SPARK)
    circle(694, 500, 17, SPARK)
    rounded_rect(340, 372, 684, 618, 92, METAL)
    rounded_rect(340, 372, 684, 618, 92, METAL)
    ellipse(512, 398, 150, 34, WHITE)
    # Face screen.
    rounded_rect(382, 420, 642, 584, 72, (52, 66, 84))
    ellipse(512, 448, 104, 24, (86, 104, 128))
    # Big earnest eyes, gazing up at the loaf.
    ellipse(452, 500, 34, 44, WHITE)
    ellipse(572, 500, 34, 44, WHITE)
    ellipse(452, 486, 19, 26, EYE)
    ellipse(572, 486, 19, 26, EYE)
    circle(445, 476, 7, WHITE)
    circle(565, 476, 7, WHITE)
    circle(460, 496, 4, WHITE)
    circle(580, 496, 4, WHITE)
    # Raised hopeful brows, sitting just above the eyes.
    arc(452, 462, 30, math.radians(205), math.radians(335), 8, WHITE)
    arc(572, 462, 30, math.radians(205), math.radians(335), 8, WHITE)
    # Rosy cheeks and a big proud open grin (not a tiny nose-like oval).
    ellipse(406, 540, 28, 16, CHEEK)
    ellipse(618, 540, 28, 16, CHEEK)
    ellipse(512, 546, 46, 27, WHITE)
    ellipse(512, 550, 38, 20, (122, 52, 58))
    ellipse(512, 560, 22, 10, HEART)
    rect(476, 528, 548, 540, WHITE)
    # Antenna with a heart tip, wobbling out to the right of the tray.
    capsule(640, 392, 700, 430, 7, TEAL_D)
    heart(712, 442, 22, HEART)


def loaf_and_tray():
    # The hilariously lopsided loaf, one clear comic idea: a small flat
    # shoulder on the left, then one enormous bulge rearing up on the
    # right and drooping over the tray's edge under its own weight.
    # The whole tray tilts down toward that heavy side.
    ellipse(512, 330, 282, 40, CRUST_D)          # baked base shadow
    ellipse(356, 282, 118, 62, CRUST)            # small flat left shoulder
    ellipse(500, 262, 168, 96, CRUST)            # swelling middle
    ellipse(634, 212, 178, 132, CRUST)           # giant right bulge
    ellipse(716, 286, 104, 82, CRUST)            # droop over the edge
    ellipse(758, 336, 58, 52, CRUST)             # hanging drip of dough
    ellipse(646, 168, 128, 76, CRUST_L)          # sunlit crown
    ellipse(420, 248, 96, 48, CRUST_L)
    ellipse(700, 252, 84, 56, CRUST_L)
    # Gentle toasted shading along the underside only -- no dark blobs.
    ellipse(512, 336, 250, 24, CRUST_D)
    ellipse(512, 326, 250, 24, CRUST)
    # Pale scored slashes: short diagonal cuts opening on the surface,
    # each with a thin crisp lip along its upper edge.
    for (x, y, s) in [(368, 262, 32), (492, 224, 38),
                      (618, 188, 42), (716, 244, 32)]:
        capsule(x - s, y + s * 0.38, x + s, y - s * 0.38, 12, SCORE)
        capsule(x - s * 0.8, y + s * 0.38 - 10, x + s * 0.8,
                y - s * 0.38 - 10, 4, CRUST_D)
    # A light dusting of flour still sitting on the crown only.
    rng = Rng(20261217)
    for _ in range(36):
        x = rng.between(330, 760)
        y = rng.between(110, 260)
        if ((x - 545) / 250) ** 2 + ((y - 220) / 115) ** 2 < 1:
            circle(x, y, rng.between(2, 5), FLOUR)
    # Soft steam curls of fresh-baked triumph, clear of the top edge.
    for (x, y) in [(420, 176), (560, 128), (712, 140)]:
        bezier((x, y), (x - 24, y - 30), (x + 24, y - 52),
               (x - 6, y - 78), 12, STEAM)
    # Tray tilted down toward the heavy right side, gripped at both ends.
    polygon([(206, 330), (822, 382), (782, 424), (246, 372)], TRAY)
    polygon([(206, 330), (822, 382), (818, 396), (210, 344)], TRAY_D)
    capsule(222, 338, 806, 388, 7, (205, 214, 226))
    # Red oven mitts clamped over the tray rim -- they pop against the
    # grey tray and the white flour where white gloves vanished.
    for (hx, hy) in [(252, 352), (772, 402)]:
        ellipse(hx, hy, 34, 30, RED)
        circle(hx + (26 if hx < 512 else -26), hy + 12, 15, RED)
        ellipse(hx - 8, hy - 14, 17, 9, (250, 140, 128))
        capsule(hx - 24, hy + 24, hx + 24, hy + 24, 7, WHITE)


def chef_hat():
    # Chef hat knocked sideways off the left ear, clear of the face:
    # three puffs above a tilted band, hanging by one corner.
    ellipse(292, 470, 82, 42, HAT_D)
    circle(238, 446, 44, HAT)
    circle(304, 424, 52, HAT)
    circle(362, 450, 38, HAT)
    ellipse(298, 460, 84, 42, HAT)
    polygon([(214, 468), (378, 440), (386, 488), (224, 516)], HAT)
    capsule(226, 510, 382, 482, 10, HAT_D)
    capsule(240, 478, 368, 454, 5, (244, 238, 226))


def flour_dust():
    rng = Rng(777)
    # Flour ON the robot -- head rim, arms, apron -- in soft patches,
    # not a snowstorm of speckles over the whole picture.
    for _ in range(55):
        x = rng.between(330, 694)
        y = rng.between(380, 850)
        if 390 < x < 634 and 428 < y < 580:
            continue        # keep the earnest face readable
        circle(x, y, rng.between(3, 8), FLOUR)
    # Handprint-ish smears where little hands wiped the apron.
    ellipse(442, 724, 30, 19, FLOUR)
    ellipse(594, 792, 34, 21, FLOUR)
    ellipse(512, 402, 58, 14, FLOUR)
    ellipse(648, 470, 24, 15, FLOUR)
    # Two small puffs where the mitts shook flour loose, nothing more.
    for (x, y, r) in [(196, 470, 20), (224, 492, 13),
                      (838, 470, 21), (810, 494, 13)]:
        circle(x, y, r, FLOUR)
    for _ in range(16):
        circle(rng.between(150, 874), rng.between(180, 760),
               rng.between(2, 4), FLOUR)
    # Sparkles of pride, kept to the corners.
    sparkle(168, 210, 30, SPARK)
    sparkle(862, 196, 34, SPARK)
    sparkle(888, 640, 24, SPARK)
    sparkle(132, 640, 24, SPARK)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            acc_r = acc_g = acc_b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc_r += canvas[i]
                    acc_g += canvas[i + 1]
                    acc_b += canvas[i + 2]
            o = (y * W + x) * 3
            n = SS * SS
            out[o] = acc_r // n
            out[o + 1] = acc_g // n
            out[o + 2] = acc_b // n
    return bytes(out)


def png_bytes(pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    background()
    props()
    robot()
    loaf_and_tray()
    chef_hat()
    flour_dust()
    data = png_bytes(downsample())
    targets = ["/output/entry.png"]
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        targets.append(os.path.join(out_dir, "entry.png"))
    written = []
    for path in targets:
        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
            written.append(path)
        except OSError:
            pass
    if not written:
        with open("entry.png", "wb") as fh:
            fh.write(data)
        written.append("entry.png")
    print("wrote %s (%d bytes, %dx%d)" % (", ".join(written), len(data), W, H))


if __name__ == "__main__":
    main()
