-- GILCANNON1B V1 (Claude) - 火炮换用可抬高仰角的载具设定，《血与灰烬》改为 25 只。前提：GILCANNON1A 已装。停 worldserver，在 acore_world 执行，再启动。可重复执行。
-- 必须先放好服务端 Data/dbc 的新 Vehicle.dbc，否则服务器认不出载具 976。
SET NAMES utf8mb4;
UPDATE `creature_template` SET `VehicleId` = 976 WHERE `entry` = 9196400;
UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = 25, `LogDescription` = '点击广场上的叛军火炮坐上去开炮(技能栏第1个，抬高炮口可打更远)，消灭25只血牙猎手。也可以亲自动手。' WHERE `ID` = 14218;
UPDATE `quest_template_locale` SET `Objectives` = '点击广场上的叛军火炮坐上去开炮(技能栏第1个，抬高炮口可打更远)，消灭25只血牙猎手。也可以亲自动手。' WHERE `ID` = 14218 AND `locale` = 'zhCN';
SELECT (SELECT `VehicleId` FROM `creature_template` WHERE `entry` = 9196400) AS vehicle_must_be_976,
       (SELECT `RequiredNpcOrGoCount1` FROM `quest_template` WHERE `ID` = 14218) AS kills_must_be_25;
