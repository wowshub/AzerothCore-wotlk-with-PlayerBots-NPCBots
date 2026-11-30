-- 撤销 GILCANNON1D：换回上一版的炮。另把撤销目录里的 Lua 覆盖回去。
SET NAMES utf8mb4;
UPDATE `creature_template` SET `VehicleId` = 976 WHERE `entry` = 9196400;
UPDATE `creature_template_model` SET `CreatureDisplayID` = 25723 WHERE `CreatureID` = 9196400;
UPDATE `creature_template_spell` SET `Spell` = 52435 WHERE `CreatureID` = 9196400 AND `Index` = 0;
