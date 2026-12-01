# -*- coding: utf-8 -*-
"""Read only: which building group lies under a camera near a Haranir spot, as the client decides indoor against outdoor.
python inside.py x y z"""
import io, os, sys, struct, math, collections, pickle
import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
LIVE = u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\TwoFormsTables'
cached = raw


def read(fid):
    p = os.path.join(LIVE, '%d.bin' % fid)
    return open(p, 'rb').read() if os.path.exists(p) else cached(fid)


PX, PY, PZ = [float(v) for v in sys.argv[1:4]]
MID = 17066.666666
parts = lambda b: {t: d for t, d in chunks(b)}
a = parts(read(5413167))[b'DIAM']
place = {}
tx, ty = int(32 - PY / (MID / 32)), int(32 - PX / (MID / 32))
for i in range(4096):
    e = struct.unpack_from('<8I', a, i * 32)
    if not e[1]:
        continue
    b = read(e[1])
    for t, d in chunks(b):
        if t == b'FDOM':
            for k in range(len(d) // 64):
                r = d[k * 64:k * 64 + 64]
                fid, uid = struct.unpack_from('<2I', r)
                pos = struct.unpack_from('<3f', r, 8)
                rot = struct.unpack_from('<3f', r, 20)
                ex = struct.unpack_from('<6f', r, 32)
                flags = struct.unpack_from('<H', r, 56)[0]
                xs, ys = sorted((MID - ex[2], MID - ex[5])), sorted((MID - ex[0], MID - ex[3]))
                if math.hypot(max(xs[0] - PX, 0, PX - xs[1]), max(ys[0] - PY, 0, PY - ys[1])) < 60:
                    place[uid] = (fid, pos, rot, flags)


def matrix(rot):
    z, y, x = [math.radians(v) for v in (rot[1], rot[0], rot[2])]
    Rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    return Rz @ Ry @ Rx


groups = []
for uid, (fid, pos, rot, flags) in place.items():
    root = read(fid)
    c = parts(root)
    n = struct.unpack_from('<I', c[b'DHOM'], 4)[0]
    nport = struct.unpack_from('<I', c[b'DHOM'], 8)[0]
    R = matrix(rot)
    ip = np.array((pos[2], pos[0], pos[1]))
    for gi, g in enumerate(struct.unpack_from('<%dI' % n, c[b'DIFG'])):
        gb = read(g)
        if not gb:
            continue
        m = parts(gb)[b'PGOM']
        fl, fl2 = struct.unpack_from('<I', m, 8)[0], struct.unpack_from('<I', m, 60)[0]
        pc = struct.unpack_from('<2H', m, 36)
        sub = {}
        for t, d in chunks(m, 68):
            sub.setdefault(t[::-1], d)
        V = np.frombuffer(sub[b'MOVT'], '<f4').reshape(-1, 3).astype(float)
        wide = b'MOVX' in sub
        I = np.frombuffer(sub[b'MOVX'] if wide else sub[b'MOVI'], '<u4' if wide else '<u2').astype(np.int64)
        P = np.frombuffer(sub[b'MOPY'], 'u1').reshape(-1, 2) if b'MOPY' in sub else None
        W = V @ R.T + ip
        W = np.stack((MID - W[:, 0], MID - W[:, 1], W[:, 2]), 1)
        T = W[I[:len(I) // 3 * 3]].reshape(-1, 3, 3)
        groups.append(dict(uid=uid, fid=fid, gi=gi, file=g, flags=fl, flags2=fl2, portals=pc, root_portals=nport, ngroup=n, T=T, P=P, lo=W.min(0), hi=W.max(0)))


def below(x, y, z):
    """triangles straight under (x,y,z): list of (drop, group, collides)"""
    out = []
    for g in groups:
        if not (g['lo'][0] <= x <= g['hi'][0] and g['lo'][1] <= y <= g['hi'][1] and g['lo'][2] <= z):
            continue
        T = g['T']
        A, B, C = T[:, 0], T[:, 1], T[:, 2]
        den = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1])
        ok = np.abs(den) > 1e-9
        den = np.where(ok, den, 1)
        u = ((B[:, 1] - C[:, 1]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (y - C[:, 1])) / den
        v = ((C[:, 1] - A[:, 1]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (y - C[:, 1])) / den
        w = 1 - u - v
        h = u * A[:, 2] + v * B[:, 2] + w * C[:, 2]
        for i in np.nonzero(ok & (u >= 0) & (v >= 0) & (w >= 0) & (h <= z))[0]:
            col = True
            if g['P'] is not None and i < len(g['P']):
                f, m = g['P'][i]
                col = bool(f & 0x08) or (bool(f & 0x20) and not f & 0x04)
            out.append((z - h[i], g, col))
    return sorted(out, key=lambda t: t[0])


kind = lambda g: 'OUTDOOR' if g['flags'] & 0x8 else ('indoor' if g['flags'] & 0x2000 else 'neither')
print('placements within 60 yd', len(place), '| groups', len(groups))
c = collections.Counter(kind(g) for g in groups)
print('groups by kind', dict(c))
h = below(PX, PY, PZ + 2)
print('under the character:', [(round(float(d), 2), g['fid'], g['gi'], kind(g), hex(g['flags']), 'collides' if col else 'visual') for d, g, col in h[:6]])
# cameras around the character, as the view turns and zooms
seen = collections.Counter()
detail = {}
total = 0
for dist in (4, 8, 15, 25):
    for ang in range(0, 360, 15):
        for up in (3, 8, 15):
            x, y, z = PX + dist * math.cos(math.radians(ang)), PY + dist * math.sin(math.radians(ang)), PZ + up
            h = [t for t in below(x, y, z) if t[2]]
            total += 1
            if not h:
                seen['no building below (terrain)'] += 1
                continue
            g = h[0][1]
            seen[kind(g)] += 1
            if kind(g) != 'OUTDOOR':
                detail.setdefault((g['fid'], g['gi'], g['uid']), []).append((dist, ang, up, round(float(h[0][0]), 1)))
print('camera positions', total, dict(seen))
for k, v in sorted(detail.items(), key=lambda t: -len(t[1])):
    g = next(g for g in groups if (g['fid'], g['gi'], g['uid']) == k)
    print('  non-outdoor floor: building %d group %d/%d (file %d) flags %s flags2 %s portals %s of building %d | %d cameras, e.g. %s | size %s' % (
        k[0], k[1], g['ngroup'], g['file'], hex(g['flags']), hex(g['flags2']), g['portals'], g['root_portals'], len(v), v[:2], (g['hi'] - g['lo']).round().astype(int).tolist()))
inbox = [g for g in groups if kind(g) == 'indoor' and all(g['lo'][i] <= (PX, PY, PZ + 2)[i] <= g['hi'][i] for i in range(3))]
print('indoor group boxes containing the character:', [(g['fid'], g['gi'], hex(g['flags']), g['portals']) for g in inbox])
