import io, sys, pickle, collections, math, glob, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = pickle.load(open(r'D:\_zsdc\gil\b8\data.pkl', 'rb'))
T, U = D['quests'], D['world']
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\'", "'") if s.strip().startswith("'") else s.strip()
ct = {r['entry']: r for r in U['creature_template']}
cz = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if unq(r.get('locale') or r.get('Locale')) == 'zhCN'}
models = collections.defaultdict(list)
for r in U['creature_template_model']:
    models[r['CreatureID']].append(r['CreatureDisplayID'])
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
sp = collections.defaultdict(list)
for r in A['creature']:
    sp[r['id']].append(r)
shipped = ''
for p in glob.glob(r'D:\_zsdc\gil\b*\sql\02_world_*.sql'):
    shipped += open(p, encoding='utf-8').read()
ids = ['38854', '38331', '38469', '38287', '38363', '38147', '37916', '37938', '37921', '42141', '38611', '38539', '38144', '38149', '43727', '36616', '37783', '38144', '38218', '38464', '38465', '38466', '38467', '38468', '38470', '38473', '38415', '38420', '38424', '38426', '38348', '38530', '38533', '38615', '38617', '38553', '38150', '38364', '43729', '43751', '38377', '37807', '44427', '44429', '43566', '38753']
want_words = ('Tobias', 'Gorerot', 'Sylvanas', 'Bat', 'Catapult', 'Glaive', 'Hippogryph', 'Gunship', 'Krennan', 'Liam', 'Orc', 'Wolfmaw', 'Nightwind', 'Machine', 'Invading')
extra = [e for e, r in ct.items() if any(w.lower() in unq(r['name']).lower() for w in want_words)]
for e in sorted(set(ids) | set(extra), key=int):
    if e not in ct and e not in sp:
        continue
    n = unq(ct[e]['name']) if e in ct else '?'
    s = sp.get(e, [])
    ph = collections.Counter(r['PhaseId'] for r in s)
    cen = (round(sum(float(r['position_x']) for r in s) / len(s)), round(sum(float(r['position_y']) for r in s) / len(s)), round(sum(float(r['position_z']) for r in s) / len(s))) if s else None
    print(e, n, cz.get(e, ''), '| models', models.get(e, [])[:4], '| spawns', len(s), dict(ph.most_common(4)), cen, '| shipped' if re.search(r'^\(%s, ' % e, shipped, re.M) else '')
