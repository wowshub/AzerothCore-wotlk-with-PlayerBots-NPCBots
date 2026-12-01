import io, sys, math, struct, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open('walk.py', encoding='utf-8').read().split("N = Nav('nav802.pkl')")[0].split("D = sys.argv[2] + '/'")[1])
import pickle, collections, heapq
exec('class Nav:' + open('walk.py', encoding='utf-8').read().split('class Nav:')[1].split("N = Nav('nav802.pkl')")[0])
M = Nav('nav1.pkl')
S = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\maps'
def terrain(X, Y):
    d = open(os.path.join(S, '001%02d%02d.map' % (int(32 - X / 533.33333), int(32 - Y / 533.33333))), 'rb').read(); off = struct.unpack_from('<I', d, 20)[0]
    _, fl, lo, hi = struct.unpack_from('<4sIff', d, off)
    fx = 128 * (32 - X / 533.33333); fy = 128 * (32 - Y / 533.33333); i, j = int(fx) & 127, int(fy) & 127
    t, s, mx = ('H', 2, 65535.0) if fl & 2 else (('B', 1, 255.0) if fl & 4 else ('f', 4, 0))
    v = struct.unpack_from('<' + t, d, off + 16 + (i * 129 + j) * s)[0]
    return v if t == 'f' else lo + v * (hi - lo) / mx
start = M.near((2291.3, -1731.71, 118.36), 15)
dist = M.walk(start)
cand = []
for i, c in enumerate(M.cen):
    r = math.hypot(c[0] - 1706, c[1] + 1270)
    if r < 45 and i in dist:
        h = terrain(c[0], c[1])
        around = [terrain(c[0] + a, c[1] + b) for a in (-4, 0, 4) for b in (-4, 0, 4)]
        if abs(h - c[2]) < 0.8:
            cand.append((max(around) - min(around) + r * 0.03, round(c[0], 1), round(c[1], 1), round(h, 2), round(max(around) - min(around), 2), round(r), round(dist[i])))
print('reachable candidates', len(cand))
for k in sorted(cand)[:8]:
    print('x %.1f y %.1f z %.2f rough %.2f from turtle spot %d walk from graveyard %d' % k[1:])
