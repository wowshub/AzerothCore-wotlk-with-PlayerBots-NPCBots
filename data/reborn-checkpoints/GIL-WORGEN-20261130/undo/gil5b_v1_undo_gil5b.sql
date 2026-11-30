-- 撤销 GIL5B(停服执行，acore_world)。
UPDATE `creature_template_model` SET `CreatureDisplayID` = 1738 WHERE `CreatureID` = 36397 AND `Idx` = 0;
UPDATE `creature_template_model` SET `CreatureDisplayID` = 1737 WHERE `CreatureID` = 36399 AND `Idx` = 0;
UPDATE `creature_template_model` SET `CreatureDisplayID` = 1739 WHERE `CreatureID` = 36461 AND `Idx` = 0;
DELETE FROM `creature_model_info` WHERE `DisplayID` IN (712042, 712043, 712044);
