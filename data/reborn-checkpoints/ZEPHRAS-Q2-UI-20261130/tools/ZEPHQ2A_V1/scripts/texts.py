# -*- coding: utf-8 -*-
"""Read only: the texts of the batch's quests, and what the repack's scripts do around their creatures."""
import io, os, sys, pickle, sqlite3, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
W = r'D:\_zsdc\forever\q2'
D = pickle.load(open(os.path.join(W, 'data.pkl'), 'rb'))
loc = lambda t: {int(r['ID']): r for r in D[t] if r['locale'] == 'zhCN'}
zq, zr, zc = loc('quest_template_locale'), loc('quest_offer_reward_locale'), loc('quest_request_items_locale')
er = {int(r['ID']): r for r in D['quest_offer_reward']}
ec = {int(r['ID']): r for r in D['quest_request_items']}
q = {int(r['ID']): r for r in D['quest_template']}
ct = {int(r['entry']): r for r in D['creature_template']}
if len(sys.argv) < 2 or sys.argv[1] == 'quests':
    for i in D['ids']:
        r, z = q[i], zq.get(i, {})
        print('\n== %d %s | %s | xp %s start %s' % (i, r['LogTitle'], z.get('LogTitle'), r['RewardXPDifficulty'], r['StartItem']))
        print(' D:', r['QuestDescription'])
        print(' zD:', z.get('QuestDescription'))
        print(' zL:', z.get('LogDescription'))
        print(' R:', er.get(i, {}).get('RewardText'))
        print(' zR:', zr.get(i, {}).get('RewardText'))
        c, cz = ec.get(i, {}).get('CompletionText'), zc.get(i, {}).get('CompletionText')
        if c or cz:
            print(' C:', c)
            print(' zC:', cz)
else:
    involved = set()
    for t in ('creature_queststarter', 'creature_questender'):
        involved |= {int(r['id']) for r in D[t]}
    involved |= {int(o['ObjectID']) for o in D['quest_objectives'] if int(o['Type']) in (0, 3)}
    involved |= {252078, 252863, 256966, 250929, 252957, 257066, 256514}
    for e in sorted(involved):
        s = [r for r in D['smart_scripts'] if int(r['entryorguid']) == e]
        t = [r for r in D['creature_text'] if int(r['CreatureID']) == e]
        if s or t:
            print('\n== %d %s AI %s script %s' % (e, ct.get(e, {}).get('name'), ct.get(e, {}).get('AIName'), ct.get(e, {}).get('ScriptName')))
            for r in s:
                print('  smart %s/%s ev %s(%s,%s,%s) act %s(%s,%s,%s) tgt %s | %s' % (r.get('source_type'), r['id'], r['event_type'], r['event_param1'], r['event_param2'], r.get('event_param3'),
                      r['action_type'], r['action_param1'], r['action_param2'], r.get('action_param3'), r['target_type'], r.get('comment')))
            for r in t[:14]:
                print('  say', r.get('GroupID'), r.get('ID'), r.get('Type'), r.get('Text'))
        else:
            print('== %d %s: no script, no text (ScriptName %s)' % (e, ct.get(e, {}).get('name'), ct.get(e, {}).get('ScriptName')))
