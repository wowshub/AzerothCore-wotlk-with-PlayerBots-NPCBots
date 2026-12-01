# -*- coding: utf-8 -*-
"""Read only: shortest walk from the zone to both sides of the dungeon door, and where the door sits on the zone map."""
import pickle, math, collections, heapq, io, sys, struct
from PIL import Image, ImageDraw

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
data = pickle.load(open(r'D:\_zsdc\dung\nav_now.pkl', 'rb'))
links = pickle.load(open(r'D:\_zsdc\dung\nav_now.pkl.links', 'rb'))
R = pickle.load(open(r'D:\_zsdc\dung\retail2694.pkl', 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
adj = collections.defaultdict(list)
for a, b in links:
    adj[a].append(b)
    adj[b].append(a)


def inside(p, x, y):
    s = [(p[(k + 1) % len(p)][0] - p[k][0]) * (y - p[k][1]) - (p[(k + 1) % len(p)][1] - p[k][1]) * (x - p[k][0]) for k in range(len(p))]
    return all(v >= -0.01 for v in s) or all(v <= 0.01 for v in s)


def nearest(pt):
    c = [i for i in range(len(cen)) if abs(cen[i][0] - pt[0]) < 40 and abs(cen[i][1] - pt[1]) < 40 and inside(data[i][0], pt[0], pt[1])]
    c = c or [i for i in range(len(cen)) if math.dist(cen[i][:2], pt[:2]) < 8]
    return min(c, key=lambda i: abs(cen[i][2] - pt[2]))


def dijkstra(src, banned=lambda i: False):
    dist, prev, q = {src: 0}, {}, [(0, src)]
    while q:
        d, u = heapq.heappop(q)
        if d > dist[u]:
            continue
        for v in adj[u]:
            if banned(v):
                continue
            nd = d + math.dist(cen[u], cen[v])
            if nd < dist.get(v, 1e18):
                dist[v], prev[v] = nd, u
                heapq.heappush(q, (nd, v))
    return dist, prev


def path(prev, src, dst):
    out = [dst]
    while out[-1] != src:
        if out[-1] not in prev:
            return None
        out.append(prev[out[-1]])
    return out[::-1]


start = nearest((-1269, 1413, 1104))          # retail creature in the open zone south-east of the door
door = nearest((-1413, 1570, 1139))
user = nearest((-1411.9, 1643.2, 1133.4))
vill = nearest((1263, 923, 1332))
dist, prev = dijkstra(start)
for name, t in (('door', door), ('user side', user), ('village', vill)):
    p = path(prev, start, t)
    print('walk zone ->', name, 'yards', round(dist.get(t, -1)), 'door passed on the way' if p and name == 'user side' and min(math.hypot(cen[i][0] + 1413, cen[i][1] - 1570) for i in p) < 12 else '')
    if p:
        step = max(1, len(p) // 24)
        print('   ', ' '.join('(%.0f,%.0f,%.0f)' % cen[i] for i in p[::step]))
        if name == 'user side':
            pickle.dump([cen[i] for i in p], open(r'D:\_zsdc\dung\route_user.pkl', 'wb'))
        if name == 'door':
            pickle.dump([cen[i] for i in p], open(r'D:\_zsdc\dung\route_door.pkl', 'wb'))
# can the west side be reached without going through the doorway?
d2, p2 = dijkstra(start, banned=lambda i: math.hypot(cen[i][0] + 1413, cen[i][1] - 1570) < 25 and cen[i][2] < 1175)
print('west side reachable while avoiding a 25 yd circle at the door:', user in d2, round(d2.get(user, -1)))


def draw(out, cx, cy, half, scale, zlo, zhi, routes):
    W = int(half * 2 * scale)
    img = Image.new('RGB', (W, W), (0, 0, 0))
    d = ImageDraw.Draw(img)
    P = lambda x, y: ((cy + half - y) * scale, (cx + half - x) * scale)
    main = data[start][1]
    for i in sorted(range(len(data)), key=lambda i: cen[i][2]):
        p, c = data[i]
        if abs(cen[i][0] - cx) < half + 30 and abs(cen[i][1] - cy) < half + 30 and zlo <= cen[i][2] <= zhi and c == main and i in dist:
            f = (cen[i][2] - zlo) / (zhi - zlo)
            d.polygon([P(v[0], v[1]) for v in p], fill=(int(40 + 200 * f), int(90 + 100 * f), int(200 - 160 * f)))
    for pts, col in routes:
        d.line([P(x, y) for x, y, z in pts], fill=col, width=4)
    for name, (x, y) in (('DOOR', (-1413, 1570)), ('YOU', (-1411.9, 1643.2))):
        u, v = P(x, y)
        d.ellipse([u - 7, v - 7, u + 7, v + 7], outline=(255, 255, 255), width=3)
        d.text((u + 9, v - 6), name, fill=(255, 255, 255))
    img.save(out)


draw(r'D:\_zsdc\dung\route.png', -1380, 1520, 260, 3, 1085, 1185,
     [(pickle.load(open(r'D:\_zsdc\dung\route_door.pkl', 'rb')), (255, 255, 255)), (pickle.load(open(r'D:\_zsdc\dung\route_user.pkl', 'rb')), (255, 60, 60))])
# zone map percentage, from the client's WorldMapArea row
src = open(r'D:\_zsdc\dung\tables.py', encoding='utf-8').read()
src = src[:src.index('pickle = __import__')].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", '')
src = src.replace("NAMES = ['Map.dbc', 'AreaTable.dbc', 'LiquidType.dbc', 'MapDifficulty.dbc']", "NAMES = ['WorldMapArea.dbc']")
src = src.replace("files = glob.glob(ROOT + '*') + glob.glob(ROOT + 'enUS' + B + '*')", "files = [ROOT + 'Patch-X.mpq']")
exec(src)
b = found['WorldMapArea.dbc'][0][1]
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
for i in range(n):
    r = struct.unpack_from('<%dI' % nf, b, 20 + i * rs)
    if r[1] == 12694:
        l, rt, t, bt = struct.unpack_from('<4f', b, 20 + i * rs + 16)
        pct = lambda x, y: (round(100 * (l - y) / (l - rt), 1), round(100 * (t - x) / (t - bt), 1))
        print('map row', r[0], r[2], 'bounds', round(l), round(rt), round(t), round(bt), '| door at map', pct(-1413, 1570), '| your spot', pct(-1411.9, 1643.2), '| zone start', pct(-1269, 1413))
# width of the walkable passage across the doorway
for yy in (1558, 1564, 1570, 1576, 1582):
    xs = []
    near_ = [i for i in dist if abs(cen[i][1] - yy) < 40 and -1480 < cen[i][0] < -1340 and 1120 < cen[i][2] < 1165]
    for k in range(-1470, -1349):
        zs = [cen[i][2] for i in near_ if inside(data[i][0], k, yy)]
        if zs:
            xs.append((k, round(min(zs))))
    runs = []
    for k, z in xs:
        if runs and k - runs[-1][1] <= 1:
            runs[-1][1] = k
            runs[-1][3] = z
        else:
            runs.append([k, k, z, z])
    print('across y=%d walkable x runs (from, to, z at ends):' % yy, runs)
