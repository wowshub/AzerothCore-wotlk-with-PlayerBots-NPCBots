-- 撤销 GILCANNON1A：停 worldserver，在 acore_world 执行。回到 GIL4A 的点击式火炮和 20 只。另需把 GIL4A 包里的 RebornGilneasDusk.lua 覆盖回 lua_scripts。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` LIKE 'GILCANNON1A %';
DELETE FROM `creature_template` WHERE `entry` = 9196400;
DELETE FROM `creature_template_model` WHERE `CreatureID` = 9196400;
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 9196400;
DELETE FROM `creature_template_spell` WHERE `CreatureID` = 9196400;
DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` = 9196400;
DELETE FROM `creature_template_locale` WHERE `entry` = 9196400 AND `locale` = 'zhCN';
DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 18 AND `SourceGroup` = 9196400;
UPDATE `creature` SET `spawntimesecs` = 30 WHERE `map` = 12654 AND `id1` = 35229 AND `Comment` = 'GIL4A 35229';
UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = 20, `LogDescription` = '使用广场上的叛军火炮(也可亲自动手)消灭20只血牙猎手。' WHERE `ID` = 14218;
UPDATE `quest_template_locale` SET `Objectives` = '使用广场上的叛军火炮(也可亲自动手)消灭20只血牙猎手。' WHERE `ID` = 14218 AND `locale` = 'zhCN';
DELETE FROM `gameobject_template` WHERE `entry` = 9196400;
INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES
(9196400, 10, 245, 'Rebel Cannon 叛军火炮(点击开炮)', 'Cast', '', 1, 0, 14218, 0, 3000, 0, 0, 0, 0, 0);
DELETE FROM `gameobject` WHERE `map` = 12654 AND `id` = 9196400;
SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
(@o + 2, 9196400, 12654, 1, 1, -1518.080, 1589.228, 24.121, 0.9168, 0.00000, 0.00000, 0.44253, 0.89675, 60, 255, 1, 'GIL4A 9196400'),
(@o + 3, 9196400, 12654, 1, 1, -1514.514, 1580.619, 25.276, 5.9268, 0.00000, 0.00000, 0.17723, -0.98417, 60, 255, 1, 'GIL4A 9196400'),
(@o + 4, 9196400, 12654, 1, 1, -1525.472, 1594.900, 24.622, 1.4891, 0.00000, 0.00000, 0.67765, 0.73538, 60, 255, 1, 'GIL4A 9196400');
