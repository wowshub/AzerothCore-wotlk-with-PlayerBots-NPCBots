-- BOAT2A V1 (world database). Needs BOAT1A SQL first. Safe to run again.
DELETE FROM `creature_template` WHERE `entry` IN (9190002, 9190003, 9190004, 9190005, 9190006, 9190007, 9190008);
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190001;
UPDATE `tmp_boat` SET `entry` = 9190002, `name` = 'Stormwind Rowboat', `VehicleId` = 9601, `speed_run` = 1.7;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190001;
UPDATE `tmp_boat` SET `entry` = 9190003, `name` = 'Silvermoon Rowboat', `VehicleId` = 9602, `speed_run` = 1.7;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190001;
UPDATE `tmp_boat` SET `entry` = 9190004, `name` = 'Darnassian Skiff', `VehicleId` = 9603, `speed_run` = 1.7;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190001;
UPDATE `tmp_boat` SET `entry` = 9190005, `name` = 'Vrykul Raider', `VehicleId` = 9600, `speed_run` = 2.2;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190001;
UPDATE `tmp_boat` SET `entry` = 9190006, `name` = 'Tauren Canoe', `VehicleId` = 9606, `speed_run` = 2.0;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190001;
UPDATE `tmp_boat` SET `entry` = 9190007, `name` = 'Alliance Warship', `VehicleId` = 9607, `speed_run` = 3.0;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190001;
UPDATE `tmp_boat` SET `entry` = 9190008, `name` = 'Horde Warship', `VehicleId` = 9608, `speed_run` = 3.0;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;

DELETE FROM `creature_template_model` WHERE `CreatureID` IN (9190001, 9190002, 9190003, 9190004, 9190005, 9190006, 9190007, 9190008);
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`, `VerifiedBuild`) VALUES
(9190001, 0, 23278, 1, 1, 0),
(9190002, 0, 30846, 1, 1, 0),
(9190003, 0, 30852, 1, 1, 0),
(9190004, 0, 30874, 1, 1, 0),
(9190005, 0, 24946, 1, 1, 0),
(9190006, 0, 21602, 1, 1, 0),
(9190007, 0, 29766, 1, 1, 0),
(9190008, 0, 29771, 1, 1, 0);

DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` IN (9190001, 9190002, 9190003, 9190004, 9190005, 9190006, 9190007, 9190008);
INSERT INTO `npc_spellclick_spells` (`npc_entry`, `spell_id`, `cast_flags`, `user_type`) VALUES
(9190001, 46598, 1, 0),
(9190002, 46598, 1, 0),
(9190003, 46598, 1, 0),
(9190004, 46598, 1, 0),
(9190005, 46598, 1, 0),
(9190006, 46598, 1, 0),
(9190007, 46598, 1, 0),
(9190008, 46598, 1, 0);

DELETE FROM `creature_template_locale` WHERE `entry` IN (9190001, 9190002, 9190003, 9190004, 9190005, 9190006, 9190007, 9190008, 9190020) AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`, `VerifiedBuild`) VALUES
(9190001, 'zhCN', '维库长船', '', 0),
(9190002, 'zhCN', '暴风城小艇', '', 0),
(9190003, 'zhCN', '银月城小艇', '', 0),
(9190004, 'zhCN', '达纳苏斯轻舟', '', 0),
(9190005, 'zhCN', '维库突袭船', '', 0),
(9190006, 'zhCN', '牛头人独木舟', '', 0),
(9190007, 'zhCN', '联盟战船', '', 0),
(9190008, 'zhCN', '部落战船', '', 0),
(9190020, 'zhCN', '造船师', '船只买卖', 0);

-- Shipwright (looks like the Stormwind dockmaster).
DELETE FROM `creature_template` WHERE `entry` = 9190020;
DROP TEMPORARY TABLE IF EXISTS `tmp_wright`;
CREATE TEMPORARY TABLE `tmp_wright` AS SELECT * FROM `creature_template` WHERE `entry` = 26548;
UPDATE `tmp_wright` SET `entry` = 9190020, `name` = 'Shipwright', `subname` = 'Boats', `gossip_menu_id` = 0,
    `npcflag` = 1, `faction` = 35, `AIName` = '', `ScriptName` = 'npc_reborn_shipwright';
INSERT INTO `creature_template` SELECT * FROM `tmp_wright`;
DROP TEMPORARY TABLE `tmp_wright`;
DELETE FROM `creature_template_model` WHERE `CreatureID` = 9190020;
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`, `VerifiedBuild`)
SELECT 9190020, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`, 0 FROM `creature_template_model` WHERE `CreatureID` = 26548;

DELETE FROM `npc_text` WHERE `ID` = 9190020;
INSERT INTO `npc_text` (`ID`, `text0_0`, `text0_1`, `Probability0`) VALUES
(9190020, 'Pick a hull. Then face deep water and type .boat.', 'Pick a hull. Then face deep water and type .boat.', 1);
DELETE FROM `npc_text_locale` WHERE `ID` = 9190020 AND `Locale` = 'zhCN';
INSERT INTO `npc_text_locale` (`ID`, `Locale`, `Text0_0`, `Text0_1`) VALUES
(9190020, 'zhCN', '挑一艘船吧。然后到水边，面向水面，输入 .boat。', '挑一艘船吧。然后到水边，面向水面，输入 .boat。');

DELETE FROM `creature` WHERE `guid` IN (9190020, 9190021, 9190022) AND `id1` = 9190020;
INSERT INTO `creature` (`guid`, `id1`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `curhealth`) VALUES
(9190020, 9190020, 0, -8300.66, 1403.47, 5.31, 5.36, 300, 1),
(9190021, 9190020, 0, -14295.71, 539.86, 8.93, 4.80, 300, 1),
(9190022, 9190020, 1, -986.19, -3794.28, 5.21, 0.24, 300, 1);
