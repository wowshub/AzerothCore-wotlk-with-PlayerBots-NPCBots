# -*- coding: utf-8 -*-
"""Read only: the real floor (terrain or collision model) under every placement of Fading Island batch one."""
import io, os, sys, math, struct, glob, pickle, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend'
V = J(SRV, 'Data', 'vmaps')
MID = 32 * 533.3333333
code = open(r'D:\_zsdc\gil\gate2\cross.py', encoding='utf-8').read()
code = code[code.index('def spawns():'):code.index("if __name__ == '__main__':")]
code = code.replace("'12654_*.vmtile'", "'907_*.vmtile'").replace("assert b[:8] == b'VMAP_4.7', b[:8]", "assert b[:6] == b'VMAP_4', b[:8]")
exec(code)
MAP = 907
_maps = {}
src = open(r'D:\_zsdc\fading\q1\build.py', encoding='utf-8').read()
exec(src[src.index('def terrain(x, y):'):src.index('def around(')])
F = pickle.load(open(r'D:\_zsdc\fading\q1\built.pkl', 'rb'))
pts = [('npc', s[0], s[1], s[2], s[3]) for s in F['spawns'] if s[0] < 9270100 or s[0] > 9270200] + [('obj', g[0], g[1], g[2], g[3]) for g in F['gos']]
pts.append(('grave', 190706, F['grave'][0], F['grave'][1], F['grave'][2]))
hits = collections.defaultdict(set)
all_ = spawns()
print('collision spawns on the map', len(all_))
cache = {}
for pos, rot, scale, box, name in all_:
    if box:
        gx, gy = (MID - box[3], MID - box[0]), (MID - box[4], MID - box[1])
        near = [k for k, p in enumerate(pts) if gx[0] - 1 <= p[2] <= gx[1] + 1 and gy[0] - 1 <= p[3] <= gy[1] + 1]
    else:
        near = [k for k, p in enumerate(pts) if math.hypot(MID - pos[0] - p[2], MID - pos[1] - p[3]) < 60]
    if not near:
        continue
    name = name.rstrip(chr(0))
    if name not in cache:
        has = os.path.exists(J(V, name + '.vmo')) or os.path.exists(J(V, name))
        cache[name] = list(triangles(name)) if has else []
    M = matrix(rot)
    for tri in cache[name]:
        w = []
        for v in tri:
            p = [sum(M[i][k] * v[k] for k in range(3)) * scale + pos[i] for i in range(3)]
            w.append((MID - p[0], MID - p[1], p[2]))
        a, b, c = w
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-9:
            continue
        lo = (min(a[0], b[0], c[0]), max(a[0], b[0], c[0]), min(a[1], b[1], c[1]), max(a[1], b[1], c[1]))
        for k in near:
            x, y = pts[k][2], pts[k][3]
            if not (lo[0] <= x <= lo[1] and lo[2] <= y <= lo[3]):
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v_ = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-5 and v_ >= -1e-5 and u + v_ <= 1 + 1e-5:
                z = u * a[2] + v_ * b[2] + (1 - u - v_) * c[2]
                nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                length = math.sqrt(((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])) ** 2 + ((b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])) ** 2 + nz ** 2)
                if length and abs(nz) / length > 0.6 and abs(z - pts[k][4]) < 15:
                    hits[k].add(round(z, 2))
bad = 0
result = []
for k, (kind, e, x, y, z) in enumerate(pts):
    t = terrain(x, y)
    floors = sorted(hits[k] | ({round(t, 2)} if abs(t - z) < 15 else set()))
    under = [f for f in floors if f <= z + 1.2]
    stand = max(under) if under else None
    above = [f for f in floors if z + 1.2 < f <= z + 3.5]
    diff = None if stand is None else z - stand
    flag = stand is None or abs(diff) > 0.45 or above
    if flag:
        bad += 1
    result.append((kind, e, x, y, z, stand, floors))
    if flag or kind != 'npc' or e < 9180000:
        print('%s %s %d (%.1f, %.1f) z %.2f floor %s diff %s above %s' % ('!!' if flag else 'ok', kind, e, x, y, z, stand, None if diff is None else round(diff, 2), above))
print('checked', len(pts), 'flagged', bad)
pickle.dump(result, open(r'D:\_zsdc\fading\q1\vfloor.pkl', 'wb'))
