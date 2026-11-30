# -*- coding: utf-8 -*-
"""Read only: retail objects of every phase around the Merchant Square exits, their kind, size and model."""
import io, os, sys, pickle, collections, csv, math

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
sys.path.append(r'D:\_zsdc\wow12x')
src = open(r'D:\_zsdc\dung\survey.py', encoding='utf-8').read()
src = src.split("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", 1)[1]
exec('import io, os, sys, pickle, collections\n' + src.split('def scan', 1)[0] + 'def scan' + src.split('def scan', 1)[1].split('return dict(out), cols')[0] + 'return dict(out), cols\n')
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
near = [r for r in A['gameobject'] if math.hypot(float(r['position_x']) + 1405, float(r['position_y']) - 1447) < 170]
ids = {r['id'] for r in near}
T, _ = scan(('gameobject_template', 'gameobject_template_addon', 'gameobject_addon'), lambda t, d: (d.get('entry') in ids) if t != 'gameobject_addon' else False)
gt = {r['entry']: r for r in T.get('gameobject_template', [])}
gd = {r['ID']: r for r in csv.DictReader(open(r'D:\_zsdc\wago_ach\data\GameObjectDisplayInfo.csv', encoding='utf-8-sig'))}
rows = []
for r in near:
    t = gt.get(r['id'], {})
    d = gd.get(t.get('displayId', ''), {})
    w = max(float(d.get('GeoBox_3', 0)) - float(d.get('GeoBox_0', 0)), float(d.get('GeoBox_4', 0)) - float(d.get('GeoBox_1', 0))) if d else 0
    h = float(d.get('GeoBox_5', 0)) - float(d.get('GeoBox_2', 0)) if d else 0
    x, y, z = (float(r[k]) for k in ('position_x', 'position_y', 'position_z'))
    rows.append((math.hypot(x + 1405, y - 1447), r['id'], t.get('name'), t.get('type'), t.get('displayId'), d.get('FileDataID'), w, h, r.get('PhaseId'), r.get('PhaseGroup'), x, y, z, float(r['orientation'])))
print('objects within 170 yd of the lieutenant:', len(rows))
for d, e, name, typ, disp, fid, w, h, ph, pg, x, y, z, o in sorted(rows):
    if (w > 4 or h > 4 or typ == "0" or "ate" in str(name)) and e != '195327':
        print('  %4.0f yd %s %-30s type %s display %s model %s size %.1f x %.1f | phase %s/%s | (%.1f, %.1f, %.1f) o %.3f' % (d, e, str(name)[:30], typ, disp, fid, w, h, ph, pg, x, y, z, o))
pickle.dump(rows, open(r'D:\_zsdc\gil\gate\near.pkl', 'wb'))
