-- WHSKILL3A: Purifier's Edge / Guard Strike / Daring Escape / Edict ranks / Greater Edicts.
-- World database only, re-runnable.
START TRANSACTION;
DELETE FROM `spell_ranks` WHERE `first_spell_id` IN (9005111,9005021,9005030,9005031);
INSERT INTO `spell_ranks` (`first_spell_id`,`spell_id`,`rank`) VALUES
(9005111,9005111,1),
(9005111,9005112,2),
(9005111,9005113,3),
(9005111,9005114,4),
(9005111,9005115,5),
(9005111,9005116,6),
(9005111,9005117,7),
(9005021,9005021,1),
(9005021,9005122,2),
(9005021,9005123,3),
(9005021,9005124,4),
(9005021,9005125,5),
(9005021,9005126,6),
(9005030,9005030,1),
(9005030,9005127,2),
(9005030,9005128,3),
(9005030,9005129,4),
(9005031,9005031,1),
(9005031,9005130,2),
(9005031,9005131,3),
(9005031,9005132,4);
-- one edict per caster: the greater ones join the existing group
DELETE FROM `spell_group` WHERE `id`=9005021 AND `spell_id` IN (9005133,9005134,9005135);
INSERT INTO `spell_group` (`id`,`spell_id`) VALUES (9005021,9005133),(9005021,9005134),(9005021,9005135);
-- single and greater of one edict never stack, whoever cast them
DELETE FROM `spell_group` WHERE `id` IN (9005011,9005012,9005013);
INSERT INTO `spell_group` (`id`,`spell_id`) VALUES (9005011,9005021),(9005011,9005133),(9005012,9005030),(9005012,9005134),(9005013,9005031),(9005013,9005135);
DELETE FROM `spell_group_stack_rules` WHERE `group_id` IN (9005011,9005012,9005013);
INSERT INTO `spell_group_stack_rules` (`group_id`,`stack_rule`,`description`) VALUES (9005011,1,'WHSKILL3A edict and greater edict'),(9005012,1,'WHSKILL3A edict and greater edict'),(9005013,1,'WHSKILL3A edict and greater edict');
DELETE FROM `spell_script_names` WHERE `spell_id` IN (9005111,9005112,9005113,9005114,9005115,9005116,9005117,-9005111,9005133,9005134,9005135);
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES
(-9005111,'spell_reborn_whsk3a_purifier'),
(9005133,'spell_reborn_whsk3a_greater_edict'),
(9005134,'spell_reborn_whsk3a_greater_edict'),
(9005135,'spell_reborn_whsk3a_greater_edict');
COMMIT;
