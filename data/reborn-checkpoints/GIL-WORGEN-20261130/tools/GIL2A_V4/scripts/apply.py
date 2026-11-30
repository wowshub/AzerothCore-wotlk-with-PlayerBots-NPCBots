# -*- coding: utf-8 -*-
"""Change build_sql.py: never write the stock rat and cat templates, restore their stock rows, add the two retail city gates."""
import io, os, shutil

p = r'D:\_zsdc\gil\b1\build_sql.py'
shutil.copyfile(p, r'D:\_zsdc\gil\gate\build_sql_v3.py')
s = open(p, encoding='utf-8').read()


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


# ---- stock creatures are only spawned, never rewritten
sub("entries = ', '.join(map(str, sorted(C)))\n", """STOCK = {4075, 6368}                 # Rat and Cat belong to the stock world database: spawn them, never rewrite their rows
OWN = {e: v for e, v in C.items() if e not in STOCK}
entries = ', '.join(map(str, sorted(OWN)))
spawned = ', '.join(map(str, sorted(C)))
STOCKROWS = pickle.load(open(r'D:\\_zsdc\\gil\\gate\\stock.pkl', 'rb'))
""")
sub("sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)\nrows = []\nfor e in sorted(C):", """def stock_rows(table, ids, only=None):
    \"\"\"the stock rows of the base database, limited to the columns the running core has\"\"\"
    cols, rows = STOCKROWS[table]
    key = 'CreatureID' if 'CreatureID' in cols else 'entry'
    out = []
    for r in rows:
        d = dict(zip(cols, r))
        if int(d[key]) in ids and (only is None or all(d[k] == v for k, v in only.items())):
            out.append(d)
    keep = [c for c in cols if c in COLS[table]]
    return keep, out


def restore(table, key, only=None, extra=''):
    keep, rows = stock_rows(table, STOCK, only)
    assert rows, table
    ids_ = ', '.join(map(str, sorted(STOCK)))
    sql.append('DELETE FROM `%s` WHERE `%s` IN (%s)%s;' % (table, key, ids_, extra))
    sql.append('INSERT INTO `%s` (%s) VALUES\\n%s;' % (table, ', '.join('`%s`' % c for c in keep), ',\\n'.join('(%s)' % ', '.join(r[c] for c in keep) for r in rows)))
    return len(rows)


sql.append('-- restore the stock Rat and Cat that GIL2A V1-V3 had rewritten')
restored = {'creature_template': restore('creature_template', 'entry'),
            'creature_template_model': restore('creature_template_model', 'CreatureID'),
            'creature_template_addon': restore('creature_template_addon', 'entry'),
            'creature_template_locale': restore('creature_template_locale', 'entry', {'locale': "'zhCN'"}, " AND `locale` = 'zhCN'")}
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in sorted(OWN):""")
sub("insert('creature_template_locale', [collections.OrderedDict(entry=e, locale='zhCN', Name=cn.get(str(e), unq(ce[str(e)]['name'])), Title='') for e in sorted(C)])",
    "insert('creature_template_locale', [collections.OrderedDict(entry=e, locale='zhCN', Name=cn.get(str(e), unq(ce[str(e)]['name'])), Title='') for e in sorted(OWN)])")
sub("for e in sorted(C):\n    ms = sorted(tm[e]", "for e in sorted(OWN):\n    ms = sorted(tm[e]")
sub("ta = {int(r['entry']): dress(r) for r in U.get('creature_template_addon', []) if int(r['entry']) in C}",
    "ta = {int(r['entry']): dress(r) for r in U.get('creature_template_addon', []) if int(r['entry']) in OWN}")
# ---- the two retail city gates (generic objects: nobody can click them open)
sub("gids = ', '.join(map(str, GO))", """GATES = {195581: ('Gilneas City Gate 吉尔尼斯城门(北)', 712003, (-1403.0, 1450.0)), 195578: ('Gilneas City Gate 吉尔尼斯城门(东)', 712002, (-1429.6, 1342.8))}
for e, (n, disp, _) in GATES.items():
    GO[e] = (n, 5, disp, '', [0] * 9)
gate_rows = []
for e, (_, _, at) in GATES.items():
    near_ = [r for r in A['gameobject'] if r['id'] == str(e) and math.hypot(float(r['position_x']) - at[0], float(r['position_y']) - at[1]) < 3]
    assert near_, e
    gate_rows.append(near_[0])
gids = ', '.join(map(str, GO))""")
sub("objs = [r for r in D['objects'] if int(r['id']) in GO and r['PhaseId'] == '0']",
    "objs = [r for r in D['objects'] if int(r['id']) in GO and int(r['id']) not in GATES and r['PhaseId'] == '0'] + gate_rows")
sub("float(r['position_x']), float(r['position_y']), float(r['position_z']), o, rot[0], rot[1], rot[2], rot[3], 30 if e == 195306 else 120, e))",
    "float(r['position_x']), float(r['position_y']), float(r['position_z']), o, rot[0], rot[1], rot[2], rot[3], 30 if e == 195306 else 120, e))")
# ---- checks, pre-check and undo cover only our own rows
sub("""checks = [('creature_template', "`entry` IN (%s)" % entries, len(C)),""", """checks = [('creature_template', "`entry` IN (%s)" % entries, len(OWN)),""")
sub("""('creature_addon', "`guid` IN (SELECT `guid` FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL2A %%')" % MAP, len(arows))]""",
    """('creature_addon', "`guid` IN (SELECT `guid` FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL2A %%')" % MAP, len(arows)),
          ('creature_template_model', '`CreatureID` IN (%s)' % ', '.join(map(str, sorted(STOCK))), restored['creature_template_model'])]""")
sub("ours = ', '.join(q(names[e]) for e in sorted(C))", "ours = ', '.join(q(names[e]) for e in sorted(OWN))")
sub("db.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')",
    """db.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')""")
sub("""assert all(db.execute('select count(*) from `%s`' % t).fetchone()[0] == 0 for t in list(COLS) + ['creature_loot_template'] if t not in ('game_tele',)), 'undo leaves rows'""",
    """left = {t: db.execute('select count(*) from `%s`' % t).fetchone()[0] for t in list(COLS) + ['creature_loot_template'] if t != 'game_tele'}
assert {t: n for t, n in left.items() if n} == restored, ('undo must leave exactly the restored stock rows', left)
# damaged database: stock rat/cat rewritten by V3, then the new script puts them back
db2 = sqlite3.connect(':memory:')
for t, cols in COLS.items():
    db2.execute('create table `%s` (%s)' % (t, ', '.join('`%s`' % c for c in cols)))
db2.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')
keep_db, db = db, db2
v3 = open(r'D:\\_zsdc\\gil\\b1\\sql\\v3_installed.sql', encoding='utf-8').read()
run(v3)
assert db.execute('select name, faction from creature_template where entry = 4075').fetchone() == ('Rat 老鼠', 31)
run(install)
cat = db.execute('select name, faction, HealthModifier, MovementType from creature_template where entry = 6368').fetchone()
assert cat == ('Cat', 188, 0.01, 1), cat
assert db.execute('select name from creature_template where entry = 4075').fetchone()[0] == 'Rat'
assert [r[0] for r in db.execute('select CreatureDisplayID from creature_template_model where CreatureID = 6368 order by Idx')] == [5555, 5556, 5585, 5586]
assert db.execute('select count(*) from creature_template_addon where entry in (4075, 6368)').fetchone()[0] == 2
db = keep_db
print('repair of a V3 database checked')""")
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('build_sql.py updated')
