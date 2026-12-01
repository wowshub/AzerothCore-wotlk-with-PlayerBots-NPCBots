# -*- coding: utf-8 -*-
"""Read only: every island building - live occluder groups, and the portal / indoor layout of the ones near Hardluck."""
import sys, struct, pickle, collections, math
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
exec(open(r'D:\_zsdc\fading\fmtlib.py', encoding='utf-8').read())
C = pickle.load(open(J(W, 'closure.pkl'), 'rb'))
names = sorted({v['name'] for v in C['res'].values() if v['kind'] == 'wmo'}, key=str.lower)
extra = [r'World\wmo\Dungeon\KezanDungeon\FDU_KEZAN_HORDE_GOBLIN_LAUNCHPAD02.WMO']
live, scaled_anti = [], collections.Counter()
for name in names:
    a, data = get(ours, name)
    if data is None:
        continue
    t = wchunks(data)
    if 'MOGI' not in t:
        continue
    ng = len(t['MOGI'][0]) // 32
    mogn = t.get('MOGN', [b''])[0]
    for g in range(ng):
        f, = struct.unpack_from('<I', t['MOGI'][0], g * 32)
        nm, = struct.unpack_from('<i', t['MOGI'][0], g * 32 + 28)
        label = mogn[nm:mogn.find(b'\0', nm)].decode('latin1') if nm >= 0 else ''
        ga, gd = get(ours, name[:-4] + '_%03d.wmo' % g)
        if gd is None:
            continue
        gflags, = struct.unpack_from('<I', gd, 20 + 8)
        sub = wchunks(gd, 20 + 0x44)
        own = sub.get('MOVT', [b''])[0]
        gn_off, = struct.unpack_from('<I', gd, 20)
        gname = mogn[gn_off:mogn.find(b'\0', gn_off)].decode('latin1') if gn_off < len(mogn) else ''
        is_anti = 'antiportal' in (label.lower(), gname.lower()) or gflags & 0x4000000 or f & 0x4000000
        if is_anti and own and any(abs(c) > 1e-3 for c in struct.unpack('<%df' % (len(own) // 4), own)):
            live.append((name, g, label, gname, hex(gflags), len(own) // 12, a, ga))
print('buildings', len(names), '| live occluder groups', len(live), 'in', len({r[0] for r in live}), 'buildings')
for r in live[:60]:
    print('  ', r[0].split(B)[-1], 'group', r[1], r[2], r[3], r[4], 'verts', r[5], r[6])
pickle.dump(live, open(J(W, 'occ', 'live.pkl'), 'wb'))
print('--- Hardluck buildings: groups, portals, flags')
for short in ('A01_GOBLINHOUSE_03', 'A01_GOBLINMODULAR_02', 'INFORTUNIA_CITY_01', 'INFORTUNIA_CITY_02', 'FADING_ISLAND_NZOTH_GIANTTEMPLE'):
    name = next(n for n in names if n.split(B)[-1].upper() == short + '.WMO')
    a, data = get(ours, name)
    t = wchunks(data)
    mogn = t.get('MOGN', [b''])[0]
    mopr = t.get('MOPR', [b''])[0]
    refs = [struct.unpack_from('<HHhH', mopr, i * 8) for i in range(len(mopr) // 8)]
    print(short, a, 'header', struct.unpack_from('<7I', t['MOHD'][0]), 'flags', struct.unpack_from('<H', t['MOHD'][0], 60)[0], 'portal refs', len(refs))
    for g in range(len(t['MOGI'][0]) // 32):
        f, = struct.unpack_from('<I', t['MOGI'][0], g * 32)
        box = struct.unpack_from('<6f', t['MOGI'][0], g * 32 + 4)
        gd = get(ours, name[:-4] + '_%03d.wmo' % g)[1]
        gflags, = struct.unpack_from('<I', gd, 20 + 8)
        pstart, pcount = struct.unpack_from('<HH', gd, 20 + 0x24)
        nm, = struct.unpack_from('<i', t['MOGI'][0], g * 32 + 28)
        label = mogn[nm:mogn.find(b'\0', nm)].decode('latin1') if nm >= 0 else ''
        print('    g%02d root %s file %s %s%s portals %d box %s %s' % (g, hex(f), hex(gflags), 'indoor ' if gflags & 0x2000 else '', 'exterior' if gflags & 0x8 else '', pcount,
              [round(v) for v in box], label[:24]))
