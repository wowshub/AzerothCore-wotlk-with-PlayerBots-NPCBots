import pickle, math, collections, heapq, io, sys
sys.path.insert(0, sys.argv[1]); from tsql import table
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = sys.argv[2] + '/'


class Nav:
    def __init__(self, f):
        self.data = pickle.load(open(f, 'rb')); links = pickle.load(open(f + '.links', 'rb'))
        self.cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in self.data]
        self.adj = collections.defaultdict(list)
        for a, b in links:
            self.adj[a].append(b); self.adj[b].append(a)
        self.grid = collections.defaultdict(list)
        for i, c in enumerate(self.cen):
            self.grid[int(c[0] // 30), int(c[1] // 30)].append(i)

    def near(self, pt, reach=6.0):
        best = None
        gx, gy = int(pt[0] // 30), int(pt[1] // 30)
        for a in range(-2, 3):
            for b in range(-2, 3):
                for i in self.grid[gx + a, gy + b]:
                    p = self.data[i][0]
                    s = [(p[(k + 1) % len(p)][0] - p[k][0]) * (pt[1] - p[k][1]) - (p[(k + 1) % len(p)][1] - p[k][1]) * (pt[0] - p[k][0]) for k in range(len(p))]
                    inside = all(v >= -0.01 for v in s) or all(v <= 0.01 for v in s)
                    d = (0 if inside else math.dist(self.cen[i][:2], pt[:2])) + abs(self.cen[i][2] - pt[2]) * 0.7
                    if (inside or math.dist(self.cen[i][:2], pt[:2]) < reach) and (best is None or d < best[0]):
                        best = (d, i)
        return best[1] if best else None

    def walk(self, src):
        dist, q = {src: 0}, [(0, src)]
        while q:
            d, u = heapq.heappop(q)
            if d > dist[u]:
                continue
            for v in self.adj[u]:
                nd = d + math.dist(self.cen[u], self.cen[v])
                if nd < dist.get(v, 1e18):
                    dist[v] = nd; heapq.heappush(q, (nd, v))
        return dist


N = Nav('nav802.pkl')
start = N.near((579.13, 90.7, 276.11))
print('arrival polygon', start, N.cen[start] if start is not None else None)
dist = N.walk(start)
_, cr = table(D + 'tw_world_creature.sql', 'creature')
_, tr = table(D + 'tw_world_creature_template.sql', 'creature_template')
names = {r['entry']: r['name'] for r in tr}
bosses = (92107, 92105, 92106, 92108, 92109, 92110, 92111, 92133)
reach = off = cut = 0
for r in cr:
    if r['map'] != 802: continue
    pt = (r['position_x'], r['position_y'], r['position_z'])
    i = N.near(pt)
    if i is None: off += 1
    elif i in dist: reach += 1
    else: cut += 1
    if r['id'] in bosses:
        print(' boss', r['id'], names[r['id']], [round(v, 1) for v in pt], 'walk', round(dist[i]) if i in dist else ('off mesh' if i is None else 'NOT CONNECTED'))
print('spawns reachable', reach, 'on a separate piece', cut, 'off mesh', off)
for n, pt in (('exit trigger', (585.62, 96.658, 275.854)), ('turtle arrival', (579.13, 90.7, 276.11))):
    i = N.near(pt, 3)
    print(n, 'polygon', None if i is None else [round(v, 1) for v in N.cen[i]], 'walk', None if i is None else round(dist.get(i, -1)))
M = Nav('nav1.pkl')
g = M.near((1706, -1270, 163.95))
print('gate polygon', None if g is None else [round(v, 1) for v in M.cen[g]])
if g is not None:
    d2 = M.walk(g)
    for n, pt in (('Nightsong graveyard', (2291.3, -1731.71, 118.36)), ('Astranaar graveyard', (2633.41, -629.74, 107.58))):
        j = M.near(pt, 12)
        print(' walk gate ->', n, None if j is None else round(d2.get(j, -1)))
    print(' connected area polygons', len(d2))
