-- GILCANNON1B 安装前检查(只读，acore_world)。应为 1、1。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 9196400 AND `VehicleId` IN (139, 976)) AS cannon_from_1a_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 14218) AS quest_must_be_1;
