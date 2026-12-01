# -*- coding: utf-8 -*-
"""DUNG0: everything the local retail database has for The Blinding Vale (map 2859)."""
import io, os, sys, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.append(r'D:\_zsdc\wow12x')
from sqlrows import split_rows

W = r'D:\wow12\LoreWalkerTDB\world.sql'
MAP = '2859'
PK = r'D:\_zsdc\dung\dung.pkl'
SPAWN = ('creature', 'gameobject')
BYMAP = {'instance_template': 'map', 'areatrigger': 'MapId', 'world_safe_locs': 'MapID', 'access_requirement': 'mapId', 'areatrigger_teleport': 'target_map', 'instance_encounters': None,
         'map_difficulty': None, 'spawn_group': None}


def scan(tables, keep):
    cur = None
    cols = {}
    out = collections.defaultdict(list)
    with open(W, encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('CREATE TABLE `'):
                n = line.split('`')[1]
                cur = n if n in tables else None
                if cur:
                    cols[cur] = []
                continue
            if not cur:
                continue
            if line.startswith('  `'):
                cols[cur].append(line.split('`')[1])
                continue
            s = line.strip()
            if s.startswith('INSERT'):
                s = s[s.index('VALUES') + 6:].strip() if 'VALUES' in s else ''
            if not s.startswith('('):
                continue
            for r in split_rows('INSERT INTO x VALUES ' + s.rstrip(',;') + ';'):
                if len(r) == len(cols[cur]):
                    d = dict(zip(cols[cur], [x.strip() for x in r]))
                    if keep(cur, d):
                        out[cur].append(d)
    return dict(out), cols


A, cols = scan(('creature', 'gameobject', 'instance_template', 'areatrigger', 'world_safe_locs', 'access_requirement', 'areatrigger_teleport'),
               lambda t, d: d.get('map', d.get('MapId', d.get('MapID', d.get('mapId', d.get('target_map'))))) == MAP)
cids = {r['id'] for r in A.get('creature', [])}
gids = {r['id'] for r in A.get('gameobject', [])}
ids = lambda d, *k: next((d[x] for x in k if x in d), None)
B, cols2 = scan(('creature_template', 'creature_template_difficulty', 'creature_template_model', 'creature_template_spell', 'creature_text', 'smart_scripts', 'creature_template_locale',
                 'gameobject_template', 'creature_template_addon', 'creature_summon_groups', 'creature_addon', 'creature_equip_template'),
                lambda t, d: (ids(d, 'entry', 'Entry', 'CreatureID', 'CreatureId') in (gids if t == 'gameobject_template' else cids)) if t != 'smart_scripts' else d['entryorguid'] in cids
                if t != 'creature_addon' else False)
A.update(B)
cols.update(cols2)
pickle.dump({'rows': A, 'cols': cols}, open(PK, 'wb'))
for t, v in A.items():
    print(t, len(v), list(v[0].keys())[:9] if v else '')
