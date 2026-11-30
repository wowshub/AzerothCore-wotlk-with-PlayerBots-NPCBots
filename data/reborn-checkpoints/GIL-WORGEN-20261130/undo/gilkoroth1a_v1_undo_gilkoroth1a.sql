-- 撤销 GILKOROTH1A (acore_world，停服执行)
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILKOROTH1A';
DELETE FROM `creature_loot_template` WHERE `Entry` = 36294;
DELETE FROM `smart_scripts` WHERE `entryorguid` = 36294 AND `source_type` = 0;
DELETE FROM `creature_text_locale` WHERE `CreatureID` = 36294 AND `Locale` = 'zhCN';
DELETE FROM `creature_text` WHERE `CreatureID` = 36294;
DELETE FROM `creature_model_info` WHERE `DisplayID` = 712045;
DELETE FROM `creature_template_model` WHERE `CreatureID` = 36294;
DELETE FROM `creature_template_locale` WHERE `entry` = 36294 AND `locale` = 'zhCN';
DELETE FROM `creature_template` WHERE `entry` = 36294 AND `name` LIKE 'Koroth%';
