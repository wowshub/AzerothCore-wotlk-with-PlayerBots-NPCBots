# -*- coding: utf-8 -*-
"""Read only: walking distance on the server navmesh between consecutive quest spots (batch 6 and any list passed in)."""
import io, os, sys, math, heapq, pickle, collections

exec(open(r'D:\_zsdc\gil\b7\floor.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0])
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, _ in nav]
graph = collections.defaultdict(list)
for a, b in links:
    d = math.dist(cen[a], cen[b])
    graph[a].append((b, d))
    graph[b].append((a, d))


def poly(pt):
    x, y, z = pt
    best = None
    for idx in set(i for dx in (-CELL, 0, CELL) for dy in (-CELL, 0, CELL) for i in bins.get((int((x + dx) // CELL), int((y + dy) // CELL)), [])):
        if find(idx) != main:
            continue
        p = nav[idx][0]
        d = min(math.dist((x, y, z), v) for v in p + [cen[idx]])
        for h, c in walk(x, y):
            pass
        if best is None or d < best[0]:
            best = (d, idx)
    inside = []
    for idx in bins.get((int(x // CELL), int(y // CELL)), []):
        if find(idx) != main:
            continue
        p = nav[idx][0]
        a = p[0]
        for b, c in zip(p[1:], p[2:]):
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-6:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-4 and v >= -1e-4 and u + v <= 1 + 1e-4:
                inside.append((abs(u * a[2] + v * b[2] + (1 - u - v) * c[2] - z), idx))
    if inside and min(inside)[0] < 3:
        return min(inside)[1]
    return best[1] if best else None


def route(a, b):
    s, t = poly(a), poly(b)
    if s is None or t is None:
        return None, []
    dist, prev, heap = {s: 0.0}, {}, [(0.0, 0.0, s)]
    while heap:
        _, d, u = heapq.heappop(heap)
        if u == t:
            path = [u]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return d, [cen[i] for i in reversed(path)]
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd + math.dist(cen[v], cen[t]), nd, v))
    return None, []


def report(name, a, b):
    d, path = route(a, b)
    straight = math.dist(a, b)
    if d is None:
        print('%-28s NO ROUTE (straight %.0f)' % (name, straight))
        return
    mid = [path[int(len(path) * f)] for f in (0.25, 0.5, 0.75)] if len(path) > 4 else []
    print('%-28s walk %5.0f  straight %5.0f  ratio %.1f  via %s' % (name, d, straight, d / max(straight, 1), [tuple(round(v) for v in m) for m in mid]))


if __name__ == '__main__':
    S = pickle.load(open(r'D:\_zsdc\gil\b6\sql.pkl', 'rb'))
    w = {e: tuple(v) for e, v in S['where'].items()}
    first = lambda e: next((s['x'], s['y'], s['z']) for s in S['spawns'] if s['entry'] == e)
    horses = [(s['x'], s['y'], s['z']) for s in S['spawns'] if s['entry'] == 51589]
    duskhaven = w[34571]
    report('Duskhaven > fishery', duskhaven, w[36456])
    report('Duskhaven > orchard', duskhaven, w[36457])
    for n, h in enumerate(horses):
        report('horse %d > orchard' % n, h, w[36457])
    report('Duskhaven > queen', duskhaven, w[36606])
    report('queen > king (top)', w[36606], w[36743])
    report('king > carriage', w[36743], w[44928])
    report('crash site > crocodiles', w[37065], first(37078))
    report('crash site > ogre banner', w[37065], w[9201594])
    report('crash site > Stormglen', w[37065], w[37102])
    report('Stormglen > spiders', w[37102], first(36813))
    report('Stormglen > Rygna', w[37102], w[37045])
    report('Stormglen > Belysra', w[37815], w[37822])
    report('Belysra > scout', w[37822], w[37953])
    report('Belysra > Taldoren', w[37822], w[37195])
