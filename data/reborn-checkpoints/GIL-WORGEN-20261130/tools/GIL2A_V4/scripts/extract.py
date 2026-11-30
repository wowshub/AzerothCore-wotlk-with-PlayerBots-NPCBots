# -*- coding: utf-8 -*-
"""Batch 1 (Merchant Square): every retail row for the six quests and the spawns around them."""
import io, os, sys, pickle, collections, struct

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
sys.path.append(r'D:\_zsdc\wow12x')
src = open(r'D:\_zsdc\dung\survey.py', encoding='utf-8').read()
src = src.split("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", 1)[1]
exec('import io, os, sys, pickle, collections\n' + src.split('def scan', 1)[0] + 'def scan' + src.split('def scan', 1)[1].split('return dict(out), cols')[0] + 'return dict(out), cols\n')
J = os.path.join
QUESTS = ['14078', '14091', '14093', '14094', '14098', '14099']
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
MAPS = r'D:\_zsdc\gil\m\ext\maps'
S = 533.33333
cache = {}


def area_at(x, y):
    gx, gy = int(32 - x / S), int(32 - y / S)
    p = J(MAPS, '12654%02d%02d.map' % (gx, gy))
    if p not in cache:
        cache[p] = open(p, 'rb').read() if os.path.exists(p) else None
    b = cache[p]
    if b is None:
        return 0
    aoff = struct.unpack_from('<I', b, 12)[0]
    _, flags, garea = struct.unpack_from('<4sHH', b, aoff)
    if flags & 1:
        return garea
    cx, cy = int(16 * (32 - x / S)) & 15, int(16 * (32 - y / S)) & 15
    return struct.unpack_from('<H', b, aoff + 8 + 2 * (cx * 16 + cy))[0]


for kind in ('creature', 'gameobject'):
    for r in A[kind]:
        r['_area'] = area_at(float(r['position_x']), float(r['position_y']))
city = {34756}
cs = [r for r in A['creature'] if r['_area'] in city]
gs = [r for r in A['gameobject'] if r['_area'] in city]
print('merchant square spawns', len(cs), 'objects', len(gs))
print('phase use', collections.Counter((r['PhaseId'], r['PhaseGroup']) for r in cs).most_common(10))
T, cols = scan(('quest_template', 'quest_template_addon', 'quest_objectives', 'quest_template_locale', 'quest_offer_reward', 'quest_offer_reward_locale', 'quest_request_items', 'quest_request_items_locale',
                'quest_details', 'creature_queststarter', 'creature_questender', 'gameobject_queststarter', 'gameobject_questender', 'quest_poi', 'quest_poi_points'),
               lambda t, d: (d.get('quest') if t.startswith(('creature_quest', 'gameobject_quest')) else d.get('QuestID', d.get('ID', d.get('id')))) in QUESTS)
qgivers = {r['id'] for t in ('creature_queststarter', 'creature_questender') for r in T.get(t, [])}
qgo = {r['id'] for t in ('gameobject_queststarter', 'gameobject_questender') for r in T.get(t, [])}
obj_npc = {r['ObjectID'] for r in T['quest_objectives'] if r['Type'] == '0'}
obj_go = {r['ObjectID'] for r in T['quest_objectives'] if r['Type'] == '2'}
obj_item = {r['ObjectID'] for r in T['quest_objectives'] if r['Type'] == '1'}
entries = {r['id'] for r in cs} | qgivers | obj_npc
goentries = {r['id'] for r in gs} | qgo | obj_go
U, cols2 = scan(('creature_template', 'creature_template_locale', 'creature_template_model', 'creature_template_difficulty', 'creature_equip_template', 'creature_template_addon', 'creature_addon',
                 'creature_text', 'creature_text_locale', 'smart_scripts', 'creature_loot_template', 'gameobject_template', 'gameobject_template_locale', 'gameobject_loot_template',
                 'gossip_menu', 'gossip_menu_option', 'npc_vendor', 'creature_model_info', 'waypoint_path_node', 'phase_area', 'spell_area', 'conditions', 'npc_text', 'creature_trainer', 'spell_script_names'),
                lambda t, d: (d.get('entry') in entries) if t in ('creature_template', 'creature_template_locale', 'creature_template_addon') else
                (d.get('CreatureID') in entries) if t in ('creature_template_model', 'creature_equip_template', 'creature_text', 'creature_text_locale') else
                (d.get('Entry') in entries) if t == 'creature_template_difficulty' else
                (d.get('guid') in {r['guid'] for r in cs}) if t == 'creature_addon' else
                (d.get('entryorguid') in entries or d.get('entryorguid') in goentries or d.get('entryorguid', '0').lstrip('-') in {r['guid'] for r in cs}) if t == 'smart_scripts' else
                (d.get('entry') in goentries) if t in ('gameobject_template', 'gameobject_template_locale') else
                (d.get('Item') in obj_item) if t in ('creature_loot_template', 'gameobject_loot_template') else
                (d.get('AreaId') in ('4714', '4755', '4756')) if t == 'phase_area' else
                (d.get('quest_start') in QUESTS or d.get('quest_end') in QUESTS) if t == 'spell_area' else
                (d.get('ConditionValue1') in QUESTS or d.get('SourceEntry') in QUESTS) if t == 'conditions' else False)
pickle.dump(dict(quests=T, world=U, spawns=cs, objects=gs, cols=dict(cols, **cols2), obj_npc=obj_npc, obj_go=obj_go, obj_item=obj_item), open(r'D:\_zsdc\gil\b1\data.pkl', 'wb'))
for t in list(T) + list(U):
    v = T.get(t, U.get(t, []))
    print('%-28s %d' % (t, len(v)))
