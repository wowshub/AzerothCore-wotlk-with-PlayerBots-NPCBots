# -*- coding: utf-8 -*-
"""Read only: terrain height, water, walkable surfaces (rebuilt navmesh) and model surfaces at the batch 5 spots."""
import io, os, sys, math, struct, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
D = pickle.load(open(r'D:\_zsdc\gil\b8\data.pkl', 'rb'))
S = 533.33333
MAPS = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\maps'
files = {}


def mapfile(x, y):
    gx, gy = int(32 - x / S), int(32 - y / S)
    p = os.path.join(MAPS, '12654%02d%02d.map' % (gx, gy))
    if p not in files:
        files[p] = open(p, 'rb').read() if os.path.exists(p) else None
    return files[p]


def ground(x, y):
    b = mapfile(x, y)
    if b is None:
        return None
    off = struct.unpack_from('<I', b, 20)[0]
    _, flags, lo, hi = struct.unpack_from('<4sIff', b, off)
    if flags & 1:
        return lo
    fx, fy = 128 * (32 - x / S), 128 * (32 - y / S)
    ix, iy = int(fx) & 127, int(fy) & 127
    rx, ry = fx - int(fx), fy - int(fy)
    base = off + 16
    if flags & 2:
        val = lambda i, j: lo + struct.unpack_from('<H', b, base + 2 * (i * 129 + j))[0] * (hi - lo) / 65535
    elif flags & 4:
        val = lambda i, j: lo + b[base + i * 129 + j] * (hi - lo) / 255
    else:
        val = lambda i, j: struct.unpack_from('<f', b, base + 4 * (i * 129 + j))[0]
    a, c, d, e = val(ix, iy), val(ix + 1, iy), val(ix, iy + 1), val(ix + 1, iy + 1)
    return (a * (1 - rx) + c * rx) * (1 - ry) + (d * (1 - rx) + e * rx) * ry


def water(x, y):
    b = mapfile(x, y)
    off = struct.unpack_from('<I', b, 28)[0] if b else 0
    if not off:
        return None
    _, flags, lflags, ltype, ox, oy, w, h, level = struct.unpack_from('<4sBBHBBBBf', b, off)
    at = off + 16
    fx, fy = 128 * (32 - x / S), 128 * (32 - y / S)
    ix, iy = int(fx) & 127, int(fy) & 127
    if not flags & 1:
        cell = (ix // 8) * 16 + iy // 8
        if not b[at + 512 + cell]:
            return None
        at += 768
    elif not lflags:
        return None
    if flags & 2:
        return round(level, 1)
    lx, ly = ix - oy, iy - ox
    if not (0 <= lx < h and 0 <= ly < w):
        return None
    return round(struct.unpack_from('<f', b, at + 4 * (lx * w + ly))[0], 1)


nav = pickle.load(open(r'D:\_zsdc\gil\floor\nav2.pkl', 'rb'))
CELL = 20
bins = collections.defaultdict(list)
for idx, (p, _) in enumerate(nav):
    xs, ys = [v[0] for v in p], [v[1] for v in p]
    for i in range(int(min(xs) // CELL), int(max(xs) // CELL) + 1):
        for j in range(int(min(ys) // CELL), int(max(ys) // CELL) + 1):
            bins[i, j].append(idx)
links = pickle.load(open(r'D:\_zsdc\gil\floor\nav2.pkl.links', 'rb'))
parent = list(range(len(nav)))


def find(u):
    while parent[u] != u:
        parent[u] = parent[parent[u]]
        u = parent[u]
    return u


for a, b in links:
    parent[find(a)] = find(b)
size = collections.Counter(find(i) for i in range(len(nav)))
main = size.most_common(1)[0][0]


def walk(x, y):
    out = []
    for idx in bins.get((int(x // CELL), int(y // CELL)), []):
        p = nav[idx][0]
        a = p[0]
        for b, c in zip(p[1:], p[2:]):
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-6:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-4 and v >= -1e-4 and u + v <= 1 + 1e-4:
                comp = find(idx)
                out.append((round(u * a[2] + v * b[2] + (1 - u - v) * c[2], 1), 'M' if comp == main else 'x%d' % size[comp]))
    return sorted(set(out))


def report(tag, x, y, z):
    g = ground(x, y)
    print('%-18s (%.0f, %.0f, %.1f) terrain %s water %s walk %s' % (tag, x, y, z, g is not None and round(g, 1), water(x, y), walk(x, y)))


if __name__ == '__main__':
    print('main component polys', size[main], 'of', len(nav))
    sp = collections.defaultdict(dict)
    for r in D['near'] + D['mine']:
        sp[r['id']][r['guid']] = r
    go = collections.defaultdict(dict)
    for r in D['gnear']:
        go[r['id']][r['guid']] = r
    P = lambda r: (float(r['position_x']), float(r['position_y']), float(r['position_z']))
    names = sys.argv[1].split(',')
    for n in names:
        kind, e = n[0], n[1:]
        src = sp if kind == 'c' else go
        for r in sorted(src[e].values(), key=lambda r: r['guid'])[:int(os.environ.get('N', '6'))]:
            report('%s %s' % (n, r['PhaseId']), *P(r))
    if 'c36440' in names:
        diff = [(P(r)[2], ground(*P(r)[:2]), water(*P(r)[:2])) for r in sp['36440'].values()]
        print('watchmen: below terrain', sum(1 for z, g, w in diff if z < g - 1), 'of', len(diff), '| water present', sum(1 for z, g, w in diff if w is not None))
        print('stock map water samples', collections.Counter(w for z, g, w in diff))
