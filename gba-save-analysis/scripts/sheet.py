#!/usr/bin/env python3
"""Tile the emulator's PPM screenshots into one 2x PNG, two across, so many screens can be read at once.

Usage: python3 sheet.py out.png a.ppm b.ppm ...
"""
import struct, sys, zlib


def load(path):
    head = open(path, "rb").read().split(b"\n", 3)
    w, h = map(int, head[1].split())
    return w, h, head[3]


images = [load(p) for p in sys.argv[2:]]
w, h = images[0][:2]
cols = min(2, len(images))
rows = (len(images) + cols - 1) // cols
W, H = cols * w * 2 + (cols - 1) * 8, rows * h * 2 + (rows - 1) * 8
canvas = bytearray(b"\xff\x00\xff" * (W * H))
for i, (_, _, px) in enumerate(images):
    ox, oy = (i % cols) * (w * 2 + 8), (i // cols) * (h * 2 + 8)
    for y in range(h):
        row = b"".join(px[(y * w + x) * 3:(y * w + x) * 3 + 3] * 2 for x in range(w))
        for k in (0, 1):
            at = ((oy + 2 * y + k) * W + ox) * 3
            canvas[at:at + len(row)] = row
raw = b"".join(b"\0" + canvas[y * W * 3:(y + 1) * W * 3] for y in range(H))
chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
open(sys.argv[1], "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                              + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
