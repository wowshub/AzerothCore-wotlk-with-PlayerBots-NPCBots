# -*- coding: utf-8 -*-
"""Read only: which buildings with indoor-only groups stand in the Hardluck area, where the live occluders are, and whether other maps use them."""
import sys, struct, pickle, collections, math
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
exec(open(r'D:\_zsdc\fading\fmtlib.py', encoding='utf-8').read())
HALF = 17066.666
live = pickle.load(open(J(W, 'occ', 'live.pkl'), 'rb'))
anti = {r[0].lower() for r in live}
C = pickle.load(open(J(W, 'closure.pkl'), 'rb'))
tiles = [v['name'] for v in C['res'].values() if v['name'].lower().endswith('.adt')]
placed = []
for tile in tiles:
    d = get(ours, tile)[1]
    top_ = {}
    o = 0
    while o + 8 <= len(d):
        n = struct.unpack_from('<I', d, o + 4)[0]
        top_.setdefault(d[o:o + 4], d[o + 8:o + 8 + n])
        o += 8 + n
    names, ids, modf = top_.get(b'OMWM', b''), top_.get(b'DIWM', b''), top_.get(b'FDOM', b'')
    offs = struct.unpack('<%dI' % (len(ids) // 4), ids)
    for k in range(len(modf) // 64):
        nameid, uid = struct.unpack_from('<II', modf, k * 64)
        lo = struct.unpack_from('<3f', modf, k * 64 + 32)
        hi = struct.unpack_from('<3f', modf, k * 64 + 44)
        s = offs[nameid]
        name = names[s:names.find(b'\0', s)].decode('latin1')
        placed.append((uid, name, (HALF - hi[2], HALF - lo[2]), (HALF - hi[0], HALF - lo[0]), (lo[1], hi[1])))
placed = list({p[0]: p for p in placed}.values())
CENTRES = [(1202.5, -3616.3), (1339.0, -3826.0)]
dist = lambda p: min(math.hypot(max(p[2][0] - x, 0, x - p[2][1]), max(p[3][0] - y, 0, y - p[3][1])) for x, y in CENTRES)
cache = {}


def info(name):
    if name.lower() not in cache:
        a, d = get(ours, name)
        t = wchunks(d)
        indoor = []
        for g in range(len(t['MOGI'][0]) // 32):
            gd = get(ours, name[:-4] + '_%03d.wmo' % g)[1]
            f = struct.unpack_from('<I', gd, 28)[0]
            if f & 0x2000 and not f & 0x8 and not f & 0x4000000:
                indoor.append(g)
        cache[name.lower()] = (a, indoor)
    return cache[name.lower()]


print('placements of the buildings with live occluders:')
for p in placed:
    if p[1].lower() in anti:
        print('   %s uid %d at x %.0f..%.0f y %.0f..%.0f, %.0f yd from Hardluck' % (p[1].split(B)[-1], p[0], p[2][0], p[2][1], p[3][0], p[3][1], dist(p)))
town = collections.OrderedDict()
for p in sorted(placed, key=dist):
    if dist(p) > 350:
        continue
    a, indoor = info(p[1])
    if indoor:
        town.setdefault(p[1], [a, indoor, 0, dist(p), p[4]])
        town[p[1]][2] += 1
print('buildings with indoor-only groups within 350 yd:', len(town))
for n, v in town.items():
    print('   %-48s %-13s groups %2d placed %d nearest %.0f yd height %.0f..%.0f' % (n.split(B)[-1], v[0], len(v[1]), v[2], v[3], v[4][0], v[4][1]))
# who else uses them: any other map's tiles in our patches would need a private copy
pickle.dump(dict(town=town, placed=placed), open(J(W, 'occ', 'town.pkl'), 'wb'))
