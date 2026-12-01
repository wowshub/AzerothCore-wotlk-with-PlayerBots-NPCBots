# -*- coding: utf-8 -*-
"""Pick standing points on the island's navigation mesh for the upstream teleport spots and test walking connections."""
import pickle, math, collections, heapq, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
W = r'D:\_zsdc\fading'
data = pickle.load(open(W + r'\nav907.pkl', 'rb'))
links = pickle.load(open(W + r'\nav907.pkl.links', 'rb'))
polys = [p for p, c in data]
comp = [c for p, c in data]
grid = collections.defaultdict(list)
for i, p in enumerate(polys):
    if not p:
        continue
    xs, ys = [v[0] for v in p], [v[1] for v in p]
    for gx in range(int(min(xs) // 20), int(max(xs) // 20) + 1):
        for gy in range(int(min(ys) // 20), int(max(ys) // 20) + 1):
            grid[gx, gy].append(i)
size = collections.Counter()
for i, p in enumerate(polys):
    if not p:
        continue
    s = 0
    for k in range(1, len(p) - 1):
        s += abs((p[k][0] - p[0][0]) * (p[k + 1][1] - p[0][1]) - (p[k + 1][0] - p[0][0]) * (p[k][1] - p[0][1])) / 2
    size[comp[i]] += s


def on(i, x, y):
    p = polys[i]
    a = p[0]
    for k in range(1, len(p) - 1):
        b, c = p[k], p[k + 1]
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-9:
            continue
        u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
        v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
        if u >= -1e-6 and v >= -1e-6 and 1 - u - v >= -1e-6:
            return u * a[2] + v * b[2] + (1 - u - v) * c[2]
    return None


def pick(x, y, z, reach=120.0, big=3000):
    """walkable spot at (x, y, z) on a large connected piece, else the nearest such spot"""
    here = []
    for i in grid.get((int(x // 20), int(y // 20)), []):
        h = on(i, x, y)
        if h is not None and size[comp[i]] >= big:
            here.append((abs(h - z), h, i))
    if here:
        d, h, i = min(here)
        if d <= 4:
            return (x, y, h), 0.0, i
    best = None
    r = int(reach // 20) + 1
    for gx in range(int(x // 20) - r, int(x // 20) + r + 1):
        for gy in range(int(y // 20) - r, int(y // 20) + r + 1):
            for i in grid.get((gx, gy), []):
                if size[comp[i]] < big:
                    continue
                p = polys[i]
                c = tuple(sum(v[k] for v in p) / len(p) for k in range(3))
                dist = math.hypot(c[0] - x, c[1] - y)
                if dist <= reach and c[2] > -1.0:
                    score = dist + abs(c[2] - z) * 2
                    if best is None or score < best[0]:
                        best = (score, c, i, dist)
    assert best, (x, y, z)
    return best[1], best[3], best[2]


up = open(r'D:\_zsdc\coamap\up\rev_20261026_00_coa_ascension_zone_teleports.sql', encoding='utf-8').read()
tele = {m.group(5): tuple(float(m.group(i)) for i in range(1, 5)) for m in re.finditer(
    r"\(\d+, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), 907, '(\w+)'\)", up)}
names = ['Hardluck', 'Concord', 'FastfuseCompany', 'FastfuseOpenPitMine', 'FavorTown', 'DuskglenForest', 'DarkandleGrandBurrow', 'WiggleteethBurrow', 'Eyirhold',
         'PilgrimsCove', 'OldSalthillyen', 'HelyasRevengeGeneralArea']
spots = {}
for n in names:
    x, y, z, o = tele[n]
    (px, py, pz), moved, i = pick(x, y, z)
    spots[n] = (round(px, 2), round(py, 2), round(pz + 0.6, 2), o, comp[i])
    print('%-26s upstream (%.0f, %.0f, %.1f) -> (%.1f, %.1f, %.1f) moved %.0f yd, height change %.1f, walk piece %d (%.0f sq yd)' % (n, x, y, z, px, py, pz, moved, pz - z, comp[i], size[comp[i]]))
print('connected pieces among spots', collections.Counter(v[4] for v in spots.values()))
pickle.dump(spots, open(W + r'\spots.pkl', 'wb'))
healers = {}
for n, (x, y, z, o, c) in spots.items():
    (hx, hy, hz), moved, i = pick(x + 3.0, y, z - 0.6, reach=12.0, big=500)
    healers[n] = (round(hx, 2), round(hy, 2), round(hz + 0.1, 2))
    assert abs(hz + 0.6 - z) < 4 and ((hx - x) ** 2 + (hy - y) ** 2) ** .5 < 12, (n, healers[n], spots[n])
pickle.dump(healers, open(W + r'\healers.pkl', 'wb'))
print('healer spots', healers)
