# -*- coding: utf-8 -*-
"""Rewrite the batch specific parts of the batch six builder into batch seven."""
import io

p = r'D:\_zsdc\gil\b7\build_sql.py'
s = open(p, encoding='utf-8').read()
BS = chr(92)


def cut(start, end, new):
    global s
    a = s.index(start)
    b = s.index(end, a)
    s = s[:a] + new + s[b:]


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


a = s.index('"""')
b = s.index('"""', a + 3)
s = s[:a] + '"""GIL7A world data: twelve quests from Tal\'doren to Emberstone. Offline checked in sqlite on top of batches 1 to 6.' + s[b:]
sub("W = r'D:" + BS + "_zsdc" + BS + "gil" + BS + "b6'", "W = r'D:" + BS + "_zsdc" + BS + "gil" + BS + "b7'")
sub("B1, B2, B3, B4, B5 = (r'D:" + BS + "_zsdc" + BS + "gil" + BS + "b%d' % i for i in (1, 2, 3, 4, 5))", "B1, B2, B3, B4, B5, B6 = (r'D:" + BS + "_zsdc" + BS + "gil" + BS + "b%d' % i for i in (1, 2, 3, 4, 5, 6))")
sub("for b in (B1, B2, B3, B4, B5) for p", "for b in (B1, B2, B3, B4, B5, B6) for p")
sub("assert len(early_files) == 5, early_files", "assert len(early_files) == 6, early_files")
s = s.replace('GIL6A', 'GIL7A').replace('gil6a', 'gil7a')
cut('PEOPLE = OD([', 'OWN = sorted(', u'''PEOPLE = OD([
    (37694, (10, 0, 770, 1.0, [712007, 712009, 712010])), (37783, (14, 2, 770, 1.0, [4618])), (37803, (12, 2, 770, 1.0, [712002])),
    (37873, (14, 2, 770, 1.0, [2865])), (37874, (14, 2, 770, 1.0, [712038])), (37876, (15, 2, 770, 1.0, [712034])), (38029, (14, 0, 770, 1.0, [712032])),
    (38143, (10, 2, 770, 1.0, [1692])), (38764, (12, 1, 770, 1.0, [712008]))])
#        entry: (level, damage, health, displays, spacing, kill credit)
STAG = 37786
FOES = OD([
    (37685, (14, 0.8, 1.8, [16176], 0, 0)), (37686, (14, 0.9, 2.2, [3545], 0, 0)), (37692, (13, 0.55, 0.85, [1648, 1666, 2855], 9, 0)),
    (37733, (13, 0.8, 1.8, [4321], 0, 0)), (37735, (13, 0.8, 1.8, [1758], 0, 0)), (37757, (12, 0.55, 0.85, [10702], 14, 0)),
    (STAG, (11, 0.4, 0.8, [1917], 14, 0)), (37802, (14, 1.0, 3.0, [7864], 0, 0)), (38022, (13, 0.6, 1.0, [21746], 8, 0))])
CREDIT = OD()
SUMMONED = ()
MOONLEAF, ARTIFACT, FURY, TRANQ, BALANCE, CHAIN = 9201914, 9201939, 9201950, 9201951, 9201952, 9201775
#        object: (display, name, quest, respawn seconds, retail entry, how many at most, auto close ms, used up on click)
OBJECTS = OD([(MOONLEAF, (270, u'Moonleaf 月叶草', 24628, 30, '201914', 14, 1500, 1)), (ARTIFACT, (5743, u'Mysterious Artifact 神秘古物', 24646, 15, '201939', 1, 1500, 1)),
              (FURY, (439, u'Well of Fury 愤怒之泉', 24593, 120, '201950', 1, 0, 0)), (TRANQ, (439, u'Well of Tranquility 宁静之泉', 24593, 120, '201951', 1, 0, 0)),
              (BALANCE, (439, u'Well of Balance 平衡之泉', 24593, 120, '201952', 1, 0, 0)), (CHAIN, (181, u'Ball and Chain 铁球镣铐', 24575, 30, '201775', 14, 1500, 1))])
QUESTS = [24627, 24628, 24646, 24593, 24673, 24672, 24592, 24677, 24575, 24674, 24675, 24676]
''')
sub("for d in sorted(all_displays - {400185}):", "for d in sorted(all_displays):")
sub("        fac, npc, flags, credit = MONSTER, 0, 512, FOES[e][5]\n", "        fac, npc, flags, credit = MONSTER, 0, 512, FOES[e][5]\n        if e == STAG:\n            fac, flags = 7, 0                   # a wild animal: can be hunted, never attacks first\n")
sub("lootid=e if foe else 0, mingold=5 if foe else 0, maxgold=15 if foe else 0,", "lootid=e if foe else 0, mingold=6 if foe and e != STAG else 0, maxgold=18 if foe and e != STAG else 0,")
sub("flags_extra=100663296 if foe else 0, KillCredit1=credit))", "flags_extra=100663296 if foe and e != STAG else 0, KillCredit1=credit))")
cut("# the stagecoach look is not a stock row", "sql.append('DELETE FROM `creature_template_addon`", '')
sub("for e in sorted(FOES) for i, c in", "for e in sorted(FOES) if e != STAG for i, c in")
cut("spawns = []\nwhere = {", "def thin(", u'''spawns = []
where = {37195: (-2070.0, 1278.0, -85.3), 37102: (-2457.0, 1556.0, 18.8)}
for r in A_['creature']:
    if r['id'] in ('37694', '37783', '37803', '37873', '37874', '37876', '38029', '38143', '38764', '37685', '37686', '37692', '37733', '37735', '37757', '37786', '37802', '38022'):
        every[r['id']].setdefault(r['guid'], r)
for e, phase in ((37873, '0'), (37874, '0'), (37876, '40395'), (38764, '40395'), (37783, '0'), (37803, '0'), (38143, '0'), (38029, '0'), (37735, '0'), (37733, '0'), (37686, '0'), (37685, '0'), (37802, '0')):
    got = sorted((r for r in every[str(e)].values() if r['PhaseId'] == phase), key=lambda r: pos(r)[1])
    assert len(got) == 1 or e == 37802 and len(got) == 3, (e, len(got))
    x, y, z = pos(got[0])                       # of the slavemaster's spots: the one deep in the mine
    h = floor((x, y, z), 1.6)
    assert h is not None, ('no floor', e, x, y, z, walk(x, y))
    spawns.append(place(e, x, y, max(z, h) + 0.05, got[0]['orientation']))
    where[e] = (x, y, z)


''')
cut("quiet = [(where[e], 16) for e in", "# ------------------------------------------------------------------ objects", u'''quiet = [(where[e], 18) for e in (37873, 37874, 37876, 38764, 37783, 37803, 38143)] + [(where[37195], 20), (where[37102], 25)]
banshees = thin([37757], 16, quiet, 10, reach=3.0)
rangers = thin([38022], 6, quiet, 4, reach=3.0)
bosses = [(where[e], 9) for e in (37686, 37685, 37802)]
soldiers = thin([37692], 9, quiet + bosses, 6, reach=3.0)
stags = thin([37786], 18, quiet + [(where[e], 20) for e in (37686, 37685, 37735, 37733)], 14, reach=3.0)
villagers = thin([37694], 6, quiet + [((s_['x'], s_['y'], s_['z']), 6) for s_ in soldiers + bosses and soldiers], 3, reach=2.0, wanderers=False)
spawns += banshees + rangers + soldiers + stags + villagers
''')
cut("for entry, v in OBJECTS.items():\n    got = []", "sql.append(\"DELETE FROM `creature` WHERE", u'''for entry, v in OBJECTS.items():
    got = []
    for r in sorted(gmine[v[4]].values(), key=lambda r: (r['PhaseId'] != '0', r['guid'])):
        if r['PhaseId'] not in ('0', '186'):
            continue
        x, y, z = pos(r)
        h = floor((x, y, z), 2.0)
        if h is None or any(math.hypot(x - g[1], y - g[2]) < (7 if entry in (MOONLEAF, CHAIN) else 3) for g in got):
            continue
        got.append((entry, x, y, z, float(r['orientation'])))
        if len(got) == v[5]:
            break
    assert len(got) >= {MOONLEAF: 10, CHAIN: 8}.get(entry, 1), (entry, len(got))
    gos += got
    where[entry] = got[0][1:4]
''')
sub('''"(%d, 10, %d, %s, '', '', 1, 0, %d, 0, 1500, 0, 1, 0, 0, 0)" % (e, v[0], q(v[1]), v[2]) for e, v in OBJECTS.items()))''',
    '''"(%d, 10, %d, %s, '', '', 1, 0, %d, 0, %d, 0, %d, 0, 0, 0)" % (e, v[0], q(v[1]), v[2], v[6], v[7]) for e, v in OBJECTS.items()))''')
cut("GWEN, SEBASTIAN, LORNA, MIA, GENN, LIAM", "assert list(PLAN) == QUESTS", u'''DARIUS, VASSANDRA, GWEN, KRENNAN, GENN, LORNA, MARCUS, MAGDA = 37195, 37873, 37102, 37874, 37876, 37783, 37803, 38143
#        quest: giver, taker, next popup, previous, level, money, objectives
PLAN = OD([
    (24627, (DARIUS, DARIUS, 0, 24617, 12, 150, [(37757, 6)])), (24628, (VASSANDRA, VASSANDRA, 0, 24617, 12, 125, [(-MOONLEAF, 6)])),
    (24646, (DARIUS, DARIUS, 24593, 24627, 12, 175, [(-ARTIFACT, 1)])), (24593, (DARIUS, DARIUS, 24673, 24646, 12, 150, [(-FURY, 1), (-TRANQ, 1), (-BALANCE, 1)])),
    (24673, (DARIUS, GWEN, 24672, 24593, 13, 100, [])), (24672, (GWEN, KRENNAN, 24592, 24673, 13, 125, [])),
    (24592, (KRENNAN, GENN, 24677, 24672, 13, 250, [(37735, 1), (37733, 1)])), (24677, (GENN, LORNA, 24575, 24592, 13, 100, [])),
    (24575, (LORNA, LORNA, 0, 24677, 14, 200, [(-CHAIN, 5)])), (24674, (MARCUS, MARCUS, 0, 24677, 14, 200, [(37802, 1)])),
    (24675, (MAGDA, MAGDA, 0, 24677, 13, 200, [(STAG, 10)])), (24676, (LORNA, LORNA, 0, 24575, 14, 250, [(37692, 4), (37686, 1), (37685, 1)]))])
PAIRS = {}
''')
sub("sql.append('UPDATE `quest_template_addon` SET `ExclusiveGroup` = -14402, `NextQuestID` = 14465 WHERE `ID` = 14402;')",
    "sql.append('UPDATE `quest_template` SET `RewardNextQuest` = 24627 WHERE `ID` = 24617;')")
sub("spots[36560] = spots[51589]\nspots[37078] = spots[37078] + spots[36882]\n", "")
sub("""('quest_template_addon', '(`ID` IN (%s) AND `NextQuestID` > 0) OR (`ID` = 14402 AND `NextQuestID` = 14465)' % qids, len(PAIRS) + 1),""",
    """('quest_template_addon', '`ID` IN (%s) AND `PrevQuestID` > 0' % qids, len(QUESTS)),""")
sub("""       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 14402) AS batch5_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 34571) AS gwen_must_be_1;""",
    """       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 24617) AS batch6_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 37195) AS darius_must_be_1;""")
sub("undo_lines += ['UPDATE `quest_template_addon` SET `ExclusiveGroup` = 0, `NextQuestID` = 0 WHERE `ID` = 14402;']",
    "undo_lines += ['UPDATE `quest_template` SET `RewardNextQuest` = 0 WHERE `ID` = 24617;']")
sub(u"吉尔尼斯第六批：海沃德渔场到塔多伦 20 个任务。前提：GIL5A V1 已装。", u"吉尔尼斯第七批：塔多伦到烬石村 12 个任务。前提：GIL6A V1 已装。")
cut("lua = open(J(W, 'RebornGilneasMarsh.lua')", "# ------------------------------------------------------------------ offline run", u'''lua = open(J(W, 'RebornGilneasTaldoren.lua'), encoding='utf-8').read()
L_ = where[37783]
land = None
for k in range(16):
    x, y = L_[0] + 7 * math.cos(k * math.pi / 8), L_[1] + 7 * math.sin(k * math.pi / 8)
    h = floor((x, y, L_[2]), 1.0)
    if h is not None and all(math.hypot(x - s_['x'], y - s_['y']) > 3 for s_ in spawns):
        land = (x, y, h + 0.2, math.atan2(L_[1] - y, L_[0] - x) % (2 * math.pi))
        break
assert land
decks = {'--LIVERY--': '%.2f, %.2f, %.2f, %.3f' % land}
for k, v in decks.items():
    assert lua.count(k) == 1, k
    lua = lua.replace(k, v)
os.makedirs(J(W, 'sql'), exist_ok=True)
open(J(W, 'sql', 'RebornGilneasTaldoren.lua'), 'w', encoding='utf-8', newline='\\n').write(lua)
''')
sub("assert len(set(before['quest_template_addon']) - set(once['quest_template_addon'])) == 1", "assert not set(before['quest_template_addon']) - set(once['quest_template_addon'])") if "assert len(set(before['quest_template_addon']) - set(once['quest_template_addon'])) == 1" in s else None
sub("    if t not in ('quest_template_addon',):\n        assert set(before[t]) <= set(once[t]), ('earlier rows changed', t)",
    "    if t not in ('quest_template',):\n        assert set(before[t]) <= set(once[t]), ('earlier rows changed', t)")
sub("assert not set(before['quest_template_addon']) - set(once['quest_template_addon'])", "assert len(set(before['quest_template']) - set(once['quest_template'])) == 1")
cut("done = {14397, 14402}", "run(undo)\n", u'''done = {24617}
assert available(24627, done) and available(24628, done) and not available(24646, done) and not available(24575, done)
for i in QUESTS:
    assert available(i, done), (i, sorted(done))
    giver = [e for (e,) in db.execute('select id from creature_queststarter where quest=?', (i,))]
    taker = [e for (e,) in db.execute('select id from creature_questender where quest=?', (i,))]
    for who in (giver, taker):
        assert len(who) == 1 and db.execute('select count(*) from creature where id1=?', (who[0],)).fetchone()[0] >= 1 and db.execute('select npcflag from creature_template where entry=?', (who[0],)).fetchone()[0] & 2, (i, who)
    for e, n in zip(*[iter(db.execute('select RequiredNpcOrGo1, RequiredNpcOrGoCount1, RequiredNpcOrGo2, RequiredNpcOrGoCount2, RequiredNpcOrGo3, RequiredNpcOrGoCount3 from quest_template where ID=?', (i,)).fetchone())] * 2):
        if e < 0:
            assert db.execute('select count(*) from gameobject where id=?', (-e,)).fetchone()[0] >= min(n, 6) and db.execute('select Data1 from gameobject_template where entry=?', (-e,)).fetchone()[0] == i, (i, e)
        elif e:
            assert db.execute('select count(*) from creature_template_model where CreatureID=?', (e,)).fetchone()[0] >= 1, (i, e)
            have = db.execute('select count(*) from creature where id1=?', (e,)).fetchone()[0]
            assert have >= min(n, 6), (i, e, have)
    done.add(i)
''')
sub("print('landing', decks['--CRASH--'], '| readback', want)", "print('landing', decks['--LIVERY--'], '| readback', want)")
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('rewritten', len(s.splitlines()), 'lines')
