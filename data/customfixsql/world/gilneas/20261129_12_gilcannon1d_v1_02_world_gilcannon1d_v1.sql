-- GILCANNON1D V1 (Claude) - 叛军火炮换成冬拥湖城防炮(原版载具 244、技能 51421、外观 27101)。前提：GILCANNON1A 到 1C 已装。
-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。重装更早的火炮 SQL 后需要再执行本文件。
SET NAMES utf8mb4;
UPDATE `creature_template` SET `VehicleId` = 244 WHERE `entry` = 9196400;
UPDATE `creature_template_model` SET `CreatureDisplayID` = 27101 WHERE `CreatureID` = 9196400;
UPDATE `creature_template_spell` SET `Spell` = 51421 WHERE `CreatureID` = 9196400 AND `Index` = 0;
SELECT (SELECT `VehicleId` FROM `creature_template` WHERE `entry` = 9196400) AS vehicle_must_be_244,
       (SELECT `Spell` FROM `creature_template_spell` WHERE `CreatureID` = 9196400 AND `Index` = 0) AS shot_must_be_51421,
       (SELECT `CreatureDisplayID` FROM `creature_template_model` WHERE `CreatureID` = 9196400) AS look_must_be_27101;
