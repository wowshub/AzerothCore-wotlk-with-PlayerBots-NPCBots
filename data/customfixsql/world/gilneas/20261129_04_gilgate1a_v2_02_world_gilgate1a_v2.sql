-- GILGATE1A V2 (Claude) - 地图 12654：军事区铁门(改到拱门洞) + 补 7 位灵魂医者。停 worldserver，在 acore_world 执行，再启动。可重复执行；装过 V1 直接执行本文件即可。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `gameobject` WHERE `map` = 12654 AND `Comment` = 'GILGATE1A gate';
DELETE FROM `gameobject_template` WHERE `entry` = 9195581;
INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES
(9195581, 5, 712003, 'Gilneas City Gate 吉尔尼斯城门(军事区)', '', '', 0.65, 0, 0, 0, 0, 0, 0, 0, 0, 0);
SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
(@o + 1, 9195581, 12654, 1, 1, -1783.635, 1330.221, 20.000, 0.7854, 0.00000, 0.00000, 0.38268, 0.92388, 120, 255, 1, 'GILGATE1A gate');
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILGATE1A healer';
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 6491, 12654, 1, 1, 0, -1391.39, 1372.74, 36.03, 5.2360, 30, 0, 0, 'GILGATE1A healer'),
(@g + 2, 6491, 12654, 1, 1, 0, -1765.11, 1416.56, 19.93, 4.9742, 30, 0, 0, 'GILGATE1A healer'),
(@g + 3, 6491, 12654, 1, 1, 0, -1558.71, 1593.33, 28.04, 2.3562, 30, 0, 0, 'GILGATE1A healer'),
(@g + 4, 6491, 12654, 1, 1, 0, -1344.41, 1210.19, 35.64, 5.7596, 30, 0, 0, 'GILGATE1A healer'),
(@g + 5, 6491, 12654, 1, 1, 0, -1705.61, 1858.21, 14.84, 4.7124, 30, 0, 0, 'GILGATE1A healer'),
(@g + 6, 6491, 12654, 1, 1, 0, -2494.40, 1469.59, 16.80, 3.6652, 30, 0, 0, 'GILGATE1A healer'),
(@g + 7, 6491, 12654, 1, 1, 0, -2232.27, 1841.37, 13.87, 0.5236, 30, 0, 0, 'GILGATE1A healer');
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 9195581) AS gate_template_must_be_1,
       (SELECT COUNT(*) FROM `gameobject` WHERE `map` = 12654 AND `Comment` = 'GILGATE1A gate') AS gate_must_be_1,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILGATE1A healer') AS new_healers_must_be_7,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `id1` = 6491) AS all_healers_must_be_14;
SELECT ROUND(`position_x`, 2) AS gate_x_must_be_minus_1783_64, ROUND(`position_y`, 2) AS gate_y_must_be_1330_22 FROM `gameobject` WHERE `map` = 12654 AND `Comment` = 'GILGATE1A gate';
