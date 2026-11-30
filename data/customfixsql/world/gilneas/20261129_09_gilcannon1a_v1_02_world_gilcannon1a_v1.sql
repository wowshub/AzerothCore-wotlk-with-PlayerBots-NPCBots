-- GILCANNON1A V1 (Claude) - 叛军火炮改为可乘坐的载具，《血与灰烬》80 只，炮前加怪。前提：GIL4A V1 已装。停 worldserver，在 acore_world 执行，再启动。可重复执行。
-- 重装 GIL4A 的 SQL 会换回点击式火炮，需要再执行本文件。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `gameobject` WHERE `map` = 12654 AND `id` = 9196400;
DELETE FROM `gameobject_template` WHERE `entry` = 9196400;
DELETE FROM `creature_template` WHERE `entry` = 9196400;
INSERT INTO `creature_template` (`entry`, `name`, `subname`, `IconName`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `rank`, `DamageModifier`, `BaseAttackTime`, `RangeAttackTime`, `unit_class`, `unit_flags`, `unit_flags2`, `type`, `VehicleId`, `AIName`, `MovementType`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `ExperienceModifier`, `RegenHealth`, `flags_extra`, `ScriptName`) VALUES
(9196400, 'Rebel Cannon 叛军火炮', '', 'vehichleCursor', 20, 20, 0, 35, 16777216, 1, 1.14286, 0, 1, 2000, 2000, 2, 4, 2048, 10, 139, '', 0, 30, 1, 1, 0, 0, 0, '');
DELETE FROM `creature_template_locale` WHERE `entry` = 9196400 AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES
(9196400, 'zhCN', '叛军火炮', '');
DELETE FROM `creature_template_model` WHERE `CreatureID` = 9196400;
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES
(9196400, 0, 25723, 1, 1);
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 9196400;
INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`, `Rooted`, `Chase`, `Random`, `InteractionPauseTimer`) VALUES
(9196400, 1, 1, 0, 1, 0, 0, 0);
DELETE FROM `creature_template_spell` WHERE `CreatureID` = 9196400;
INSERT INTO `creature_template_spell` (`CreatureID`, `Index`, `Spell`) VALUES
(9196400, 0, 52435);
DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` = 9196400;
INSERT INTO `npc_spellclick_spells` (`npc_entry`, `spell_id`, `cast_flags`, `user_type`) VALUES
(9196400, 46598, 1, 0);
DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 18 AND `SourceGroup` = 9196400;
INSERT INTO `conditions` (`SourceTypeOrReferenceId`, `SourceGroup`, `SourceEntry`, `SourceId`, `ElseGroup`, `ConditionTypeOrReference`, `ConditionTarget`, `ConditionValue1`, `ConditionValue2`, `ConditionValue3`, `NegativeCondition`, `ErrorType`, `ErrorTextId`, `ScriptName`, `Comment`) VALUES
(18, 9196400, 46598, 0, 0, 9, 0, 14218, 0, 0, 0, 0, 0, '', 'GILCANNON1A board while By Blood and Ash is open');
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` LIKE 'GILCANNON1A %';
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 9196400, 12654, 1, 1, 0, -1518.080, 1589.228, 24.382, 0.9168, 30, 0, 0, 'GILCANNON1A gun'),
(@g + 2, 9196400, 12654, 1, 1, 0, -1514.514, 1580.619, 24.910, 5.9268, 30, 0, 0, 'GILCANNON1A gun'),
(@g + 3, 9196400, 12654, 1, 1, 0, -1525.472, 1594.900, 25.340, 1.4891, 30, 0, 0, 'GILCANNON1A gun'),
(@g + 4, 35229, 12654, 1, 1, 0, -1486.320, 1586.550, 20.610, 2.4788, 15, 3, 1, 'GILCANNON1A worgen'),
(@g + 5, 35229, 12654, 1, 1, 0, -1486.300, 1608.040, 20.610, 2.0378, 15, 3, 1, 'GILCANNON1A worgen'),
(@g + 6, 35229, 12654, 1, 1, 0, -1491.900, 1616.980, 24.596, 3.8758, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 7, 35229, 12654, 1, 1, 0, -1470.400, 1581.290, 20.607, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 8, 35229, 12654, 1, 1, 0, -1485.660, 1622.610, 20.569, 3.8758, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 9, 35229, 12654, 1, 1, 0, -1474.980, 1618.250, 20.610, 0.3650, 15, 3, 1, 'GILCANNON1A worgen'),
(@g + 10, 35229, 12654, 1, 1, 0, -1492.660, 1636.460, 20.569, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 11, 35229, 12654, 1, 1, 0, -1463.560, 1559.610, 20.610, 1.5560, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 12, 35229, 12654, 1, 1, 0, -1503.940, 1645.840, 20.610, 1.4012, 15, 3, 1, 'GILCANNON1A worgen'),
(@g + 13, 35229, 12654, 1, 1, 0, -1455.550, 1581.020, 20.860, 0.5042, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 14, 35229, 12654, 1, 1, 0, -1567.250, 1636.660, 20.733, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 15, 35229, 12654, 1, 1, 0, -1467.080, 1619.840, 20.569, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 16, 35229, 12654, 1, 1, 0, -1532.490, 1654.470, 20.826, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 17, 35229, 12654, 1, 1, 0, -1575.390, 1632.430, 20.617, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 18, 35229, 12654, 1, 1, 0, -1487.100, 1646.850, 20.610, 0.5673, 15, 3, 1, 'GILCANNON1A worgen'),
(@g + 19, 35229, 12654, 1, 1, 0, -1545.320, 1657.250, 20.568, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 20, 35229, 12654, 1, 1, 0, -1469.090, 1633.210, 20.569, 3.8186, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 21, 35229, 12654, 1, 1, 0, -1565.450, 1647.730, 20.568, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 22, 35229, 12654, 1, 1, 0, -1492.470, 1652.830, 20.569, 4.1188, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 23, 35229, 12654, 1, 1, 0, -1573.310, 1641.490, 20.628, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 24, 35229, 12654, 1, 1, 0, -1448.280, 1563.830, 20.610, 0.2685, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 25, 35229, 12654, 1, 1, 0, -1462.200, 1631.560, 20.610, 1.5716, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 26, 35229, 12654, 1, 1, 0, -1443.550, 1588.420, 20.735, 1.7426, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 27, 35229, 12654, 1, 1, 0, -1442.970, 1577.820, 20.887, 4.2941, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 28, 35229, 12654, 1, 1, 0, -1485.360, 1654.870, 20.569, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 29, 35229, 12654, 1, 1, 0, -1582.190, 1640.780, 20.770, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 30, 35229, 12654, 1, 1, 0, -1524.520, 1671.310, 21.234, 0.5284, 15, 3, 1, 'GILCANNON1A worgen'),
(@g + 31, 35229, 12654, 1, 1, 0, -1453.990, 1630.910, 20.569, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 32, 35229, 12654, 1, 1, 0, -1477.300, 1656.330, 20.610, 5.1902, 15, 3, 1, 'GILCANNON1A worgen'),
(@g + 33, 35229, 12654, 1, 1, 0, -1443.810, 1545.190, 20.569, 2.5947, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 34, 35229, 12654, 1, 1, 0, -1483.650, 1664.250, 20.569, 4.1059, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 35, 35229, 12654, 1, 1, 0, -1445.220, 1625.260, 20.569, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 36, 35229, 12654, 1, 1, 0, -1488.790, 1669.260, 20.569, 0.0000, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 37, 35229, 12654, 1, 1, 0, -1534.810, 1678.380, 20.700, 5.1241, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 38, 35229, 12654, 1, 1, 0, -1542.810, 1679.040, 20.799, 4.7473, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 39, 35229, 12654, 1, 1, 0, -1461.030, 1655.930, 20.569, 5.1391, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 40, 35229, 12654, 1, 1, 0, -1472.020, 1664.820, 20.569, 4.1620, 15, 0, 0, 'GILCANNON1A worgen'),
(@g + 41, 35229, 12654, 1, 1, 0, -1572.180, 1671.610, 20.596, 4.0143, 15, 0, 0, 'GILCANNON1A worgen');
UPDATE `creature` SET `spawntimesecs` = 15 WHERE `map` = 12654 AND `id1` = 35229 AND `Comment` = 'GIL4A 35229';
UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = 80, `LogDescription` = '点击广场上的叛军火炮坐上去开炮(技能栏第1个)，消灭80只血牙猎手。也可以亲自动手。' WHERE `ID` = 14218;
UPDATE `quest_template_locale` SET `Objectives` = '点击广场上的叛军火炮坐上去开炮(技能栏第1个)，消灭80只血牙猎手。也可以亲自动手。' WHERE `ID` = 14218 AND `locale` = 'zhCN';
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 9196400) AS cannon_template_must_be_1,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILCANNON1A gun') AS cannons_must_be_3,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILCANNON1A worgen') AS added_worgen_must_be_38,
       (SELECT COUNT(*) FROM `npc_spellclick_spells` WHERE `npc_entry` = 9196400) AS boarding_must_be_1,
       (SELECT COUNT(*) FROM `gameobject` WHERE `map` = 12654 AND `id` = 9196400) AS old_objects_must_be_0,
       (SELECT `RequiredNpcOrGoCount1` FROM `quest_template` WHERE `ID` = 14218) AS kills_must_be_80;
