-- ZEPHQ2A V2：鳞粉原来用纯粒子模型(看不见也点不到)，换成小布袋；高度按服务端地形校正。可重复执行。
UPDATE `gameobject_template` SET `displayId` = 6895 WHERE `entry` = 578959;
UPDATE `gameobject` SET `position_z` = 641.525 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 1913.177) < 0.01 AND ABS(`position_y` - 1506.807) < 0.01;
UPDATE `gameobject` SET `position_z` = 647.122 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 1933.096) < 0.01 AND ABS(`position_y` - 1385.376) < 0.01;
UPDATE `gameobject` SET `position_z` = 650.536 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 1881.240) < 0.01 AND ABS(`position_y` - 1352.035) < 0.01;
UPDATE `gameobject` SET `position_z` = 649.472 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 1911.098) < 0.01 AND ABS(`position_y` - 1344.140) < 0.01;
UPDATE `gameobject` SET `position_z` = 652.369 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 1896.326) < 0.01 AND ABS(`position_y` - 1331.054) < 0.01;
UPDATE `gameobject` SET `position_z` = 645.669 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2020.220) < 0.01 AND ABS(`position_y` - 1513.392) < 0.01;
UPDATE `gameobject` SET `position_z` = 645.220 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2020.875) < 0.01 AND ABS(`position_y` - 1517.765) < 0.01;
UPDATE `gameobject` SET `position_z` = 641.487 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2002.081) < 0.01 AND ABS(`position_y` - 1430.878) < 0.01;
UPDATE `gameobject` SET `position_z` = 649.155 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2049.177) < 0.01 AND ABS(`position_y` - 1550.209) < 0.01;
UPDATE `gameobject` SET `position_z` = 651.670 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2080.286) < 0.01 AND ABS(`position_y` - 1434.337) < 0.01;
UPDATE `gameobject` SET `position_z` = 645.922 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2018.445) < 0.01 AND ABS(`position_y` - 1558.121) < 0.01;
UPDATE `gameobject` SET `position_z` = 648.920 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2140.584) < 0.01 AND ABS(`position_y` - 1365.602) < 0.01;
UPDATE `gameobject` SET `position_z` = 668.430 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2208.135) < 0.01 AND ABS(`position_y` - 1485.006) < 0.01;
UPDATE `gameobject` SET `position_z` = 672.830 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2159.381) < 0.01 AND ABS(`position_y` - 1518.664) < 0.01;
UPDATE `gameobject` SET `position_z` = 641.139 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 1987.944) < 0.01 AND ABS(`position_y` - 1435.728) < 0.01;
UPDATE `gameobject` SET `position_z` = 648.738 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2036.370) < 0.01 AND ABS(`position_y` - 1550.110) < 0.01;
UPDATE `gameobject` SET `position_z` = 651.255 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2078.880) < 0.01 AND ABS(`position_y` - 1429.100) < 0.01;
UPDATE `gameobject` SET `position_z` = 655.161 WHERE `map` = 12991 AND `id` = 578959 AND ABS(`position_x` - 2087.950) < 0.01 AND ABS(`position_y` - 1479.150) < 0.01;
-- 应为 6895、22
SELECT (SELECT `displayId` FROM `gameobject_template` WHERE `entry` = 578959) AS display_must_be_6895, (SELECT COUNT(*) FROM `gameobject` WHERE `map` = 12991 AND `id` = 578959) AS piles_at_least_22;
