# -*- coding: utf-8 -*-
"""Read only: walkable width of the passage at the exit swirl of map 802, from the installed navigation mesh."""
import math, pickle, sys

d = pickle.load(open(r'D:\_zsdc\tw\nav802.pkl', 'rb'))
polys = [p for p, component in d]
EXIT = (585.62, 96.658, 275.854)
ARRIVE = (579.13, 90.7)
AXIS = math.atan2(EXIT[1] - ARRIVE[1], EXIT[0] - ARRIVE[0])
near = [p for p in polys if p and any(math.hypot(v[0] - EXIT[0], v[1] - EXIT[1]) < 60 for v in p)]


def height(x, y):
    """walkable heights at x, y (2D containment, then plane fan interpolation)"""
    out = []
    for p in near:
        a = p[0]
        for i in range(1, len(p) - 1):
            b, c = p[i], p[i + 1]
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            w = 1 - u - v
            if u >= -1e-6 and v >= -1e-6 and w >= -1e-6:
                out.append(u * a[2] + v * b[2] + w * c[2])
    return out


print('axis from arrival to exit %.3f rad (%.0f deg); polys near %d' % (AXIS, math.degrees(AXIS), len(near)))
side = (-math.sin(AXIS), math.cos(AXIS))
for along in (-8, -5, -3, -2, -1, 0, 1, 2, 3, 5, 8, 12):
    cx = EXIT[0] + math.cos(AXIS) * along
    cy = EXIT[1] + math.sin(AXIS) * along
    ext, zs = [], []
    for sign in (-1, 1):
        s, z = 0.0, None
        base = [h for h in height(cx, cy) if abs(h - EXIT[2]) < 6]
        if not base:
            ext.append(None)
            continue
        z = min(base, key=lambda h: abs(h - EXIT[2]))
        while s < 30:
            t = s + 0.25
            hs = [h for h in height(cx + side[0] * sign * t, cy + side[1] * sign * t) if abs(h - z) < 1.2]
            if not hs:
                break
            z = min(hs, key=lambda h: abs(h - z))
            s = t
            zs.append(z)
        ext.append(s)
    if ext[0] is None:
        print('along %+d: not walkable on the axis' % along)
    else:
        print('along %+3d: walkable %.2f one side, %.2f other side, total %.1f, floor %.1f..%.1f' % (along, ext[0], ext[1], sum(ext), min(zs or [0]), max(zs or [0])))
