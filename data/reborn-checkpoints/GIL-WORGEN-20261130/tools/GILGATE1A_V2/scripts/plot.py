# -*- coding: utf-8 -*-
"""Read only: top view around the requested gate position, then search for a way round a wall placed there."""
import pickle, math, heapq, collections, io, sys
from PIL import Image, ImageDraw, ImageFont

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
data = pickle.load(open(r'D:\_zsdc\gil\nav.pkl', 'rb'))
links = pickle.load(open(r'D:\_zsdc\gil\nav.pkl.links', 'rb'))
exec(open(r'D:\_zsdc\gil\gate2\cross.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
adj = collections.defaultdict(list)
for a, b in links:
    adj[a].append(b)
    adj[b].append(a)
F = (math.cos(math.radians(225)), math.sin(math.radians(225)))
RT = (-F[1], F[0])
O = (-1785.0, 1333.0)
at = lambda s, t: (O[0] + F[0] * s + RT[0] * t, O[1] + F[1] * s + RT[1] * t)
along = lambda p: (p[0] - O[0]) * F[0] + (p[1] - O[1]) * F[1]
across = lambda p: (p[0] - O[0]) * RT[0] + (p[1] - O[1]) * RT[1]
U = (-1783.63, 1331.31, 19.94)
print('requested point s %.2f t %.2f' % (along(U), across(U)))


def crosses(p, q, a, b):
    s = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return s(p, q, a) * s(p, q, b) < 0 and s(a, b, p) * s(a, b, q) < 0


def nearest(pt, r=14):
    c = [i for i in range(len(cen)) if abs(cen[i][0] - pt[0]) < r and abs(cen[i][1] - pt[1]) < r and abs(cen[i][2] - pt[2]) < 6]
    return min(c, key=lambda i: math.dist(cen[i], pt)) if c else None


def walk(walls):
    src = nearest((-1767.7, 1347.9, 20))
    dist, prev, q = {src: 0}, {}, [(0, src)]
    while q:
        d, u = heapq.heappop(q)
        p = cen[u]
        if along(p) > 50 and -14 < across(p) < 20 and 14 < p[2] < 30:
            path = [u]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return d, path[::-1]
        if d > dist[u]:
            continue
        for v in adj[u]:
            if any(crosses(p[:2], cen[v][:2], a, b) for a, b in walls):
                continue
            nd = d + math.dist(p, cen[v])
            if nd < dist.get(v, 1e18):
                dist[v], prev[v] = nd, u
                heapq.heappush(q, (nd, v))
    return None, []


paths = {}
for label, walls in (('no gate', []), ('wall s=0.5 t -6.5..12.3', [(at(0.5, -6.5), at(0.5, 12.3))]), ('wall s=2 t -6.5..12.3', [(at(2, -6.5), at(2, 12.3))])):
    d, path = walk(walls)
    paths[label] = path
    print(label, '->', 'blocked' if d is None else 'reachable, walk %d' % d)
    if d:
        keep, last = [], None
        for i in path:
            p = cen[i]
            if last is None or math.dist(p, last) > 6:
                keep.append((round(along(p)), round(across(p)), round(p[2])))
                last = p
        print('  route (s,t,z)', keep[:30])
# picture: collision cut at 21.5 (one yard and a half above the deck) over the walkable mesh
CX, CY, R = -1790.0, 1325.0, 40
K = 1000 / (2 * R)
P = lambda x, y: ((CY + R - y) * K, (CX + R - x) * K)
im = Image.new('RGB', (1000, 1000), (0, 0, 0))
d = ImageDraw.Draw(im)
for p, c in data:
    if abs(p[0][0] - CX) < R + 20 and abs(p[0][1] - CY) < R + 20:
        z = sum(v[2] for v in p) / len(p)
        if 14 < z < 30:
            d.polygon([P(v[0], v[1]) for v in p], fill=(60, 120, 70), outline=(40, 85, 50))
for pos, rot, scale, box, name in spawns():
    if math.hypot(MID - pos[0] - CX, MID - pos[1] - CY) > 140:
        continue
    M = matrix(rot)
    for tri in triangles(name):
        w = []
        for v in tri:
            q = [sum(M[i][k] * v[k] for k in range(3)) * scale + pos[i] for i in range(3)]
            w.append((MID - q[0], MID - q[1], q[2]))
        for h, col in ((20.8, (255, 170, 60)), (22.5, (255, 255, 255))):
            cut = []
            for i in range(3):
                a, c = w[i], w[(i + 1) % 3]
                if (a[2] - h) * (c[2] - h) < 0:
                    k = (h - a[2]) / (c[2] - a[2])
                    cut.append(P(a[0] + k * (c[0] - a[0]), a[1] + k * (c[1] - a[1])))
            if len(cut) == 2:
                d.line(cut, fill=col, width=2)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 17)
for label, s, col in ((u'指定位置', 0.23, (255, 60, 60)), (u'现在的门', 31.5, (120, 160, 255))):
    c = at(s, 2.7)
    d.line([P(*at(s, -6)), P(*at(s, 12))], fill=col, width=5)
    d.text((P(*c)[0] + 10, P(*c)[1]), label, font=font, fill=col)
u = P(U[0], U[1])
d.ellipse([u[0] - 6, u[1] - 6, u[0] + 6, u[1] + 6], fill=(255, 0, 255))
path = paths.get('wall s=0.5 t -6.5..12.3') or []
if path:
    d.line([P(cen[i][0], cen[i][1]) for i in path], fill=(255, 255, 0), width=3)
d.text((10, 8), u'上=北 左=西 | 橙/白=离地 0.8 / 2.5 码的碰撞截面', font=font, fill=(255, 255, 255))
im.save(r'D:\_zsdc\gil\gate3\top.png')
