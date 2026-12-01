-- FADE1A V1 (2026-12-01, Claude) - candidate. Fading Island (map 907): graveyards, spirit healers, teleport names.
-- Stop worldserver, run on the WORLD database, start again. Safe to run twice.
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
SELECT IF(COUNT(*) = 0, 'graveyard ids OK', 'ABORT: ids used by another map, do not continue') AS graveyard_id_check FROM `game_graveyard` WHERE `ID` IN (190700, 190701, 190702, 190703, 190704, 190705) AND `Map` <> 907;
DELETE FROM `game_graveyard` WHERE `ID` IN (190700, 190701, 190702, 190703, 190704, 190705);
INSERT INTO `game_graveyard` (`ID`, `Map`, `x`, `y`, `z`, `Comment`) VALUES
(190700, 907, 1202.54, -3616.31, -6.34, '消逝群岛 霉运港'),
(190701, 907, 2221.98, -4072.67, 244.13, '消逝群岛 恩惠镇'),
(190702, 907, 1466.14, -4064.35, 247.03, '消逝群岛 暮谷森林'),
(190703, 907, 856.26, -5023.97, 322.66, '消逝群岛 艾尔霍尔德'),
(190704, 907, 293.27, -4924.73, -7.47, '消逝群岛 朝圣者湾'),
(190705, 907, 3088.63, -4597.26, 49.71, '消逝群岛 旧萨尔提连');
DELETE FROM `graveyard_zone` WHERE `GhostZone` = 16202;
INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES
(190700, 16202, 0, 'FADE1A Hardluck'),
(190701, 16202, 0, 'FADE1A FavorTown'),
(190702, 16202, 0, 'FADE1A DuskglenForest'),
(190703, 16202, 0, 'FADE1A Eyirhold'),
(190704, 16202, 0, 'FADE1A PilgrimsCove'),
(190705, 16202, 0, 'FADE1A OldSalthillyen');
DELETE FROM `creature` WHERE `id1` = 6491 AND `map` = 907;
SELECT COALESCE(MAX(`guid`), 0) INTO @c FROM `creature` WHERE `guid` < @spawn_limit;
SELECT IF(@c + 6 + 10000 < @spawn_limit, 'creature guid base OK', 'ABORT: no guid room, do not continue') AS creature_guid_check, @c AS creature_max;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `curhealth`, `curmana`, `MovementType`) VALUES
(@c + 1, 6491, 907, 1, 1, 0, 1205.54, -3616.31, -6.53, 3.3769, 120, 0, 1, 0, 0),
(@c + 2, 6491, 907, 1, 1, 0, 2224.98, -4072.67, 243.53, 3.1337, 120, 0, 1, 0, 0),
(@c + 3, 6491, 907, 1, 1, 0, 1469.14, -4064.35, 246.59, 3.2853, 120, 0, 1, 0, 0),
(@c + 4, 6491, 907, 1, 1, 0, 859.26, -5023.97, 322.28, 0.4802, 120, 0, 1, 0, 0),
(@c + 5, 6491, 907, 1, 1, 0, 296.27, -4924.73, -7.77, 3.4754, 120, 0, 1, 0, 0),
(@c + 6, 6491, 907, 1, 1, 0, 3091.63, -4597.26, 48.74, 6.0216, 120, 0, 1, 0, 0);
DELETE FROM `game_tele` WHERE `name` IN ('FadingIsland', 'FadingConcord', 'FadingFastfuse', 'FadingFavorTown', 'FadingDuskglen', 'FadingBurrow', 'FadingEyirhold', 'FadingPilgrims', 'FadingSalthillyen', 'FadingPeak');
SELECT COALESCE(MAX(`id`), 0) INTO @t FROM `game_tele`;
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES
(@t + 1, 1202.54, -3616.31, -6.34, 3.3769, 907, 'FadingIsland'),
(@t + 2, 933.37, -3416, 1.3, 2.4401, 907, 'FadingConcord'),
(@t + 3, 1385.19, -3228.06, 207.96, 0.099, 907, 'FadingFastfuse'),
(@t + 4, 2221.98, -4072.67, 244.13, 3.1337, 907, 'FadingFavorTown'),
(@t + 5, 1466.14, -4064.35, 247.03, 3.2853, 907, 'FadingDuskglen'),
(@t + 6, 1484.07, -4313.91, 217.48, 2.7471, 907, 'FadingBurrow'),
(@t + 7, 856.26, -5023.97, 322.66, 0.4802, 907, 'FadingEyirhold'),
(@t + 8, 293.27, -4924.73, -7.47, 3.4754, 907, 'FadingPilgrims'),
(@t + 9, 3088.63, -4597.26, 49.71, 6.0216, 907, 'FadingSalthillyen'),
(@t + 10, 2597.25, -3105.78, 946.05, 1.6098, 907, 'FadingPeak');
SELECT (SELECT COUNT(*) FROM `game_graveyard` WHERE `Map` = 907) AS graveyards_must_be_6,
       (SELECT COUNT(*) FROM `graveyard_zone` WHERE `GhostZone` = 16202) AS links_must_be_6,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 907 AND `id1` = 6491) AS healers_must_be_6,
       (SELECT COUNT(*) FROM `game_tele` WHERE `map` = 907 AND `name` LIKE 'Fading%') AS teleports_must_be_10;
