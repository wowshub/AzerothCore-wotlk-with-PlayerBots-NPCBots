# -*- coding: utf-8 -*-
"""Read only: the column lists of the running core's world tables (base CREATE TABLE plus later ALTERs)."""
import io, os, sys, re, glob, pickle

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
R = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql'
T = ['creature_template', 'creature_template_model', 'creature_model_info', 'creature_equip_template', 'creature_template_addon', 'creature', 'creature_addon', 'creature_template_locale', 'creature_text',
     'creature_queststarter', 'creature_questender', 'quest_template', 'quest_template_addon', 'quest_template_locale', 'quest_offer_reward', 'quest_offer_reward_locale', 'quest_request_items', 'quest_request_items_locale',
     'quest_details', 'quest_poi', 'quest_poi_points', 'gameobject_template', 'gameobject_template_locale', 'gameobject', 'gameobject_loot_template', 'item_template', 'item_template_locale', 'game_tele']
cols = {}
for t in T:
    s = open(os.path.join(R, 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()
    body = s[s.index('CREATE TABLE `%s`' % t):]
    body = body[:body.index(') ENGINE')]
    cols[t] = re.findall(r'^\s+`(\w+)`\s', body, re.M)
changes = []
for p in sorted(glob.glob(os.path.join(R, 'updates', 'db_world', '*.sql'))) + sorted(glob.glob(os.path.join(R, 'updates', 'pending_db_world', '*.sql'))):
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'ALTER\s+TABLE\s+`?(\w+)`?\s+(.*?);', s, re.S | re.I):
        t, body = m.group(1), m.group(2)
        if t not in cols:
            continue
        for part in re.split(r',(?![^()]*\))', body):
            q = part.strip()
            a = re.match(r'(?i)drop\s+(?:column\s+)?`?(\w+)`?', q)
            if a and a.group(1).lower() not in ('primary', 'index', 'key'):
                if a.group(1) in cols[t]:
                    cols[t].remove(a.group(1))
                    changes.append((os.path.basename(p), t, 'drop', a.group(1)))
                continue
            a = re.match(r'(?i)add\s+(?:column\s+)?`(\w+)`.*?(?:after\s+`(\w+)`)?$', q, re.S)
            if a and a.group(1) not in cols[t]:
                at = cols[t].index(a.group(2)) + 1 if a.group(2) in cols[t] else len(cols[t])
                cols[t].insert(at, a.group(1))
                changes.append((os.path.basename(p), t, 'add', a.group(1)))
                continue
            a = re.match(r'(?i)(?:change|rename\s+column)\s+(?:column\s+)?`(\w+)`\s+(?:to\s+)?`(\w+)`', q)
            if a and a.group(1) in cols[t] and a.group(1) != a.group(2):
                cols[t][cols[t].index(a.group(1))] = a.group(2)
                changes.append((os.path.basename(p), t, 'rename', a.group(1), a.group(2)))
pickle.dump(cols, open(r'D:\_zsdc\gil\b1\cols.pkl', 'wb'))
for t in T:
    print(t, len(cols[t]), cols[t])
print('schema changes after base:', changes[-25:])
