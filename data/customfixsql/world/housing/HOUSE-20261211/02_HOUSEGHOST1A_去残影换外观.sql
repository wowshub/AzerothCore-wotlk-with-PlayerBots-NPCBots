-- WORLD DATABASE. HOUSEGHOST1A V2: point the older houses at the outdoor copies; remove the trial object.
SET NAMES utf8mb4;
UPDATE `gameobject_template` SET `displayId` = 941102 WHERE `entry` = 9200601;
UPDATE `gameobject_template` SET `displayId` = 941103 WHERE `entry` = 9200602;
UPDATE `gameobject_template` SET `displayId` = 941104 WHERE `entry` = 9200603;
UPDATE `gameobject_template` SET `displayId` = 941105 WHERE `entry` = 9200604;
UPDATE `gameobject_template` SET `displayId` = 941106 WHERE `entry` = 9200605;
UPDATE `gameobject_template` SET `displayId` = 941107 WHERE `entry` = 9200606;
UPDATE `gameobject_template` SET `displayId` = 941108 WHERE `entry` = 9200607;
UPDATE `gameobject_template` SET `displayId` = 941109 WHERE `entry` = 9200608;
UPDATE `gameobject_template` SET `displayId` = 941110 WHERE `entry` = 9230034;
DELETE FROM `gameobject` WHERE `id` = 9230901;
DELETE FROM `gameobject_template` WHERE `entry` = 9230901;
