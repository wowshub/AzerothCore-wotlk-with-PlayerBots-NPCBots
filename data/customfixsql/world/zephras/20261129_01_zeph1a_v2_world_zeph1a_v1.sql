-- ZEPH1A V1 (Claude) - 新地图 12991(无限服泽风岛)：复活点、灵魂医者、传送名。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
-- 执行前：第一个应为 1；第二个应为 0(不为 0 表示编号被别人占用，停下告诉我)
SELECT COUNT(*) AS healer_template_must_be_1 FROM `creature_template` WHERE `entry` = 6491;
SELECT COUNT(*) AS foreign_graveyards_must_be_0 FROM `game_graveyard` WHERE `ID` BETWEEN 127100 AND 127103 AND `Comment` NOT LIKE '%(ZEPH1A)';
DELETE FROM `creature` WHERE `map` = 12991 AND `Comment` = 'ZEPH1A healer';
DELETE FROM `graveyard_zone` WHERE `ID` BETWEEN 127100 AND 127103;
DELETE FROM `game_graveyard` WHERE `ID` BETWEEN 127100 AND 127103 AND `Map` = 12991;
INSERT INTO `game_graveyard` (`ID`, `Map`, `x`, `y`, `z`, `Comment`) VALUES
(127100, 12991, 4122.50, 1939.00, 974.60, '泽风岛·出生村 (ZEPH1A)'),
(127101, 12991, 2598.80, 1982.40, 781.10, '泽风岛·北岛西路 (ZEPH1A)'),
(127102, 12991, 3284.60, 1150.80, 759.40, '泽风岛·中部 (ZEPH1A)'),
(127103, 12991, 2419.80, 1167.70, 677.50, '泽风岛·南部 (ZEPH1A)');
INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES
(127100, 56593, 0, '泽风岛·出生村 (ZEPH1A)'),
(127101, 56593, 0, '泽风岛·北岛西路 (ZEPH1A)'),
(127102, 56593, 0, '泽风岛·中部 (ZEPH1A)'),
(127103, 56593, 0, '泽风岛·南部 (ZEPH1A)');
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
SELECT IF(@g + 4 + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room, do not continue') AS guid_check, @g AS creature_max;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 6491, 12991, 1, 1, 0, 2428.53, 1172.15, 679.59, 3.7252, 30, 0, 0, 'ZEPH1A healer'),
(@g + 2, 6491, 12991, 1, 1, 0, 2589.68, 1993.67, 781.89, 5.2964, 30, 0, 0, 'ZEPH1A healer'),
(@g + 3, 6491, 12991, 1, 1, 0, 3290.41, 1150.97, 761.64, 3.0096, 30, 0, 0, 'ZEPH1A healer'),
(@g + 4, 6491, 12991, 1, 1, 0, 4128.89, 1947.80, 975.48, 3.7252, 30, 0, 0, 'ZEPH1A healer');
DELETE FROM `game_tele` WHERE `name` IN ('ZephrasIsle', 'ZephrasSouth');
SELECT COALESCE(MAX(`id`), 0) + 1 INTO @t FROM `game_tele`;
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES (@t, 4098.12, 1849.69, 975.55, 2.5270, 12991, 'ZephrasIsle');
SELECT COALESCE(MAX(`id`), 0) + 1 INTO @t FROM `game_tele`;
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES (@t, 2264.00, 771.38, 678.00, 0.0000, 12991, 'ZephrasSouth');
SELECT (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` BETWEEN 127100 AND 127103 AND `Map` = 12991) AS graveyards_must_be_4,
       (SELECT COUNT(*) FROM `graveyard_zone` WHERE `ID` BETWEEN 127100 AND 127103) AS zone_links_must_be_4,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12991 AND `Comment` = 'ZEPH1A healer') AS healers_must_be_4,
       (SELECT COUNT(*) FROM `game_tele` WHERE `name` IN ('ZephrasIsle', 'ZephrasSouth')) AS tele_must_be_2;
