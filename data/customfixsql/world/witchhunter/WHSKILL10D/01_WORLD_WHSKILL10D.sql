-- WHSKILL10D (world). Witching Idol: original model and Chinese name. Re-runnable.
START TRANSACTION;
UPDATE `creature_template_model` SET `CreatureDisplayID`=32796, `DisplayScale`=1 WHERE `CreatureID`=9005300;
DELETE FROM `creature_model_info` WHERE `DisplayID`=32796;
INSERT INTO `creature_model_info` (`DisplayID`,`BoundingRadius`,`CombatReach`,`Gender`,`DisplayID_Other_Gender`) VALUES (32796,0.3,1,2,0);
UPDATE `creature_template` SET `name`='巫术神像' WHERE `entry`=9005300;
COMMIT;
SELECT `CreatureID`,`CreatureDisplayID` FROM `creature_template_model` WHERE `CreatureID`=9005300;
