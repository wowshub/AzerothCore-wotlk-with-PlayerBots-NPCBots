-- GIL1A V1 (Claude) - 新地图 12654(正式服吉尔尼斯)：复活点、灵魂医者、传送名。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
-- 执行前：第一个应为 1；第二个应为 0(不为 0 表示编号被别人占用，停下告诉我)
SELECT COUNT(*) AS healer_template_must_be_1 FROM `creature_template` WHERE `entry` = 6491;
SELECT COUNT(*) AS foreign_graveyards_must_be_0 FROM `game_graveyard` WHERE `ID` BETWEEN 127000 AND 127012 AND `Comment` NOT LIKE '%(GIL1A)';
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL1A healer';
DELETE FROM `graveyard_zone` WHERE `ID` BETWEEN 127000 AND 127012;
DELETE FROM `game_graveyard` WHERE `ID` BETWEEN 127000 AND 127012 AND `Map` = 12654;
INSERT INTO `game_graveyard` (`ID`, `Map`, `x`, `y`, `z`, `Comment`) VALUES
(127000, 12654, -1389.89, 1370.14, 35.99, '吉尔尼斯城·商人区 (GIL1A)'),
(127001, 12654, -1763.56, 1410.76, 20.89, '吉尔尼斯城·军事区 (GIL1A)'),
(127002, 12654, -1765.41, 1658.10, 21.33, '吉尔尼斯城·格雷迈恩广场 (GIL1A)'),
(127003, 12654, -1561.54, 1596.16, 28.10, '吉尔尼斯城·教堂区 (GIL1A)'),
(127004, 12654, -1340.08, 1207.69, 35.64, '城南 (GIL1A)'),
(127005, 12654, -1705.61, 1854.21, 14.81, '埃德里奇的安息地 (GIL1A)'),
(127006, 12654, -1395.45, 2112.26, 12.32, '覆舟海湾 (GIL1A)'),
(127007, 12654, -1951.29, 967.66, 77.01, '风暴海崖 (GIL1A)'),
(127008, 12654, -2161.65, 1672.23, -38.09, '黑瘴林 (GIL1A)'),
(127009, 12654, -2497.00, 1468.09, 16.81, '风谷村 (GIL1A)'),
(127010, 12654, -2227.07, 1844.37, 13.86, '马车事故现场 (GIL1A)'),
(127011, 12654, -1891.67, 2322.45, 39.56, '暮湾镇 (GIL1A)'),
(127012, 12654, -1917.62, 2571.77, 1.39, '农场 (GIL1A)');
INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES
(127000, 34714, 0, '吉尔尼斯城·商人区 (GIL1A)'),
(127000, 34755, 0, '吉尔尼斯城·商人区 (GIL1A)'),
(127001, 34714, 0, '吉尔尼斯城·军事区 (GIL1A)'),
(127001, 34755, 0, '吉尔尼斯城·军事区 (GIL1A)'),
(127002, 34714, 0, '吉尔尼斯城·格雷迈恩广场 (GIL1A)'),
(127002, 34755, 0, '吉尔尼斯城·格雷迈恩广场 (GIL1A)'),
(127003, 34714, 0, '吉尔尼斯城·教堂区 (GIL1A)'),
(127003, 34755, 0, '吉尔尼斯城·教堂区 (GIL1A)'),
(127004, 34714, 0, '城南 (GIL1A)'),
(127005, 34714, 0, '埃德里奇的安息地 (GIL1A)'),
(127006, 34714, 0, '覆舟海湾 (GIL1A)'),
(127007, 34714, 0, '风暴海崖 (GIL1A)'),
(127008, 34714, 0, '黑瘴林 (GIL1A)'),
(127009, 34714, 0, '风谷村 (GIL1A)'),
(127010, 34714, 0, '马车事故现场 (GIL1A)'),
(127011, 34714, 0, '暮湾镇 (GIL1A)'),
(127012, 34714, 0, '农场 (GIL1A)');
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
SELECT IF(@g + 7 + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room, do not continue') AS guid_check, @g AS creature_max;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 6491, 12654, 1, 1, 0, -1739.92, 1667.26, 20.48, 4.7430, 30, 0, 0, 'GIL1A healer'),
(@g + 2, 6491, 12654, 1, 1, 0, -1895.08, 2338.22, 39.17, 5.1161, 30, 0, 0, 'GIL1A healer'),
(@g + 3, 6491, 12654, 1, 1, 0, -1920.88, 2585.13, 2.04, 1.8613, 30, 0, 0, 'GIL1A healer'),
(@g + 4, 6491, 12654, 1, 1, 0, -1384.29, 2117.24, 12.38, 3.5696, 30, 0, 0, 'GIL1A healer'),
(@g + 5, 6491, 12654, 1, 1, 0, -1913.00, 2576.00, 1.49, 0.0000, 30, 0, 0, 'GIL1A healer'),
(@g + 6, 6491, 12654, 1, 1, 0, -2154.17, 1672.46, -38.03, 5.0543, 30, 0, 0, 'GIL1A healer'),
(@g + 7, 6491, 12654, 1, 1, 0, -1950.75, 967.87, 76.93, 0.9848, 30, 0, 0, 'GIL1A healer');
DELETE FROM `game_tele` WHERE `name` = 'RetailGilneas';
SELECT COALESCE(MAX(`id`), 0) + 1 INTO @t FROM `game_tele`;
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES (@t, -1451.53, 1403.35, 35.56, 0.33, 12654, 'RetailGilneas');
SELECT (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` BETWEEN 127000 AND 127012 AND `Map` = 12654) AS graveyards_must_be_13,
       (SELECT COUNT(*) FROM `graveyard_zone` WHERE `ID` BETWEEN 127000 AND 127012) AS zone_links_must_be_17,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL1A healer') AS healers_must_be_7,
       (SELECT COUNT(*) FROM `game_tele` WHERE `name` = 'RetailGilneas') AS tele_must_be_1;
