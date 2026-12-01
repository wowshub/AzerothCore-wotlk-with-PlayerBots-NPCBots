# -*- coding: utf-8 -*-
"""World SQL, checks, undo, the escort script and the offline run (executed inside build.py)."""
own = list(PEOPLE) + list(MOBS) + [CREDIT]
entries = ', '.join(map(str, own))
qids = ', '.join(map(str, QUESTS))
all_obj = list(OBJ) + [CAGE]
goes = ', '.join(map(str, all_obj))
for t, ids in (('creature_template', own), ('quest_template', QUESTS), ('gameobject_template', all_obj)):
    assert not set(ids) & stock_ids(t), (t, set(ids) & stock_ids(t))
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)


def creature(e, name, sub, lo, hi, faction, npc, det, dmg, flags, type_, loot, gold, health, ai, move, xp, extra):
    return OD(entry=e, name=name, subname=sub, minlevel=lo, maxlevel=hi, exp=0, faction=faction, npcflag=npc, speed_walk=1.0, speed_run=1.14286, detection_range=det, rank=0,
              DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=flags, unit_flags2=2048, type=type_, lootid=loot, skinloot=0,
              mingold=gold[0], maxgold=gold[1], AIName=ai, MovementType=move, HealthModifier=health, ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=xp, RegenHealth=1, flags_extra=extra)


trows = [creature(e, '%s %s' % (en, zh), sub, lvl, lvl, 35, npc, 20.0, 1.0, 768, 7, 0, (0, 0), 2.0, '', 0, 0.0, 2) for e, (en, zh, sub, lvl, npc, disp) in PEOPLE.items()]
for e, (en, zh, lo, hi, fac, typ, disp, scale, loot, g0, g1, hp, det) in MOBS.items():
    trows.append(creature(e, '%s %s' % (en, zh), '', lo, hi, fac, 0, det, 1.0, 0, typ, loot, (g0, g1), hp, 'SmartAI' if e == BOSS else '', 0 if e == BOSS else 1, 1.0, 0x02000000 | 0x04000000))
trows.append(creature(CREDIT, u'Escort Done 护送完成', '', 1, 1, 35, 0, 20.0, 1.0, 768, 10, 0, (0, 0), 1.0, '', 0, 0.0, 0))
insert('creature_template', trows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=v[1], Title=v[2]) for e, v in PEOPLE.items()] + [OD(entry=e, locale='zhCN', Name=v[1], Title='') for e, v in MOBS.items()]
       + [OD(entry=CREDIT, locale='zhCN', Name=u'护送完成', Title='')])
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
insert('creature_template_model', [OD(CreatureID=e, Idx=0, CreatureDisplayID=v[5], DisplayScale=1.0, Probability=1.0) for e, v in PEOPLE.items()] +
       [OD(CreatureID=e, Idx=0, CreatureDisplayID=v[6], DisplayScale=float(v[7]), Probability=1.0) for e, v in MOBS.items()] + [OD(CreatureID=CREDIT, Idx=0, CreatureDisplayID=11686, DisplayScale=1.0, Probability=1.0)])
sql.append('DELETE FROM `npc_vendor` WHERE `entry` IN (%s);' % ', '.join(map(str, VENDOR_OF)))
vrows = []
for mine, sources in VENDOR_OF.items():
    seen_items = set()
    for src in sources:
        goods = [r for r in vendor_rows if int(r['entry']) == src and int(r.get('ExtendedCost') or 0) == 0 and int(r['item']) in items]
        assert goods, src
        for r in goods:
            if int(r['item']) not in seen_items:
                seen_items.add(int(r['item']))
                vrows.append(OD(entry=mine, slot=0, item=int(r['item']), maxcount=0, incrtime=0, ExtendedCost=0))
insert('npc_vendor', vrows)
sql.append('DELETE FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` = %d;' % BOSS)
insert('smart_scripts', [OD(entryorguid=BOSS, source_type=0, id=0, link=0, event_type=0, event_phase_mask=0, event_chance=100, event_flags=0, event_param1=3000, event_param2=4000,
                            event_param3=7000, event_param4=9000, action_type=11, action_param1=133, action_param2=64, target_type=2, comment='%s foreman - throws powder (Fireball rank 1)' % TAG)])
BOSS_LOOT = [(2572, 20), (4861, 20), (3471, 20), (2966, 20), (4496, 15)]
sql.append('DELETE FROM `creature_loot_template` WHERE `Entry` = %d;' % BOSS)
insert('creature_loot_template', [OD(Entry=BOSS, Item=i, Reference=0, Chance=c, QuestRequired=0, LootMode=1, GroupId=0, MinCount=1, MaxCount=1, Comment=TAG) for i, c in BOSS_LOOT])
mine_ = "`Comment` LIKE '%s %%'" % TAG
sql.append('DELETE FROM `creature` WHERE %s;' % mine_)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
srows = ["(@g + %d, %d, %d, 1, 1, 0, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, '%s %d')" % (n, e, MAP, x, y, z, o, resp, wd, 1 if wd else 0, TAG, e) for n, (e, x, y, z, o, wd, resp) in enumerate(spawns, 1)]
used_tables.add('creature')
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
sql.append('DELETE FROM `gameobject` WHERE %s;' % mine_)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
used_tables.add('gameobject_template')
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n%s;" % ',\n'.join(
    ["(%d, 10, %d, %s, '', '', %s, 0, %d, 0, 1500, 0, 1, 0, 0, 0)" % (e, v[2], q('%s %s' % v[:2]), q(float(v[3])), v[4]) for e, v in OBJ.items()] +
    ["(%d, 5, 1787, %s, '', '', 1, 0, 0, 0, 0, 0, 0, 0, 0, 0)" % (CAGE, q(u'Empty Cage 牢笼'))]))
sql.append("DELETE FROM `gameobject_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % goes)
insert('gameobject_template_locale', [OD(entry=e, locale='zhCN', name=v[1], castBarCaption='') for e, v in OBJ.items()] + [OD(entry=CAGE, locale='zhCN', name=u'牢笼', castBarCaption='')])
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, '%s %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), resp, TAG, e)
          for n, (e, x, y, z, o, resp) in enumerate(gos, 1)]
used_tables.add('gameobject')
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
sql.append('DELETE FROM `game_graveyard` WHERE `ID` = 190707;')
sql.append("INSERT INTO `game_graveyard` (`ID`, `Map`, `x`, `y`, `z`, `Comment`) VALUES (190707, %d, %.2f, %.2f, %.2f, '消逝群岛 速燃前哨');" % (MAP, GRAVE[0], GRAVE[1], GRAVE[2]))
used_tables.add('game_graveyard')
sql.append('DELETE FROM `graveyard_zone` WHERE `ID` = 190707;')
sql.append("INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES (190707, %d, 0, '%s forward camp');" % (ZONE, TAG))
used_tables.add('graveyard_zone')
qrows = write_quests()
checks = [('creature_template', '`entry` IN (%s)' % entries, len(own)), ('creature', mine_, len(srows)), ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(own)),
          ('npc_vendor', '`entry` IN (%s)' % ', '.join(map(str, VENDOR_OF)), len(vrows)), ('gameobject_template', '`entry` IN (%s)' % goes, len(all_obj)), ('gameobject', mine_, len(gorows)),
          ('quest_template', '`ID` IN (%s)' % qids, len(QUESTS)), ('creature_queststarter', '`quest` IN (%s)' % qids, len(QUESTS)),
          ('creature_questender', '`quest` IN (%s)' % qids, len(QUESTS)), ('game_graveyard', '`ID` = 190707', 1)]
readback = 'SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';'
sql.append(readback)
want = [c[2] for c in checks]
install = u'-- %s V1 (Claude) - 消逝群岛第二批：速燃前哨、公司与暮谷怪物、任务 13-23。前提：FADEQ1A V2 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' % TAG + '\n'.join(sql) + '\n'
check = u'''-- %s V1 安装前检查(只读，acore_world)。结果应为 0、0、0、0、12。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` = 190707 AND `Map` <> 907) AS foreign_graveyard_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` BETWEEN 927001 AND 927012) AS batch1_quests_must_be_12;
''' % (TAG, entries, ', '.join(q(r['name']) for r in trows), qids, ', '.join(q(r['LogTitle']) for r in qrows), goes,
       ', '.join([q('%s %s' % v[:2]) for v in OBJ.values()] + [q(u'Empty Cage 牢笼')]))
undo_lines = ['DELETE FROM `creature` WHERE %s;' % mine_, 'DELETE FROM `gameobject` WHERE %s;' % mine_, 'DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes,
              "DELETE FROM `gameobject_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % goes, 'DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries,
              "DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries, 'DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries,
              'DELETE FROM `npc_vendor` WHERE `entry` IN (%s);' % ', '.join(map(str, VENDOR_OF)), 'DELETE FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` = %d;' % BOSS,
              'DELETE FROM `creature_loot_template` WHERE `Entry` = %d;' % BOSS, 'DELETE FROM `game_graveyard` WHERE `ID` = 190707;', 'DELETE FROM `graveyard_zone` WHERE `ID` = 190707;']
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo = u'-- 撤销 %s (停服执行，acore_world)。\nSET NAMES utf8mb4;\n' % TAG + '\n'.join(undo_lines) + '\n'
for n, text in (('01_check_fadeq2a.sql', check), ('02_world_fadeq2a_v1.sql', install), ('undo_fadeq2a.sql', undo)):
    p = J(OUT, 'sql', n)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(text.encode('utf-8'))
fmt = lambda p: '{ %.2f, %.2f, %.2f }' % p
lua = open(J(W, 'RebornFadingIsle.lua'), encoding='utf-8').read()
for tag, val in (('--PATH--', ', '.join(fmt(p) for p in WALK)), ('--AMBUSH--', ', '.join('[%d] = %s' % (k, fmt(v)) for k, v in sorted(AMBUSH.items())))):
    assert lua.count(tag) == 1, tag
    lua = lua.replace(tag, val)
os.makedirs(J(OUT, 'lua'), exist_ok=True)
open(J(OUT, 'lua', 'RebornFadingIsle.lua'), 'wb').write(lua.encode('utf-8'))
exec(open(J(W, 'offline.py'), encoding='utf-8').read())
pickle.dump(dict(spawns=spawns, gos=gos, want=want, people=PEOPLE, mobs=MOBS, quests=qrows, plan=PLAN, walk=WALK, ambush=AMBUSH, camp=CAMP, grave=GRAVE, vendors=len(vrows)), open(J(W, 'built.pkl'), 'wb'))
print('people', len(PEOPLE), 'monsters', len(MOBS), 'spawns', len(spawns), 'objects', len(gos), 'vendor rows', len(vrows), 'readback', want)
for n, a, b in (('Duskglen -> camp', DUSK, CAMP), ('camp -> escort start', CAMP, WALK[0]), ('camp -> boss', CAMP, (boss[1], boss[2])), ('camp -> works', CAMP, COMPANY)):
    print('%s: north %+.0f west %+.0f' % (n, b[0] - a[0], b[1] - a[1]))
