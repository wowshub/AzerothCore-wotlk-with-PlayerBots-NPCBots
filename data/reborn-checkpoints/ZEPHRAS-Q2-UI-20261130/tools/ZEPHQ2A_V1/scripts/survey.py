# -*- coding: utf-8 -*-
"""Read only: what the repack spawns in the batch's region (outside batch 1's box) -> q2/looks.pkl and a listing."""
import io, os, sys, math, pickle, sqlite3, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r'D:\_zsdc\forever')
import db2

J = os.path.join
W = r'D:\_zsdc\forever\q2'
db = sqlite3.connect(r'D:\_zsdc\forever\work\forever_world2.sqlite')
db.row_factory = sqlite3.Row
rows = lambda s, a=(): [dict(r) for r in db.execute(s, a)]
BOX = (1750, 3900, 450, 2450)
OLD = (3840, 4330, 1430, 2270)
inside = lambda x, y, b: b[0] <= x <= b[1] and b[2] <= y <= b[3]
ZMAP = 2991
spawn = rows('select * from creature where map=?', (ZMAP,))
Q1 = pickle.load(open(r'D:\_zsdc\forever\q1\looks.pkl', 'rb'))
OWN1 = set(Q1['region'])
here = collections.defaultdict(list)
for r in spawn:
    x, y = float(r['position_x']), float(r['position_y'])
    if inside(x, y, BOX) and not inside(x, y, OLD):
        here[int(r['id'])].append((x, y, float(r['position_z'])))
ids = ','.join(map(str, here))
by = lambda t, col: rows('select * from "%s" where cast(%s as integer) in (%s)' % (t, col, ids))
ct = {int(r['entry']): r for r in by('creature_template', 'entry')}
lv = {int(r['entry']): (r['level_min'], r['level_max']) for r in by('creature_classic_level', 'entry')}
zh = {int(r['entry']): (r.get('Name'), r.get('Title')) for r in by('creature_template_locale', 'entry') if r['locale'] == 'zhCN'}
md = collections.defaultdict(list)
for r in by('creature_template_model', 'CreatureID'):
    t = (int(r['CreatureDisplayID']), float(r.get('DisplayScale') or 1))
    if t not in md[int(r['CreatureID'])]:
        md[int(r['CreatureID'])].append(t)
R = 'D:/_zsdc/forever/work/db2raw/'
cdi = db2.rows(R + '1108759.bin')
cmd = db2.rows(R + '1365368.bin')
ext = db2.rows(R + '1264997.bin')
f = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
looks = {}
for e in sorted(here, key=lambda e: (-len(here[e]), e)):
    t = ct.get(e, {})
    p = here[e]
    kind = []
    for d, sc in md[e][:6]:
        if d not in cdi:
            kind.append('%d?' % d)
            continue
        v = cdi[d][0]
        model, scale, extra, tex = v[1], f(v[4]), v[7], v[27]
        mv = cmd.get(model)
        fid = mv[0][2] if mv else None
        looks[d] = dict(model=model, fid=fid, scale=scale, extra=extra, tex=tex, sound=v[2], size=v[3], dscale=sc)
        kind.append('%d:%s%s' % (d, fid, 'h' if extra else ''))
    print('%d x%-3d %-30s %-14s L%-8s fac %-5s npc %-6s uf %-9s q%s %s | %d..%d %d..%d z%d | %s | %s' % (
        e, len(p), t.get('name'), (zh.get(e) or ('',))[0], '%s-%s' % lv.get(e, ('?', '?')), t.get('faction'), t.get('npcflag'), t.get('unit_flags'), 'Y' if e in OWN1 else '',
        t.get('subname') or '', min(a[0] for a in p), max(a[0] for a in p), min(a[1] for a in p), max(a[1] for a in p), sum(a[2] for a in p) / len(p), (zh.get(e) or ('', ''))[1] or '', ' '.join(kind)))
print('entries', len(here), 'spawns', sum(map(len, here.values())), 'already defined by batch 1', len(set(here) & OWN1))
models = collections.Counter(v['fid'] for v in looks.values() if not v['extra'])
print('non humanoid model files', len(models), models.most_common())
gos = collections.defaultdict(list)
for r in rows('select * from gameobject where map=?', (ZMAP,)):
    x, y = float(r['position_x']), float(r['position_y'])
    if inside(x, y, BOX) and not inside(x, y, OLD):
        gos[int(r['id'])].append((x, y, float(r['position_z'])))
gt = {int(r['entry']): r for r in rows('select * from gameobject_template where cast(entry as integer) in (%s)' % ','.join(map(str, gos)))}
print('\nobjects')
for e in sorted(gos, key=lambda e: -len(gos[e])):
    t = gt.get(e, {})
    print('  %d x%-3d type %-3s disp %-7s %s' % (e, len(gos[e]), t.get('type'), t.get('displayId'), t.get('name')))
pickle.dump(dict(looks=looks, here=dict(here), box=BOX, old=OLD, md=dict(md), ct=ct, lv=lv, zh=zh, gos=dict(gos), gt=gt), open(J(W, 'region.pkl'), 'wb'))
