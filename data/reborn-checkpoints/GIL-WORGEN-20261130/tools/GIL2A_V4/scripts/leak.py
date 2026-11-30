# -*- coding: utf-8 -*-
"""Read only: with each gate as a wall of its retail (scaled) width, is there still a short way from the square side to the far side?"""
import io, sys, math, heapq, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
data = pickle.load(open(r'D:\_zsdc\gil\nav.pkl', 'rb'))
links = pickle.load(open(r'D:\_zsdc\gil\nav.pkl.links', 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
adj = collections.defaultdict(list)
for a, b in links:
    adj[a].append(b)
    adj[b].append(a)
GATES = [('北门', (-1403.0, 1450.0, 35.9), 4.707, 18.6, 0.6), ('东门', (-1429.6, 1342.8, 35.4), 1.818, 15.1, 0.89)]
SQUARE = (-1451.5, 1403.4, 35.6)


def cross(p, q, a, b):
    s = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return s(p, q, a) * s(p, q, b) < 0 and s(a, b, p) * s(a, b, q) < 0


def nearest(pt, r=12):
    c = [i for i in range(len(cen)) if abs(cen[i][0] - pt[0]) < r and abs(cen[i][1] - pt[1]) < r and abs(cen[i][2] - pt[2]) < 6]
    return min(c, key=lambda i: math.dist(cen[i], pt)) if c else None


def walk(src, dst, walls):
    dist, prev, q = {src: 0}, {}, [(0, src)]
    while q:
        d, u = heapq.heappop(q)
        if u == dst:
            path = [u]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return d, path[::-1]
        if d > dist[u]:
            continue
        for v in adj[u]:
            if any(cross(cen[u][:2], cen[v][:2], a, b) for a, b in walls):
                continue
            nd = d + math.dist(cen[u], cen[v])
            if nd < dist.get(v, 1e18):
                dist[v], prev[v] = nd, u
                heapq.heappush(q, (nd, v))
    return None, []


def wall(g, scale):
    _, (x, y, z), o, half, size = g
    h = half * scale
    return ((x + h * math.sin(o), y - h * math.cos(o)), (x - h * math.sin(o), y + h * math.cos(o)))


for g in GATES:
    name, (x, y, z), o, half, size = g
    fx, fy = math.cos(o), math.sin(o)
    if (SQUARE[0] - x) * fx + (SQUARE[1] - y) * fy > 0:
        fx, fy = -fx, -fy                       # (fx, fy) points away from the square
    inner, outer = nearest((x - fx * 7, y - fy * 7, z)), nearest((x + fx * 12, y + fy * 12, z), 16)
    print(name, 'inner', [round(v, 1) for v in cen[inner]], 'outer', [round(v, 1) for v in cen[outer]])
    for label, walls in (('无门', []), ('原版缩放 %.2f' % size, [wall(g, size)]), ('缩放 1.0', [wall(g, 1.0)])):
        d, path = walk(inner, outer, walls)
        print('   %-14s walk %s' % (label, round(d) if d else '不通'))
        if d and d < 120 and walls:
            near = [cen[i] for i in path if math.hypot(cen[i][0] - x, cen[i][1] - y) < 24]
            print('      passes', [(round(p[0]), round(p[1]), round(p[2])) for p in near])
both = [wall(g, g[4]) for g in GATES]
start = nearest(SQUARE)
for name, p in (('沃登中尉', (-1405, 1447, 36)), ('格温(广场)', (-1465, 1404, 36)), ('军事区格温', (-1633.1, 1303.8, 22))):
    d, _ = walk(start, nearest(p), both)
    print(name, '两门(原版缩放)后可达', round(d) if d else '不通')
for g in GATES:
    name, (x, y, z), o, half, size = g
    fx, fy = math.cos(o), math.sin(o)
    if (SQUARE[0] - x) * fx + (SQUARE[1] - y) * fy > 0:
        fx, fy = -fx, -fy
    d, path = walk(start, nearest((x + fx * 12, y + fy * 12, z), 16), both)
    print(name, '外侧: 两门都关时从广场', ('仍可绕到, 步行 %d' % d) if d else '到不了')
    if d:
        pts = [cen[i] for i in path]
        keep, last = [], None
        for p in pts:
            if last is None or math.dist(p, last) > 25:
                keep.append((round(p[0]), round(p[1]), round(p[2])))
                last = p
        print('   路线', keep)
