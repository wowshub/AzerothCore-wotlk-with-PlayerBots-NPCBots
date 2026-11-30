# -*- coding: utf-8 -*-
"""Read only: walkable mesh of the new map - polygon under the start point and walking distance to the graveyards."""
import io, os, sys, pickle, math, collections, heapq, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
W = r'D:\_zsdc\gil'
src = open(r'D:\_zsdc\dung\navmesh12859.py', encoding='utf-8').read().replace("'12859*.mmtile'", "'12654*.mmtile'")
src = src.replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", '')
sys.argv = ['x', r'D:\_vm\gil\mm\mmaps', os.path.join(W, 'nav.pkl')]
exec(src)
data = pickle.load(open(os.path.join(W, 'nav.pkl'), 'rb'))
links = pickle.load(open(os.path.join(W, 'nav.pkl.links'), 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
adj = collections.defaultdict(list)
for a, b in links:
    adj[a].append(b)
    adj[b].append(a)


def nearest(pt):
    c = [i for i in range(len(cen)) if abs(cen[i][0] - pt[0]) < 15 and abs(cen[i][1] - pt[1]) < 15 and abs(cen[i][2] - pt[2]) < 6]
    return min(c, key=lambda i: math.dist(cen[i], pt)) if c else None


start = nearest((-1451.5, 1403.4, 35.6))
print('start polygon', start, start is not None and tuple(round(v, 1) for v in cen[start]))
dist = {start: 0}
q = [(0, start)]
while q:
    d, u = heapq.heappop(q)
    if d > dist[u]:
        continue
    for v in adj[u]:
        nd = d + math.dist(cen[u], cen[v])
        if nd < dist.get(v, 1e18):
            dist[v] = nd
            heapq.heappush(q, (nd, v))
A = pickle.load(open(os.path.join(W, 'retail654.pkl'), 'rb'))
safe = {r['ID']: r for r in A['world_safe_locs']}
for k in ('1692', '1693', '1694', '1695', '1699', '1696', '1697', '1698', '1866', '1494', '1495', '20044', '20045'):
    s = safe[k]
    p = (float(s['LocX']), float(s['LocY']), float(s['LocZ']))
    i = nearest(p)
    print(k, s['Comment'][:46], '| on mesh', i is not None, '| walk from start', round(dist[i]) if i in dist else 'not connected')
