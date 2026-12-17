-- WHSKILL8A (world). Re-runnable. Proc rules follow upstream 69338f73 where it defines them.
START TRANSACTION;
DELETE FROM `spell_proc` WHERE `SpellId` IN (9005224,9005226,9005228,9005230,9005232,9005234,9005236,9005241,9005243,9005245,9005247,9005251);
INSERT INTO `spell_proc` (`SpellId`,`SchoolMask`,`SpellFamilyName`,`SpellFamilyMask0`,`SpellFamilyMask1`,`SpellFamilyMask2`,`ProcFlags`,`SpellTypeMask`,`SpellPhaseMask`,`HitMask`,`AttributesMask`,`DisableEffectsMask`,`ProcsPerMinute`,`Chance`,`Cooldown`,`Charges`) VALUES
(9005224,4,0,0,0,0,332116,1,2,9283,2,0,0,100,0,0),
(9005226,1,0,0,0,0,332116,1,2,9283,2,0,0,100,0,0),
(9005228,0,21,0,134217728,0,16,7,4,0,0,0,0,100,0,0),
(9005230,4,21,0,0,16384,65536,1,2,0,2,0,0,100,0,0),
(9005232,0,21,0,134217728,131072,16,7,4,12287,0,0,0,100,0,0),
(9005234,0,21,512,0,0,16,1,2,9283,2,0,0,15,0,0),
(9005236,0,0,0,0,0,4,1,2,9283,0,0,0,100,0,0),
(9005241,0,0,0,0,0,4,1,2,9283,2,0,0,25,0,0),
(9005243,0,0,0,0,0,139944,1,2,32,2,0,0,100,0,0),
(9005245,0,21,0,64,0,16,7,4,0,0,0,0,100,0,0),
(9005247,0,0,0,0,0,69904,1,2,9283,2,0,0,100,0,0),
(9005251,1,0,0,0,0,69972,1,2,2,0,0,0,100,0,0);
DELETE FROM `spell_script_names` WHERE `spell_id`=9005246;
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES (9005246,'aura_reborn_whsk8a_shield');
COMMIT;

-- WHSKILL9A (world). Re-runnable.
START TRANSACTION;
DELETE FROM `spell_script_names` WHERE `ScriptName` IN ('aura_reborn_whsk9a_cheat','aura_reborn_whsk9a_dawnknight','aura_reborn_whsk9a_gaze','aura_reborn_whsk9a_power','aura_reborn_whsk9a_seal_dot','spell_reborn_whsk9a_abilities','spell_reborn_whsk9a_seal','spell_reborn_whsk9a_storm');
DELETE FROM `spell_proc` WHERE `SpellId`=9005262;
DELETE FROM `creature_template` WHERE `entry`=9005300;
DELETE FROM `creature_template_model` WHERE `CreatureID`=9005300;
DELETE FROM `creature_template_locale` WHERE `entry`=9005300;
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES
(-9005000,'spell_reborn_whsk9a_abilities'),
(-9005169,'spell_reborn_whsk9a_abilities'),
(-9005206,'spell_reborn_whsk9a_abilities'),
(-9005178,'spell_reborn_whsk9a_abilities'),
(9005242,'spell_reborn_whsk9a_abilities'),
(9005106,'spell_reborn_whsk9a_abilities'),
(9005278,'spell_reborn_whsk9a_storm'),
(9005255,'spell_reborn_whsk9a_seal'),
(9005256,'aura_reborn_whsk9a_seal_dot'),
(9005259,'aura_reborn_whsk9a_gaze'),
(9005274,'aura_reborn_whsk9a_power'),
(9005275,'aura_reborn_whsk9a_cheat'),
(9005262,'aura_reborn_whsk9a_dawnknight');
INSERT INTO `spell_proc` (`SpellId`,`SchoolMask`,`SpellFamilyName`,`SpellFamilyMask0`,`SpellFamilyMask1`,`SpellFamilyMask2`,`ProcFlags`,`SpellTypeMask`,`SpellPhaseMask`,`HitMask`,`AttributesMask`,`DisableEffectsMask`,`ProcsPerMinute`,`Chance`,`Cooldown`,`Charges`) VALUES
(9005262,0,0,0,0,0,12,7,2,115,0,0,0,40,0,0);
DROP TEMPORARY TABLE IF EXISTS `tmp_wh9_ct`, `tmp_wh9_cm`;
CREATE TEMPORARY TABLE `tmp_wh9_ct` AS SELECT * FROM `creature_template` WHERE `entry`=5913;
UPDATE `tmp_wh9_ct` SET `entry`=9005300, `name`='Witching Idol', `subname`='', `AIName`='', `ScriptName`='npc_reborn_whsk9a_idol', `unit_flags`=2;
INSERT INTO `creature_template` SELECT * FROM `tmp_wh9_ct`;
CREATE TEMPORARY TABLE `tmp_wh9_cm` AS SELECT * FROM `creature_template_model` WHERE `CreatureID`=5913;
UPDATE `tmp_wh9_cm` SET `CreatureID`=9005300;
INSERT INTO `creature_template_model` SELECT * FROM `tmp_wh9_cm`;
INSERT INTO `creature_template_locale` (`entry`,`locale`,`Name`,`Title`) VALUES (9005300,'zhCN','巫术神像','');
DROP TEMPORARY TABLE `tmp_wh9_ct`, `tmp_wh9_cm`;
COMMIT;
SELECT `entry`,`name`,`ScriptName` FROM `creature_template` WHERE `entry`=9005300;

-- WHSKILL10A alignment
START TRANSACTION;
DELETE FROM `spell_script_names` WHERE `ScriptName` LIKE '%whsk10a%' OR (`spell_id`=-9005199 AND `ScriptName`='spell_reborn_whsk9a_abilities');
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES
(9005247,'aura_reborn_whsk10a_brand'),
(9005236,'aura_reborn_whsk10a_purity'),
(9005230,'aura_reborn_whsk10a_torchstacks'),
(9005243,'aura_reborn_whsk10a_riposte'),
(9005254,'aura_reborn_whsk10a_hatred'),
(9005242,'spell_reborn_whsk10a_grasp'),
(9005136,'spell_reborn_whsk10a_torch'),
(9005193,'spell_reborn_whsk10a_pyro'),
(9005150,'spell_reborn_whsk10a_hunt'),
(-9005111,'spell_reborn_whsk10a_bright'),
(-9005199,'spell_reborn_whsk9a_abilities');
DELETE FROM `spell_proc` WHERE `SpellId`=9005254;
INSERT INTO `spell_proc` (`SpellId`,`SchoolMask`,`SpellFamilyName`,`SpellFamilyMask0`,`SpellFamilyMask1`,`SpellFamilyMask2`,`ProcFlags`,`SpellTypeMask`,`SpellPhaseMask`,`HitMask`,`AttributesMask`,`DisableEffectsMask`,`ProcsPerMinute`,`Chance`,`Cooldown`,`Charges`) VALUES
(9005254,0,21,0,0,1024,69972,1,2,2,0,0,0,100,0,0);
COMMIT;
