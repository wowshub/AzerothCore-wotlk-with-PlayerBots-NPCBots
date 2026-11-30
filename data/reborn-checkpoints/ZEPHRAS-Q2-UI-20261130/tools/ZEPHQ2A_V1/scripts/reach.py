# -*- coding: utf-8 -*-
"""Read only: can every place the batch needs be walked to from the start village (server navmesh of map 12991)."""
import io, os, sys, pickle, math, heapq, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
nav = pickle.load(open(r'D:\_zsdc\forever\work\nav.pkl', 'rb'))
lk = pickle.load(open(r'D:\_zsdc\forever\work\nav.pkl.links', 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in nav]
adj = collections.defaultdict(list)
for a, b in lk:
    adj[a].append(b)
    adj[b].append(a)
grid = collections.defaultdict(list)
for i, (p, c) in enumerate(nav):
    xs, ys = [v[0] for v in p], [v[1] for v in p]
    for a in range(int(min(xs) // 20), int(max(xs) // 20) + 1):
        for b in range(int(min(ys) // 20), int(max(ys) // 20) + 1):
            grid[a, b].append(i)


def inside(p, x, y):
    s = 0
    for k in range(len(p)):
        a, b = p[k], p[(k + 1) % len(p)]
        cr = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
        if abs(cr) > 1e-4:
            if s and (cr > 0) != (s > 0):
                return False
            s = 1 if cr > 0 else -1
    return True


def poly(pt, reach=6):
    c = [i for i in grid.get((int(pt[0] // 20), int(pt[1] // 20)), ()) if inside(nav[i][0], pt[0], pt[1]) and abs(cen[i][2] - pt[2]) < reach]
    return min(c, key=lambda i: abs(cen[i][2] - pt[2])) if c else None


start = poly((4098.12, 1849.69, 975.55))
dist, prev = {start: 0}, {}
q = [(0, start)]
while q:
    d, u = heapq.heappop(q)
    if d > dist[u]:
        continue
    for v in adj[u]:
        nd = d + math.dist(cen[u], cen[v])
        if nd < dist.get(v, 1e18):
            dist[v], prev[v] = nd, u
            heapq.heappush(q, (nd, v))


def report(name, pt, reach=6):
    i = poly(pt, reach)
    if i is not None and i in dist:
        print('%-26s %s walk %d' % (name, [round(v) for v in pt], dist[i]))
        return
    near = min(dist, key=lambda j: math.dist(cen[j], pt))
    print('%-26s %s NOT walkable; nearest reachable ground %.1f yd away at %s' % (name, [round(v) for v in pt], math.dist(cen[near], pt), [round(v) for v in cen[near]]))


if __name__ == '__main__':
    P = pickle.load(open(r'D:\_zsdc\forever\q2\region.pkl', 'rb'))
    want = [251523, 251903, 254089, 251993, 251905, 251906, 251991, 251904, 257065, 252095, 252155, 252172, 252383, 252476, 257006, 252448, 252800, 250929,
            251966, 256966, 252076, 252077, 255534, 256935, 254589]
    for e in want:
        for k, s in enumerate(P['here'].get(e, [])[:2]):
            report('%d %s' % (e, P['ct'][e]['name'][:18]), s)
    for e in (617704, 617674, 617675, 610954):
        report('go %d' % e, P['gos'][e][0])
    for e in (251918, 252068, 251291, 251284, 251261, 257532, 251145, 251448, 252802, 252820, 251707, 254588, 251727, 251245, 251661, 250928, 578937, 617839, 578959, 576179):
        pts = P['here'].get(e) or P['gos'].get(e)
        ok = sum(1 for s in pts if poly(s, 6) in dist)
        print('%d %-24s spawns %d walkable %d' % (e, (P['ct'].get(e) or P['gt'].get(e) or {}).get('name'), len(pts), ok))
