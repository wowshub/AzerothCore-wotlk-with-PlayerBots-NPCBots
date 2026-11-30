# -*- coding: utf-8 -*-
"""Batch 3 (Military District and the prison): every retail row for the ten quests and the spawns around them."""
import io, os, sys, pickle, collections, struct

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
sys.path.append(r'D:\_zsdc\wow12x')
src = open(r'D:\_zsdc\dung\survey.py', encoding='utf-8').read()
src = src.split("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", 1)[1]
exec('import io, os, sys, pickle, collections\n' + src.split('def scan', 1)[0] + 'def scan' + src.split('def scan', 1)[1].split('return dict(out), cols')[0] + 'return dict(out), cols\n')
J = os.path.join
OUT = r'D:\_zsdc\gil\b4'
QUESTS = ['14159', '14204', '14214', '14293', '14294', '14212', '14218', '14221', '14222', '24616', '24617', '14375', '14313', '14319', '14320', '14321', '14336', '14347', '14366', '14348', '14367']
AROUND = ['26129', '14368']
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
QT = ('quest_template', 'quest_template_addon', 'quest_objectives', 'quest_template_locale', 'quest_offer_reward', 'quest_offer_reward_locale', 'quest_request_items',
      'quest_request_items_locale', 'quest_details', 'creature_queststarter', 'creature_questender', 'gameobject_queststarter', 'gameobject_questender', 'quest_poi', 'quest_poi_points')
T, cols = scan(QT, lambda t, d: (d.get('quest') if t.startswith(('creature_quest', 'gameobject_quest')) else d.get('QuestID', d.get('ID', d.get('id')))) in QUESTS + AROUND)
qgivers = {r['id'] for t in ('creature_queststarter', 'creature_questender') for r in T.get(t, []) if r['quest'] in QUESTS}
obj_npc = {r['ObjectID'] for r in T['quest_objectives'] if r['Type'] == '0' and r['QuestID'] in QUESTS}
need = qgivers | obj_npc
mine = [r for r in A['creature'] if r['id'] in need]
areas = collections.Counter(r['_area'] for r in mine)
zone = {a for a, n in areas.items() if a}
near = [r for r in A['creature'] if r['_area'] in zone]
gnear = [r for r in A['gameobject'] if r['_area'] in zone]
entries = {r['id'] for r in near} | need
goentries = {r['id'] for r in gnear}
guids = {r['guid'] for r in near + mine}
gq = {r['id'] for t in ('gameobject_queststarter', 'gameobject_questender') for r in T.get(t, [])}
U, cols2 = scan(('creature_template', 'creature_template_locale', 'creature_template_model', 'creature_template_difficulty', 'creature_equip_template', 'creature_template_addon', 'creature_addon',
                 'creature_text', 'creature_text_locale', 'smart_scripts', 'gameobject_template', 'phase_area', 'conditions', 'creature_template_spell', 'spell_area',
                 'npc_spellclick_spells', 'vehicle_template_accessory', 'creature_template_movement', 'waypoint_path', 'waypoint_path_node'),
                lambda t, d: (d.get('entry') in entries) if t in ('creature_template', 'creature_template_locale', 'creature_template_addon') else
                (d.get('CreatureID', d.get('CreatureId')) in entries) if t in ('creature_template_model', 'creature_equip_template', 'creature_text', 'creature_text_locale', 'creature_template_spell', 'creature_template_movement') else
                (d.get('Entry') in entries) if t == 'creature_template_difficulty' else
                (d.get('guid') in guids) if t == 'creature_addon' else
                (d.get('entryorguid', '').lstrip('-') in entries | guids or (d.get('source_type') == '9' and d.get('entryorguid', '')[:-2] in entries)) if t == 'smart_scripts' else
                (d.get('entry') in goentries | gq) if t == 'gameobject_template' else
                (d.get('AreaId') in {str(a - 30000) for a in zone} | {'4714', '4755'}) if t == 'phase_area' else
                (d.get('quest_start') in QUESTS or d.get('quest_end') in QUESTS) if t == 'spell_area' else
                (d.get('ConditionValue1') in QUESTS or d.get('SourceEntry') in QUESTS) if t == 'conditions' else
                (d.get('npc_entry') in entries) if t == 'npc_spellclick_spells' else
                (d.get('entry') in entries) if t == 'vehicle_template_accessory' else False)
pickle.dump(dict(quests=T, world=U, mine=mine, near=near, gnear=gnear, need=need, cols=dict(cols, **cols2), zone=zone), open(J(OUT, 'data.pkl'), 'wb'))
for t in list(T) + list(U):
    print('%-28s %d' % (t, len(T.get(t, U.get(t, [])))))
print('areas of giver / target spawns', areas.most_common())
print('spawns in those areas', len(near), 'objects', len(gnear))
