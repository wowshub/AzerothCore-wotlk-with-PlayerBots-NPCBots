# -*- coding: utf-8 -*-
"""Check the rebuilt data: collision floor at the user's spot and the quest places, walkable mesh and connection to outside."""
import io, os, sys, pickle, math, collections, heapq, struct, glob

sys.stdout.reconfigure(encoding='utf-8')
NEW = r'D:\_vm\gil2\mm'
src = open(r'D:\_zsdc\dung\navmesh12859.py', encoding='utf-8').read().replace("'12859*.mmtile'", "'12654*.mmtile'")
src = src.replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", '')
sys.argv = ['x', os.path.join(NEW, 'mmaps'), r'D:\_zsdc\gil\floor\nav2.pkl']
exec(src)
PTS = collections.OrderedDict([('user', (-1590.99, 1518.62, 29.24)), ('crowley retail', (-1619.70, 1498.03, 32.88)), ('frenzied A', (-1610, 1527, 29)), ('frenzied B', (-1603, 1534, 29)),
                               ('frenzied C', (-1587, 1541, 29)), ('frenzied D', (-1595, 1512, 29)), ('tobias', (-1532.36, 1578.27, 27.04)), ('rooftop', (-1680, 1442, 52.4)), ('prison door', (-1755, 1418, 24)), ('king', (-1768, 1348, 20))])


def load(path):
    data = pickle.load(open(path, 'rb'))
    links = pickle.load(open(path + '.links', 'rb'))
    cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
    adj = collections.defaultdict(list)
    for a, b in links:
        adj[a].append(b)
        adj[b].append(a)
    return data, cen, adj


def under(data, pt, tol=2.5):
    x, y, z = pt
    best = None
    for i, (p, _) in enumerate(data):
        if abs(p[0][0] - x) > 80 or abs(p[0][1] - y) > 80:
            continue
        a = p[0]
        for b, c in zip(p[1:], p[2:]):
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-6:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-4 and v >= -1e-4 and u + v <= 1 + 1e-4:
                h = u * a[2] + v * b[2] + (1 - u - v) * c[2]
                if abs(h - z) < tol and (best is None or abs(h - z) < abs(best[1] - z)):
                    best = (i, h)
    return best


def walk(cen, adj, a, b):
    dist, q = {a: 0}, [(0, a)]
    while q:
        d, u = heapq.heappop(q)
        if u == b:
            return 'walk %d' % d
        if d > dist[u]:
            continue
        for v in adj[u]:
            nd = d + math.dist(cen[u], cen[v])
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                heapq.heappush(q, (nd, v))
    return 'not connected'


for label, path in (('before', r'D:\_zsdc\gil\nav.pkl'), ('after', r'D:\_zsdc\gil\floor\nav2.pkl')):
    data, cen, adj = load(path)
    found = {k: under(data, p) for k, p in PTS.items()}
    print(label, 'polygons', len(data))
    for k, p in PTS.items():
        f = found[k]
        extra = ''
        if f and found['tobias'] and k != 'tobias':
            extra = '| from Tobias: ' + walk(cen, adj, found['tobias'][0], f[0])
        print('   %-15s mesh %s %s' % (k, f and round(f[1], 2), extra))
# collision model: highest surface at or below the point + 2 yd, in the rebuilt vmaps
exec(open(r'D:\_zsdc\gil\gate2\cross.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
for label, folder in (('server now', r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\vmaps'), ('rebuilt', os.path.join(NEW, 'vmaps'))):
    V = folder
    hit = {k: None for k in PTS}
    for pos, rot, scale, box, name in spawns():
        if math.hypot(MID - pos[0] + 1640, MID - pos[1] - 1480) > 330:
            continue
        M = matrix(rot)
        for tri in triangles(name):
            w = []
            for v in tri:
                p = [sum(M[i][k] * v[k] for k in range(3)) * scale + pos[i] for i in range(3)]
                w.append((MID - p[0], MID - p[1], p[2]))
            a, b, c = w
            for k, (x, y, z) in PTS.items():
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(den) < 1e-9:
                    continue
                u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
                v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
                if u >= -1e-5 and v >= -1e-5 and u + v <= 1 + 1e-5:
                    h = u * a[2] + v * b[2] + (1 - u - v) * c[2]
                    if h <= z + 1.5 and (hit[k] is None or h > hit[k]):
                        hit[k] = h
    print(label, {k: v and round(v, 2) for k, v in hit.items()})
