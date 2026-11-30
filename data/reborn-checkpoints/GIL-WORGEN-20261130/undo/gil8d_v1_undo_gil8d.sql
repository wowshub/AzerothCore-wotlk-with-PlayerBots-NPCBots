-- 撤销 GIL8D (停服执行，acore_world)，回到 GIL8C 装完的状态
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` IN ('GIL8A 42141', 'GIL8D 42141');
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 42141, 12654, 1, 1, 1, -1399.350, 3357.710, 116.857, 5.8505, 20, 0, 0, 'GIL8A 42141'),
(@g + 2, 42141, 12654, 1, 1, 1, -1395.330, 3362.540, 116.931, 5.1947, 20, 0, 0, 'GIL8A 42141'),
(@g + 3, 42141, 12654, 1, 1, 1, -1394.360, 3340.810, 116.214, 0.6449, 20, 0, 0, 'GIL8A 42141'),
(@g + 4, 42141, 12654, 1, 1, 1, -1389.970, 3365.350, 117.130, 4.3527, 20, 0, 0, 'GIL8A 42141'),
(@g + 5, 42141, 12654, 1, 1, 1, -1388.430, 3335.250, 115.406, 1.2669, 20, 0, 0, 'GIL8A 42141'),
(@g + 6, 42141, 12654, 1, 1, 1, -1381.280, 3348.400, 115.524, 5.0604, 20, 0, 0, 'GIL8A 42141'),
(@g + 7, 42141, 12654, 1, 1, 1, -1380.860, 3332.880, 114.949, 2.0711, 20, 0, 0, 'GIL8A 42141'),
(@g + 8, 42141, 12654, 1, 1, 1, -1379.470, 3361.400, 116.443, 4.3527, 20, 0, 0, 'GIL8A 42141'),
(@g + 9, 42141, 12654, 1, 1, 1, -1377.680, 3370.110, 116.420, 4.2286, 20, 0, 0, 'GIL8A 42141'),
(@g + 10, 42141, 12654, 1, 1, 1, -1374.280, 3355.820, 116.420, 3.8909, 20, 0, 0, 'GIL8A 42141'),
(@g + 11, 42141, 12654, 1, 1, 1, -1369.680, 3338.990, 114.613, 2.5518, 20, 0, 0, 'GIL8A 42141'),
(@g + 12, 42141, 12654, 1, 1, 1, -1366.140, 3344.270, 114.790, 2.9445, 20, 0, 0, 'GIL8A 42141');
DELETE FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082;
SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
(@o + 1, 9210082, 12654, 1, 1, -1369.110, 3332.280, 159.083, 2.3601, 0.00000, 0.00000, 0.92463, 0.38086, 120, 255, 1, 'GIL8A 9210082');
UPDATE `gameobject` SET `position_z` = 80.083 WHERE `map` = 12654 AND `id` = 9210082;
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 42141;
INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`, `Rooted`, `Chase`, `Random`) VALUES (42141, 0, 1, 1, 1, 0, 0);
UPDATE `creature_template` SET `HealthModifier` = 0.7 WHERE `entry` = 42141;
UPDATE `quest_template` SET `LogDescription` = '右键点击托比亚斯旁边的角鹰兽骑上去，向北飞到部落炮艇，轰炸甲板，消灭5名炮艇兽人步兵。完成后会自动送回龙骨港。' WHERE `ID` = 26706;
UPDATE `quest_template_locale` SET `Objectives` = '右键点击托比亚斯旁边的角鹰兽骑上去，向北飞到部落炮艇，轰炸甲板，消灭5名炮艇兽人步兵。完成后会自动送回龙骨港。' WHERE `ID` = 26706 AND `locale` = 'zhCN';
DELETE FROM `quest_poi_points` WHERE `QuestID` = 26706 AND `Idx1` = 1;
INSERT INTO `quest_poi_points` (`QuestID`, `Idx1`, `Idx2`, `X`, `Y`) VALUES
(26706, 1, 0, -1399, 3333),
(26706, 1, 1, -1366, 3333),
(26706, 1, 2, -1366, 3370),
(26706, 1, 3, -1399, 3370);
