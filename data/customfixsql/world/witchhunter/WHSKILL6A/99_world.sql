DELETE FROM `spell_ranks` WHERE `first_spell_id` IN (9005178,9005185);
DELETE FROM `spell_script_names` WHERE `spell_id`=-9005185;
DELETE FROM `spell_group` WHERE `id`=9005020 AND `spell_id`=9005193;
