-- GILCANNON1C 安装前查看(只读，acore_world)。把这一行结果发给我：它能看出上一包的 SQL 有没有执行。
-- 上一包已执行时应为 976、25、0。
SET NAMES utf8mb4;
SELECT (SELECT `VehicleId` FROM `creature_template` WHERE `entry` = 9196400) AS cannon_vehicle,
       (SELECT `RequiredNpcOrGoCount1` FROM `quest_template` WHERE `ID` = 14218) AS kills_needed,
       (SELECT `KillCredit1` FROM `creature_template` WHERE `entry` = 35627) AS frenzied_credit;
