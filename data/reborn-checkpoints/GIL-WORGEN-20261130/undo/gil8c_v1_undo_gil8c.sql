-- 撤销 GIL8C (停服执行，acore_world)
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
UPDATE `gameobject_template` SET `Data3` = 0 WHERE `entry` = 9210082;
UPDATE `gameobject` SET `position_z` = 159.083 WHERE `map` = 12654 AND `id` = 9210082 AND `Comment` = 'GIL8A 9210082';
UPDATE `creature` SET `position_z` = `position_z` + 79 WHERE `map` = 12654 AND `Comment` = 'GIL8A 42141' AND `position_z` < 150;
UPDATE `creature_template_addon` SET `visibilityDistanceType` = 3 WHERE `entry` = 42141;
SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
(@o + 1, 9210082, 12654, 1, 1, -1578.320, 3133.310, 125.987, 5.5991, 0.00000, 0.00000, 0.33540, -0.94208, 120, 255, 1, 'GIL8A 9210082');
