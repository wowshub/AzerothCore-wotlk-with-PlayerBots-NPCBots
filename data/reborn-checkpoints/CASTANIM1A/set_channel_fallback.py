"""CASTANIM1A: models without animation 125 (area channel) fall back to 124 instead of 31.

Usage: python set_channel_fallback.py <AnimationData.dbc> <output.dbc>
The game file itself is not distributed; apply this to your own copy.
"""
import struct
import sys

data = bytearray(open(sys.argv[1], "rb").read())
magic, records, fields, size, _ = struct.unpack_from("<4s4I", data, 0)
assert magic == b"WDBC" and fields >= 6 and size == fields * 4

for index in range(records):
    offset = 20 + index * size
    if struct.unpack_from("<I", data, offset)[0] == 125:
        fallback = offset + 5 * 4
        current = struct.unpack_from("<I", data, fallback)[0]
        assert current == 31, "unexpected fallback %d" % current
        struct.pack_into("<I", data, fallback, 124)
        break
else:
    sys.exit("animation 125 not found")

open(sys.argv[2], "wb").write(data)
