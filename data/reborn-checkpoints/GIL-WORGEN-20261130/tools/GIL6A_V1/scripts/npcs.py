# -*- coding: utf-8 -*-
"""Read only: people, monsters and objects of batch 5 - spawns by phase and height, retail looks, kill credits, what we already ship."""
import io, sys, pickle, collections, csv, glob, os, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = pickle.load(open(r'D:\_zsdc\gil\b6\data.pkl', 'rb'))
T, U = D['quests'], D['world']
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\\'", "'") if s.strip().startswith("'") else s.strip()
loc = lambda r: unq(r.get('locale') or r.get('Locale'))
ct = {r['entry']: r for r in U['creature_template']}
cz = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if loc(r) == 'zhCN'}
sp = collections.defaultdict(dict)
for r in D['near'] + D['mine']:
    sp[r['id']][r['guid']] = r
rows = lambda n: {r['ID']: r for r in csv.DictReader(open(r'D:\_zsdc\wago_ach\data\%s.csv' % n, encoding='utf-8-sig'))}
cdi, ex = rows('CreatureDisplayInfo'), rows('CreatureDisplayInfoExtra')
made = {}
for p in glob.glob(r'D:\_zsdc\gil\b[12345]\looks_built.pkl'):
    made.update(pickle.load(open(p, 'rb'))['made'])
have = collections.defaultdict(list)
for p in glob.glob(r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate2026112[6-9]\*\*\*.sql'):
    s = open(p, encoding='utf-8', errors='replace').read()
    a = s.find('INSERT INTO `creature_template` (')
    if a < 0:
        continue
    for e in re.findall(r"^\((\d+), ", s[a:s.find(';\n', a)], re.M):
        have[e].append(re.search(r'阶段([A-Z0-9]+)', p).group(1) if re.search(r'阶段([A-Z0-9]+)', p) else '?')
ids = collections.Counter(r['id'] for r in D['near'])
zone_areas = {'34786', '34792', '34793', '34714', '34806'}
want = sys.argv[1].split(',') if len(sys.argv) > 1 else None
for e, n in sorted(((e, len(v)) for e, v in sp.items()), key=lambda t: -t[1]):
    if want and e not in want:
        continue
    r = ct.get(e)
    if not r:
        continue
    s = sp[e]
    ph = collections.Counter(v['PhaseId'] for v in s.values())
    if not want:
        print('%s %s %s | %d %s%s' % (e, unq(r['name']), cz.get(e, ''), len(s), dict(ph.most_common(6)), ' | ours %s' % sorted(set(have[e])) if e in have else ''))
        continue
    models = [(m['CreatureDisplayID'], m.get('DisplayScale')) for m in U['creature_template_model'] if m['CreatureID'] == e]
    info = []
    for d, sc in models[:5]:
        x = cdi.get(d, {}).get('ExtendedDisplayInfoID')
        ee = ex.get(x, {})
        info.append('%s%s r%s s%s model %s scale %s' % (d, '(built %d)' % made[d]['id'] if d in made else '', ee.get('DisplayRaceID'), ee.get('DisplaySexID'), cdi.get(d, {}).get('ModelID'), sc))
    eq = [tuple(x.get('ItemID%d' % k) for k in (1, 2, 3)) for x in U['creature_equip_template'] if x['CreatureID'] == e and x.get('ID') == '1']
    print('\n%s %s %s | ours %s | spawns %d %s' % (e, unq(r['name']), cz.get(e, ''), sorted(set(have.get(e, []))), len(s), dict(ph.most_common(5))))
    print('   looks', info, '| equip', eq)
    print('   flags', {k: r.get(k) for k in ('npcflag', 'unit_flags', 'KillCredit1', 'KillCredit2', 'type', 'VehicleId', 'faction', 'MovementType') if r.get(k) not in (None, '0')},
          '| addon', [{k: v for k, v in a.items() if v not in ('0', "''", 'NULL')} for a in U['creature_template_addon'] if a['entry'] == e][:1])
    for v in sorted(s.values(), key=lambda v: (v['PhaseId'], float(v['position_x'])))[:int(os.environ.get('N', '8'))]:
        print('     ph %s area %s (%.1f, %.1f, %.1f) o %.2f mt %s wander %s' % (v['PhaseId'], v['_area'], float(v['position_x']), float(v['position_y']), float(v['position_z']), float(v['orientation']), v.get('MovementType'), v.get('wander_distance')))
if not want:
    print('\nobjects')
    gt = {r['entry']: r for r in U['gameobject_template']}
    g = collections.defaultdict(list)
    for r in D['gnear']:
        g[r['id']].append(r)
    for e, v in sorted(g.items(), key=lambda t: -len(t[1])):
        t = gt.get(e, {})
        print('%s %s type %s display %s x%d %s' % (e, unq(t.get('name')), t.get('type'), t.get('displayId'), len(v), dict(collections.Counter(r['PhaseId'] for r in v).most_common(5))))
