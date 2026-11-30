# -*- coding: utf-8 -*-
"""Rewrite the batch specific parts of the copied builder into batch six."""
import io

p = r'D:\_zsdc\gil\b6\build_sql.py'
s = open(p, encoding='utf-8').read()


def cut(start, end, new):
    """Replace everything from the line starting with `start` up to (not including) `end`."""
    global s
    a = s.index(start)
    b = s.index(end, a)
    s = s[:a] + new + s[b:]


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


cut('PEOPLE = OD([', 'OWN = sorted(', u'''PEOPLE = OD([
    (36456, (10, 2, 770, 1.0, [5008])), (36457, (10, 2, 770, 1.0, [4618])), (36606, (10, 2, 770, 1.0, [8769])), (36743, (12, 2, 770, 1.0, [712034])),
    (37065, (11, 2, 770, 1.0, [712041])), (37067, (8, 0, 770, 1.0, [712007, 712009, 712010, 712024])), (37102, (10, 2, 770, 1.0, [712001])),
    (37195, (14, 2, 770, 1.0, [712033])), (37815, (10, 2, 770, 1.0, [4618])), (37822, (12, 2, 770, 1.0, [6348])), (44928, (10, 1, 770, 1.0, [400185])),
    (51589, (8, 1, 770, 1.0, [229]))])
#        entry: (level, damage, health, displays, spacing, kill credit)
FOES = OD([
    (36293, (11, 0.7, 1.3, [1052], 9, 0)), (36488, (9, 0.55, 0.85, [21956, 21957, 21958], 8, 0)), (36813, (11, 0.55, 0.85, [955], 10, 0)),
    (36882, (10, 0.55, 0.8, [1035], 9, 37078)), (37045, (12, 0.9, 2.5, [22185], 0, 0)), (37078, (10, 0.55, 0.8, [1035], 9, 0)), (37953, (12, 0.9, 1.8, [21746], 0, 0))])
CREDIT = OD([(36560, ('Mountain Horse Credit', u'高山马', 11686))])
SUMMONED = ()
PLANKS, TAR, TOOLS, BANNER, PAGE = 9196809, 9196808, 9196810, 9201594, 9201607
#        object: (display, name, quest, respawn seconds, retail entry, how many at most)
OBJECTS = OD([(PLANKS, (6736, u'Planks of Wood 木板', 14404, 15, '196809', 2)), (TAR, (436, u'Barrel of Coal Tar 煤焦油桶', 14404, 15, '196808', 2)),
              (TOOLS, (317, u"Shipwright's Tools 造船工具", 14404, 15, '196810', 2)), (BANNER, (6957, u"Koroth's Banner 克洛斯的旗帜", 24472, 15, '201594', 1)),
              (PAGE, (164, u'Old Journal Page 旧日记残页', 24495, 30, '201607', 16))])
QUESTS = [14403, 14412, 14404, 14405, 14406, 14416, 14463, 14465, 14466, 14467, 24438, 24468, 24472, 24483, 24484, 24501, 24495, 24578, 24616, 24617]
''')
sub("all_displays = {d for v in PEOPLE.values() for d in v[4]} | {d for v in FOES.values() for d in v[3]} | {11686, 10718}",
    "all_displays = {d for v in PEOPLE.values() for d in v[4]} | {d for v in FOES.values() for d in v[3]} | {11686}")
sub("for d in sorted(all_displays):", "for d in sorted(all_displays - {400185}):")
sub("names.update({e: '%s %s' % v[:2] for e, v in CREDIT.items()})", "names.update({e: '%s %s' % v[:2] for e, v in CREDIT.items()})\nassert not all(e in names for e in ()), names")
sub("assert not all(e in names for e in ()), names\n", "")
cut("# the fallen watchmen lie on the ground", "sql.append(\"DELETE FROM `creature_loot_template`", u'''# the stagecoach look is not a stock row: give it model data unless the server already has some
sql.append('INSERT IGNORE INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES (400185, 1, 2, 2, 0);')
sql.append('DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);' % entries)
''')
sub("for i, c in ((7073, 30), (7074, 25), (4541, 12), (1179, 10))))", "for i, c in ((7073, 30), (7074, 25), (4541, 12), (1179, 10))))\nA_ = pickle.load(open(r'D:\\_zsdc\\gil\\retail654.pkl', 'rb'))")
cut("spawns = []\nwhere = {", "box = None if False else None\n" if False else "# ------------------------------------------------------------------ quests", u'''spawns = []
where = {34571: (-1862.0, 2263.0, 44.0)}
for r in A_['creature']:
    if r['id'] in ('51589', '36813', '36293'):
        every[r['id']].setdefault(r['guid'], r)
for e, phase in ((36456, '0'), (36457, '0'), (36606, '0'), (36743, '0'), (37065, '40394'), (37102, '0'), (37815, '0'), (37822, '0'), (37195, '0'), (44928, '40393'), (37045, '0'), (37953, '0')):
    got = [r for r in every[str(e)].values() if r['PhaseId'] == phase]
    assert len(got) == 1, (e, len(got))
    x, y, z = pos(got[0])
    h = floor((x, y, z), 2.2)
    assert h is not None, ('no floor', e, x, y, z, walk(x, y))
    spawns.append(place(e, x, y, max(z, h) + 0.05, got[0]['orientation']))
    where[e] = (x, y, z)


def thin(ids, gap, keep, count_floor, reach=1.6, phases=('0',), wanderers=True):
    out = []
    for r in sorted((r for e in ids for r in every[str(e)].values()), key=lambda r: r['guid']):
        if r['PhaseId'] not in phases:
            continue
        p = pos(r)
        h = floor(p, reach)
        if h is None:
            continue
        p = (p[0], p[1], h)
        if any(math.dist(p, o) < d for o, d in keep):
            continue
        if all(math.dist(p, (o['x'], o['y'], o['z'])) >= gap for o in out):
            wander = float(r.get('wander_distance') or 0) if wanderers and int(r.get('MovementType') or 0) == 1 else 0
            out.append(place(r['id'], p[0], p[1], h + 0.05, r['orientation'], min(wander, 6)))
    assert len(out) >= count_floor, (ids, len(out))
    return out


quiet = [(where[e], 16) for e in (36457, 36606, 36743, 37065, 37102, 37815, 37822, 37195, 44928)] + [(where[36456], 12), (where[34571], 25)]
castaways = thin([36488], 8, quiet, 6, reach=3.0)
crocs = thin([37078, 36882], 9, quiet, 8, reach=3.0)
ogres = thin([36293], 9, quiet, 8)
spiders = thin([36813], 10, quiet + [(where[37045], 10)], 10)
survivors = thin([37067], 5, [((c['x'], c['y'], c['z']), 4) for c in crocs], 4, wanderers=False)
horses = thin([51589], 3, [], 6, reach=2.5)
spawns += castaways + crocs + ogres + spiders + survivors + horses
# ------------------------------------------------------------------ objects at their retail places
gmine = collections.defaultdict(dict)
for r in D['gnear'] + A_['gameobject']:
    gmine[r['id']][r['guid']] = r
gos = []
for entry, v in OBJECTS.items():
    got = []
    for r in sorted(gmine[v[4]].values(), key=lambda r: (r['PhaseId'] != '0', r['guid'])):
        x, y, z = pos(r)
        h = floor((x, y, z), 2.0)
        if h is None or any(math.hypot(x - g[1], y - g[2]) < (7 if entry == PAGE else 3) for g in got):
            continue
        got.append((entry, x, y, z, float(r['orientation'])))
        if len(got) == v[5]:
            break
    assert got and (entry != PAGE or len(got) >= 10), (entry, len(got))
    gos += got
    where[entry] = got[0][1:4]
sql.append("DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL6A %%';" % MAP)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
srows = []
for n, s in enumerate(sorted(spawns, key=lambda s: (s['entry'], s['x'])), 1):
    e = s['entry']
    srows.append("(@g + %d, %d, %d, 1, 1, %d, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, 'GIL6A %d')" % (
        n, e, MAP, 1 if e in equip else 0, s['x'], s['y'], s['z'], s['o'], 30 if e in FOES or e == 51589 else 120, int(s['wander']), 1 if s['wander'] >= 1 else 0, e))
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\\n%s;' % ',\\n'.join(srows))
sql.append("DELETE FROM `gameobject` WHERE `map` = %d AND `Comment` LIKE 'GIL6A %%';" % MAP)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\\n%s;" % ',\\n'.join(
    "(%d, 10, %d, %s, '', '', 1, 0, %d, 0, 1500, 0, 1, 0, 0, 0)" % (e, v[0], q(v[1]), v[2]) for e, v in OBJECTS.items()))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, 'GIL6A %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), OBJECTS[e][3], e)
          for n, (e, x, y, z, o) in enumerate(gos, 1)]
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\\n%s;' % ',\\n'.join(gorows))
''')
cut("GWEN, LIAM, GODFREY, MELINDA, ALLEN_LIAM, WAHL = ", "assert list(PLAN) == QUESTS", u'''GWEN, SEBASTIAN, LORNA, MIA, GENN, LIAM, STORM_GWEN, STORM_LORNA, BELYSRA, DARIUS = 34571, 36456, 36457, 36606, 36743, 37065, 37102, 37815, 37822, 37195
#        quest: giver, taker, next popup, previous, level, money, objectives
PLAN = OD([
    (14403, (GWEN, SEBASTIAN, 0, 14397, 9, 75, [])), (14412, (SEBASTIAN, SEBASTIAN, 0, 14403, 9, 150, [(36488, 6)])),
    (14404, (SEBASTIAN, SEBASTIAN, 14405, 14403, 9, 150, [(-PLANKS, 1), (-TAR, 1), (-TOOLS, 1)])), (14405, (SEBASTIAN, GWEN, 14465, 0, 9, 100, [])),
    (14406, (GWEN, LORNA, 14416, 14397, 9, 75, [])), (14416, (LORNA, LORNA, 14463, 14406, 10, 175, [(36560, 5)])),
    (14463, (LORNA, GWEN, 14465, 14416, 10, 75, [])), (14465, (GWEN, MIA, 14466, 0, 10, 100, [])), (14466, (MIA, GENN, 0, 14465, 10, 75, [])),
    (14467, (GENN, GENN, 24438, 14466, 10, 50, [])), (24438, (GENN, LIAM, 24468, 14467, 10, 100, [(44928, 1)])),
    (24468, (LIAM, LIAM, 24472, 24438, 10, 175, [(37078, 5)])), (24472, (LIAM, LIAM, 0, 24468, 11, 200, [(36293, 4), (-BANNER, 1)])),
    (24483, (LIAM, STORM_GWEN, 24484, 24472, 11, 100, [])), (24484, (STORM_GWEN, STORM_GWEN, 24501, 24483, 11, 200, [(36813, 6)])),
    (24501, (STORM_GWEN, STORM_GWEN, 0, 24484, 12, 250, [(37045, 1)])), (24495, (STORM_LORNA, STORM_LORNA, 24578, 24483, 11, 200, [(-PAGE, 6)])),
    (24578, (STORM_LORNA, BELYSRA, 24616, 24495, 11, 100, [])), (24616, (BELYSRA, BELYSRA, 24617, 24578, 12, 200, [(37953, 1)])),
    (24617, (BELYSRA, DARIUS, 0, 24616, 12, 125, []))])
# several quests must all be turned in before the next one: negative exclusive group
PAIRS = {14412: (-14404, 14405), 14404: (-14404, 14405), 14405: (-14402, 14465), 14463: (-14402, 14465)}
''')
sub("sql.append('UPDATE `quest_template_addon` SET `ExclusiveGroup` = -14347, `NextQuestID` = 14366 WHERE `ID` = 14347;')",
    "sql.append('UPDATE `quest_template_addon` SET `ExclusiveGroup` = -14402, `NextQuestID` = 14465 WHERE `ID` = 14402;')")
sub("spots[36233] = spots[36231]\nspots[36634] = spots[36236] + spots[36810]\n", "spots[36560] = spots[51589]\nspots[37078] = spots[37078] + spots[36882]\n")
sub("('gameobject_template', '`entry` IN (%s)' % goes, 3)", "('gameobject_template', '`entry` IN (%s)' % goes, len(OBJECTS))")
sub("('quest_template', '`ID` IN (%s)' % qids, 15)", "('quest_template', '`ID` IN (%s)' % qids, len(QUESTS))")
sub("""('quest_template_addon', '(`ID` IN (%s) AND `NextQuestID` > 0) OR (`ID` = 14347 AND `NextQuestID` = 14366)' % qids, 4),""",
    """('quest_template_addon', '(`ID` IN (%s) AND `NextQuestID` > 0) OR (`ID` = 14402 AND `NextQuestID` = 14465)' % qids, len(PAIRS) + 1),""")
sub(u"吉尔尼斯第五批：海岸、艾伦农场到薇儿外婆 15 个任务。前提：GIL4A V1 已装。", u"吉尔尼斯第六批：海沃德渔场到塔多伦 20 个任务。前提：GIL5A V1 已装。")
sub(u"最后一行应为 0、0、0、1、1。", u"最后一行应为 0、0、0、1、1。(batch5_must_be_1 / gwen_must_be_1)")
sub("""       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 14347) AS batch4_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 36140) AS prince_must_be_1;""",
    """       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 14402) AS batch5_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 34571) AS gwen_must_be_1;""")
sub("undo_lines += ['UPDATE `quest_template_addon` SET `ExclusiveGroup` = 0, `NextQuestID` = 0 WHERE `ID` = 14347;']",
    "undo_lines += ['UPDATE `quest_template_addon` SET `ExclusiveGroup` = 0, `NextQuestID` = 0 WHERE `ID` = 14402;']")
cut("lua = open(J(W, 'RebornGilneasShore.lua')", "# ------------------------------------------------------------------ offline run", u'''lua = open(J(W, 'RebornGilneasMarsh.lua'), encoding='utf-8').read()
L_ = where[37065]
land = None
for k in range(16):
    x, y = L_[0] + 6 * math.cos(k * math.pi / 8), L_[1] + 6 * math.sin(k * math.pi / 8)
    h = floor((x, y, L_[2]), 1.0)
    if h is not None and all(math.hypot(x - s['x'], y - s['y']) > 3 for s in spawns):
        land = (x, y, h + 0.2, math.atan2(L_[1] - y, L_[0] - x) % (2 * math.pi))
        break
assert land
decks = {'--CRASH--': '%.2f, %.2f, %.2f, %.3f' % land}
for k, v in decks.items():
    assert lua.count(k) == 1, k
    lua = lua.replace(k, v)
os.makedirs(J(W, 'sql'), exist_ok=True)
open(J(W, 'sql', 'RebornGilneasMarsh.lua'), 'w', encoding='utf-8', newline='\\n').write(lua)
''')
sub("db.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')",
    "db.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')\ndb.execute('create unique index one_model on creature_model_info (DisplayID)')")
sub("        if s.startswith('SET '):\n            continue\n", "        if s.startswith('SET '):\n            continue\n        s = s.replace('INSERT IGNORE INTO', 'INSERT OR IGNORE INTO')\n")
sub("assert run(check)[0] == (0, 0, 0, 1, 1)\nfor t in ALL:", "assert run(check)[0] == (0, 0, 0, 1, 1)\nfor t in ALL:", 1)
cut("done = {14336, 14347}", "# no monster that looks like", u'''done = {14397, 14402}
assert not available(14465, done), 'the manor needs the two side lines too'
assert available(14403, done) and available(14406, done) and not available(24438, done)
for i in QUESTS:
    assert available(i, done), (i, sorted(done))
    if i == 14405:
        assert not available(14405, done - {14412}) and not available(14405, done - {14404}), 'ship needs both'
    if i == 14465:
        assert not available(14465, done - {14405}) and not available(14465, done - {14463}), 'manor needs all three'
    giver = [e for (e,) in db.execute('select id from creature_queststarter where quest=?', (i,))]
    taker = [e for (e,) in db.execute('select id from creature_questender where quest=?', (i,))]
    for who in (giver, taker):
        assert len(who) == 1 and db.execute('select count(*) from creature where id1=?', (who[0],)).fetchone()[0] >= 1 and db.execute('select npcflag from creature_template where entry=?', (who[0],)).fetchone()[0] & 2, (i, who)
    for e, n in zip(*[iter(db.execute('select RequiredNpcOrGo1, RequiredNpcOrGoCount1, RequiredNpcOrGo2, RequiredNpcOrGoCount2, RequiredNpcOrGo3, RequiredNpcOrGoCount3 from quest_template where ID=?', (i,)).fetchone())] * 2):
        if e < 0:
            assert db.execute('select count(*) from gameobject where id=?', (-e,)).fetchone()[0] >= n and db.execute('select Data1 from gameobject_template where entry=?', (-e,)).fetchone()[0] == i, (i, e)
        elif e:
            assert db.execute('select count(*) from creature_template where entry=?', (e,)).fetchone()[0] == 1, (i, e)
            assert db.execute('select count(*) from creature_template_model where CreatureID=?', (e,)).fetchone()[0] >= 1, (i, e)
            src = 51589 if e == 36560 else e
            have = db.execute('select count(*) from creature c join creature_template t on t.entry=c.id1 where c.id1=? or t.KillCredit1=?', (src, src)).fetchone()[0]
            assert have >= min(n, 8), (i, e, have)
    done.add(i)
''')
cut("# no monster that looks like", "run(undo)\n", u'''db.execute('delete from creature_model_info where DisplayID = 400185') if not [1 for p_ in early_files if '(400185,' in open(p_, encoding='utf-8').read()] else None
''')
sub("print('kegs', retail_kegs, 'retail +', len(aboms), 'beside abominations | equipment', equip)\nprint('lucius', decks['--LUCIUS--'], '| readback', want)",
    "print('objects', collections.Counter(g[0] for g in gos), '| equipment', equip)\nprint('landing', decks['--CRASH--'], '| readback', want)")
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('rewritten', len(s.splitlines()), 'lines')
