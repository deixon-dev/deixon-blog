#!/usr/bin/env python3
"""Assemble favicon.ico from rendered PNGs (stdlib only).

Usage: make_ico.py <out.ico> <in.png> [<in.png> ...]
Sizes are read from each PNG's IHDR (16 and 32 expected).
"""
import struct
import sys


def ico_bytes(blobs):  # blobs: list of (size, png-data)
    out = bytearray(struct.pack("<HHH", 0, 1, len(blobs)))
    off = 6 + 16 * len(blobs)
    for s, data in blobs:
        dim = s if s < 256 else 0
        out += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), off)
        off += len(data)
    for _, data in blobs:
        out += data
    return bytes(out)


out_path = sys.argv[1]
blobs = []
for path in sys.argv[2:]:
    data = open(path, "rb").read()
    size = struct.unpack(">I", data[16:20])[0]
    blobs.append((size, data))
with open(out_path, "wb") as f:
    f.write(ico_bytes(blobs))
print("wrote", out_path, [s for s, _ in blobs])
