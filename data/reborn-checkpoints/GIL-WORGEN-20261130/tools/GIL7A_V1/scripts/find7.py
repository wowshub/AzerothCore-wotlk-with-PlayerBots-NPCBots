# -*- coding: utf-8 -*-
"""Read only: creatures and objects batch 7 needs, from every retail spawn of the map (not only the quest areas)."""
import re

src = open(r'D:\_zsdc\gil\b7\extract.py', encoding='utf-8').read()
exec(src.split("A = pickle.load", 1)[0])
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
NPC = {'37757', '37873', '37195', '37874', '37876', '37735', '37733', '37783', '37803', '38143', '37802', '37786', '37692', '37686', '37685', '38022', '38029'}
GO = {'201914', '201950', '201951', '201952', '201775'}
NPC_NAMES = re.compile(r'Hewell|Dark Ranger|Ashbury|Walden|Godfrey|Forsaken Infantry|Executor Cornell|Valnov|Tobias')
GO_NAMES = re.compile(r'Artifact|Scythe|Horn of|Moonleaf|Ball and Chain|Well of|Cabin')
spawned = {r['id'] for r in A['creature']}
gspawned = {r['id'] for r in A['gameobject']}
T, cols = scan(('creature_template', 'gameobject_template'),
               lambda t, d: (d.get('entry') in NPC or (d.get('entry') in spawned and NPC_NAMES.search(d.get('name', '')) is not None)) if t == 'creature_template'
               else (d.get('entry') in GO or (d.get('entry') in gspawned and GO_NAMES.search(d.get('name', '')) is not None)))
M, c2 = scan(('creature_template_model',), lambda t, d: d.get('CreatureID') in {r['entry'] for r in T['creature_template']})
models = collections.defaultdict(list)
for r in M['creature_template_model']:
    models[r['CreatureID']].append(r['CreatureDisplayID'])
pickle.dump(dict(T=T, models=models), open(r'D:\_zsdc\gil\b7\extra.pkl', 'wb'))


def where(rows, e):
    got = [r for r in rows if r['id'] == e]
    return len(got), sorted({(r['PhaseId'], round(float(r['position_x'])), round(float(r['position_y'])), round(float(r['position_z']))) for r in got})[:14]


for r in sorted(T['creature_template'], key=lambda r: int(r['entry'])):
    n, s = where(A['creature'], r['entry'])
    print(r['entry'], r['name'], {k: r.get(k) for k in ('npcflag', 'KillCredit1', 'VehicleId') if r.get(k) not in (None, '0')}, models[r['entry']][:4], n, s)
print()
for r in sorted(T['gameobject_template'], key=lambda r: int(r['entry'])):
    n, s = where(A['gameobject'], r['entry'])
    print('go', r['entry'], r['name'], 'type', r.get('type'), 'display', r.get('displayId'), n, s[:8])
