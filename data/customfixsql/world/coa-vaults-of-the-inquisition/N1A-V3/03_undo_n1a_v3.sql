-- N1A V3 undo. WORLD database.
START TRANSACTION;
DELETE FROM `gameobject_template` WHERE `entry` = 9372014;
DELETE FROM `gameobject_template_locale` WHERE `entry` = 9372014 AND `locale` = 'zhCN';
DELETE FROM `gameobject` WHERE `guid` = 7912010;
COMMIT;
