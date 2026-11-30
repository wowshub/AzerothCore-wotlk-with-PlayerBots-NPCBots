-- GILCANNON1D 安装前检查(只读，acore_world)。应为 1。
SET NAMES utf8mb4;
SELECT COUNT(*) AS cannon_installed_must_be_1 FROM `creature_template` WHERE `entry` = 9196400;
