# -*- coding: utf-8 -*-
"""Read only: print the batch 3 quests, their people, objectives and phases."""
import io, sys, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = pickle.load(open(r'D:\_zsdc\gil\b8\data.pkl', 'rb'))
T, U = D['quests'], D['world']
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\\'", "'") if s.strip().startswith("'") else s.strip()
ct = {r['entry']: r for r in U['creature_template']}
cz = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if unq(r.get('locale') or r.get('Locale')) == 'zhCN'}
name = lambda e: '%s %s%s' % (e, unq(ct[e]['name']) if e in ct else '?', cz.get(e, ''))
Q = sys.argv[1].split(',')
qt = {r['ID']: r for r in T['quest_template']}
ad = {r['ID']: r for r in T['quest_template_addon']}
zh = {r['ID']: r for r in T['quest_template_locale'] if unq(r.get('locale') or r.get('Locale')) == 'zhCN'}
by = collections.defaultdict(list)
for r in D['near'] + D['mine']:
    if all(x['guid'] != r['guid'] for x in by[r['id']]):
        by[r['id']].append(r)
for i in Q:
    r, a = qt.get(i, {}), ad.get(i, {})
    print('\n== %s %s / %s' % (i, unq(r.get('LogTitle')), unq(zh.get(i, {}).get('Title'))))
    print('   prev %s next %s excl %s class %s | RewardNext %s money %s xp %s flags %s item %s spell %s source %s' % (a.get('PrevQuestID'), a.get('NextQuestID'), a.get('ExclusiveGroup'), a.get('AllowableClasses'),
          r.get('RewardNextQuest'), r.get('RewardMoney'), r.get('RewardXPDifficulty'), r.get('Flags'), [r.get('RewardItem%d' % k) for k in (1, 2, 3, 4) if r.get('RewardItem%d' % k) not in (None, '0')]
          + [r.get('RewardChoiceItemID%d' % k) for k in range(1, 7) if r.get('RewardChoiceItemID%d' % k) not in (None, '0')], r.get('RewardSpell'), a.get('ProvidedItemCount')))
    print('   log:', unq(r.get('LogDescription'))[:200])
    print('   desc:', unq(r.get('QuestDescription'))[:600])
    for o in T['quest_objectives']:
        if o['QuestID'] == i:
            print('   objective type %s id %s x%s %s' % (o['Type'], o['ObjectID'], o['Amount'], unq(o.get('Description'))))
    for t in ('creature_queststarter', 'creature_questender', 'gameobject_queststarter', 'gameobject_questender'):
        who = [x['id'] for x in T.get(t, []) if x['quest'] == i]
        if who:
            print('  ', t, [name(w) if t.startswith('creature') else w for w in who])
            for w in who:
                if t.startswith('creature'):
                    sp = collections.Counter((s['PhaseId'], s['_area'], round(float(s['position_x'])), round(float(s['position_y'])), round(float(s['position_z']))) for s in by[w])
                    print('      spawns', w, sorted(sp)[:8])
print('\nphase_area:')
for p in U['phase_area']:
    print('  area', p.get('AreaId'), 'phase', p.get('PhaseId'), unq(p.get('Comment'))[:150])
print('conditions:')
for c in U.get('conditions', []):
    print('  type %s grp %s entry %s | cond %s v1 %s v2 %s neg %s | %s' % (c.get('SourceTypeOrReferenceId'), c.get('SourceGroup'), c.get('SourceEntry'), c.get('ConditionTypeOrReference'), c.get('ConditionValue1'), c.get('ConditionValue2'), c.get('NegativeCondition'), unq(c.get('Comment'))[:140]))
print('spellclick', U.get('npc_spellclick_spells'), '\nvehicle', U.get('vehicle_template_accessory'))
