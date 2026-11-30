-- GILCANNON1C V1 (Claude) - 打死狂暴猎手也计入《血与灰烬》；同时补一次上一包的三条设置(可炮口抬高、25 只)。
-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。前提：GILCANNON1B 的客户端和服务端文件已放好。
SET NAMES utf8mb4;
UPDATE `creature_template` SET `KillCredit1` = 35229 WHERE `entry` = 35627;
UPDATE `creature_template` SET `VehicleId` = 976 WHERE `entry` = 9196400;
UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = 25, `LogDescription` = '点击广场上的叛军火炮坐上去开炮(技能栏第1个，抬高炮口可打更远)，消灭25只血牙猎手。也可以亲自动手。' WHERE `ID` = 14218;
UPDATE `quest_template_locale` SET `Objectives` = '点击广场上的叛军火炮坐上去开炮(技能栏第1个，抬高炮口可打更远)，消灭25只血牙猎手。也可以亲自动手。' WHERE `ID` = 14218 AND `locale` = 'zhCN';
SELECT (SELECT `VehicleId` FROM `creature_template` WHERE `entry` = 9196400) AS vehicle_must_be_976,
       (SELECT `RequiredNpcOrGoCount1` FROM `quest_template` WHERE `ID` = 14218) AS kills_must_be_25,
       (SELECT `KillCredit1` FROM `creature_template` WHERE `entry` = 35627) AS frenzied_credit_must_be_35229;
