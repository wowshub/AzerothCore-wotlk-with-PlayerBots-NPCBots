-- WHSKILL5A: Darkslayer's Lantern / Dusk Blade / Noctis Blade / Chains of Darkness.
-- World database only, re-runnable.
START TRANSACTION;
DELETE FROM `spell_ranks` WHERE `first_spell_id` IN (9005161,9005169);
INSERT INTO `spell_ranks` (`first_spell_id`,`spell_id`,`rank`) VALUES
(9005161,9005161,1),
(9005161,9005162,2),
(9005161,9005163,3),
(9005161,9005164,4),
(9005161,9005165,5),
(9005161,9005166,6),
(9005161,9005167,7),
(9005169,9005169,1),
(9005169,9005170,2),
(9005169,9005171,3),
(9005169,9005172,4),
(9005169,9005173,5);
DELETE FROM `spell_script_names` WHERE `spell_id` IN (-9005161,-9005169,9005168,9005160,9005175,9005161,9005162,9005163,9005164,9005165,9005166,9005167,9005169,9005170,9005171,9005172,9005173);
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES
(-9005161,'spell_reborn_whsk5a_blade'),
(-9005169,'spell_reborn_whsk5a_blade'),
(9005168,'spell_reborn_whsk5a_blade'),
(9005160,'spell_reborn_whsk5a_lantern'),
(9005175,'spell_reborn_whsk5a_grip');
COMMIT;
