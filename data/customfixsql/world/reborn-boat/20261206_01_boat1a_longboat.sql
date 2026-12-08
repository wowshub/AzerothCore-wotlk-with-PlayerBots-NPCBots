-- BOAT1A V1 (world database). Safe to run again.
DELETE FROM `creature_template` WHERE `entry` = 9190001;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat1a`;
CREATE TEMPORARY TABLE `tmp_boat1a` AS SELECT * FROM `creature_template` WHERE `entry` = 27587;
UPDATE `tmp_boat1a` SET `entry` = 9190001, `name` = 'Reborn Longboat', `subname` = '', `faction` = 35,
    `minlevel` = 80, `maxlevel` = 80, `unit_flags` = 0, `speed_walk` = 1, `speed_run` = 2, `speed_swim` = 3,
    `VehicleId` = 9600, `AIName` = '', `ScriptName` = 'npc_reborn_boat', `RegenHealth` = 1;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat1a`;
DROP TEMPORARY TABLE `tmp_boat1a`;

DELETE FROM `creature_template_model` WHERE `CreatureID` = 9190001;
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`, `VerifiedBuild`)
VALUES (9190001, 0, 23278, 1, 1, 0);

DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` = 9190001;
INSERT INTO `npc_spellclick_spells` (`npc_entry`, `spell_id`, `cast_flags`, `user_type`) VALUES (9190001, 46598, 1, 0);

DELETE FROM `creature_template_locale` WHERE `entry` = 9190001 AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`, `VerifiedBuild`) VALUES (9190001, 'zhCN', '维库长船', '', 0);
