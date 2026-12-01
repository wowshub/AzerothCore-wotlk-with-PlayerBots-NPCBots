# -*- coding: utf-8 -*-
# Generic extractor: python exbatch.py out.json q1,q2,... extraNpc1,extraNpc2   (reads LoreWalkerTDB through er_lib)
import sys, json
sys.path.insert(0, r'D:\_zsdc\wow12x')
from er_lib import rows, unq
QS = [s for s in sys.argv[2].split(',') if s]
EXTRA = [s for s in (sys.argv[3].split(',') if len(sys.argv) > 3 else []) if s]
Q = set(QS)
out = {'quests': {}, 'npcs': {}, 'items': {}}
for r in rows('quest_template'):
    if r['ID'] in Q:
        out['quests'][r['ID']] = {k: unq(r[k]) for k in ('ID', 'LogTitle', 'LogDescription', 'QuestDescription', 'QuestCompletionLog', 'RewardXPDifficulty', 'RewardMoney', 'RewardItem1', 'RewardAmount1', 'RewardItem2', 'RewardAmount2',
                                                          'RewardSpell', 'StartItem', 'ItemDrop1', 'ItemDropQuantity1', 'RewardNextQuest') if k in r}
for t in ('quest_offer_reward', 'quest_request_items'):
    for r in rows(t):
        if r['ID'] in Q:
            out['quests'][r['ID']][t] = unq(r.get('RewardText') or r.get('CompletionText'))
for r in rows('quest_template_addon'):
    if r['ID'] in Q:
        out['quests'][r['ID']].update(PrevQuestID=r.get('PrevQuestID'), NextQuestID=r.get('NextQuestID'), AllowableClasses=r.get('AllowableClasses'))
need = set(EXTRA)
for r in rows('quest_objectives'):
    if r['QuestID'] in Q:
        out['quests'][r['QuestID']].setdefault('objectives', []).append(dict(type=r['Type'], obj=r['ObjectID'], amt=r['Amount'], flags=r['Flags'], desc=unq(r.get('Description'))))
        if r['Type'] == '0':
            need.add(r['ObjectID'])
        if r['Type'] == '1':
            out['items'][r['ObjectID']] = {}
for t, key in (('creature_queststarter', 'starts'), ('creature_questender', 'ends')):
    for r in rows(t):
        if r['quest'] in Q:
            out['quests'][r['quest']].setdefault(key, []).append(r['id'])
            need.add(r['id'])
out['need'] = sorted(need)
tpl = {}
for r in rows('creature_template'):
    if r['entry'] in need:
        tpl[r['entry']] = dict(name=unq(r['name']), subname=unq(r.get('subname')), faction=r.get('faction'), npcflag=r.get('npcflag'), type=r.get('type'), rank=r.get('rank'), AIName=unq(r.get('AIName')))
for r in rows('creature_template_model'):
    if r['CreatureID'] in need:
        tpl.setdefault(r['CreatureID'], {}).setdefault('models', []).append(r['CreatureDisplayID'])
for r in rows('creature'):
    if r.get('map') == '2175' and r['id'] in need:
        tpl.setdefault(r['id'], {}).setdefault('spawns', []).append([r['position_x'], r['position_y'], r['position_z'], r['orientation'], r.get('PhaseId')])
loot = {}
for r in rows('creature_loot_template'):
    if r['Entry'] in need or r.get('QuestRequired') == '1' and r['Item'] in out['items']:
        loot.setdefault(r['Entry'], []).append((r['Item'], r['Chance'], r['QuestRequired']))
for e in list(loot):
    if e in need:
        tpl.setdefault(e, {})['loot'] = loot[e]
for r in rows('creature_loot_template'):
    if r['Item'] in out['items']:
        out['items'][r['Item']].setdefault('dropped_by', []).append(r['Entry'])
out['npcs'] = tpl
out['smart'] = {}
for r in rows('smart_scripts'):
    if r.get('source_type') == '0' and r['entryorguid'] in need:
        out['smart'].setdefault(r['entryorguid'], []).append('%s ev%s act%s %s' % (r['id'], r['event_type'], r['action_type'], unq(r.get('comment'))))
json.dump(out, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('quests', len(out['quests']), 'npcs', len(tpl), 'items', len(out['items']))
for e, t in sorted(tpl.items(), key=lambda x: int(x[0])):
    print(e, t.get('name'), '| faction', t.get('faction'), 'flag', t.get('npcflag'), 'type', t.get('type'), 'ai', t.get('AIName'), '| models', t.get('models'), '| spawns', len(t.get('spawns', [])), '| loot', t.get('loot'))
