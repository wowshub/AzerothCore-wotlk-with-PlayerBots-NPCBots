# -*- coding: utf-8 -*-
"""Read only: walkable connectivity of the installed Haranir navigation mesh. Saves polygons with a component id."""
import glob, os, struct, pickle, collections, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
SD = sys.argv[1]
OUT = sys.argv[2]
polys, ext = [], collections.defaultdict(list)
links = []
parent = []


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


def join(a, b):
    links.append((a, b))
    a, b = find(a), find(b)
    if a != b:
        parent[a] = b


files = sorted(glob.glob(os.path.join(SD, '12694*.mmtile')))
climb = 0
for f in files:
    b = open(f, 'rb').read()
    o = b.index(b'VAND')
    h = struct.unpack_from('<5iI9i3f3f3ff', b, o)
    npoly, nvert = h[6], h[7]
    climb = h[17]
    vo = o + 100
    verts = [struct.unpack_from('<3f', b, vo + 12 * i) for i in range(nvert)]
    po = vo + 12 * nvert
    base = len(polys)
    for i in range(npoly):
        p = struct.unpack_from('<I6H6HHBB', b, po + 32 * i)
        vs, nei, n, at = p[1:7], p[7:13], p[14], p[15]
        if at >> 6:
            parent.append(len(polys))
            polys.append(None)
            continue
        pts = [verts[v] for v in vs[:n]]
        gid = len(polys)
        polys.append([(v[2], v[0], v[1]) for v in pts])       # back to world x, y, height
        parent.append(gid)
    for i in range(npoly):
        p = struct.unpack_from('<I6H6HHBB', b, po + 32 * i)
        vs, nei, n, at = p[1:7], p[7:13], p[14], p[15]
        gid = base + i
        if polys[gid] is None:
            continue
        for j in range(n):
            if nei[j] & 0x8000:
                a, c = verts[vs[j]], verts[vs[(j + 1) % n]]
                side = nei[j] & 0xf
                axis = 0 if side in (0, 4) else 2          # recast axis that is constant along this border
                run = 2 - axis
                ext[(axis, round(a[axis], 1))].append((min(a[run], c[run]), max(a[run], c[run]), a if a[run] <= c[run] else c, c if a[run] <= c[run] else a, run, gid, f))
            elif nei[j]:
                join(gid, base + nei[j] - 1)
for edges in ext.values():
    edges.sort(key=lambda e: e[0])
    for i, e in enumerate(edges):
        for g in edges[i + 1:]:
            if g[0] >= e[1] - 0.01:
                break
            if g[6] == e[6]:
                continue
            mid = (max(e[0], g[0]) + min(e[1], g[1])) / 2
            ht = []
            for s in (e, g):
                lo, hi, a, c, run = s[:5]
                t = 0 if hi - lo < 1e-6 else (mid - lo) / (hi - lo)
                ht.append(a[1] + t * (c[1] - a[1]))
            if abs(ht[0] - ht[1]) <= climb + 0.5:
                join(e[5], g[5])
comp = [find(i) for i in range(len(polys))]
data = [(p, comp[i]) for i, p in enumerate(polys) if p]
pickle.dump(data, open(OUT, 'wb'))
new = {}
for i, p in enumerate(polys):
    if p:
        new[i] = len(new)
pickle.dump([(new[a], new[b]) for a, b in links if a in new and b in new], open(OUT + '.links', 'wb'))
area = collections.Counter()
for p, c in data:
    s = 0
    for k in range(1, len(p) - 1):
        s += abs((p[k][0] - p[0][0]) * (p[k + 1][1] - p[0][1]) - (p[k + 1][0] - p[0][0]) * (p[k][1] - p[0][1])) / 2
    area[c] += s
print('tiles', len(files), 'polygons', len(data), 'climb', round(climb, 2), 'connected pieces', len(area))
print('largest pieces (square yards):', [(c, int(a)) for c, a in area.most_common(8)])
