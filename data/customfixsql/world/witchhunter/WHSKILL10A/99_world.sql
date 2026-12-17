DELETE FROM `spell_proc` WHERE `SpellId` IN (9005224,9005226,9005228,9005230,9005232,9005234,9005236,9005241,9005243,9005245,9005247,9005251);
DELETE FROM `spell_script_names` WHERE `spell_id`=9005246;
DELETE FROM `spell_script_names` WHERE `ScriptName` IN ('aura_reborn_whsk9a_cheat','aura_reborn_whsk9a_dawnknight','aura_reborn_whsk9a_gaze','aura_reborn_whsk9a_power','aura_reborn_whsk9a_seal_dot','spell_reborn_whsk9a_abilities','spell_reborn_whsk9a_seal','spell_reborn_whsk9a_storm');
DELETE FROM `spell_proc` WHERE `SpellId`=9005262;
DELETE FROM `creature_template` WHERE `entry`=9005300;
DELETE FROM `creature_template_model` WHERE `CreatureID`=9005300;
DELETE FROM `creature_template_locale` WHERE `entry`=9005300;
DELETE FROM `spell_script_names` WHERE `ScriptName` LIKE '%whsk10a%';
DELETE FROM `spell_proc` WHERE `SpellId`=9005254;
