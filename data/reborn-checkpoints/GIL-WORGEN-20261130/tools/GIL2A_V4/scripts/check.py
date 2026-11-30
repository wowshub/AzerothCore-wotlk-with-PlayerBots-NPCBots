# -*- coding: utf-8 -*-
"""GATE: convert the two retail gate models, check they carry collision, and check every batch 1 target stays reachable."""
import io, os, sys, struct, pickle, math, heapq, collections, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
W = r'D:\_zsdc\gil\gate'
PROBE2 = os.path.join('D:' + os.sep, '_zsdc', 'home64f', 'w', 'build-x64', 'Release', 'RetailAssetProbe.exe')
STAGE = J(W, 'stage')
CACHE = J(STAGE, REL, '2', 'strict')
INI = J(STAGE, 'Data', 'Retail', 'collect.ini')
os.makedirs(CACHE, exist_ok=True)
open(INI, 'w', newline='\n').write('mode=local\npath=D:/wow12/World of Warcraft69587\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\n' % BUILD)
seen = {310495: 'm2', 310496: 'm2'}
fetch(sorted(seen), 'lvl')
wave = dict(seen)
while wave:
    nxt = {}
    for f, k in wave.items():
        b = raw(f)
        if b is None or k == 'leaf':
            continue
        for g, gk in refs(f, k, b):
            if g not in seen:
                nxt[g] = gk
    if nxt:
        fetch(sorted(nxt), 'lvl')
    seen.update(nxt)
    wave = nxt
assert all(raw(f) is not None for f in seen)
for f in (310495, 310496):
    b = raw(f)
    base = b.find(b'MD21') + 8
    n, off = struct.unpack_from('<II', b, base + 8)
    name = b[base + off:base + off + n].split(b'\0')[0].decode('latin1')
    print(f, 'name', name, '| files in closure', len(seen))
open(J(STAGE, 'Data', 'Retail', 'aliases_maps.csv'), 'w', newline='\n').write('310495;retail\\GilGate\\GilGateA.m2\r\n310496;retail\\GilGate\\GilGateB.m2\r\n')
off_ini = J(STAGE, 'Data', 'Retail', 'offline.ini')
open(off_ini, 'w', newline='\n').write('mode=local\npath=D:/_zsdc/gil/no_such_folder\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\naliases=aliases_maps.csv\n' % BUILD)
names = ['retail\\GilGate\\GilGateA.m2', 'retail\\GilGate\\GilGateB.m2', 'retail\\GilGate\\GilGateA00.skin', 'retail\\GilGate\\GilGateB00.skin']
lst = J(W, 'g.lst')
open(lst, 'w', newline='\n').write(''.join(x.replace(chr(92), '/') + '\n' for x in names))
out = J(W, 'converted')
os.makedirs(out, exist_ok=True)
r = subprocess.run([PROBE2, off_ini, '--batch', lst], env=dict(os.environ, PROBE_OUT=out), capture_output=True, text=True, errors='replace', cwd=J(STAGE, 'Data', 'Retail'), timeout=300)
print(r.stdout)
converted = [J(dp, x) for dp, _, fs in os.walk(out) for x in fs]
print('converted files', [os.path.basename(x) for x in converted])
for x in sorted(converted):
    b = open(x, 'rb').read()
    if b[:4] == b'MD20':
        ntri, otri, nv, ov = struct.unpack_from('<4I', b, 0xD8)
        vs = [struct.unpack_from('<3f', b, ov + 12 * i) for i in range(nv)]
        box = [(min(v[k] for v in vs), max(v[k] for v in vs)) for k in range(3)] if vs else None
        print(os.path.basename(x), 'collision triangles', ntri // 3, 'vertices', nv, 'box', [(round(a, 1), round(c, 1)) for a, c in box] if box else None)
pickle.dump(sorted(seen), open(J(W, 'assets.pkl'), 'wb'))
# ---------------- walking: treat both gates as walls
data = pickle.load(open(r'D:\_zsdc\gil\nav.pkl', 'rb'))
links = pickle.load(open(r'D:\_zsdc\gil\nav.pkl.links', 'rb'))
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in data]
adj = collections.defaultdict(list)
for a, b in links:
    adj[a].append(b)
    adj[b].append(a)
GATES = [((-1403.0, 1450.0), 4.707, 18.6), ((-1429.6, 1342.8), 1.818, 15.1)]
walls = [((x - h * -math.sin(o), y - h * math.cos(o)), (x + h * -math.sin(o), y + h * math.cos(o))) for (x, y), o, h in GATES]
for w_ in walls:
    print('gate spans', [tuple(round(v, 1) for v in p) for p in w_])


def cross(p, q, a, b):
    s = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return s(p, q, a) * s(p, q, b) < 0 and s(a, b, p) * s(a, b, q) < 0


def nearest(pt):
    c = [i for i in range(len(cen)) if abs(cen[i][0] - pt[0]) < 12 and abs(cen[i][1] - pt[1]) < 12 and abs(cen[i][2] - pt[2]) < 6]
    return min(c, key=lambda i: math.dist(cen[i], pt)) if c else None


def dijkstra(src, blocked):
    dist, prev, q = {src: 0}, {}, [(0, src)]
    while q:
        d, u = heapq.heappop(q)
        if d > dist[u]:
            continue
        for v in adj[u]:
            if blocked and any(cross(cen[u][:2], cen[v][:2], a, b) for a, b in walls):
                continue
            nd = d + math.dist(cen[u], cen[v])
            if nd < dist.get(v, 1e18):
                dist[v], prev[v] = nd, u
                heapq.heappush(q, (nd, v))
    return dist, prev


D = pickle.load(open(r'D:\_zsdc\gil\b1\data.pkl', 'rb'))
start = nearest((-1451.5, 1403.4, 35.6))
free, _ = dijkstra(start, False)
shut, prev = dijkstra(start, True)
targets = [('沃登中尉', (-1405, 1447, 36)), ('利亚姆(开场)', (-1448, 1407, 36)), ('利亚姆(入侵)', (-1438, 1401, 36)), ('格温(广场)', (-1465, 1404, 36)), ('军事区格温(交最后一个任务)', (-1633.1, 1303.8, 22))]
targets += [('补给箱' if r['id'] == '195306' else '房门', (float(r['position_x']), float(r['position_y']), float(r['position_z']))) for r in D['objects'] if r['id'] in ('195306', '195327') and r['PhaseId'] == '0']
res = collections.defaultdict(lambda: [0, 0, 0, []])
for name, p in targets:
    i = nearest(p)
    t = res[name]
    t[0] += 1
    if i in free:
        t[1] += 1
    if i in shut:
        t[2] += 1
        t[3].append(round(shut[i]))
for name, (n, a, b, d) in res.items():
    print('%-26s spots %2d | reachable open %2d, with both gates %2d | walk %s' % (name, n, a, b, (min(d), max(d)) if d else '-'))
