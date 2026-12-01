# -*- coding: utf-8 -*-
"""Read only: what the repack spawns in the final part of the isle that no earlier batch placed -> q3/region.pkl."""
import io, os, sys, math, pickle, sqlite3, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r'D:\_zsdc\forever')
import db2

J = os.path.join
W = r'D:\_zsdc\forever\q3'
db = sqlite3.connect(r'D:\_zsdc\forever\work\forever_world2.sqlite')
db.row_factory = sqlite3.Row
rows = lambda s, a=(): [dict(r) for r in db.execute(s, a)]
B1 = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
B2 = pickle.load(open(r'D:\_zsdc\forever\q2\built.pkl', 'rb'))
PLACED = collections.defaultdict(list)
for s in B1['spawns'] + B2['spawns']:
    PLACED[s['entry']].append((s['x'], s['y']))
DEFINED = set(B1['names']) | set(B2['own'])
QUEST = [92699, 92727, 92849, 92850, 99260, 92840, 92834, 92860, 93320, 92642, 92645, 92880, 92881, 92643, 92644, 94568, 92640, 93065, 92947, 93958, 93835, 94369, 93089, 94946, 92709, 92741, 98512]
people = set()
for t in ('creature_queststarter', 'creature_questender'):
    for r in rows('select id from %s where cast(quest as integer) in (%s)' % (t, ','.join(map(str, QUEST)))):
        people.add(int(r['id']))
targets = set()
for r in rows('select Type, ObjectID from quest_objectives where cast(QuestID as integer) in (%s)' % ','.join(map(str, QUEST))):
    if int(r['Type']) in (0, 3):
        targets.add(int(r['ObjectID']))
targets |= {251968, 252475, 252383, 252476, 253590, 253576, 253844, 253372, 253002, 253283, 253284, 253285, 254151}
BOX = (2300, 4000, 150, 1420)
spawn = rows('select * from creature where map=?', (2991,))
here = collections.defaultdict(list)
for r in spawn:
    e = int(r['id'])
    x, y, z = float(r['position_x']), float(r['position_y']), float(r['position_z'])
    inside = BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]
    if not inside and e not in people | targets:
        continue
    if any(math.hypot(x - a, y - b) < 1.0 for a, b in PLACED.get(e, [])):
        continue
    here[e].append((x, y, z, float(r.get('orientation') or 0), float(r.get('wander_distance') or 0), int(float(r.get('MovementType') or 0))))
ids = ','.join(map(str, set(here) | people | targets))
by = lambda t, col: rows('select * from "%s" where cast(%s as integer) in (%s)' % (t, col, ids))
ct = {int(r['entry']): r for r in by('creature_template', 'entry')}
lv = {int(r['entry']): (int(r['level_min']), int(r['level_max'])) for r in by('creature_classic_level', 'entry')}
zh = {int(r['entry']): (r.get('Name'), r.get('Title')) for r in by('creature_template_locale', 'entry') if r['locale'] == 'zhCN'}
md = collections.defaultdict(list)
for r in by('creature_template_model', 'CreatureID'):
    t = (int(r['CreatureDisplayID']), float(r.get('DisplayScale') or 1))
    if t not in md[int(r['CreatureID'])]:
        md[int(r['CreatureID'])].append(t)
R = 'D:/_zsdc/forever/work/db2raw/'
cdi = db2.rows(R + '1108759.bin')
cmd = db2.rows(R + '1365368.bin')
f = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
M2 = pickle.load(open(r'D:\_zsdc\forever\q2\models.pkl', 'rb'))
B2d = B2['display']
B1d = B1['display']
looks, newfid = {}, collections.Counter()
for e in sorted(set(here) | people | targets, key=lambda e: (-len(here.get(e, [])), e)):
    t = ct.get(e)
    if not t:
        continue
    p = here.get(e, [])
    kind = []
    for d, sc in md[e][:4]:
        if d not in cdi:
            kind.append('%d?' % d)
            continue
        v = cdi[d][0]
        mv = cmd.get(v[1])
        fid = mv[0][2] if mv else None
        looks[d] = dict(model=v[1], fid=fid, scale=f(v[4]), extra=v[7], tex=v[27], sound=v[2], size=v[3], dscale=sc)
        state = 'have' if d in B1d or d in B2d else 'human' if v[7] else 'stock' if d <= 32000 else ('newskin' if fid in M2['folder'] else 'NEWMODEL')
        kind.append('%d:%s:%s' % (d, fid, state))
        if state == 'NEWMODEL':
            newfid[fid] += 1
    mark = ('Q' if e in people else '') + ('T' if e in targets else '') + ('d' if e in DEFINED else '')
    box_ = '%d..%d %d..%d z%d' % (min(a[0] for a in p), max(a[0] for a in p), min(a[1] for a in p), max(a[1] for a in p), sum(a[2] for a in p) / len(p)) if p else 'no new spawn'
    print('%d %-3s x%-3d %-32s %-16s L%-7s fac %-5s | %s | %s' % (e, mark, len(p), t.get('name'), (zh.get(e) or ('',))[0], '%s-%s' % lv.get(e, ('?', '?')), t.get('faction'), box_, ' '.join(kind)))
print('entries', len(here), 'spawns', sum(map(len, here.values())), '| new model files', dict(newfid))
gos = collections.defaultdict(list)
for r in rows('select * from gameobject where map=?', (2991,)):
    x, y = float(r['position_x']), float(r['position_y'])
    if BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]:
        gos[int(r['id'])].append((x, y, float(r['position_z']), float(r.get('orientation') or 0)))
gt = {int(r['entry']): r for r in rows('select * from gameobject_template where cast(entry as integer) in (%s)' % ','.join(map(str, list(gos) + [581822])))}
for r in rows('select * from gameobject where cast(id as integer)=581822'):
    gos[581822].append((float(r['position_x']), float(r['position_y']), float(r['position_z']), float(r.get('orientation') or 0)))
print('objects')
for e in sorted(gos, key=lambda e: -len(gos[e])):
    t = gt.get(e, {})
    if len(gos[e]) >= 4 or e == 581822:
        print('  %d x%-3d type %-3s disp %-7s %s' % (e, len(gos[e]), t.get('type'), t.get('displayId'), t.get('name')))
pickle.dump(dict(looks=looks, here=dict(here), md=dict(md), ct=ct, lv=lv, zh=zh, gos=dict(gos), gt=gt, people=people, targets=targets, quests=QUEST), open(J(W, 'region.pkl'), 'wb'))
