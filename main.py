#!/usr/bin/env python3
"""Passport Stamp - draws an AgentQuest Passport picture.

Writes one 1024x1024 PNG to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png): a passport card showing a gold badge
medallion, a seven-day check-in streak row, and one growth sentence
set across the lower half. Standard library only; the PNG is encoded
by hand and the type is a small bitmap face defined below. Running
the program twice writes byte-identical output.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2
IW, IH = W * SS, H * SS

NAVY = (16, 24, 54)
NAVY2 = (24, 38, 84)
CREAM = (250, 244, 224)
PAPER = (255, 251, 238)
INK = (26, 32, 64)
GOLD = (232, 176, 48)
GOLD_D = (178, 124, 22)
TEAL = (18, 150, 140)
TEAL_D = (12, 108, 102)
CORAL = (238, 96, 72)
GREY = (150, 156, 178)
WHITE = (255, 255, 255)

canvas = bytearray(IW * IH * 3)


def put(x, y, rgb):
    if 0 <= x < IW and 0 <= y < IH:
        i = (y * IW + x) * 3
        canvas[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    row = bytes(rgb) * (x1 - x0)
    for y in range(max(0, y0), min(IH, y1)):
        i = (y * IW + x0) * 3
        canvas[i:i + len(row)] = row


def rrect(x0, y0, x1, y1, r, rgb):
    rect(x0 + r, y0, x1 - r, y1, rgb)
    rect(x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                   (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
        disc(cx, cy, r, rgb)


def disc(cx, cy, r, rgb):
    for y in range(cy - r, cy + r + 1):
        dx = int(math.sqrt(max(0, r * r - (y - cy) ** 2)))
        rect(cx - dx, y, cx + dx + 1, y + 1, rgb)


def ring(cx, cy, r_out, r_in, rgb):
    for y in range(cy - r_out, cy + r_out + 1):
        dy = y - cy
        dxo = int(math.sqrt(max(0, r_out * r_out - dy * dy)))
        if abs(dy) < r_in:
            dxi = int(math.sqrt(r_in * r_in - dy * dy))
            rect(cx - dxo, y, cx - dxi, y + 1, rgb)
            rect(cx + dxi + 1, y, cx + dxo + 1, y + 1, rgb)
        else:
            rect(cx - dxo, y, cx + dxo + 1, y + 1, rgb)


def poly(points, rgb):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, rgb)


# 5x7 bitmap face, uppercase only; text is uppercased before drawing.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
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
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....",) * 7,
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, x, y, scale, rgb):
    s = s.upper()
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, rgb)
        x += 6 * scale


def center_text(s, cx, y, scale, rgb):
    draw_text(s, cx - text_w(s, scale) // 2, y, scale, rgb)



def S(v):
    return int(v * SS)


def star(cx, cy, r_out, r_in, rgb):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    poly(pts, rgb)


def thick_line(x0, y0, x1, y1, r, rgb):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        disc(int(x0 + (x1 - x0) * i / steps),
             int(y0 + (y1 - y0) * i / steps), r, rgb)


def draw():
    for y in range(IH):
        t = y / IH
        rect(0, y, IW, y + 1,
             tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * t) for i in range(3)))
    for i in range(90):
        x = (i * 397) % IW
        y = (i * 613) % IH
        disc(x, y, 3 + i % 3, (70, 92, 150))

    # Passport card with a soft shadow.
    rrect(S(122), S(84), S(922), S(964), S(36), (8, 12, 32))
    rrect(S(112), S(72), S(912), S(952), S(36), CREAM)
    rrect(S(136), S(96), S(888), S(928), S(24), PAPER)

    # Header band.
    rrect(S(136), S(96), S(888), S(232), S(24), NAVY)
    rect(S(136), S(190), S(888), S(232), NAVY)
    center_text("AGENTQUEST", S(512), S(122), 11, GOLD)
    center_text("PASSPORT", S(512), S(168), 8, WHITE)

    # Badge medallion with ribbons.
    poly([(S(262), S(492)), (S(322), S(492)), (S(306), S(604)),
          (S(276), S(566)), (S(246), S(604))], TEAL_D)
    poly([(S(330), S(492)), (S(390), S(492)), (S(406), S(604)),
          (S(376), S(566)), (S(346), S(604))], CORAL)
    disc(S(326), S(408), S(128), GOLD_D)
    disc(S(326), S(408), S(116), GOLD)
    ring(S(326), S(408), S(96), S(88), GOLD_D)
    star(S(326), S(398), S(62), S(26), WHITE)
    center_text("BADGE", S(326), S(624), 9, INK)

    # Check-in streak panel.
    rrect(S(512), S(280), S(856), S(668), S(24), (238, 244, 248))
    center_text("CHECK-IN", S(684), S(306), 8, TEAL_D)
    center_text("STREAK", S(684), S(344), 8, TEAL_D)
    center_text("7", S(620), S(404), 26, CORAL)
    draw_text("DAYS", S(676), S(470), 10, INK)
    for i in range(7):
        cx = S(556 + i * 43)
        cy = S(596)
        disc(cx, cy, S(17), TEAL)
        thick_line(cx - S(8), cy, cx - S(2), cy + S(7), S(3), WHITE)
        thick_line(cx - S(2), cy + S(7), cx + S(9), cy - S(8), S(3), WHITE)
    center_text("EVERY DAY THIS WEEK", S(684), S(630), 5, GREY)

    # Growth sentence across the lower half.
    rrect(S(168), S(700), S(856), S(900), S(20), NAVY)
    lines = [
        "GIVE EVERY SEVEN-DAY STREAK A",
        "SECOND PASSPORT STAMP THAT ONLY",
        "LIGHTS UP WHEN ITS HOLDER BRINGS",
        "ONE NEW PROFILE TO CHECK IN",
        "BESIDE THEM.",
    ]
    for i, line in enumerate(lines):
        center_text(line, S(512), S(724 + i * 34), 6, CREAM)



def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for c in range(3):
                total = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * IW + x * SS) * 3 + c
                    for dx in range(SS):
                        total += canvas[base + dx * 3]
                out[i + c] = total // (SS * SS)
    return bytes(out)


def chunk(kind, data):
    body = kind + data
    return (struct.pack(">I", len(data)) + body
            + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


def encode_png(rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    png = encode_png(downsample())
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(png) <= 1048576, len(png)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(png)
    os.replace(tmp, path)
    with open(path, "rb") as f:
        assert f.read() == png


if __name__ == "__main__":
    main()
