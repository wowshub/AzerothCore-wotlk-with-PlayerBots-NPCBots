-- GILCANNON1A 安装前检查(只读，acore_world)。应为 1、0、1。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 14218 AND `RequiredNpcOrGo1` = 35229) AS quest_from_gil4a_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 9196400 AND `name` <> 'Rebel Cannon 叛军火炮') AS foreign_creature_must_be_0,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 35229) AS stalker_must_be_1;
