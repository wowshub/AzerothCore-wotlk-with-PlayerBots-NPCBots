# -*- coding: utf-8 -*-
"""Read only: everything the repack knows about the places where the batch's quests need events."""
import io, os, sys, math, sqlite3, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = sqlite3.connect(r'D:\_zsdc\forever\work\forever_world2.sqlite')
db.row_factory = sqlite3.Row
rows = lambda s, a=(): [dict(r) for r in db.execute(s, a)]
ZMAP = db.execute("select map from creature where cast(id as integer)=251523").fetchone()[0]
name = lambda e: (rows('select name from creature_template where cast(entry as integer)=?', (e,)) or [{'name': '?'}])[0]['name']
goinfo = lambda e: rows('select * from gameobject_template where cast(entry as integer)=?', (e,))
levels = {int(r['entry']): (r['level_min'], r['level_max']) for r in rows('select * from creature_classic_level')}


def near(x, y, r, zone=ZMAP):
    got = collections.defaultdict(list)
    for s in rows('select * from creature where map=?', (zone,)):
        px, py = float(s['position_x']), float(s['position_y'])
        if math.hypot(px - x, py - y) <= r:
            got[int(s['id'])].append((round(px), round(py), round(float(s['position_z']))))
    for e, p in sorted(got.items(), key=lambda t: -len(t[1])):
        print('   c %d %-32s x%-3d L%s first %s' % (e, name(e), len(p), levels.get(e, ('?',))[0], p[:2]))
    gos = collections.defaultdict(list)
    for s in rows('select * from gameobject where map=?', (zone,)):
        px, py = float(s['position_x']), float(s['position_y'])
        if math.hypot(px - x, py - y) <= r:
            gos[int(s['id'])].append((round(px), round(py), round(float(s['position_z']), 1)))
    for e, p in sorted(gos.items(), key=lambda t: -len(t[1])):
        t = goinfo(e)
        t = t[0] if t else {}
        print('   g %d %-32s x%-3d type %s disp %s first %s' % (e, t.get('name'), len(p), t.get('type'), t.get('displayId'), p[:2]))


for title, x, y, r in (('Falaath village', 2890, 1505, 130), ('Falaath inn / Aanders (north)', 2990, 1560, 70), ('western watchtower', 2610, 1910, 110),
                       ('orchard', 1925, 1630, 70), ('Valanaar peacekeepers', 2118, 552, 25), ('Windfield in Valanaar', 2237, 777, 20)):
    print('\n###', title, (x, y), r)
    near(x, y, r)
for t in ('areatrigger_involvedrelation', 'areatrigger_scripts', 'creature_summon_groups', 'spell_script_names'):
    try:
        got = rows('select * from "%s"' % t)
    except sqlite3.OperationalError as e:
        print(t, e)
        continue
    if t == 'areatrigger_involvedrelation':
        print(t, [r for r in got if 90000 <= int(r['quest']) <= 99999][:20])
    elif t == 'creature_summon_groups':
        print(t, [r for r in got if 250000 <= int(r['summonerId']) <= 262000][:30])
for e in (252078, 252863, 256966, 252957, 250929, 253842, 253843):
    t = rows('select * from creature_template where cast(entry as integer)=?', (e,))
    if t:
        r = t[0]
        print('template', e, r['name'], 'L', levels.get(e), 'faction', r['faction'], 'flags', r['unit_flags'], r['npcflag'], 'script', r.get('ScriptName'),
              'spawns', [(round(float(s['position_x'])), round(float(s['position_y']))) for s in rows('select * from creature where cast(id as integer)=?', (e,))][:4])
for e in (617675, 617674, 578959, 578937, 576179, 617839, 610954):
    t = goinfo(e)
    if t:
        print('go', e, t[0]['name'], 'type', t[0]['type'], [t[0].get('Data%d' % k) for k in range(8)])
for t in ('item_template', 'item_sparse'):
    try:
        print(t, [dict(r) for r in db.execute('select * from "%s" where cast(entry as integer) in (253666,263491,253152,254871)' % t)][:6])
    except sqlite3.OperationalError as e:
        print(t, e)
