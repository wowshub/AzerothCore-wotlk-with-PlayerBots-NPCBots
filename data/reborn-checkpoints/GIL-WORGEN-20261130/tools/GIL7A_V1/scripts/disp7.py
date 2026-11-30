exec(open(r'D:\_zsdc\gil\b6\disp.py', encoding='utf-8').read().split("for d in (5008,")[0])
import pickle, glob
rows_ = rows
rcdi, rex = rows_('CreatureDisplayInfo'), rows_('CreatureDisplayInfoExtra')
made = {}
for p in glob.glob(r'D:\_zsdc\gil\b[1-5]\looks_built.pkl'):
    made.update(pickle.load(open(p, 'rb'))['made'])
for d in (30730, 30735, 7864, 16176, 30714, 30785, 30288, 30813, 30216, 29613, 29675, 29301, 33508, 21746, 10702, 1917, 30290, 29463, 29476, 29619):
    r = rcdi.get(str(d), {})
    x = rex.get(r.get('ExtendedDisplayInfoID'), {})
    print(d, 'retail race', x.get('DisplayRaceID'), 'sex', x.get('DisplaySexID'), 'model', r.get('ModelID'), '| ours', made.get(str(d), {}).get('id'), '| client', desc(d))
for d in (712002, 712005, 712006, 712008, 712014, 712019, 712032, 2865, 1692, 3330, 4618, 5008, 1648, 1666, 2855):
    print(d, desc(d))
ct = {r['entry']: r for r in load('creature_template')}
model = {}
for r in load('creature_template_model'):
    model.setdefault(r['CreatureID'], []).append(int(r['CreatureDisplayID']))
for name in ('Venture Co. Overseer', 'Deathstalker', 'High Executor', 'Apothecary Renferrel', 'Apothecary Zinge', 'Abomination', 'Patchwerk', 'Lord ', 'Noble', 'Baron '):
    hit = [(e, r['name']) for e, r in ct.items() if r['name'].startswith(name)][:6]
    for e, n in hit:
        print(n, e, [(d, desc(d)) for d in model.get(e, [])[:1]])
