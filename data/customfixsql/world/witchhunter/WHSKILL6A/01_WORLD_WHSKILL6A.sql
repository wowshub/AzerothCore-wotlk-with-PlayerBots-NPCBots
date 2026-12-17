-- WHSKILL6A (world). Re-runnable.
START TRANSACTION;
DELETE FROM `spell_ranks` WHERE `first_spell_id` IN (9005178,9005185);
INSERT INTO `spell_ranks` (`first_spell_id`,`spell_id`,`rank`) VALUES
(9005178,9005178,1),
(9005178,9005179,2),
(9005178,9005180,3),
(9005178,9005181,4),
(9005178,9005182,5),
(9005178,9005183,6),
(9005178,9005184,7),
(9005185,9005185,1),
(9005185,9005186,2),
(9005185,9005187,3),
(9005185,9005188,4),
(9005185,9005189,5),
(9005185,9005190,6),
(9005185,9005191,7);
DELETE FROM `spell_script_names` WHERE `spell_id` IN (-9005185,9005185,9005186,9005187,9005188,9005189,9005190,9005191);
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES (-9005185,'aura_reborn_whsk6a_march');
-- Pyro Tonic joins the existing exclusive tonic group.
DELETE FROM `spell_group` WHERE `id`=9005020 AND `spell_id`=9005193;
INSERT INTO `spell_group` (`id`,`spell_id`) VALUES (9005020,9005193);
COMMIT;
