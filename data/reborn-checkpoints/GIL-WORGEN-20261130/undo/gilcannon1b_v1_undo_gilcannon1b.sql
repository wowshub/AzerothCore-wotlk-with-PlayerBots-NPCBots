-- 撤销 GILCANNON1B：回到 GILCANNON1A(上下 25 度，80 只)。
SET NAMES utf8mb4;
UPDATE `creature_template` SET `VehicleId` = 139 WHERE `entry` = 9196400;
UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = 80, `LogDescription` = '点击广场上的叛军火炮坐上去开炮(技能栏第1个)，消灭80只血牙猎手。也可以亲自动手。' WHERE `ID` = 14218;
UPDATE `quest_template_locale` SET `Objectives` = '点击广场上的叛军火炮坐上去开炮(技能栏第1个)，消灭80只血牙猎手。也可以亲自动手。' WHERE `ID` = 14218 AND `locale` = 'zhCN';
