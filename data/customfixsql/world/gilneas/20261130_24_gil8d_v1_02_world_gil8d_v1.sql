-- GIL8D V1 (Claude) - 《最后决战》：兽人站到海上敌船的甲板上(4 艘，每艘 5 名)，撤掉空中看不见的炮艇。
-- 前提：GIL8A V1 已装(装没装过 GIL8C 都可以)。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` IN ('GIL8A 42141', 'GIL8D 42141');
DELETE FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082;
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 42141, 12654, 1, 1, 1, -1389.500, 3094.500, 14.947, 4.8069, 15, 0, 0, 'GIL8D 42141'),
(@g + 2, 42141, 12654, 1, 1, 1, -1382.000, 3090.000, 9.403, 4.7994, 15, 0, 0, 'GIL8D 42141'),
(@g + 3, 42141, 12654, 1, 1, 1, -1395.500, 3091.500, 14.797, 4.8135, 15, 0, 0, 'GIL8D 42141'),
(@g + 4, 42141, 12654, 1, 1, 1, -1383.500, 3097.500, 14.800, 4.8003, 15, 0, 0, 'GIL8D 42141'),
(@g + 5, 42141, 12654, 1, 1, 1, -1395.500, 3084.000, 9.404, 4.8143, 15, 0, 0, 'GIL8D 42141'),
(@g + 6, 42141, 12654, 1, 1, 1, -1344.000, 3198.500, 15.071, 4.7543, 15, 0, 0, 'GIL8D 42141'),
(@g + 7, 42141, 12654, 1, 1, 1, -1338.000, 3201.500, 14.888, 4.7485, 15, 0, 0, 'GIL8D 42141'),
(@g + 8, 42141, 12654, 1, 1, 1, -1350.000, 3194.000, 14.875, 4.7602, 15, 0, 0, 'GIL8D 42141'),
(@g + 9, 42141, 12654, 1, 1, 1, -1350.000, 3200.000, 15.151, 4.7600, 15, 0, 0, 'GIL8D 42141'),
(@g + 10, 42141, 12654, 1, 1, 1, -1344.000, 3204.500, 15.196, 4.7541, 15, 0, 0, 'GIL8D 42141'),
(@g + 11, 42141, 12654, 1, 1, 1, -1469.000, 3133.500, 14.712, 4.8826, 15, 0, 0, 'GIL8D 42141'),
(@g + 12, 42141, 12654, 1, 1, 1, -1460.000, 3129.000, 9.135, 4.8744, 15, 0, 0, 'GIL8D 42141'),
(@g + 13, 42141, 12654, 1, 1, 1, -1473.500, 3129.000, 14.532, 4.8878, 15, 0, 0, 'GIL8D 42141'),
(@g + 14, 42141, 12654, 1, 1, 1, -1463.000, 3136.500, 14.520, 4.8761, 15, 0, 0, 'GIL8D 42141'),
(@g + 15, 42141, 12654, 1, 1, 1, -1469.000, 3120.000, 9.136, 4.8849, 15, 0, 0, 'GIL8D 42141'),
(@g + 16, 42141, 12654, 1, 1, 1, -1339.500, 3372.000, 9.179, 4.7447, 15, 0, 0, 'GIL8D 42141'),
(@g + 17, 42141, 12654, 1, 1, 1, -1347.000, 3376.500, 14.749, 4.7507, 15, 0, 0, 'GIL8D 42141'),
(@g + 18, 42141, 12654, 1, 1, 1, -1341.000, 3379.500, 14.564, 4.7457, 15, 0, 0, 'GIL8D 42141'),
(@g + 19, 42141, 12654, 1, 1, 1, -1353.000, 3372.000, 14.560, 4.7557, 15, 0, 0, 'GIL8D 42141'),
(@g + 20, 42141, 12654, 1, 1, 1, -1350.000, 3364.500, 9.180, 4.7535, 15, 0, 0, 'GIL8D 42141');
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 42141;
INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`, `Rooted`, `Chase`, `Random`) VALUES (42141, 0, 1, 1, 1, 0, 0);
UPDATE `creature_template` SET `HealthModifier` = 0.1 WHERE `entry` = 42141;
UPDATE `creature_template_addon` SET `visibilityDistanceType` = 4 WHERE `entry` = 42141;
UPDATE `quest_template` SET `LogDescription` = '在龙骨港右键点击角鹰兽骑上去，向正西飞到海上的敌船，轰击甲板上的兽人(飞近了会自动投炸药)，消灭5名。完成后自动送回龙骨港。' WHERE `ID` = 26706;
UPDATE `quest_template_locale` SET `Objectives` = '在龙骨港右键点击角鹰兽骑上去，向正西飞到海上的敌船，轰击甲板上的兽人(飞近了会自动投炸药)，消灭5名。完成后自动送回龙骨港。' WHERE `ID` = 26706 AND `locale` = 'zhCN';
DELETE FROM `quest_poi_points` WHERE `QuestID` = 26706 AND `Idx1` = 1;
INSERT INTO `quest_poi_points` (`QuestID`, `Idx1`, `Idx2`, `X`, `Y`) VALUES
(26706, 1, 0, -1469, 3134),
(26706, 1, 1, -1390, 3094),
(26706, 1, 2, -1344, 3198),
(26706, 1, 3, -1340, 3372);
SELECT (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL8D 42141') AS grunts_must_be_20,
       (SELECT COUNT(*) FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082) AS ships_must_be_0,
       (SELECT COUNT(*) FROM `creature_template_movement` WHERE `CreatureId` = 42141 AND `Rooted` = 1) AS rooted_must_be_1,
       (SELECT COUNT(*) FROM `quest_poi_points` WHERE `QuestID` = 26706 AND `Idx1` = 1) AS marks_must_be_4;
