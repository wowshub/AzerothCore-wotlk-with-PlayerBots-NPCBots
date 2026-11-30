# -*- coding: utf-8 -*-
"""ZEPHQ2: everything the first quest batch needs from the surveyed repack data -> q1/data.pkl, and a readable dump."""
import io, os, sys, sqlite3, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
W = r'D:\_zsdc\forever\q2'
db = sqlite3.connect(r'D:\_zsdc\forever\work\forever_world2.sqlite')
db.row_factory = sqlite3.Row
IDS = [92470, 92472, 92544, 93461, 92515, 92553, 92596, 94413, 92516, 92517, 93319, 93951, 93036, 92529, 92528, 92550, 93926, 93927, 93948, 92701, 93949,
       93317, 93318, 92551, 92679, 92682, 92683, 92684, 92685, 92693, 92698, 92703]
inl = lambda s: ','.join(str(int(x)) for x in s) or '-1'
rows = lambda t, where='1', args=(): [dict(r) for r in db.execute('select * from "%s" where %s' % (t, where), args)]
byid = lambda t, col, ids: rows(t, 'cast(%s as integer) in (%s)' % (col, inl(ids)))
D = {}
for t, col in (('quest_template', 'ID'), ('quest_template_addon', 'ID'), ('quest_objectives', 'QuestID'), ('quest_offer_reward', 'ID'), ('quest_request_items', 'ID'), ('quest_details', 'ID'),
               ('quest_template_locale', 'ID'), ('quest_offer_reward_locale', 'ID'), ('quest_request_items_locale', 'ID'), ('quest_template_classic_level', 'ID'), ('quest_poi', 'QuestID'), ('quest_poi_points', 'QuestID')):
    D[t] = byid(t, col, IDS)
for t in ('creature_queststarter', 'creature_questender', 'gameobject_queststarter', 'gameobject_questender'):
    D[t] = byid(t, 'quest', IDS)
spawn = rows('creature')
gospawn = rows('gameobject')
givers = {int(r['id']) for t in ('creature_queststarter', 'creature_questender') for r in D[t]}
gogivers = {int(r['id']) for t in ('gameobject_queststarter', 'gameobject_questender') for r in D[t]}
objs = D['quest_objectives']
kill = {int(o['ObjectID']) for o in objs if int(o['Type']) in (0, 3)}
gos = {int(o['ObjectID']) for o in objs if int(o['Type']) == 2}
items = {int(o['ObjectID']) for o in objs if int(o['Type']) == 1} | {int(q['StartItem'] or 0) for q in D['quest_template']} - {0}
D['creature_loot_template'] = byid('creature_loot_template', 'Item', items)
D['gameobject_loot_template'] = byid('gameobject_loot_template', 'Item', items)
D['creature_questitem'] = byid('creature_questitem', 'ItemId', items) if 'ItemId' in [c[1] for c in db.execute('pragma table_info(creature_questitem)')] else rows('creature_questitem', 'cast(ItemId as integer) in (%s)' % inl(items))
D['gameobject_questitem'] = rows('gameobject_questitem', 'cast(ItemId as integer) in (%s)' % inl(items))
droppers = {int(r['Entry']) for r in D['creature_loot_template']} | {int(r['CreatureEntry']) for r in D['creature_questitem']}
need = givers | kill | droppers
D['creature_all'] = spawn
D['gameobject_all'] = gospawn
spawned = {int(r['id']) for r in spawn}
D['creature_template'] = byid('creature_template', 'entry', need | spawned)
D['creature_template_model'] = byid('creature_template_model', 'CreatureID', need | spawned)
D['creature_template_addon'] = byid('creature_template_addon', 'entry', need | spawned)
D['creature_equip_template'] = byid('creature_equip_template', 'CreatureID', need | spawned)
D['creature_classic_level'] = byid('creature_classic_level', 'entry', need | spawned)
D['creature_template_locale'] = [r for r in byid('creature_template_locale', 'entry', need | spawned) if r['locale'] == 'zhCN']
D['creature_text'] = byid('creature_text', 'CreatureID', need | spawned)
D['creature_model_info'] = []
D['creature_addon'] = byid('creature_addon', 'guid', [r['guid'] for r in spawn])
D['smart_scripts'] = byid('smart_scripts', 'entryorguid', need | spawned)
D['gameobject_template'] = byid('gameobject_template', 'entry', gos | gogivers | {int(r['id']) for r in gospawn} | {int(r['Entry']) for r in D['gameobject_loot_template']})
disp = {int(r['CreatureDisplayID']) for r in D['creature_template_model']}
D['creature_model_info'] = byid('creature_model_info', 'DisplayID', disp)
D['ids'] = IDS
pickle.dump(D, open(os.path.join(W, 'data.pkl'), 'wb'))
# ------------------------------------------------------------ readable dump
ct = {int(r['entry']): r for r in D['creature_template']}
gt = {int(r['entry']): r for r in D['gameobject_template']}
lv = {int(r['entry']): (r['level_min'], r['level_max']) for r in D['creature_classic_level']}
sp = collections.defaultdict(list)
for r in spawn:
    sp[int(r['id'])].append((float(r['position_x']), float(r['position_y']), float(r['position_z'])))
gsp = collections.defaultdict(list)
for r in gospawn:
    gsp[int(r['id'])].append((float(r['position_x']), float(r['position_y']), float(r['position_z'])))
md = collections.defaultdict(list)
for r in D['creature_template_model']:
    md[int(r['CreatureID'])].append(int(r['CreatureDisplayID']))


def box(p):
    if not p:
        return 'no spawn'
    xs, ys, zs = zip(*p)
    return '%d spawns x %.0f..%.0f y %.0f..%.0f z %.0f' % (len(p), min(xs), max(xs), min(ys), max(ys), sum(zs) / len(zs))


def cname(e):
    r = ct.get(e)
    return '%d %s L%s disp %s | %s' % (e, r['name'] if r else '?', lv.get(e, ('?',))[0], md.get(e, [])[:3], box(sp.get(e, [])))


def gname(e):
    r = gt.get(e)
    return '%d %s type %s disp %s | %s' % (e, r['name'] if r else '?', r and r['type'], r and r['displayId'], box(gsp.get(e, [])))


q = {int(r['ID']): r for r in D['quest_template']}
for i in IDS:
    r = q[i]
    a = next((x for x in D['quest_template_addon'] if int(x['ID']) == i), {})
    level = next((x['QuestLevel'] for x in D['quest_template_classic_level'] if int(x['ID']) == i), None)
    print('\n== %d L%s %s | races %s cls %s prev %s next %s src %s item %s money %s' % (i, level, r['LogTitle'], r['AllowableRaces'], a.get('AllowableClasses'), a.get('PrevQuestID'), a.get('NextQuestID'),
          a.get('SourceSpellID'), r['StartItem'], r['RewardMoneyDifficulty']))
    print('  log:', r['LogDescription'])
    for t, kind in (('creature_queststarter', 'from'), ('creature_questender', 'to')):
        for x in D[t]:
            if int(x['quest']) == i:
                print('  %s %s' % (kind, cname(int(x['id']))))
    for t, kind in (('gameobject_queststarter', 'from obj'), ('gameobject_questender', 'to obj')):
        for x in D[t]:
            if int(x['quest']) == i:
                print('  %s %s' % (kind, gname(int(x['id']))))
    for o in sorted((o for o in objs if int(o['QuestID']) == i), key=lambda o: int(o['Order'] or 0)):
        typ, oid = int(o['Type']), int(o['ObjectID'])
        print('  obj type %d x%s %s' % (typ, o['Amount'], o['Description'] or ''))
        if typ in (0, 3):
            print('      ', cname(oid))
        elif typ == 2:
            print('      ', gname(oid))
        elif typ == 1:
            d = sorted({int(x['Entry']) for x in D['creature_loot_template'] if int(x['Item']) == oid})
            g = sorted({int(x['Entry']) for x in D['gameobject_loot_template'] if int(x['Item']) == oid})
            qi = sorted({int(x['CreatureEntry']) for x in D['creature_questitem'] if int(x['ItemId']) == oid})
            gqi = sorted({int(x['GameObjectEntry']) for x in D['gameobject_questitem'] if int(x['ItemId']) == oid})
            print('       item %d dropped by creatures %s / %s, from objects loot %s quest %s' % (oid, [cname(e)[:60] for e in d[:3]], [cname(e)[:60] for e in qi[:3]], g[:3], [gname(e)[:80] for e in gqi[:3]]))
print('\nsmart script sources for batch creatures', collections.Counter(int(r['entryorguid']) for r in D['smart_scripts']).most_common(10))
