# -*- coding: utf-8 -*-
"""Read only: landing spots on the two Forsaken ships (connected to the captain below), and the mastiff look we ship."""
import io, os, sys, math, glob, re, collections

exec(open(r'D:\_zsdc\gil\b5\floor.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0])
sp = collections.defaultdict(dict)
for r in D['near'] + D['mine']:
    sp[r['id']][r['guid']] = r
P = lambda r: (float(r['position_x']), float(r['position_y']), float(r['position_z']))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, _ in nav]


def area(p):
    return sum(abs((p[i][0] - p[0][0]) * (p[i + 1][1] - p[0][1]) - (p[i + 1][0] - p[0][0]) * (p[i][1] - p[0][1])) / 2 for i in range(1, len(p) - 1))


crew = [P(r) for e in ('36396', '36397', '36399') for r in sp[e].values()]
for name, cap in (('Anson', min((P(r) for r in sp['36397'].values()), key=lambda p: p[2])), ('Morris', min((P(r) for r in sp['36399'].values()), key=lambda p: p[2]))):
    at = min(range(len(nav)), key=lambda i: math.dist(cen[i], cap) if math.dist(cen[i][:2], cap[:2]) < 8 else 1e9)
    comp = find(at)
    ids = [i for i in range(len(nav)) if find(i) == comp]
    lv = collections.Counter()
    for i in ids:
        lv[round(cen[i][2] / 2) * 2] += area(nav[i][0])
    xs, ys = [cen[i][0] for i in ids], [cen[i][1] for i in ids]
    print(name, 'captain', [round(v, 1) for v in cap], 'component', len(ids), 'polys x', round(min(xs)), round(max(xs)), 'y', round(min(ys)), round(max(ys)))
    print('  walkable area per height', sorted((k, round(v)) for k, v in lv.items() if v > 15))

    def level(x, y, z):
        for h, c in walk(x, y):
            if abs(h - z) < 0.7:
                return h
        return None

    spots = []
    for i in ids:
        x, y, z = cen[i]
        if not 7 < z < 24:
            continue
        h = level(x, y, z)
        if h is None or any(level(x + 1.6 * math.cos(t * math.pi / 4), y + 1.6 * math.sin(t * math.pi / 4), h) is None for t in range(8)):
            continue
        near = min(math.dist((x, y, h), c) for c in crew)
        spots.append((round(h), round(min(near, 20)), area(nav[i][0]), round(x, 1), round(y, 1), round(h, 1), round(math.atan2(cap[1] - y, cap[0] - x) % (2 * math.pi), 2)))
    by = collections.defaultdict(list)
    for s in spots:
        by[s[0]].append(s)
    for h in sorted(by):
        best = max(by[h], key=lambda s: (s[1], s[2]))
        print('  level %d: %d open spots, best (crew %d yd) x %.1f y %.1f z %.1f o %.2f | water there %s terrain %.0f' % (h, len(by[h]), best[1], best[3], best[4], best[5], best[6], water(best[3], best[4]), ground(best[3], best[4])))
s = ''.join(open(p, encoding='utf-8').read() for p in glob.glob(r'D:\_zsdc\gil\b[12]\sql\02*.sql'))
a = s.find('INSERT INTO `creature_template_model`')
print('mastiff model rows', re.findall(r'^\(38468, \d+, (\d+),', s, re.M))
