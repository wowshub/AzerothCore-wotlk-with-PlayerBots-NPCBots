-- GIL5B V1 (Claude) - 安森船长、莫里斯船长、卢修斯改回被遗忘者外观。前提：GIL5A V1 已装。
-- 停 worldserver，覆盖服务端 DBC 后在 acore_world 执行。可重复执行。
DELETE FROM `creature_model_info` WHERE `DisplayID` IN (712042, 712043, 712044);
INSERT INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES
(712042, 0.383, 1.5, 0, 0),
(712043, 0.383, 1.5, 0, 0),
(712044, 0.383, 1.5, 0, 0);
UPDATE `creature_template_model` SET `CreatureDisplayID` = 712042 WHERE `CreatureID` = 36397 AND `Idx` = 0;
UPDATE `creature_template_model` SET `CreatureDisplayID` = 712043 WHERE `CreatureID` = 36399 AND `Idx` = 0;
UPDATE `creature_template_model` SET `CreatureDisplayID` = 712044 WHERE `CreatureID` = 36461 AND `Idx` = 0;
SELECT (SELECT COUNT(*) FROM `creature_model_info` WHERE `DisplayID` IN (712042, 712043, 712044)) AS model_info_must_be_3,
       (SELECT COUNT(*) FROM `creature_template_model` WHERE `CreatureID` IN (36397, 36399, 36461) AND `CreatureDisplayID` IN (712042, 712043, 712044)) AS new_looks_must_be_3;
