# -*- coding: utf-8 -*-
"""ZEPH1 offline check of the server data against the Forever spawn points: do creatures stand on our ground?
Also walking connectivity from the start village to the graveyards."""
import io, os, sys, glob, struct, pickle, math, collections, heapq

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
F = r'D:\_zsdc\forever'
M = J(F, 'work', 'srv', 'ext', 'maps')
S = 1600.0 / 3
D = pickle.load(open(J(F, 'work', 'zephras_sql.pkl'), 'rb'))

# walkable mesh (reader of dung/navmesh12859.py, pointed at the new map)
src = open(r'D:\_zsdc\dung\navmesh12859.py', encoding='utf-8').read().replace("'12859*.mmtile'", "'12991*.mmtile'")
src = src.replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", '')
g = {}
sys.argv = ['x', r'D:\_vm\zeph\mm\mmaps', J(F, 'work', 'nav.pkl')]
exec(src, g)
data = pickle.load(open(J(F, 'work', 'nav.pkl'), 'rb'))
links = pickle.load(open(J(F, 'work', 'nav.pkl.links'), 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
grid = collections.defaultdict(list)
for i, (p, c) in enumerate(data):
    xs, ys = [v[0] for v in p], [v[1] for v in p]
    for a in range(int(min(xs) // 20), int(max(xs) // 20) + 1):
        for b in range(int(min(ys) // 20), int(max(ys) // 20) + 1):
            grid[(a, b)].append(i)


def mesh_under(x, y, z):
    """(vertical distance, polygon) of the mesh polygon that covers x,y closest in height."""
    best = None
    for i in grid.get((int(x // 20), int(y // 20)), ()):
        p = data[i][0]
        sign = 0
        inside = True
        for k in range(len(p)):
            a, b = p[k], p[(k + 1) % len(p)]
            cr = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
            if abs(cr) > 1e-3:
                if sign and (cr > 0) != (sign > 0):
                    inside = False
                    break
                sign = 1 if cr > 0 else -1
        if not inside:
            continue
        # height by barycentric fan
        h = cen[i][2]
        for k in range(1, len(p) - 1):
            a, b, c = p[0], p[k], p[k + 1]
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-6:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -0.01 and v >= -0.01 and u + v <= 1.01:
                h = u * a[2] + v * b[2] + (1 - u - v) * c[2]
                break
        if best is None or abs(h - z) < best[0]:
            best = (abs(h - z), i)
    return best


def terrain(x, y):
    gx, gy = int(32 - x / S), int(32 - y / S)
    p = J(M, '12991%02d%02d.map' % (gx, gy))
    if not os.path.exists(p):
        return None
    b = open(p, 'rb').read()
    hoff = struct.unpack_from('<I', b, 20)[0]
    _, hf, gh, gmax = struct.unpack_from('<4sIff', b, hoff)
    xi, yi = int(128 * (32 - x / S)) & 127, int(128 * (32 - y / S)) & 127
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
    return sum(v9(xi + a, yi + c) for a in (0, 1) for c in (0, 1)) / 4


spawns = {(r['id'], round(float(r['position_x'])), round(float(r['position_y'])), round(float(r['position_z']))):
          (float(r['position_x']), float(r['position_y']), float(r['position_z'])) for r in D['creature']}
res = collections.Counter()
off = []
for k, (x, y, z) in spawns.items():
    t = terrain(x, y)
    m = mesh_under(x, y, z)
    if m and m[0] <= 2.5:
        res['on walk mesh (within 2.5)'] += 1
    elif t is not None and abs(t - z) <= 2.5:
        res['on terrain only'] += 1
    else:
        res['neither'] += 1
        off.append((k[0], round(x), round(y), round(z), None if t is None else round(t), None if not m else round(m[0], 1)))
print('creature spawns', len(spawns), dict(res))
dz = collections.Counter('above ground' if o[4] is not None and o[3] > o[4] else 'below ground' for o in off)
print('  neither:', dict(dz), 'sample', off[:12])
adj = collections.defaultdict(list)
for a, b in links:
    adj[a].append(b)
    adj[b].append(a)
start = mesh_under(4098.12, 1849.69, 975.55)
print('start village mesh', start and (round(start[0], 2), tuple(round(v, 1) for v in cen[start[1]])))
dist = {start[1]: 0}
q = [(0, start[1])]
while q:
    d, u = heapq.heappop(q)
    if d > dist[u]:
        continue
    for v in adj[u]:
        nd = d + math.dist(cen[u], cen[v])
        if nd < dist.get(v, 1e18):
            dist[v] = nd
            heapq.heappush(q, (nd, v))
pts = [(r['id'], (float(r['locx']), float(r['locy']), float(r['locz']))) for r in D['world_safe_locs']]
pts += [('start 2148', (2148.17, 711.715, 662.367)), ('inn', (3354.25, 1839.38, 827.806)), ('south inn', (2264, 771.375, 678.006))]
for name, p in pts:
    m = mesh_under(*p)
    print(name, tuple(round(v) for v in p), '| mesh dz', m and round(m[0], 2), '| walk from start', round(dist[m[1]]) if m and m[1] in dist else 'NOT CONNECTED', '| terrain', terrain(p[0], p[1]) and round(terrain(p[0], p[1]), 1))
reach = sum(1 for k, (x, y, z) in spawns.items() if (lambda m: m and m[0] <= 2.5 and m[1] in dist)(mesh_under(x, y, z)))
print('spawns walkable from the start village', reach, '| mesh polygons', len(data), 'reachable', len(dist))
