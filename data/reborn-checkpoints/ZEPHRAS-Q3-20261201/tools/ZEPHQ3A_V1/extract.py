# -*- coding: utf-8 -*-
"""ZEPHQ3: quest rows of the final main-line batch -> q3/data.pkl and the texts to translate."""
import io, os, sys, sqlite3, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
W = r'D:\_zsdc\forever\q3'
RG = pickle.load(open(os.path.join(W, 'region.pkl'), 'rb'))
IDS = RG['quests']
db = sqlite3.connect(r'D:\_zsdc\forever\work\forever_world2.sqlite')
db.row_factory = sqlite3.Row
inl = ','.join(map(str, IDS))
D = {}
for t, col in (('quest_template', 'ID'), ('quest_offer_reward', 'ID'), ('quest_request_items', 'ID'), ('quest_template_locale', 'ID'),
               ('quest_offer_reward_locale', 'ID'), ('quest_request_items_locale', 'ID'), ('quest_template_classic_level', 'ID'), ('quest_objectives', 'QuestID')):
    D[t] = [dict(r) for r in db.execute('select * from %s where cast(%s as integer) in (%s)' % (t, col, inl))]
D['ids'] = IDS
pickle.dump(D, open(os.path.join(W, 'data.pkl'), 'wb'))


def pick(t, i, *keys, loc=False):
    for r in D[t]:
        if int(r['ID']) == i and (not loc or r.get('locale') == 'zhCN'):
            for k in keys:
                if r.get(k):
                    return str(r[k]).replace('\r', '').replace('\n', '$B')
    return ''


for i in IDS:
    q = next(r for r in D['quest_template'] if int(r['ID']) == i)
    print('=== %d %s | zh: %s | xp %s money %s' % (i, q['LogTitle'], pick('quest_template_locale', i, 'LogTitle', loc=True), q.get('RewardXPDifficulty'), q.get('RewardMoneyDifficulty')))
    print('D:', pick('quest_template', i, 'QuestDescription')[:520])
    z = pick('quest_template_locale', i, 'QuestDescription', loc=True)
    if z:
        print('Dz:', z[:300])
    print('R:', pick('quest_offer_reward', i, 'RewardText')[:380])
    z = pick('quest_offer_reward_locale', i, 'RewardText', loc=True)
    if z:
        print('Rz:', z[:300])
