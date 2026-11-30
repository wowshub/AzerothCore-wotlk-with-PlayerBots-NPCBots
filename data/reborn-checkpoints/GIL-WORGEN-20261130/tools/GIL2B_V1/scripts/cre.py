# -*- coding: utf-8 -*-
"""Read only: which creatures batch 2 would spawn, whether the stock database already has them, their displays and kill credits,
military district objects, and the smart scripts around the practice credit."""
import io, os, sys, pickle, collections, csv, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
D = pickle.load(open(r'D:\_zsdc\gil\b2\data.pkl', 'rb'))
U = D['world']
L = pickle.load(open(r'D:\_zsdc\gil\b1\looks_built.pkl', 'rb'))
B1 = pickle.load(open(r'D:\_zsdc\gil\b1\sql.pkl', 'rb'))
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\\'", "'") if s.strip().startswith("'") else s.strip()
ce = {r['entry']: r for r in U['creature_template']}
cn = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if unq(r.get('locale')) == 'zhCN'}
base = open(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world\creature_template.sql', encoding='utf-8', errors='replace').read()
stock = {int(m) for m in re.findall(r'^\s*\((\d+),', base[base.index('INSERT INTO `creature_template`'):], re.M)}
here = [r for r in D['near'] if (r['_area'] == 34757 and r['PhaseId'] in ('0', '40369')) or (r['_area'] == 34755 and r['PhaseId'] == '0') or r['id'] in D['need']]
cnt = collections.Counter(r['id'] for r in here)
tm = collections.defaultdict(list)
for m in U['creature_template_model']:
    tm[m['CreatureID']].append((int(m['Idx']), m['CreatureDisplayID'], m.get('DisplayScale')))
A = r'D:\_zsdc\wago_ach\data'
rows = lambda n: {r['ID']: r for r in csv.DictReader(open(os.path.join(A, n + '.csv'), encoding='utf-8-sig'))}
cdi, cmd, cde = rows('CreatureDisplayInfo'), rows('CreatureModelData'), rows('CreatureDisplayInfoExtra')
dif = collections.defaultdict(list)
for r in U['creature_template_difficulty']:
    dif[r['Entry']].append(r)
print('first template columns', list(U['creature_template'][0]))
for e, n in sorted(cnt.items(), key=lambda kv: int(kv[0])):
    t = ce.get(e, {})
    print('%6s %3d %s %s %s | batch1 %s | stock %s | kc %s %s | npcflag %s type %s' % (
        e, n, unq(t.get('name')), cn.get(e, ''), '', 'yes' if int(e) in B1['names'] else '-', 'YES' if int(e) in stock else '-', t.get('KillCredit1'), t.get('KillCredit2'), t.get('npcflag'), t.get('type')))
    for idx, d, sc in sorted(tm[e]):
        r = cdi.get(d, {})
        m = cmd.get(r.get('ModelID'), {})
        x = cde.get(r.get('ExtendedDisplayInfoID'), {})
        print('          display %6s sc %s | made %s | model %s fdid %s scale %s x %s | extra race %s sex %s' % (
            d, sc, L['made'].get(d, {}).get('id', '-'), r.get('ModelID'), m.get('FileDataID'), r.get('CreatureModelScale'), m.get('ModelScale'), x.get('DisplayRaceID'), x.get('DisplaySexID')))
print('--- objects in the military district, phase 0')
go = {r['entry']: r for r in U['gameobject_template']}
oc = collections.Counter(r['id'] for r in D['gnear'] if r['_area'] in (34757,) and r['PhaseId'] == '0')
for e, n in oc.most_common():
    g = go.get(e, {})
    print(e, n, g.get('type'), g.get('displayId'), unq(g.get('name')), g.get('size'))
print('--- smart scripts mentioning 44175')
for r in U['smart_scripts']:
    if '44175' in r.values():
        print({k: v for k, v in r.items() if v not in ('0', "''", 'NULL')})
for e in ('44175', '35916', '35118'):
    t = ce.get(e)
    if t:
        print(e, unq(t['name']), 'faction', t.get('faction'), 'KillCredit', t.get('KillCredit1'), t.get('KillCredit2'))
print([e for e, t in ce.items() if '44175' in (t.get('KillCredit1'), t.get('KillCredit2'))])
