-- WFORGE1C: 两个世界锻造点按用户实测位置挪动(官方位置在CoA改过的北郡里,我们的世界对不上)
UPDATE `gameobject` SET `position_x`=-8739.76, `position_y`=-284.27, `position_z`=80.95, `orientation`=0.79 WHERE `guid`=6940503 AND `id`=9301107;
UPDATE `gameobject` SET `position_x`=-9123.01, `position_y`=-222.17, `position_z`=74.52, `orientation`=0.17 WHERE `guid`=6940063 AND `id`=9301103;
SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `orientation` FROM `gameobject` WHERE `guid` IN (6940503, 6940063);
