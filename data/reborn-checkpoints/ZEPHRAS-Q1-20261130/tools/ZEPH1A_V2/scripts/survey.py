# -*- coding: utf-8 -*-
"""ZEPH1: facts needed for the map rows and picture fixes: area ids, liquids, building placements and scales,
occluder groups, indoor split groups.  python survey.py <name>"""
import io, os, sys, struct, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\forever\work'
NAME = sys.argv[1]
C = pickle.load(open(J(W, NAME + '.closure.pkl'), 'rb'))
seen, WDT = C['seen'], C['wdt']


def body(f):
    for d in ('raw',):
        try:
            return open(J(W, d, '%d.bin' % f), 'rb').read()
        except OSError:
            pass
    return None


def chunks(b):
    o = 0
    while o + 8 <= len(b):
        n = struct.unpack_from('<I', b, o + 4)[0]
        yield b[o:o + 4][::-1], b[o + 8:o + 8 + n]
        o += 8 + n


wdt = {}
for t, d in chunks(body(WDT)):
    wdt[t] = d
print('WDT flags', hex(struct.unpack_from('<I', wdt[b'MPHD'])[0]), 'chunks', [k.decode() for k in wdt])
tiles = [(i % 64, i // 64, struct.unpack_from('<8I', wdt[b'MAID'], i * 32)) for i in range(4096)
         if struct.unpack_from('<I', wdt[b'MAID'], i * 32)[0]]
areas, liq, tags = collections.Counter(), collections.Counter(), collections.Counter()
place, doodads = {}, 0
for x, y, e in tiles:
    for t, d in chunks(body(e[0])):
        tags['root ' + t.decode('latin1')] += 1
        if t == b'MCNK':
            areas[struct.unpack_from('<I', d, 0x34)[0]] += 1
        if t == b'MH2O':
            for i in range(256):
                ofs, layers = struct.unpack_from('<II', d, i * 12)
                for k in range(layers):
                    liq[struct.unpack_from('<H', d, ofs + k * 24)[0]] += 1
    for t, d in chunks(body(e[1]) or b''):
        tags['obj0 ' + t.decode('latin1')] += 1
        if t == b'MDDF':
            doodads += len(d) // 36
        if t == b'MODF':
            for i in range(len(d) // 64):
                nid, uid = struct.unpack_from('<II', d, i * 64)
                flags, ds, ns, scale = struct.unpack_from('<HHHH', d, i * 64 + 56)
                pos = struct.unpack_from('<3f', d, i * 64 + 8)
                place[uid] = (nid, flags, scale, pos, (x, y))
print('tiles', len(tiles), 'x', min(t[0] for t in tiles), max(t[0] for t in tiles), 'y', min(t[1] for t in tiles), max(t[1] for t in tiles))
print('chunk kinds', dict(sorted(tags.items())))
print('area ids', dict(areas))
print('terrain liquids', dict(liq))
scaled = [p for p in place.values() if p[1] & 4 and p[2] != 1024]
print('model placements', doodads, '| building placements', len(place), 'by id flag', sum(bool(p[1] & 8) for p in place.values()),
      'scaled', len(scaled), 'distinct (building,scale)', len({(p[0], p[2]) for p in scaled}))
wl, anti, split, groups = collections.Counter(), [], [], 0
for f, k in seen.items():
    if k != 'wmo':
        continue
    p = dict(chunks(body(f)))
    if b'MOHD' not in p:
        continue
    n = struct.unpack_from('<I', p[b'MOHD'], 4)[0]
    names = p.get(b'MOGN', b'')
    info = p.get(b'MOGI', b'')
    gf = struct.unpack('<%dI' % (len(p.get(b'GFID', b'')) // 4), p.get(b'GFID', b''))[:n]
    for gi, g in enumerate(gf):
        b = body(g) if g else None
        if not b:
            continue
        groups += 1
        m = dict(chunks(b))[b'MOGP']
        flags = struct.unpack_from('<I', m, 8)[0]
        flags2 = struct.unpack_from('<I', m, 60)[0]
        no = struct.unpack_from('<I', m, 0)[0]
        nm = names[no:names.find(b'\0', no)] if no < len(names) else b''
        if nm.lower() == b'antiportal':
            anti.append((f, g))
        if flags2 & 0xC0 and flags & 0x2000:
            split.append((f, g, hex(flags2)))
        gl = struct.unpack_from('<I', m, 52)[0]
        if gl:
            wl[(gl, hex(struct.unpack_from('<I', p[b'MOHD'], 60)[0]))] += 1
print('buildings', sum(k == 'wmo' for k in seen.values()), 'groups', groups)
print('building group liquids (value, root flags)', dict(wl))
print('occluder groups', len(anti), sorted({a[0] for a in anti}))
print('indoor split groups', len(split), sorted({a[0] for a in split}))
pickle.dump(dict(tiles=tiles, areas=areas, liq=liq, wl=wl, place=place, anti=anti, split=split), open(J(W, NAME + '.survey.pkl'), 'wb'))
