import io, sys, pickle, collections, re, math
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = pickle.load(open(r'D:\_zsdc\gil\b8\data.pkl', 'rb'))
U = D['world']
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\'", "'") if s.strip().startswith("'") else s.strip()
ct = {r['entry']: r for r in U['creature_template']}
models = collections.defaultdict(list)
for r in U['creature_template_model']:
    models[r['CreatureID']].append(r['CreatureDisplayID'])
for e, r in ct.items():
    n = unq(r['name'])
    if re.search('Bat|Hippogryph|Gunship|Torch|Memento|Tomb|Offering|Ghost|Spirit|Tobias', n):
        print(e, n, models.get(e, [])[:3])
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
print('gameobject keys', list(A.keys()))
gt = {r['entry']: r for r in U['gameobject_template']}
for e, r in gt.items():
    print('go tpl', e, unq(r.get('name')), 'type', r.get('type'), 'display', r.get('displayId'), [r.get('Data%d' % i) for i in range(3)])
c = collections.defaultdict(list)
for r in A['gameobject']:
    c[r['id']].append((float(r['position_x']), float(r['position_y']), float(r['position_z']), r.get('PhaseId')))
def near(p, rad, label):
    print('--', label)
    for i, v in c.items():
        got = [q for q in v if math.hypot(q[0] - p[0], q[1] - p[1]) < rad]
        if got:
            print('  go', i, unq(gt.get(i, {}).get('name', '?')), len(got), [tuple(round(x) for x in q[:3]) + (q[3],) for q in got[:4]])
near((-1728, 1872), 90, 'tunnel end / Krennan')
near((-1384, 3351), 160, 'gunship')
near((-1300, 2125), 40, 'harbor')
