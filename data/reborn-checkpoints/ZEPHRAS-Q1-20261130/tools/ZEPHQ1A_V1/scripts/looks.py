# -*- coding: utf-8 -*-
"""ZEPHQ1: which Forever looks the creatures of the start area use: model file, textures, humanoid extras."""
import io, os, sys, pickle, collections, struct

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r'D:\_zsdc\forever')
import db2

W = r'D:\_zsdc\forever\q1'
R = 'D:/_zsdc/forever/work/db2raw/'
D = pickle.load(open(os.path.join(W, 'data.pkl'), 'rb'))
BOX = (3840, 4330, 1430, 2270)       # the start area (x0, x1, y0, y1)
cdi = db2.rows(R + '1108759.bin')
cmd = db2.rows(R + '1365368.bin')
ext = db2.rows(R + '1264997.bin')
ct = {int(r['entry']): r for r in D['creature_template']}
md = collections.defaultdict(list)
for r in D['creature_template_model']:
    md[int(r['CreatureID'])].append((int(r['CreatureDisplayID']), float(r.get('DisplayScale') or 1), float(r.get('Probability') or 1)))
lv = {int(r['entry']): (r['level_min'], r['level_max']) for r in D['creature_classic_level']}
region = collections.Counter()
for r in D['creature_all']:
    x, y = float(r['position_x']), float(r['position_y'])
    if BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]:
        region[int(r['id'])] += 1
f = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
models = collections.defaultdict(set)
print('creatures spawned in the start area', len(region), 'spawns', sum(region.values()))
out = {}
for e in sorted(region, key=lambda e: -region[e]):
    t = ct.get(e, {})
    print('%d x%-3d %-30s L%s fac %s flag %s unit %s type %s scale %s' % (e, region[e], t.get('name'), lv.get(e, ('?',))[0], t.get('faction'), t.get('npcflag'), t.get('unit_flags'), t.get('type'), t.get('scale')))
    for d, sc, p in md.get(e, [])[:6]:
        if d not in cdi:
            print('      display', d, 'NOT IN FOREVER TABLE')
            continue
        v = cdi[d][0]
        model, scale, extra, tex = v[1], f(v[4]), v[7], v[27]
        mv = cmd.get(model)
        fid = mv[0][2] if mv else None
        out[d] = dict(model=model, fid=fid, scale=scale, extra=extra, tex=tex, sound=v[2], size=v[3], dscale=sc)
        models[fid].add(d)
        print('      display %d model %s file %s scale %.2f x%.2f textures %s%s' % (d, model, fid, scale, sc, [t_ for t_ in tex if t_], ('  EXTRA %d %s' % (extra, ext[extra][0] if extra in ext else '?')) if extra else ''))
print('\ndistinct model files', len(models), 'humanoid looks (with extra)', sum(1 for v in out.values() if v['extra']), 'of', len(out))
pickle.dump(dict(looks=out, region=dict(region), box=BOX), open(os.path.join(W, 'looks.pkl'), 'wb'))
