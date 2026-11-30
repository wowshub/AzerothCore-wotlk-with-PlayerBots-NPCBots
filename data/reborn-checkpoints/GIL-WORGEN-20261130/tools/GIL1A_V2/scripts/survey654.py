# -*- coding: utf-8 -*-
"""Read only: retail database rows for map 654 (spawns for later stages, graveyards now)."""
import io, os, sys, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.append(r'D:\_zsdc\wow12x')
src = open(r'D:\_zsdc\dung\survey.py', encoding='utf-8').read()
src = src.split("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", 1)[1]
exec('import io, os, sys, pickle, collections\n' + src.split('def scan', 1)[0] + 'def scan' + src.split('def scan', 1)[1].split('return dict(out), cols')[0] + 'return dict(out), cols\n')
MAP = '654'
A, cols = scan(('creature', 'gameobject', 'world_safe_locs', 'graveyard_zone'),
               lambda t, d: d.get('map', d.get('MapID')) == MAP if t != 'graveyard_zone' else True)
for t, v in A.items():
    print(t, len(v), cols.get(t, [])[:8])
safe = {r['ID']: r for r in A.get('world_safe_locs', [])}
gz = [r for r in A.get('graveyard_zone', []) if r.get('ID') in safe]
print('graveyard links to these safe spots:', len(gz))
for r in gz:
    s = safe[r['ID']]
    print('  ', r, '->', [round(float(s[k]), 1) for k in ('LocX', 'LocY', 'LocZ')], s.get('Comment', '')[:60])
healers = [r for r in A.get('creature', []) if r['id'] in ('6491', '65183')]
print('spirit healers', len(healers), [(round(float(r['position_x'])), round(float(r['position_y'])), round(float(r['position_z']))) for r in healers])
pickle.dump(A, open(r'D:\_zsdc\gil\retail654.pkl', 'wb'))
