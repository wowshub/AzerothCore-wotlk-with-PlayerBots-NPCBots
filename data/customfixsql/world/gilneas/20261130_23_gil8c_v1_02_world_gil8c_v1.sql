-- GIL8C V1 (Claude) - 《最后决战》的部落炮艇：降低到离海面约 80 码、200 码内可见，去掉另一艘没有兽人的装饰炮艇。
-- 前提：GIL8A V1 已装。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
UPDATE `gameobject_template` SET `Data3` = 1 WHERE `entry` = 9210082;
DELETE FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082 AND `position_x` < -1500;
UPDATE `gameobject` SET `position_z` = 80.083 WHERE `map` = 12654 AND `id` = 9210082 AND `Comment` = 'GIL8A 9210082';
UPDATE `creature` SET `position_z` = `position_z` - 79 WHERE `map` = 12654 AND `Comment` = 'GIL8A 42141' AND `position_z` > 150;
UPDATE `creature_template_addon` SET `visibilityDistanceType` = 4 WHERE `entry` = 42141;
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 9210082 AND `Data3` = 1) AS ship_large_must_be_1,
       (SELECT COUNT(*) FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082 AND `position_z` < 100) AS ships_must_be_1,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL8A 42141' AND `position_z` < 150) AS grunts_must_be_12;
