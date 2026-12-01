# -*- coding: utf-8 -*-
"""Walkable ground measured on the real floor (terrain + collision), for batch two.  Imported with exec()."""
import io, os, sys, re, math, glob, random, struct, shutil, pickle, sqlite3, hashlib, subprocess, collections, heapq
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
MAP, ZONE, WMA = 907, 16202, 2065
_q1 = open(r'D:\_zsdc\fading\q1\build.py', encoding='utf-8').read()
_maps = {}
exec(_q1[_q1.index('def terrain(x, y):'):_q1.index('def around(')])
exec(open(r'D:\_zsdc\fading\q1\floorlib.py', encoding='utf-8').read())
nav = pickle.load(open(r'D:\_zsdc\fading\nav907.pkl', 'rb'))
links = pickle.load(open(r'D:\_zsdc\fading\nav907.pkl.links', 'rb'))
polys = [p for p, c in nav]
comp = [c for p, c in nav]
MAIN, SEA = 374170, -8.55
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) if p else None for p in polys]
grid = collections.defaultdict(list)
for i, p in enumerate(polys):
    if p and comp[i] == MAIN:
        grid[int(cen[i][0] // 40), int(cen[i][1] // 40)].append(i)
adj = collections.defaultdict(list)
for a, b in links:
    if cen[a] and cen[b]:
        d = math.dist(cen[a], cen[b])
        adj[a].append((b, d))
        adj[b].append((a, d))
AREAS = {'dusk': (1466.1, -4064.3, 246.4), 'outskirts': (1473.5, -3445.5, 234.0), 'company': (1385.2, -3228.1, 207.7)}
_cache = {}


def real(x, y, z):
    """the solid floor at (x, y) near height z, or None (cached)"""
    key = (round(x, 1), round(y, 1), round(z))
    if key not in _cache:
        _cache[key] = solid(x, y, z)
    return _cache[key]


def polys_near(cx, cy, r):
    for gx in range(int((cx - r) // 40), int((cx + r) // 40) + 1):
        for gy in range(int((cy - r) // 40), int((cy + r) // 40) + 1):
            for i in grid.get((gx, gy), []):
                if math.hypot(cen[i][0] - cx, cen[i][1] - cy) <= r:
                    yield i


def spots(cx, cy, rmin, rmax, zmin=-9.0, zmax=900.0, seed=1):
    """walkable, solid places in a ring, shuffled: (x, y, z, poly)"""
    got = [i for i in polys_near(cx, cy, rmax) if math.hypot(cen[i][0] - cx, cen[i][1] - cy) >= rmin and zmin <= cen[i][2] <= zmax]
    got.sort(key=lambda i: (round(cen[i][0], 2), round(cen[i][1], 2)))
    random.Random(seed).shuffle(got)
    for i in got:
        x, y, z = cen[i]
        h = real(x, y, z)
        if h is not None and abs(h - z) < 1.5:
            yield x, y, h, i


def dijkstra(src, goal=None, ok=lambda i: True):
    best, prev, q = {src: 0.0}, {}, [(0.0, src)]
    while q:
        d, i = heapq.heappop(q)
        if i == goal:
            break
        if d > best[i]:
            continue
        for j, w in adj[i]:
            if not ok(j):
                continue
            if d + w < best.get(j, 1e18):
                best[j], prev[j] = d + w, i
                heapq.heappush(q, (d + w, j))
    return best, prev


def poly_at(x, y, z):
    return min(polys_near(x, y, 60), key=lambda i: math.dist(cen[i], (x, y, z)))
