# -*- coding: utf-8 -*-
"""Read only: the buildings around the spot in the screenshot, as the installed client resolves them."""
import sys, struct, pickle, collections, math
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
exec(open(r'D:\_zsdc\fading\fmtlib.py', encoding='utf-8').read())
R = pickle.load(open(J(W, 'rows.pkl'), 'rb'))
left, right, top, bottom = R['bounds']
PX, PY = 54.62, 58.40
Y = left - PX / 100 * (left - right)
X = top - PY / 100 * (top - bottom)
print('player world position about x %.0f y %.0f' % (X, Y))
HALF = 17066.666
MAPDIR_ = 'World' + B + 'Maps' + B + DIR
tx, ty = int((HALF - Y) // 533.3333), int((HALF - X) // 533.3333)
placed = {}
for i in range(tx - 1, tx + 2):
    for j in range(ty - 1, ty + 2):
        d = get(ours, MAPDIR_ + B + '%s_%d_%d.adt' % (DIR, i, j))[1]
        if d is None:
            continue
        top_ = {}
        o = 0
        while o + 8 <= len(d):
            n = struct.unpack_from('<I', d, o + 4)[0]
            top_.setdefault(d[o:o + 4], d[o + 8:o + 8 + n])
            o += 8 + n
        names = top_.get(b'OMWM', b'')
        ids = top_.get(b'DIWM', b'')
        offs = struct.unpack('<%dI' % (len(ids) // 4), ids)
        modf = top_.get(b'FDOM', b'')
        for k in range(len(modf) // 64):
            nameid, uid = struct.unpack_from('<II', modf, k * 64)
            pos = struct.unpack_from('<3f', modf, k * 64 + 8)
            lo = struct.unpack_from('<3f', modf, k * 64 + 32)
            hi = struct.unpack_from('<3f', modf, k * 64 + 44)
            s = offs[nameid]
            name = names[s:names.find(b'\0', s)].decode('latin1')
            # placement space: x = 17066 - worldY, y = height, z = 17066 - worldX
            bx = (HALF - hi[2], HALF - lo[2])
            by = (HALF - hi[0], HALF - lo[0])
            placed[uid] = (name, (HALF - pos[2], HALF - pos[0], pos[1]), bx, by, (lo[1], hi[1]))
near = []
for uid, (name, p, bx, by, bz) in placed.items():
    dx = max(bx[0] - X, 0, X - bx[1])
    dy = max(by[0] - Y, 0, Y - by[1])
    near.append((math.hypot(dx, dy), uid, name, p, bz, bx, by))
near.sort()
print('buildings whose box holds or nearly holds the spot:')
seen_names = []
for d_, uid, name, p, bz, bx, by in near:
    if d_ > 90:
        break
    a, data = get(ours, name)
    t = wchunks(data)
    hd = struct.unpack_from('<9I', t['MOHD'][0])
    ng, npor = hd[1], hd[2]
    mogn = t.get('MOGN', [b''])[0]
    mogi = t['MOGI'][0]
    flags = []
    anti = []
    for g in range(ng):
        f = struct.unpack_from('<I', mogi, g * 32)[0]
        nm = struct.unpack_from('<i', mogi, g * 32 + 28)[0]
        label = mogn[nm:mogn.find(b'\0', nm)].decode('latin1') if nm >= 0 else ''
        flags.append(f)
        gd = get(ours, name[:-4] + '_%03d.wmo' % g)[1]
        sub = wchunks(gd, 20 + 0x44)
        nv = len(sub.get('MOVT', [b''])[0]) // 12
        gflags = struct.unpack_from('<I', gd, 20 + 8)[0]
        if label.lower() == 'antiportal' or gflags & 0x4000000:
            v = sub.get('MOVT', [b''])[0]
            nonzero = any(abs(c) > 1e-3 for c in struct.unpack('<%df' % (len(v) // 4), v)) if v else False
            anti.append((g, label, nv, 'live' if nonzero else 'zeroed'))
    indoor = sum(1 for f in flags if f & 0x2000 and not f & 0x8)
    print('%5.1f yd uid %d %s [%s] groups %d portals %d indoor-only %d outdoor %d antiportal %s height %.0f..%.0f' % (
        d_, uid, name.split(B)[-1], a, ng, npor, indoor, sum(1 for f in flags if f & 0x8), anti[:4], bz[0], bz[1]))
    seen_names.append(name)
pickle.dump(dict(X=X, Y=Y, near=[(n[0], n[2], n[3]) for n in near if n[0] <= 90]), open(J(W, 'occ', 'where.pkl'), 'wb'))
