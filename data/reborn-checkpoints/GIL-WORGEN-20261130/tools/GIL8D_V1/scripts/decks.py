# -*- coding: utf-8 -*-
"""Read only: the deck surfaces of the scenery ships (retail 249066) off Keel Harbor, from the server collision
data, and spots for the grunts. Writes b8c/decks.pkl and a top view picture."""
import io, os, sys, math, glob, pickle, collections
from PIL import Image, ImageDraw

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\gil\gate2\cross.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
SHIPS = [(-1388.0, 3090.0), (-1341.0, 3194.0), (-1466.0, 3129.0), (-1344.0, 3372.0)]
mine = []
for pos, rot, scale, box, name in spawns():
    x, y = MID - pos[0], MID - pos[1]
    if box:
        x, y = MID - (box[0] + box[3]) / 2, MID - (box[1] + box[4]) / 2
    if any(math.hypot(x - s[0], y - s[1]) < 60 for s in SHIPS):
        mine.append((pos, rot, scale, name, (x, y)))
print('collision models near the ships', len(mine), collections.Counter(m[3] for m in mine).most_common(6))
out = {}
for k, (sx, sy) in enumerate(SHIPS):
    R, STEP = 36, 1.5
    top = {}                                    # grid cell -> highest upward face below the sails
    for pos, rot, scale, name, c in mine:
        if math.hypot(c[0] - sx, c[1] - sy) > 60:
            continue
        M_ = matrix(rot)
        for tri in triangles(name):
            w = []
            for v in tri:
                p = [sum(M_[i][j] * v[j] for j in range(3)) * scale + pos[i] for i in range(3)]
                w.append((MID - p[0], MID - p[1], p[2]))
            a, b, c_ = w
            xs, ys = [a[0], b[0], c_[0]], [a[1], b[1], c_[1]]
            if max(xs) < sx - R or min(xs) > sx + R or max(ys) < sy - R or min(ys) > sy + R:
                continue
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c_[0] - a[0], c_[1] - a[1], c_[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln < 1e-9 or abs(nz) / ln < 0.85:
                continue
            den = (b[1] - c_[1]) * (a[0] - c_[0]) + (c_[0] - b[0]) * (a[1] - c_[1])
            if abs(den) < 1e-9:
                continue
            for i in range(max(0, int((min(xs) - sx + R) / STEP)), int((max(xs) - sx + R) / STEP) + 1):
                for j in range(max(0, int((min(ys) - sy + R) / STEP)), int((max(ys) - sy + R) / STEP) + 1):
                    x, y = sx - R + i * STEP, sy - R + j * STEP
                    u = ((b[1] - c_[1]) * (x - c_[0]) + (c_[0] - b[0]) * (y - c_[1])) / den
                    v = ((c_[1] - a[1]) * (x - c_[0]) + (a[0] - c_[0]) * (y - c_[1])) / den
                    if u >= -1e-4 and v >= -1e-4 and u + v <= 1 + 1e-4:
                        z = u * a[2] + v * b[2] + (1 - u - v) * c_[2]
                        if 1.0 < z < 24.0 and z > top.get((i, j), (-99,))[0]:
                            top[i, j] = (z, x, y)
    levels = collections.Counter(round(v[0] / 1.5) for v in top.values())
    print('ship', k, (sx, sy), 'deck samples', len(top), 'main levels', [(round(l * 1.5, 1), n) for l, n in levels.most_common(5)])
    img = Image.new('RGB', (49 * 8, 49 * 8), (10, 30, 60))
    d = ImageDraw.Draw(img)
    for (i, j), (z, x, y) in top.items():
        g = int(40 + min(215, z * 10))
        d.rectangle([j * 8, i * 8, j * 8 + 7, i * 8 + 7], fill=(g, g, g))
    # open deck: a cell whose neighbours lie at nearly the same height
    open_ = [(z, x, y, i, j) for (i, j), (z, x, y) in top.items()
             if all((i + a, j + b) in top and abs(top[i + a, j + b][0] - z) < 0.6 for a in (-1, 0, 1) for b in (-1, 0, 1))]
    spots = []
    main = [l for l, _ in levels.most_common(3)]
    for z, x, y, i, j in sorted(open_, key=lambda t: (0 if round(t[0] / 1.5) in main else 1, math.hypot(t[1] - sx, t[2] - sy))):
        if all(math.hypot(x - s[0], y - s[1]) >= 6.0 for s in spots):
            spots.append((x, y, z))
        if len(spots) == 6:
            break
    for x, y, z in spots:
        i, j = (x - sx + R) / STEP, (y - sy + R) / STEP
        d.ellipse([j * 8 - 5, i * 8 - 5, j * 8 + 5, i * 8 + 5], fill=(255, 40, 40))
    img.save(r'D:\_zsdc\gil\b8c\deck%d.png' % k)
    print('   open deck cells', len(open_), 'spots', [tuple(round(v, 1) for v in s) for s in spots])
    out[k] = spots
pickle.dump(out, open(r'D:\_zsdc\gil\b8c\decks.pkl', 'wb'))
