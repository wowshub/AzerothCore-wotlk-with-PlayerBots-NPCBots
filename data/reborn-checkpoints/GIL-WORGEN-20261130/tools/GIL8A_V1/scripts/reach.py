# -*- coding: utf-8 -*-
"""Read only: walking connectivity on the installed Gilneas navigation mesh between the places of batch 8."""
import io, os, sys, pickle, math, collections, heapq

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\b8'
M = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\mmaps'
if not os.path.exists(J(W, 'nav.pkl')):
    src = open(r'D:\_zsdc\dung\navmesh12859.py', encoding='utf-8').read().replace("'12859*.mmtile'", "'12654*.mmtile'")
    src = src.replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", '')
    sys.argv = ['x', M, J(W, 'nav.pkl')]
    exec(src, {})
data = pickle.load(open(J(W, 'nav.pkl'), 'rb'))
links = pickle.load(open(J(W, 'nav.pkl.links'), 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
adj = collections.defaultdict(list)
for a, b in links:
    adj[a].append(b)
    adj[b].append(a)


def nearest(pt, r=6):
    c = [i for i in range(len(cen)) if abs(cen[i][0] - pt[0]) < r and abs(cen[i][1] - pt[1]) < r and abs(cen[i][2] - pt[2]) < 5]
    return min(c, key=lambda i: math.dist(cen[i], pt)) if c else None


def route(a, b):
    s, t = nearest(a), nearest(b)
    if s is None or t is None:
        return 'no mesh at %s' % ('start' if s is None else 'end')
    dist, prev, q = {s: 0}, {}, [(0, s)]
    while q:
        d, u = heapq.heappop(q)
        if u == t:
            break
        if d > dist[u]:
            continue
        for v in adj[u]:
            nd = d + math.dist(cen[u], cen[v])
            if nd < dist.get(v, 1e18):
                dist[v], prev[v] = nd, u
                heapq.heappush(q, (nd, v))
    if t not in dist:
        return 'NOT CONNECTED'
    path = [t]
    while path[-1] != s:
        path.append(prev[path[-1]])
    path.reverse()
    return 'walk %d yd, lowest z %.0f, via %s' % (dist[t], min(cen[i][2] for i in path), [tuple(round(v) for v in cen[i]) for i in path[::max(1, len(path) // 8)]])


P = dict(lorna_gate=(-1369, 1210, 36), krennan_gate=(-1391, 1236, 36), gorerot=(-1704, 1417, 22), square=(-1642, 1561, 25), lorna_after=(-1662, 1593, 23),
         warhowl=(-1605, 1521, 29), genn=(-1645, 1645, 22), krennan_tunnel=(-1728, 1872, 18), tomb=(-1647, 1902, 32), darius_harbor=(-1322, 2120, 6),
         glaive=(-1326, 2180, 19), orcs=(-1199, 2483, 66), nightwind=(-1288, 2100, 5))
for a, b in (('lorna_gate', 'krennan_gate'), ('krennan_gate', 'gorerot'), ('gorerot', 'square'), ('square', 'lorna_after'), ('lorna_after', 'genn'), ('genn', 'krennan_tunnel'),
             ('krennan_tunnel', 'tomb'), ('krennan_tunnel', 'darius_harbor'), ('darius_harbor', 'glaive'), ('glaive', 'orcs'), ('darius_harbor', 'nightwind')):
    print(a, '->', b, route(P[a], P[b]))
