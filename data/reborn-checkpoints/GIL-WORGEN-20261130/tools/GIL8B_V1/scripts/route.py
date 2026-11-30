# -*- coding: utf-8 -*-
"""GIL8B: the march route Liam takes - through the city gate, Merchant Square, the Military District to the
Cathedral square - as checkpoints on the server's walkable ground. Writes b8b/route.pkl."""
import io, os, sys, math, pickle, heapq, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\gil\b8\floor.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
data = pickle.load(open(r'D:\_zsdc\gil\b8\nav.pkl', 'rb'))
lk = pickle.load(open(r'D:\_zsdc\gil\b8\nav.pkl.links', 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
adj = collections.defaultdict(list)
for a, b in lk:
    adj[a].append(b)
    adj[b].append(a)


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


def poly(pt):
    c = [i for i, (p, _) in enumerate(data) if min(v[0] for v in p) <= pt[0] <= max(v[0] for v in p) and min(v[1] for v in p) <= pt[1] <= max(v[1] for v in p) and inside(p, pt[0], pt[1])]
    assert c, ('no mesh', pt)
    return min(c, key=lambda i: abs(cen[i][2] - pt[2]))


def astar(a, b):
    s, t = poly(a), poly(b)
    dist, prev, q = {s: 0}, {}, [(0, s)]
    while q:
        _, u = heapq.heappop(q)
        if u == t:
            break
        for v in adj[u]:
            nd = dist[u] + math.dist(cen[u], cen[v])
            if nd < dist.get(v, 1e18):
                dist[v], prev[v] = nd, u
                heapq.heappush(q, (nd + math.dist(cen[v], cen[t]), v))
    assert t in dist, ('not connected', a, b)
    path = [t]
    while path[-1] != s:
        path.append(prev[path[-1]])
    return [a] + [cen[i] for i in path[::-1]][1:-1] + [b]


def floor(x, y, z, reach=4.0):
    near = [h for h, c in walk(x, y) if c == 'M' and abs(h - z) <= reach]
    return min(near, key=lambda h: abs(h - z)) if near else None


LIAM = (-1408.7, 1260.0, 36.4)
KEY = [LIAM, (-1426.0, 1325.0, 35.5), (-1433.5, 1358.0, 36.0), (-1480.0, 1398.0, 35.6), (-1704.2, 1417.5, 21.9), (-1678.1, 1611.8, 21.6)]
GATE_KEY, BOSS_KEY = 2, 4
route, marks = [LIAM], {}
for n in range(1, len(KEY)):
    line = astar(KEY[n - 1], KEY[n])
    length = sum(math.dist(line[i], line[i + 1]) for i in range(len(line) - 1))
    steps = max(1, round(length / 16.0))
    acc, i, pos = 0.0, 0, line[0]
    for k in range(1, steps):
        target = length * k / steps
        while acc + math.dist(line[i], line[i + 1]) < target:
            acc += math.dist(line[i], line[i + 1])
            i += 1
        f = (target - acc) / max(1e-6, math.dist(line[i], line[i + 1]))
        p = [line[i][j] + f * (line[i + 1][j] - line[i][j]) for j in range(3)]
        h = floor(p[0], p[1], p[2])
        if h is None:
            h = floor(line[i + 1][0], line[i + 1][1], line[i + 1][2])
            p = line[i + 1]
        assert h is not None, p
        route.append((p[0], p[1], h))
    end = KEY[n]
    h = floor(*end)
    assert h is not None, end
    route.append((end[0], end[1], h))
    marks[n] = len(route) - 1
    print('segment %d: %.0f yd, %d checkpoints, z %.0f..%.0f' % (n, length, steps, min(p[2] for p in line), max(p[2] for p in line)))
gate_i, boss_i = marks[GATE_KEY], marks[BOSS_KEY]
print('checkpoints', len(route), 'gate passed at', gate_i, 'boss at', boss_i)
for i, p in enumerate(route):
    print(i, [round(v, 1) for v in p], round(math.dist(p, route[i - 1])) if i else '')
pickle.dump(dict(route=route, gate=gate_i, boss=boss_i), open(r'D:\_zsdc\gil\b8b\route.pkl', 'wb'))
