-- WHSKILL2A: Fiery Judgement / Pommel Smash / Vicious Mockery / Dark Regeneration.
-- World database only, re-runnable.
START TRANSACTION;
DELETE FROM `spell_ranks` WHERE `first_spell_id`=9005101;
INSERT INTO `spell_ranks` (`first_spell_id`,`spell_id`,`rank`) VALUES
(9005101,9005101,1),
(9005101,9005102,2),
(9005101,9005103,3),
(9005101,9005104,4),
(9005101,9005105,5);
DELETE FROM `spell_bonus_data` WHERE `entry` IN (9005101,9005102,9005103,9005104,9005105,9005106,9005107,9005108,9005109,9005110);
INSERT INTO `spell_bonus_data` (`entry`,`direct_bonus`,`dot_bonus`,`ap_bonus`,`ap_dot_bonus`,`comments`) VALUES
(9005101,1,0,0.55,0,'WHSKILL2A Fiery Judgement 55% AP + 100% SP'),
(9005102,1,0,0.55,0,'WHSKILL2A Fiery Judgement 55% AP + 100% SP'),
(9005103,1,0,0.55,0,'WHSKILL2A Fiery Judgement 55% AP + 100% SP'),
(9005104,1,0,0.55,0,'WHSKILL2A Fiery Judgement 55% AP + 100% SP'),
(9005105,1,0,0.55,0,'WHSKILL2A Fiery Judgement 55% AP + 100% SP'),
(9005109,0,0,0.35,0,'WHSKILL2A Vicious Mockery 35% AP');
DELETE FROM `spell_threat` WHERE `entry` IN (9005101,9005102,9005103,9005104,9005105,9005106,9005107,9005108,9005109,9005110);
INSERT INTO `spell_threat` (`entry`,`flatMod`,`pctMod`,`apPctMod`) VALUES (9005106,0,1.3,0);
DELETE FROM `spell_script_names` WHERE `spell_id` IN (9005101,9005102,9005103,9005104,9005105,9005106,9005107,9005108,9005109,9005110,-9005101);
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES (-9005101,'spell_reborn_whsk2a_judgement');
COMMIT;
