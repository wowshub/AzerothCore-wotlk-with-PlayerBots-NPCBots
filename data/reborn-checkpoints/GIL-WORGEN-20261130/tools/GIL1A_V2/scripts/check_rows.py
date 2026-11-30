# -*- coding: utf-8 -*-
"""Read only: what the client and server tables already hold for the areas, liquids and ids the new map needs."""
import io, os, sys, struct, pickle, hashlib

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
S = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
C = pickle.load(open(r'D:\_zsdc\gil\closure654.pkl', 'rb'))
areas = sorted(a for a in C['areas'] if a)
NAMES = ('Map.dbc', 'AreaTable.dbc', 'LiquidType.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc', 'WorldMapContinent.dbc', 'Light.dbc')
for n in NAMES:
    c = carriers('DBFilesClient' + B + n)
    winners = [a for a, _ in c if a.lower().startswith('patch-')]
    s = open(os.path.join(S, n), 'rb').read()
    print(n, '| patches', winners, '| server', hashlib.sha256(s).hexdigest()[:12])
    for a, d in c:
        if a in ('Patch-X.mpq', 'Patch-XA.mpq', 'Patch-YB.mpq', 'Patch-ZC.mpq'):
            _, cnt, nf, rs, ss = struct.unpack_from('<4sIIII', d)
            rows = [struct.unpack_from('<%dI' % nf, d, 20 + i * rs) for i in range(cnt)]
            st = d[20 + cnt * rs:]
            txt = lambda o: st[o:st.find(b'\0', o)].decode('utf-8', 'replace') if 0 < o < len(st) else ''
            print('    %-14s rows %d fields %d sha %s' % (a, cnt, nf, hashlib.sha256(d).hexdigest()[:12]))
            ids = {r[0]: r for r in rows}
            if n == 'AreaTable.dbc':
                print('      missing area ids', [x for x in areas if x not in ids])
                r = ids[4714]
                print('      4714 row', r[:5], 'flags', r[4], txt(r[11]), '| 4755', ids[4755][:5], txt(ids[4755][11]))
            if n == 'LiquidType.dbc':
                print('      has', {k: (txt(ids[k][1]) if k in ids else None) for k in (1, 2, 5, 15, 301)})
            if n == 'Map.dbc':
                print('      12654 free', 12654 not in ids, '| 12694 row', [(i, v) for i, v in enumerate(ids[12694]) if v and not 5 <= i <= 20])
            if n == 'WorldMapArea.dbc':
                print('      rows for gilneas zones', [(r[0], r[1], r[2], txt(r[3])) for r in rows if r[2] in (4714, 4755) or r[1] == 12654])
                print('      free 20430/20431', 20430 not in ids, 20431 not in ids, '| max', max(ids))
            if n == 'LoadingScreens.dbc':
                print('      max', max(ids), [(r[0], txt(r[1]), txt(r[2]), r[3:]) for r in rows if r[0] in (max(ids), 9405)])
            if n == 'WorldMapContinent.dbc':
                for r in rows:
                    if r[1] in (12694, 0):
                        print('      row', r[:4])
    srows = struct.unpack_from('<I', s, 4)[0]
    if n == 'AreaTable.dbc':
        ids = {struct.unpack_from('<I', s, 20 + i * struct.unpack_from('<I', s, 12)[0])[0] for i in range(srows)}
        print('    server missing area ids', [x for x in areas if x not in ids])
