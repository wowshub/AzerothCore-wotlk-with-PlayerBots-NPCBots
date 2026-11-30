# -*- coding: utf-8 -*-
"""Print the batch 1 data in a readable form."""
import io, sys, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = pickle.load(open(r'D:\_zsdc\gil\b1\data.pkl', 'rb'))
T, U = D['quests'], D['world']
nz = lambda r: {k: v for k, v in r.items() if v not in ('0', 'NULL', "''", '', None, '-1', '0.0') and not k.startswith('_')}
cn = {r['entry']: r.get('Name', '') for r in U['creature_template_locale'] if r.get('locale') in ("'zhCN'", 'zhCN')}
ce = {r['entry']: r for r in U['creature_template']}
name = lambda e: '%s %s %s' % (e, ce.get(e, {}).get('name', '').strip("'"), cn.get(e, '').strip("'"))
for r in T['quest_template']:
    q = r['ID']
    print('=' * 20, q, r.get('LogTitle'))
    print(' T', {k: v for k, v in nz(r).items() if k in ('QuestType', 'QuestSortID', 'QuestInfoID', 'SuggestedGroupNum', 'RewardXPDifficulty', 'RewardMoneyDifficulty', 'Flags', 'FlagsEx', 'StartItem', 'RewardItem1', 'RewardAmount1', 'RewardChoiceItemID1', 'RewardSpell', 'SourceSpellID', 'AllowableRaces', 'ContentTuningID', 'RewardNextQuest', 'TimeAllowed')})
    for r2 in T['quest_template_addon']:
        if r2['ID'] == q:
            print(' A', nz(r2))
    for o in sorted((o for o in T['quest_objectives'] if o['QuestID'] == q), key=lambda o: o.get('Order', '0')):
        print(' O', nz(o))
    print(' starters', [name(x['id']) for x in T['creature_queststarter'] if x['quest'] == q], [x['id'] for x in T.get('gameobject_queststarter', []) if x['quest'] == q])
    print(' enders  ', [name(x['id']) for x in T['creature_questender'] if x['quest'] == q], [x['id'] for x in T.get('gameobject_questender', []) if x['quest'] == q])
    for l in T['quest_template_locale']:
        if l['ID'] == q and l['locale'] in ("'zhCN'", 'zhCN'):
            print(' zh', l.get('Title'), '|', l.get('Objectives'), '|', (l.get('Details') or '')[:60])
print('conditions', [nz(c) for c in T.get('conditions', [])] if 'conditions' in T else [nz(c) for c in U.get('conditions', [])])
print('=== gameobjects')
for g in U['gameobject_template']:
    print(' ', g['entry'], g['name'], 'type', g['type'], 'display', g.get('displayId'), 'data', [g.get('Data%d' % i) for i in range(8)], 'AI', g.get('AIName'), g.get('ScriptName'))
print(' gameobject loot', [nz(x) for x in U.get('gameobject_loot_template', [])])
print(' object spawns', collections.Counter((r['id'], r['PhaseId']) for r in D['objects']))
print('=== creatures in the square (entry, phase: count)')
cnt = collections.Counter((r['id'], r['PhaseId']) for r in D['spawns'])
tm = collections.defaultdict(list)
for m in U['creature_template_model']:
    tm[m['CreatureID']].append(m['CreatureDisplayID'])
for e in sorted({r['id'] for r in D['spawns']} | D['obj_npc'] | {x['id'] for x in T['creature_queststarter'] + T['creature_questender']}, key=int):
    t = ce.get(e, {})
    print('  %-60s spawns %s | faction %s npcflag %s type %s AI %s %s | displays %s' % (name(e), {p: n for (i, p), n in cnt.items() if i == e}, t.get('faction'), t.get('npcflag'), t.get('type'), t.get('AIName'), t.get('ScriptName'), tm.get(e)))
