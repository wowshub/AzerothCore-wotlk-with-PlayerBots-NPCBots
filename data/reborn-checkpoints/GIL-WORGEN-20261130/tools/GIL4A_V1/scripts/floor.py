# -*- coding: utf-8 -*-
"""Read only: what the server collision model has under the cathedral positions (downward ray), and the model names there."""
import io, sys, math, glob, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open(r'D:\_zsdc\gil\gate2\cross.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
points = {'tobias': (-1532.36, 1578.27), 'door': (-1560, 1550), 'frenzied A': (-1603, 1530), 'frenzied B': (-1592, 1538), 'frenzied C': (-1610, 1520), 'Crowley': (-1619.70, 1498.03), 'mid': (-1575, 1545), 'deep': (-1635, 1485)}
hits = {k: [] for k in points}
for pos, rot, scale, box, name in spawns():
    if box:
        gx = (MID - box[3], MID - box[0])
        gy = (MID - box[4], MID - box[1])
        if gx[0] > -1500 or gx[1] < -1660 or gy[0] > 1600 or gy[1] < 1470:
            continue
    elif math.hypot(MID - pos[0] + 1580, MID - pos[1] - 1535) > 130:
        continue
    M = matrix(rot)
    for tri in triangles(name):
        w = []
        for v in tri:
            p = [sum(M[i][k] * v[k] for k in range(3)) * scale + pos[i] for i in range(3)]
            w.append((MID - p[0], MID - p[1], p[2]))
        a, b, c = w
        for k, (x, y) in points.items():
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-5 and v >= -1e-5 and u + v <= 1 + 1e-5:
                z = u * a[2] + v * b[2] + (1 - u - v) * c[2]
                if 0 < z < 90:
                    nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                    n = math.dist((0, 0, 0), ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), nz))
                    hits[k].append((round(z, 1), name, round(abs(nz) / (n or 1), 2)))
for k, v in hits.items():
    print(k, points[k], sorted(set(v))[:14])
