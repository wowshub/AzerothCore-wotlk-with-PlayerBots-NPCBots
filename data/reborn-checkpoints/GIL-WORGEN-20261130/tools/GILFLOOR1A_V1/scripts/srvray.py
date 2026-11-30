# -*- coding: utf-8 -*-
"""Read only: the same ray through the server collision model, and which map tiles list this building."""
import io, sys, math, struct, glob, os

sys.stdout.reconfigure(encoding='utf-8')
V = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\vmaps'
b = open(os.path.join(V, '304162.wmo.vmo'), 'rb').read()
print('vmo magic', b[:8], 'size', len(b), 'time', os.path.getmtime(os.path.join(V, '304162.wmo.vmo')))
o = 8 + 12
count, o = struct.unpack_from('<I', b, o + 4)[0], o + 8
for g in range(count):
    lo = struct.unpack_from('<3f', b, o)
    hi = struct.unpack_from('<3f', b, o + 12)
    flags, gid = struct.unpack_from('<II', b, o + 24)
    o += 32
    nv = struct.unpack_from('<I', b, o + 8)[0]
    o += 12
    vs = [struct.unpack_from('<3f', b, o + 12 * i) for i in range(nv)]
    o += 12 * nv
    assert b[o:o + 4] == b'TRIM'
    nt = struct.unpack_from('<I', b, o + 8)[0]
    o += 12
    tris = [struct.unpack_from('<3I', b, o + 12 * i) for i in range(nt)]
    o += 12 * nt
    assert b[o:o + 4] == b'MBIH'
    o += 4 + 24
    n = struct.unpack_from('<I', b, o)[0]
    o += 4 + 4 * n
    m = struct.unpack_from('<I', b, o)[0]
    o += 4 + 4 * m
    assert b[o:o + 4] == b'LIQU'
    sz = struct.unpack_from('<I', b, o + 4)[0]
    o += 8
    if sz > 0:
        tx, ty = struct.unpack_from('<II', b, o)
        o += 8 + 16
        o += (4 * (tx + 1) * (ty + 1) + tx * ty) if tx and ty else 4
    print('group', g, 'flags', hex(flags), 'id', gid, 'bounds', [round(v) for v in lo], [round(v) for v in hi], 'tris', nt, 'verts', nv)
    for px, py in ((-2.5, 5.4), (-2.5, 17.4), (-14.5, 5.4)):
        hits = []
        for i, j, k in tris:
            a, bb, c = vs[i], vs[j], vs[k]
            den = (bb[1] - c[1]) * (a[0] - c[0]) + (c[0] - bb[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            u = ((bb[1] - c[1]) * (px - c[0]) + (c[0] - bb[0]) * (py - c[1])) / den
            v = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den
            if u >= -1e-5 and v >= -1e-5 and u + v <= 1 + 1e-5:
                hits.append(round(u * a[2] + v * bb[2] + (1 - u - v) * c[2], 1))
        print('    ray', (px, py), sorted(set(hits)))
# which tiles carry the building
for p in sorted(glob.glob(os.path.join(V, '12654*'))):
    d = open(p, 'rb').read()
    if b'304162.wmo' in d:
        print('listed in', os.path.basename(p))
S = 533.33333
x, y = -1590.99, 1518.62
print('player grid tile', int(32 - x / S), int(32 - y / S))
