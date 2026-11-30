# -*- coding: utf-8 -*-
"""Read only: chain links, objectives, givers, positions and phases of batch 2."""
import io, os, sys, pickle, collections, math

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
D = pickle.load(open(r'D:\_zsdc\gil\b2\data.pkl', 'rb'))
T, U = D['quests'], D['world']
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\\'", "'") if s.strip().startswith("'") else s.strip()
name = {r['entry']: unq(r['name']) for r in U['creature_template']}
cn = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if unq(r.get('locale')) == 'zhCN'}
nm = lambda e: '%s %s %s' % (e, name.get(e, '?'), cn.get(e, ''))
add = {r['ID']: r for r in T['quest_template_addon']}
qt = {r['ID']: r for r in T['quest_template']}
order = ['14099'] + [str(q) for c in D['chains'].values() for q in c] + ['14157']
for q in order:
    t, a = qt[q], add.get(q, {})
    print('==', q, unq(t['LogTitle']), '| prev', a.get('PrevQuestID'), 'next', a.get('NextQuestID'), 'excl', a.get('ExclusiveGroup'), 'class', a.get('AllowableClasses'),
          '| rewardNext', t.get('RewardNextQuest'), 'diff', t.get('RewardXPDifficulty'), 'money', t.get('RewardMoneyDifficulty'), 'srcspell', a.get('SourceSpellID'), 'flags', t.get('Flags'),
          '| items', [t.get('RewardItem%d' % i) for i in range(1, 5) if t.get('RewardItem%d' % i) not in ('0', None)], 'choice', [t.get('RewardChoiceItemID%d' % i) for i in range(1, 7) if t.get('RewardChoiceItemID%d' % i) not in ('0', None)],
          'rspell', t.get('RewardSpell'), t.get('RewardDisplaySpell1'), 'start', t.get('StartItem'))
    for o in T['quest_objectives']:
        if o['QuestID'] == q:
            print('     obj type', o['Type'], 'id', o['ObjectID'], 'x', o['Amount'], unq(o.get('Description')), nm(o['ObjectID']) if o['Type'] == '0' else '')
    for tb, label in (('creature_queststarter', 'from'), ('creature_questender', 'to')):
        print('    ', label, [nm(r['id']) for r in T[tb] if r['quest'] == q])
print('--- spawns of givers/targets')
ph = collections.defaultdict(list)
for r in D['mine']:
    ph[r['id']].append(r)
for e in sorted(D['need'], key=int):
    rows = ph.get(e, [])
    print(nm(e), 'spawns', len(rows), collections.Counter((r['PhaseId'], r['PhaseGroup'], r['_area']) for r in rows).most_common(5))
    for r in rows[:3]:
        print('       ', [round(float(r[k]), 1) for k in ('position_x', 'position_y', 'position_z')])
print('--- phase_area')
for r in U['phase_area']:
    print(r['AreaId'], r['PhaseId'], unq(r.get('Comment'))[:90])
print('--- conditions')
for r in U['conditions']:
    print({k: v for k, v in r.items() if v not in ('0', "''", 'NULL')})
print('--- everything in the military district areas by phase')
by = collections.defaultdict(collections.Counter)
for r in D['near']:
    by[(r['PhaseId'], r['_area'])][r['id']] += 1
for k in sorted(by):
    print(k, sum(by[k].values()), [(nm(e), n) for e, n in by[k].most_common(40)])
