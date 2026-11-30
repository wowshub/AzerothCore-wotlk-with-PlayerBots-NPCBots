# -*- coding: utf-8 -*-
"""Read only: retail UI map, art, loading screen, area names for map 654, and what the client already has for them."""
import io, os, sys, csv, struct, collections, pickle

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
G = r'D:\_zsdc\wago69587'
J = os.path.join
rd = lambda n: list(csv.DictReader(open(J(G, n), encoding='utf-8-sig')))
print(sorted(os.listdir(G))[:80])
mp = next(r for r in rd('Map.csv') if r['ID'] == '654')
print('Map 654:', {k: v for k, v in mp.items() if v not in ('0', '', '-1')})
asg = [r for r in rd('UiMapAssignment.csv') if r.get('MapID') == '654']
ui = {r['ID']: r for r in rd('UiMap.csv')}
for r in asg:
    u = ui.get(r['UiMapID'], {})
    print('uimap', r['UiMapID'], u.get('Name_lang'), 'type', u.get('Type'), 'parent', u.get('ParentUiMapID'), 'area', r.get('AreaID'), 'order', r.get('OrderIndex'),
          'region', [round(float(r.get('Region_%d' % i)), 1) for i in range(6)], 'uimin', r.get('UiMin_0'), r.get('UiMin_1'), 'uimax', r.get('UiMax_0'), r.get('UiMax_1'))
x = rd('UiMapXMapArt.csv')
tl = rd('UiMapArtTile.csv')
for u in sorted({r['UiMapID'] for r in asg}):
    for a in [r for r in x if r['UiMapID'] == u]:
        t = [r for r in tl if r['UiMapArtID'] == a['UiMapArtID'] and r['LayerIndex'] == '0']
        if t:
            print('   art for', u, ui.get(u, {}).get('Name_lang'), 'art', a['UiMapArtID'], 'phase', a.get('PhaseID'), 'tiles', len(t), 'cols', 1 + max(int(r['ColIndex']) for r in t), 'rows', 1 + max(int(r['RowIndex']) for r in t))
en = {r['ID']: r for r in rd('AreaTable.csv')}
zh = {r['ID']: r for r in rd('AreaTable_zh.csv')}
rows = [r for r in en.values() if r['ContinentID'] == '654']
print('retail areas on 654:', len(rows))
for r in sorted(rows, key=lambda r: int(r['ID']))[:60]:
    print('  ', r['ID'], r['AreaName_lang'], '|', zh.get(r['ID'], {}).get('AreaName_lang'), 'parent', r['ParentAreaID'], 'bit', r['AreaBit'], 'faction', r.get('FactionGroupMask'))
ls = rd('LoadingScreens.csv') if os.path.exists(J(G, 'LoadingScreens.csv')) else []
print('loading screen', mp.get('LoadingScreenID'), [{k: v for k, v in r.items() if v not in ('0', '')} for r in ls if r['ID'] == mp.get('LoadingScreenID')])
