# -*- coding: utf-8 -*-
"""Read only: which batch 2 displays the installed client already draws, which need new rows, their retail textures,
and the core facts the class lessons depend on (credit creature, smart script enums)."""
import io, os, sys, csv, struct, pickle, collections, re, glob

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])   # re-wraps stdout itself
J = os.path.join


def table(name, pref):
    c = dict(carriers('DBFilesClient' + B + name))
    for a in pref:
        if a in c:
            b = c[a]
            _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
            rows = {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(n)}
            st = b[20 + n * rs:]
            return a, rows, (lambda o, st=st: st[o:st.find(b'\0', o)].decode('latin1') if 0 < o < len(st) else '')


a1, cdi, s1 = table('CreatureDisplayInfo.dbc', ('Patch-YB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq'))
a2, cmd, s2 = table('CreatureModelData.dbc', ('Patch-YB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq'))
A = r'D:\_zsdc\wago_ach\data'
rows = lambda n: {r['ID']: r for r in csv.DictReader(open(J(A, n + '.csv'), encoding='utf-8-sig'))}
rcdi, rcmd, rex = rows('CreatureDisplayInfo'), rows('CreatureModelData'), rows('CreatureDisplayInfoExtra')
NEED = ['29613', '29675', '29935', '29959', '29960', '29956', '29957', '29958', '29961', '29826', '30215', '36777', '36778', '36779', '36781', '29757', '23960', '2177', '44816', '20923']
fb = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
for d in NEED:
    r = rcdi.get(d)
    here = cdi.get(int(d))
    txt = ''
    if here:
        txt = 'client has: %s scale %.2f tex %s' % (s2(cmd[here[1]][2]), fb(here[4]), [s1(v) for v in here[6:9] if v])
    x = rex.get(r['ExtendedDisplayInfoID']) if r else None
    print(d, '| retail model fdid', r and rcmd[r['ModelID']]['FileDataID'], 'tex', r and [r[k] for k in r if k.startswith('TextureVariationFileDataID') and r[k] != '0'],
          'extra', r and r['ExtendedDisplayInfoID'], x and (x['DisplayRaceID'], x['DisplaySexID'], x['BakeMaterialResourcesID'], x['HDBakeMaterialResourcesID']), '|', txt or 'not in client')
want = {x[k] for d in NEED if d in rcdi for x in [rex.get(rcdi[d]['ExtendedDisplayInfoID'])] if x for k in ('BakeMaterialResourcesID', 'HDBakeMaterialResourcesID')}
tfd = collections.defaultdict(list)
for r in csv.DictReader(open(J(A, 'TextureFileData.csv'), encoding='utf-8-sig')):
    if r['MaterialResourcesID'] in want:
        tfd[r['MaterialResourcesID']].append(r['FileDataID'])
for d in NEED:
    x = rex.get(rcdi[d]['ExtendedDisplayInfoID']) if d in rcdi else None
    if x:
        print('  bake', d, 'SD', tfd.get(x['BakeMaterialResourcesID']), 'HD', tfd.get(x['HDBakeMaterialResourcesID']))
print('--- client cannon / horse displays')
use = collections.defaultdict(list)
for d, r in cdi.items():
    use[r[1]].append(d)
for k, r in cmd.items():
    p = s2(r[2]).lower()
    if ('cannon' in p and 'creature' in p) or p.endswith('\\ridinghorse.mdx') or p.endswith('horse.mdx'):
        print(' ', k, p, use.get(k, [])[:6])
CODE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots'
base = open(J(CODE, r'data\sql\base\db_world\creature_template.sql'), encoding='utf-8', errors='replace').read()
print('44175 in stock base:', bool(re.search(r'^\s*\(44175,', base, re.M)), '| quest 9214286 free in stock:', '(9214286,' not in open(J(CODE, r'data\sql\base\db_world\quest_template.sql'), encoding='utf-8', errors='replace').read())
h = open(J(CODE, r'src\server\game\AI\SmartScripts\SmartScriptMgr.h'), encoding='utf-8', errors='replace').read()
for n in ('SMART_EVENT_SPELLHIT ', 'SMART_ACTION_CALL_KILLEDMONSTER ', 'SMART_TARGET_ACTION_INVOKER '):
    m = re.search(re.escape(n) + r'\s*=\s*(\d+)', h)
    print(n.strip(), m and m.group(1))
