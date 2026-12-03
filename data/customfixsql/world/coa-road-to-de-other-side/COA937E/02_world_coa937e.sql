-- COA937E: the player display 1479 has no NPC textures and renders white
UPDATE `creature_template_model` SET `CreatureDisplayID`=11223 WHERE `CreatureID`=162786 AND `CreatureDisplayID`=1479;
UPDATE `creature_template_model` SET `CreatureDisplayID`=11160 WHERE `CreatureID`=162787 AND `CreatureDisplayID`=1479;
UPDATE `creature_template_model` SET `CreatureDisplayID`=11764 WHERE `CreatureID`=162788 AND `CreatureDisplayID`=1479;
SELECT COUNT(*) FROM `creature_template_model` WHERE (`CreatureID`,`CreatureDisplayID`) IN ((162786,11223),(162787,11160),(162788,11764));
