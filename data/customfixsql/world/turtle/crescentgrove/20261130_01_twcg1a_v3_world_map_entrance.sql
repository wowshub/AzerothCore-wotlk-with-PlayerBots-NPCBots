-- TWCG1A V3 (2026-11-30, Claude) - candidate. Complete SQL for Crescent Grove, entrance inside Turtle's cave. Replaces V1/V2 SQL.
-- Stop worldserver, run on the WORLD database, start again. Safe to run twice.
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
SELECT COUNT(*) AS graveyard_1427_must_be_1 FROM `game_graveyard` WHERE `ID` = 1427;
DELETE FROM `instance_template` WHERE `map` = 802;
INSERT INTO `instance_template` (`map`, `parent`, `script`, `allowMount`) VALUES (802, 1, '', 0);
DELETE FROM `graveyard_zone` WHERE `GhostZone` = 16110;
INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES (1427, 16110, 0, 'TWCG1A ghosts leave Crescent Grove (Ashenvale, Nightsong)');
DELETE FROM `game_tele` WHERE `name` IN ('CrescentGrove', 'CrescentGroveGate');
SELECT COALESCE(MAX(`id`), 0) INTO @t FROM `game_tele`;
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES
(@t + 1, 579.13, 90.7, 276.8, 3.4, 802, 'CrescentGrove'),
(@t + 2, 1722.0, -1272.6, 161.6, 3.14, 1, 'CrescentGroveGate');
DELETE FROM `areatrigger` WHERE `entry` IN (9402, 9403);
INSERT INTO `areatrigger` (`entry`, `map`, `x`, `y`, `z`, `radius`, `length`, `width`, `height`, `orientation`) VALUES
(9402, 1, 1689.78, -1272.15, 161.678, 3.5, 0, 0, 0, 0),
(9403, 802, 585.62, 96.658, 275.854, 3, 0, 0, 0, 0);
DELETE FROM `areatrigger_teleport` WHERE `ID` IN (9402, 9403);
INSERT INTO `areatrigger_teleport` (`ID`, `Name`, `target_map`, `target_position_x`, `target_position_y`, `target_position_z`, `target_orientation`) VALUES
(9402, 'Crescent Grove entrance (TWCG1A)', 802, 579.13, 90.7, 276.8, 3.4),
(9403, 'Crescent Grove exit (TWCG1A)', 1, 1722.0, -1272.6, 161.6, 5.8);
DELETE FROM `gameobject` WHERE `Comment` LIKE 'TWCG1A portal%';
DELETE FROM `gameobject_template` WHERE `entry` IN (9128610, 9128611);
INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `size`) VALUES
(9128610, 5, 672, '新月林地 Crescent Grove', 1.0),
(9128611, 5, 672, '离开新月林地 Leave Crescent Grove', 1.0);
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `gameobject` WHERE `guid` < @spawn_limit;
SELECT IF(@g + 2 + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room, do not continue') AS guid_check, @g AS gameobject_max;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
(@g + 1, 9128610, 1, 1, 1, 1689.78, -1272.15, 161.678, 2.96471, 0, 0, 0.996092, 0.088326, 120, 255, 1, 'TWCG1A portal entrance'),
(@g + 2, 9128611, 802, 1, 1, 585.62, 96.658, 275.9, 3.9, 0, 0, 0.928960, -0.370180, 120, 255, 1, 'TWCG1A portal exit');
SELECT (SELECT COUNT(*) FROM `instance_template` WHERE `map` = 802) AS instance_must_be_1,
       (SELECT COUNT(*) FROM `graveyard_zone` WHERE `GhostZone` = 16110) AS graveyard_link_must_be_1,
       (SELECT COUNT(*) FROM `areatrigger` WHERE `entry` IN (9402, 9403)) AS triggers_must_be_2,
       (SELECT COUNT(*) FROM `areatrigger_teleport` WHERE `ID` IN (9402, 9403)) AS teleports_must_be_2,
       (SELECT COUNT(*) FROM `gameobject` WHERE `Comment` LIKE 'TWCG1A portal%') AS portals_must_be_2;
