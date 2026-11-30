# -*- coding: utf-8 -*-
"""Read only: does any enemy stand on top of a quest giver or scene, which creatures fly, how the looks came out."""
import io, os, sys, math, pickle, re, sqlite3, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
W = r'D:\_zsdc\forever\q2'
B = pickle.load(open(os.path.join(W, 'built.pkl'), 'rb'))
sql = open(os.path.join(W, 'out', 'sql', '02_world_zephq2a_v1.sql'), encoding='utf-8').read()
block = sql[sql.index('INSERT INTO `creature_template` ('):]
block = block[:block.index(';\n')]
cols = re.findall(r'`(\w+)`', block.split('VALUES')[0])[1:]
tpl = {}
for line in block.split('VALUES\n', 1)[1].split('\n'):
    v = [x.strip() for x in re.findall(r"'(?:\\.|''|[^'\\])*'|[^,()]+", line.strip().rstrip(',')) if x.strip()]
    if len(v) == len(cols):
        tpl[int(v[0])] = dict(zip(cols, v))
print('templates parsed', len(tpl), 'of', len(B['own']))
RG = pickle.load(open(os.path.join(W, 'region.pkl'), 'rb'))
foes = [s for s in B['spawns'] if s['entry'] in tpl and tpl[s['entry']]['faction'] == '14']
people = {}
for p in B['plan'].values():
    for who in p[:2]:
        if who > 0:
            people.update({who: None})
first = {}
for s in B['spawns']:
    first.setdefault(s['entry'], s)
B1 = pickle.load(open(os.path.join(W, '..', 'q1', 'built.pkl'), 'rb'))
name = lambda e: (B['names'].get(e) or B1['names'].get(e) or ('?', '?'))[1]
for e in sorted(people):
    if e not in first:
        continue
    a = first[e]
    near = sorted((math.dist((a['x'], a['y'], a['z']), (f['x'], f['y'], f['z'])), f['entry'], f['wander']) for f in foes)[:2]
    d, f, w = near[0]
    print('%-14s %6d nearest enemy %5.1f yd (%s, wander %.0f)%s' % (name(e), e, d, name(f), w, '   <-- close' if d - w < 18 else ''))
for title, pt in (('scene: bandits arrive', B['event'][:3]), ('scene: meet', B['event'][3:]), ('scene: inn', B['inn'])):
    near = sorted((round(math.dist(pt, (f['x'], f['y'], f['z'])), 1), name(f['entry']), f['wander']) for f in foes)[:5]
    print(title, near)
guards = [s for s in B['spawns'] if s['entry'] in tpl and tpl[s['entry']]['faction'] == '11' and tpl[s['entry']]['unit_flags'] == '0']
pairs = [(g['entry'], f['entry'], round(math.hypot(g['x'] - f['x'], g['y'] - f['y']))) for g in guards for f in foes if math.dist((g['x'], g['y'], g['z']), (f['x'], f['y'], f['z'])) < 18]
print('guards fighting at once', len(guards), 'pairs under 18 yd', len(pairs), collections.Counter((name(a), name(b)) for a, b, c in pairs).most_common(10))
print('flyers', [(e, name(e)) for e in B['flyers']])
air = collections.Counter(s['entry'] for s in B['spawns'] if s['air'])
print('spawned off the navmesh', sum(air.values()), [(name(e), n, sum(1 for s in B['spawns'] if s['entry'] == e)) for e, n in air.most_common(14)])
fc = collections.Counter(t['faction'] for t in tpl.values())
print('factions', fc)
print('friendly non-attackable but monster-like', [name(e) for e, t in tpl.items() if t['faction'] == '11' and t['type'] == '1'])
