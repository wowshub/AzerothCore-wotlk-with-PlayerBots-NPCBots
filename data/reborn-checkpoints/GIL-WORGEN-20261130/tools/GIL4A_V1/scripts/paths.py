# -*- coding: utf-8 -*-
"""Read only: can a player walk between the quest places, with the installed gates standing?"""
import pickle, math, heapq, collections, re, glob, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
data = pickle.load(open(r'D:\_zsdc\gil\nav.pkl', 'rb'))
links = pickle.load(open(r'D:\_zsdc\gil\nav.pkl.links', 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
adj = collections.defaultdict(list)
for a, b in links:
    adj[a].append(b)
    adj[b].append(a)
U = r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate'
gates = []
for p in glob.glob(U + r'\0*20261128\claudefix_*GIL2A_V4*\07_*\02*.sql') + glob.glob(U + r'\0*20261129\claudefix_*GILGATE1A_V2*\*SQL*\02*.sql'):
    s = open(p, encoding='utf-8').read()
    for m in re.finditer(r"\(@o \+ \d+, (\d+), 12654, \d+, \d+, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+),", s):
        e, x, y, z, o = int(m[1]), float(m[2]), float(m[3]), float(m[4]), float(m[5])
        if e in (195581, 195578, 9195581):
            half = {195581: 18.6 * 0.89, 195578: 18.6 * 0.6, 9195581: 12.1}[e]
            gates.append((e, (x, y, z), ((x - math.sin(o) * half, y + math.cos(o) * half), (x + math.sin(o) * half, y - math.cos(o) * half))))
for g in gates:
    print('gate', g[0], [round(v) for v in g[1]])


def cross(p, q, a, b):
    s = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return s(p, q, a) * s(p, q, b) < 0 and s(a, b, p) * s(a, b, q) < 0


def nearest(pt, r=20):
    c = [i for i in range(len(cen)) if abs(cen[i][0] - pt[0]) < r and abs(cen[i][1] - pt[1]) < r and abs(cen[i][2] - pt[2]) < 5]
    return min(c, key=lambda i: math.dist(cen[i], pt)) if c else None


def walk(a, b, walls):
    src, dst = nearest(a), nearest(b)
    if src is None or dst is None:
        return 'no mesh at %s' % ('start' if src is None else 'end')
    dist, q = {src: 0}, [(0, src)]
    while q:
        d, u = heapq.heappop(q)
        if u == dst:
            return 'walk %d yd' % d
        if d > dist[u]:
            continue
        for v in adj[u]:
            if any(abs(cen[u][2] - g[1][2]) < 12 and cross(cen[u][:2], cen[v][:2], *g[2]) for g in walls):
                continue
            nd = d + math.dist(cen[u], cen[v])
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                heapq.heappush(q, (nd, v))
    return 'NOT reachable'


P = dict(king=(-1768, 1348, 20), godfrey=(-1767, 1353, 20), cellar=(-1790, 1427, 13), avery=(-1814, 1428, 13), lurkers=(-1763, 1460, 21), krennan=(-1673, 1345, 19), court=(-1736, 1657, 21),
         tobias=(-1532, 1578, 27), cathedral=(-1620, 1498, 33), frenzied=(-1600, 1525, 29), dk=(-1819, 2293, 42), dkrennan=(-1860, 2263, 44), gwen=(-1862, 2262, 44), crate=(-1925, 2409, 30),
         liam=(-1930, 2313, 38), invader=(-2000, 2300, 30))
for a, b in (('king', 'cellar'), ('cellar', 'avery'), ('cellar', 'lurkers'), ('king', 'krennan'), ('krennan', 'godfrey'), ('godfrey', 'court'), ('court', 'tobias'), ('tobias', 'cathedral'),
             ('cathedral', 'frenzied'), ('dk', 'dkrennan'), ('dkrennan', 'crate'), ('crate', 'gwen'), ('gwen', 'liam'), ('liam', 'invader')):
    print('%-10s -> %-10s without gates: %-22s with gates: %s' % (a, b, walk(P[a], P[b], []), walk(P[a], P[b], gates)))
