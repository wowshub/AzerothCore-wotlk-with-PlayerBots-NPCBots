# -*- coding: utf-8 -*-
"""Read only: ground height and area of the new server .map files at the start point and at every retail graveyard."""
import io, os, sys, struct, pickle, glob

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
M = r'D:\_zsdc\gil\m\ext\maps'
S = 533.33333
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))


def probe(x, y):
    gx, gy = int(32 - x / S), int(32 - y / S)
    p = os.path.join(M, '12654%02d%02d.map' % (gx, gy))
    if not os.path.exists(p):
        return None
    b = open(p, 'rb').read()
    magic, ver, build, aoff, asize, hoff, hsize, loff, lsize, holeoff, holesize = struct.unpack_from('<4sIIIIIIIIII', b, 0)
    _, aflags, garea = struct.unpack_from('<4sHH', b, aoff)
    if aflags & 1:
        area = garea
    else:
        cx, cy = int(16 * (32 - x / S)) & 15, int(16 * (32 - y / S)) & 15
        area = struct.unpack_from('<H', b, aoff + 8 + 2 * (cx * 16 + cy))[0]
    _, hf, gh, gmax = struct.unpack_from('<4sIff', b, hoff)
    fx, fy = 128 * (32 - x / S), 128 * (32 - y / S)
    xi, yi = int(fx) & 127, int(fy) & 127
    o = hoff + 16
    def v9(i, j):
        k = i * 129 + j
        if hf & 1:
            return gh
        if hf & 2:
            return gh + struct.unpack_from('<H', b, o + 2 * k)[0] * (gmax - gh) / 65535
        if hf & 4:
            return gh + b[o + k] * (gmax - gh) / 255
        return struct.unpack_from('<f', b, o + 4 * k)[0]
    z = sum(v9(xi + a, yi + c) for a in (0, 1) for c in (0, 1)) / 4
    return z, area, loff != 0


print('maps', len(glob.glob(os.path.join(M, '12654*.map'))))
print('start (-1451.5, 1403.4, 35.56):', probe(-1451.53, 1403.35))
safe = {r['ID']: r for r in A['world_safe_locs']}
for r in A['graveyard_zone']:
    if r['ID'] in safe and r['GhostZone'] in ('4714', '4755'):
        s = safe[r['ID']]
        x, y, z = (float(s[k]) for k in ('LocX', 'LocY', 'LocZ'))
        g = probe(x, y)
        print(r['ID'], r['GhostZone'], (round(x, 1), round(y, 1), round(z, 1)), '| terrain %.1f area %d water-section %s' % g if g else 'NO TILE', '|', s['Comment'])
