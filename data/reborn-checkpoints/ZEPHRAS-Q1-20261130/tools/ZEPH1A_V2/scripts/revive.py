# -*- coding: utf-8 -*-
"""ZEPH1: graveyards, spirit healers and all creature spawns of map 2991 from the Forever repack SQL (read only).
Writes work/zephras_sql.pkl."""
import glob, io, os, re, sys, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
ROOT = r'D:\game\000forever\WoW-Forever-Bots-0.1.39.1\sql' + '\\'
TABLES = ('world_safe_locs', 'graveyard_zone', 'creature', 'gameobject', 'playercreateinfo', 'game_tele')
val = re.compile(r"'(?:[^'\\]|\\.|'')*'|[^,]+")
row = re.compile(r"\((?:'(?:[^'\\]|\\.|'')*'|[^()'])*\)")
base, out = {}, collections.defaultdict(list)
files = [ROOT + 'world.sql'] + sorted(glob.glob(ROOT + r'custom\world\**\*.sql', recursive=True))
for p in files:
    cur, active, listed, cols = None, None, None, []
    with open(p, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = re.match(r'CREATE TABLE `(\w+)`', line)
            if m:
                cur, cols = m.group(1).lower(), []
                continue
            if cur:
                m = re.match(r'\s+`(\w+)`', line)
                if m:
                    cols.append(m.group(1).lower())
                    continue
                if line.startswith(')'):
                    base.setdefault(cur, cols)
                    cur = None
                continue
            m = re.search(r'(?:INSERT|REPLACE)(?: IGNORE)? INTO\s+`?(\w+)`?\s*(\(([^)]*)\))?', line, re.I)
            if m:
                active = m.group(1).lower()
                listed = [c.strip().strip('`').lower() for c in m.group(3).split(',')] if m.group(3) else None
                line = line[m.end():]
            if active in TABLES:
                names = listed or base.get(active, [])
                for t in row.finditer(line):
                    v = [x.strip().strip("'") for x in val.findall(t.group(0)[1:-1])]
                    if names and len(v) == len(names):
                        x = dict(zip(names, v))
                        x['_file'] = os.path.basename(p)
                        if active == 'graveyard_zone' or x.get('mapid', x.get('map')) == '2991':
                            out[active].append(x)
            if active and line.rstrip().endswith(';'):
                active = None
safe = {r['id']: r for r in out['world_safe_locs']}
out['graveyard_zone'] = [r for r in out['graveyard_zone'] if r.get('id') in safe]
for t in TABLES:
    print(t, len(out[t]), (list(out[t][0])[:10] if out[t] else ''))
for k, r in sorted(safe.items()):
    print('  safe', k, r.get('locx'), r.get('locy'), r.get('locz'), r.get('facing'), r.get('transportspawnid'), r.get('comment'))
for r in out['graveyard_zone']:
    print('  gz', {k: v for k, v in r.items() if k != '_file'})
for r in out['playercreateinfo'][:3]:
    print('  start', r.get('race'), r.get('class'), r.get('position_x'), r.get('position_y'), r.get('position_z'), r.get('orientation'), r['_file'])
c = {(r.get('id'), round(float(r['position_x'])), round(float(r['position_y'])), round(float(r['position_z']))): r for r in out['creature']}
print('unique creature spawns', len(c))
pickle.dump(dict(out), open(r'D:\_zsdc\forever\work\zephras_sql.pkl', 'wb'))
