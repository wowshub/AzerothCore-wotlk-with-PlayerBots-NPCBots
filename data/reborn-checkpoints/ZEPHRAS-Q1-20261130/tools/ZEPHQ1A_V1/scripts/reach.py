import io, sys, pickle, math, heapq, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
nav = pickle.load(open(r'D:\_zsdc\forever\work\nav.pkl', 'rb'))
lk = pickle.load(open(r'D:\_zsdc\forever\work\nav.pkl.links', 'rb'))
exec(open(r'D:\_zsdc\gil\b8b\route.py', encoding='utf-8').read().split('def inside')[1].join(['def inside', '']) if False else '')
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in nav]
adj = collections.defaultdict(list)
for a, b in lk:
    adj[a].append(b); adj[b].append(a)
def inside(p, x, y):
    s = 0
    for k in range(len(p)):
        a, b = p[k], p[(k + 1) % len(p)]
        cr = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
        if abs(cr) > 1e-4:
            if s and (cr > 0) != (s > 0): return False
            s = 1 if cr > 0 else -1
    return True
def poly(pt):
    c = [i for i, (p, _) in enumerate(nav) if min(v[0] for v in p) <= pt[0] <= max(v[0] for v in p) and min(v[1] for v in p) <= pt[1] <= max(v[1] for v in p) and inside(p, pt[0], pt[1]) and abs(cen[i][2] - pt[2]) < 6]
    return min(c, key=lambda i: abs(cen[i][2] - pt[2])) if c else None
B = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
first = {}
for s in B['spawns']:
    first.setdefault(s['entry'], s)
start = poly((4098.12, 1849.69, 975.55))
dist = {start: 0}; q = [(0, start)]
while q:
    d, u = heapq.heappop(q)
    if d > dist[u]: continue
    for v in adj[u]:
        nd = d + math.dist(cen[u], cen[v])
        if nd < dist.get(v, 1e18): dist[v] = nd; heapq.heappush(q, (nd, v))
for e, p in B['plan'].items():
    for who in (p[0], p[1]):
        s = first[who]
        i = poly((s['x'], s['y'], s['z']))
        if i is None or i not in dist:
            print('quest', e, 'npc', who, 'not walkable from start', (round(s['x']), round(s['y']), round(s['z'])))
for name, pt in (('leyline', (4294.48, 1655.91, 940.6)), ('spirit', (first[251166]['x'], first[251166]['y'], first[251166]['z'])), ('tower', B['top'] and (B['top']['x'], B['top']['y'], B['top']['z']))):
    i = poly(pt)
    print(name, [round(v) for v in pt], 'walk', round(dist[i]) if i in dist else None)
