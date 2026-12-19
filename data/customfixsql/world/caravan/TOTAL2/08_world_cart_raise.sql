-- 统一包V9: the cart's wheels sank into the ground: raise the whole cart by 0.3 (route points + spawn point)
UPDATE `waypoint_data` SET `position_z` = `position_z` + 0.3 WHERE `id` = 900600000;
UPDATE `creature` SET `position_z` = `position_z` + 0.3 WHERE `guid` = 9006000 AND `id1` = 50476;
SELECT COUNT(*) AS points, MIN(`position_z`) AS minz, MAX(`position_z`) AS maxz FROM `waypoint_data` WHERE `id` = 900600000;
