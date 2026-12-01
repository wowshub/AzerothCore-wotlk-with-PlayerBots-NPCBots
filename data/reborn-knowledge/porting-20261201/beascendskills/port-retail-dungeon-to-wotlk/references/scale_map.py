# -*- coding: utf-8 -*-
"""MAPSCALE: resized copies of every scaled building of a ported map. python scale_map.py <wdt fdid> <first id> <out dir>"""
import io, os, sys, struct, pickle, shutil

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
src = open(r'D:\_zsdc\dung\scale.py', encoding='utf-8').read()
g = {}
exec(src.split('parts = lambda b')[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''), g)
chunks, walk, mul, u32s = g['chunks'], g['walk'], g['mul'], g['u32s']
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
WDT, FIRST, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
LIVE = u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\TwoFormsTables'
cached = raw


def read(fid):
    """What the client reads now: an overlay file wins over the cache (the split-group building fix lives there)."""
    p = os.path.join(LIVE, '%d.bin' % fid)
    if os.path.exists(p):
        return open(p, 'rb').read()
    return cached(fid)


# take the scaling functions from scale.py, with liquid handled instead of refused
body = src[src.index('def scale_root'):src.index('parts = lambda b')]
body = body.replace("        elif t == b'MOVB':\n            raise SystemExit('unexpected visible-block chunk')\n", '')
body = body.replace("""            elif t == b'MLIQ':
                raise SystemExit('scaled building with liquid')
""", '')
exec(body, g)
scale_root, scale_group = g['scale_root'], g['scale_group']


def scale_liquid(b, s):
    """3.3.5 liquid tiles have a fixed size, so a resized building gets a resampled grid."""
    out = bytearray()
    for tag, o, n in walk(b):
        if tag[::-1] != b'MOGP':
            out += b[o - 8:o + n]
            continue
        inner = bytearray(b[o:o + 68])
        for sub, so, sn in walk(b[:o + n], o + 68):
            data = bytes(b[so:so + sn])
            if sub[::-1] == b'MLIQ':
                xv, yv, xt, yt = struct.unpack_from('<4i', data, 0)
                base = [v * s for v in struct.unpack_from('<3f', data, 16)]
                mat = data[28:30]
                nxt, nyt = max(1, round(xt * s)), max(1, round(yt * s))
                verts = [data[30 + 8 * k: 38 + 8 * k] for k in range(xv * yv)]
                flags = data[30 + 8 * xv * yv: 30 + 8 * xv * yv + xt * yt]
                new = bytearray(struct.pack('<4i3f', nxt + 1, nyt + 1, nxt, nyt, *base)) + mat
                for j in range(nyt + 1):
                    for i in range(nxt + 1):
                        v = verts[min(yv - 1, round(j * yt / nyt)) * xv + min(xv - 1, round(i * xt / nxt))]
                        new += v[:4] + struct.pack('<f', struct.unpack_from('<f', v, 4)[0] * s)
                for j in range(nyt):
                    for i in range(nxt):
                        new.append(flags[min(yt - 1, int(j * yt / nyt)) * xt + min(xt - 1, int(i * xt / nxt))])
                data = bytes(new)
            inner += sub + struct.pack('<I', len(data)) + data
        out += tag + struct.pack('<I', len(inner)) + inner
    return bytes(out)


parts = lambda b: {t: d for t, d in chunks(b)}
a = parts(read(WDT))[b'DIAM']
tiles = [struct.unpack_from('<8I', a, i * 32) for i in range(4096) if struct.unpack_from('<I', a, i * 32)[0]]
need = {}
for e in tiles:
    b = read(e[1]) if e[1] else None
    if not b:
        continue
    for t, d in chunks(b):
        if t == b'FDOM':
            for i in range(len(d) // 64):
                fid = struct.unpack_from('<I', d, i * 64)[0]
                flags, _, _, sc = struct.unpack_from('<4H', d, i * 64 + 56)
                if flags & 4 and sc != 1024 and abs(round(sc / 1024, 2) - 1) > 1e-6:
                    assert flags & 8
                    need[(fid, round(sc / 1024, 2))] = None
print('distinct building+size', len(need))
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
nxt = FIRST
total = liquid = 0
for key in sorted(need):
    fid, s = key
    root = read(fid)
    c = parts(root)
    count = struct.unpack_from('<I', c[b'DHOM'], 4)[0]
    groups = u32s(c[b'DIFG'])[:count]
    new_root, nxt = nxt, nxt + 1
    new_groups = []
    for gfid in groups:
        data = read(gfid)
        assert data, gfid
        data = scale_group(data, s)
        if b'QILM' in data:
            data = scale_liquid(data, s)
            liquid += 1
        open(os.path.join(OUT, '%d.bin' % nxt), 'wb').write(data)
        total += len(data)
        new_groups.append(nxt)
        nxt += 1
    data = scale_root(root, s, new_groups)
    open(os.path.join(OUT, '%d.bin' % new_root), 'wb').write(data)
    total += len(data)
    need[key] = new_root
changed, tiles_changed = 0, []
for e in tiles:
    src_obj = read(e[1]) if e[1] else None
    if not src_obj:
        continue
    b = bytearray(src_obj)
    hit = 0
    for tag, o, n in walk(b):
        if tag == b'FDOM':
            for i in range(n // 64):
                at = o + i * 64
                fid = struct.unpack_from('<I', b, at)[0]
                flags, _, _, sc = struct.unpack_from('<4H', b, at + 56)
                key = (fid, round(sc / 1024, 2))
                if flags & 4 and key in need:
                    struct.pack_into('<I', b, at, need[key])
                    struct.pack_into('<H', b, at + 56, flags & ~4)
                    struct.pack_into('<H', b, at + 62, 1024)
                    hit += 1
    if hit:
        open(os.path.join(OUT, '%d.bin' % e[1]), 'wb').write(bytes(b))
        tiles_changed.append(e[1])
        changed += hit
print('copies', len(need), 'groups with liquid', liquid, '| files', len(os.listdir(OUT)), 'MB %.0f' % (total / 2 ** 20), '| tiles repointed', len(tiles_changed), 'placements', changed, '| ids', FIRST, '-', nxt - 1)
pickle.dump(dict(need=need, tiles=tiles_changed, first=FIRST, last=nxt - 1, wdt=WDT), open(OUT + '.pkl', 'wb'))
