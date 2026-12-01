# -*- coding: utf-8 -*-
"""Client and server table rows for map 907, appended to the live tables. Also music files and the loading screen."""
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
NAMEZH = u'消逝群岛'
# our id -> (name, exploration level: design choice)
AZH = {10019: (u'阿扎尔海', 1), 10111: (u'消逝雪山', 10), 10163: (u'消逝群岛', 1), 10164: (u'低语海岸', 7), 10165: (u'朝圣者湾', 7), 10166: (u'艾尔霍尔德', 10),
       10167: (u'符文堆', 8), 10168: (u'艾伊伦灯塔', 8), 10169: (u'缆车高地', 9), 10170: (u'试炼者悬崖', 9), 10171: (u'加尔纳墓地', 9), 10172: (u'迷雾海滩', 9),
       10173: (u'旧萨尔提连', 10), 10174: (u'萨尔提连沉没废墟', 10), 10175: (u'津·恩佐西', 10), 10176: (u'怀姆小村', 10), 10177: (u'深渊草甸', 10), 10178: (u'闷燃峡谷', 10),
       10179: (u'幽光深渊', 10), 10180: (u'暮谷森林', 6), 10181: (u'肯瑞托塔', 7), 10182: (u'暗烛大地穴', 8), 10183: (u'曲趾地穴', 6), 10184: (u'咳鼻地穴', 7),
       10185: (u'扭牙地穴', 8), 10186: (u'恩惠镇', 5), 10187: (u'速燃露天矿', 5), 10188: (u'金色花原', 6), 10189: (u'霉运港', 2), 10190: (u'速燃公司外围', 3),
       10191: (u'速燃公司', 4), 10192: (u'锯齿海岸', 4), 10193: (u'阿尔扎丁废墟', 10), 10194: (u'协和码头', 1)}
assert set(AZH) == set(AREA)
CLIENT = ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'WorldMapContinent.dbc', 'MapDifficulty.dbc', 'LoadingScreens.dbc', 'Light.dbc', 'LightParams.dbc',
          'LightIntBand.dbc', 'LightFloatBand.dbc', 'LightSkybox.dbc', 'ZoneMusic.dbc', 'ZoneIntroMusicTable.dbc', 'SoundEntries.dbc')
SERVER = ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'MapDifficulty.dbc', 'LoadingScreens.dbc')
donor = {n: Dbc(get(coa, 'DBFilesClient' + B + n)[1]) for n in CLIENT}
client, home = {}, {}
for n in CLIENT:
    a, d = get(ours, 'DBFilesClient' + B + n)
    client[n], home[n] = Dbc(d), a
    assert client[n].nf == donor[n].nf, (n, client[n].nf, donor[n].nf)
print('client tables live in', collections.Counter(home.values()), {n: a for n, a in home.items() if a.lower() != 'patch-x.mpq'})
server = {n: Dbc(open(J(DBC, n), 'rb').read()) for n in SERVER}
sides = {'client': client, 'server': server}
used_bits = {r[3] for s in sides.values() for r in s['AreaTable.dbc'].recs}
free = [b for b in range(4095, 0, -1) if b not in used_bits]
bits = {a: free[k] for k, a in enumerate(sorted(AREA))}
dm = donor['Map.dbc'].get(MID)
left, right, top, bottom = [bf(v) for v in donor['WorldMapArea.dbc'].get(2065)[4:8]]
print('bounds', left, right, top, bottom)
C = pickle.load(open(J(W, 'closure.pkl'), 'rb'))
tx = [t[0] for t in C['tiles']]
ty = [t[1] for t in C['tiles']]
WMA_ZONE, WMA_CONT, CONT_ID, MD_ID, LS_ID = 2065, 2066, 22, 9345, 1017
extra = {}          # client files these rows need
# loading screen
d = donor['LoadingScreens.dbc'].get(LS_ID)
ls_path = donor['LoadingScreens.dbc'].text(d[2])
wide = ls_path[:-4] + 'Wide.blp'
assert get(coa, ls_path)[1], ls_path
has_wide = get(coa, wide)[1] is not None
extra[ls_path] = get(coa, ls_path)[1]
if has_wide:
    extra[wide] = get(coa, wide)[1]
print('loading screen', ls_path, 'wide art', has_wide, 'flag', d[3])
# lights
lights = [r for r in donor['Light.dbc'].recs if r[1] == MID]
newp = sorted({p for r in lights for p in r[7:15] if p and p not in client['LightParams.dbc'].index})
print('light rows', len(lights), 'new light parameter rows', newp)
# music
zm_ids = sorted({r[8] for r in donor['AreaTable.dbc'].recs if r[1] == MID and r[8]})
intro_ids = sorted({r[9] for r in donor['AreaTable.dbc'].recs if r[1] == MID and r[9]})
sound_ids = sorted({v for i in zm_ids for v in donor['ZoneMusic.dbc'].get(i)[6:8] if v} | {donor['ZoneIntroMusicTable.dbc'].get(i)[2] for i in intro_ids})
for i in sound_ids:
    assert i not in client['SoundEntries.dbc'].index, i
    r = donor['SoundEntries.dbc'].get(i)
    folder = donor['SoundEntries.dbc'].text(r[23])
    for k in range(3, 13):
        f = donor['SoundEntries.dbc'].text(r[k])
        if f:
            p = folder + B + f
            a, data = get(coa, p)
            if data and not find(ours, p)[0]:
                extra[p] = data
print('music: zone rows', len(zm_ids), 'intro', len(intro_ids), 'sound rows', len(sound_ids), 'music files', sum(1 for p in extra if p.lower().endswith(('.mp3', '.wav', '.ogg'))))


def copy_row(side_table, name, i, strings):
    r = list(donor[name].get(i))
    for k in strings:
        r[k] = side_table.add(donor[name].text(r[k]))
    side_table.append(r)


for side, T in sides.items():
    mp, at, wma = T['Map.dbc'], T['AreaTable.dbc'], T['WorldMapArea.dbc']
    assert MID not in mp.index and not any(v in at.index for v in AREA.values()) and WMA_ZONE not in wma.index and WMA_CONT not in wma.index, side
    r = list(mp.get(12991))
    old = mp.text(r[5])
    r[0], r[1] = MID, mp.add(DIR)
    nm = mp.add(NAMEZH)
    for i in range(5, 21):
        if r[i] and mp.text(r[i]) == old:
            r[i] = nm
    r[5] = nm
    r[22], r[57] = ZONE, LS_ID
    assert r[63] == 0 and r[2] == 0
    mp.append(r)
    zone_tpl, sub_tpl = at.get(141), at.get(188)
    assert zone_tpl and sub_tpl and zone_tpl[2] == 0 and sub_tpl[2] == 141, side
    for src_id in sorted(AREA, key=lambda a: a != 10163):
        new_id = AREA[src_id]
        title, level = AZH[src_id]
        row = list(zone_tpl if new_id == ZONE else sub_tpl)
        row[0], row[1], row[2], row[3] = new_id, MID, 0 if new_id == ZONE else ZONE, bits[src_id]
        dr = donor['AreaTable.dbc'].get(src_id)
        assert dr[7] in (0, 47), (src_id, dr[7])          # 47 is the same stock ambience row on both sides
        row[7], row[8], row[9], row[10] = dr[7], dr[8], dr[9], level
        s = at.add(title)
        for i in range(11, 27):
            row[i] = s if i == 11 else 0
        row[28] = 0
        at.append(row)
    zb = [fb(left), fb(right), fb(top), fb(bottom)]
    nz = wma.add(ART)
    wma.append([WMA_ZONE, MID, ZONE, nz] + zb + [0xFFFFFFFF, 0, WMA_CONT])
    wma.append([WMA_CONT, MID, 0, nz] + zb + [0xFFFFFFFF, 0, 0])
    md = T['MapDifficulty.dbc']
    row = list(md.get(1))
    assert row[1] == 0 and row[2] == 0 and not any(x[1] == MID for x in md.recs)
    row[0], row[1] = MD_ID, MID
    md.append(row)
    ls = T['LoadingScreens.dbc']
    ls.append([LS_ID, ls.add('FadingIsland'), ls.add(ls_path), 1 if has_wide else 0])
    if side == 'client':
        wmc = T['WorldMapContinent.dbc']
        assert CONT_ID not in wmc.index
        c = list(next(x for x in wmc.recs if x[1] == 12991))
        c[0], c[1] = CONT_ID, MID
        c[2], c[3], c[4], c[5] = min(tx), max(tx), min(ty), max(ty)
        c[9], c[10], c[11], c[12] = fb(bottom), fb(right), fb(top), fb(left)
        wmc.append(c)
        for lr in lights:
            copy_row(T['Light.dbc'], 'Light.dbc', lr[0], ())
        sky_rows = set()
        for p in newp:
            row = list(donor['LightParams.dbc'].get(p))
            if row[2]:
                sk = donor['LightSkybox.dbc'].get(row[2])
                model = donor['LightSkybox.dbc'].text(sk[1])
                present = find(ours, model)[0] or source(model)[1] is not None
                if present:
                    sky_rows.add(row[2])
                else:
                    row[2] = 0
            T['LightParams.dbc'].append(row)
            for name, per in (('LightIntBand.dbc', 18), ('LightFloatBand.dbc', 6)):
                for k in range((p - 1) * per + 1, p * per + 1):
                    if donor[name].get(k):
                        copy_row(T[name], name, k, ())
        for s in sorted(sky_rows):
            if s not in T['LightSkybox.dbc'].index:
                copy_row(T['LightSkybox.dbc'], 'LightSkybox.dbc', s, (1,))
        print('sky box rows added', sorted(sky_rows))
        for i in zm_ids:
            copy_row(T['ZoneMusic.dbc'], 'ZoneMusic.dbc', i, (1,))
        for i in intro_ids:
            copy_row(T['ZoneIntroMusicTable.dbc'], 'ZoneIntroMusicTable.dbc', i, (1,))
        for i in sound_ids:
            copy_row(T['SoundEntries.dbc'], 'SoundEntries.dbc', i, tuple(range(2, 13)) + (23,))
    dst, und = J(OUT, side + '_dbc'), J(OUT, 'undo_' + side + '_dbc')
    for n, t in T.items():
        new = t.blob()
        if new == t.raw:
            continue
        save(J(dst, n), new)
        save(J(und, n), t.raw)
        print(side, n, 'rows', t.before, '->', len(t.recs), sha(t.raw)[:12], '->', sha(new)[:12], home[n] if side == 'client' else '')
for p, data in extra.items():
    save(J(OUT, 'extra', p), data)
print('extra client files', len(extra), 'MB %.0f' % (sum(map(len, extra.values())) / 1e6))
print('areas', len(AREA), 'ids', min(AREA.values()), '-', max(AREA.values()), 'explore bits', min(bits.values()), '-', max(bits.values()))
pickle.dump(dict(home=home, bounds=(left, right, top, bottom), bits=bits, AZH=AZH, AREA=AREA), open(J(W, 'rows.pkl'), 'wb'))
