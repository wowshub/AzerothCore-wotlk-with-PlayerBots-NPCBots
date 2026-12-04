-- N1A: Old Northshire Village and the Vaults of the Inquisition (map 936). WORLD database. Re-runnable.
SET NAMES utf8mb4;
START TRANSACTION;
DELETE FROM `areatrigger` WHERE `entry` IN (8002, 8003);
INSERT INTO `areatrigger` (`entry`,`map`,`x`,`y`,`z`,`radius`,`length`,`width`,`height`,`orientation`) VALUES
(8002,0,-8628.39,-491.709,44.7732,0,17,4,10,0),
(8003,936,-6658.54,-5553.9,183.4,0,17,4,10,0);
DELETE FROM `areatrigger_teleport` WHERE `ID` IN (8002, 8003);
INSERT INTO `areatrigger_teleport` (`ID`,`Name`,`target_map`,`target_position_x`,`target_position_y`,`target_position_z`,`target_orientation`) VALUES
(8002,'Old Northshire tombs - Vaults of the Inquisition',936,-6658.54,-5565,175.2,4.712389),
(8003,'Vaults of the Inquisition - Old Northshire tombs',0,-8628.39,-479,43.6,1.5707964);
DELETE FROM `instance_template` WHERE `map` = 936;
INSERT INTO `instance_template` (`map`,`parent`,`script`,`allowMount`) VALUES
(936,0,'',0);
DELETE FROM `gameobject_template` WHERE `entry` IN (2300565, 2300566);
INSERT INTO `gameobject_template` (`entry`,`type`,`displayId`,`name`,`IconName`,`castBarCaption`,`size`,`Data0`,`Data1`,`AIName`,`ScriptName`) VALUES
(2300565,31,8196,'审判庭地窖 Vaults of the Inquisition','','',1.75,936,0,'',''),
(2300566,31,8197,'审判庭地窖(英雄) Vaults of the Inquisition (Heroic)','','',1.75,936,1,'','');
DELETE FROM `gameobject_template_locale` WHERE `entry` IN (2300565, 2300566) AND `locale` = 'zhCN';
INSERT INTO `gameobject_template_locale` (`entry`,`locale`,`name`,`castBarCaption`) VALUES
(2300565,'zhCN','审判庭地窖',''),
(2300566,'zhCN','审判庭地窖(英雄)','');
DELETE FROM `gameobject` WHERE `guid` IN (7912000, 7912001, 7912003, 7912004);
INSERT INTO `gameobject` (`guid`,`id`,`map`,`zoneId`,`areaId`,`spawnMask`,`phaseMask`,`position_x`,`position_y`,`position_z`,`orientation`,`rotation0`,`rotation1`,`rotation2`,`rotation3`,`spawntimesecs`,`animprogress`,`state`,`ScriptName`,`Comment`) VALUES
(7912000,2300565,0,0,0,1,1,-8628.39,-489.8,40.15,1.5707964,0,0,0.7071068,0.7071068,300,100,1,'','N1A Vaults portal normal'),
(7912001,2300566,0,0,0,1,1,-8628.39,-489.8,40.15,1.5707964,0,0,0.7071068,0.7071068,300,100,1,'','N1A Vaults portal heroic'),
(7912003,2300565,936,0,0,1,1,-6658.54,-5555.8,178.55,4.712389,0,0,0.7071068,-0.7071068,300,100,1,'','N1A Vaults exit normal'),
(7912004,2300566,936,0,0,2,1,-6658.54,-5555.8,178.55,4.712389,0,0,0.7071068,-0.7071068,300,100,1,'','N1A Vaults exit heroic');
DELETE FROM `graveyard_zone` WHERE `GhostZone` = 16306;
INSERT INTO `graveyard_zone` (`ID`,`GhostZone`,`Faction`,`Comment`) VALUES
(105,16306,0,'Vaults of the Inquisition - Northshire');
DELETE FROM `game_tele` WHERE `id` IN (9361, 9362);
INSERT INTO `game_tele` (`id`,`position_x`,`position_y`,`position_z`,`orientation`,`map`,`name`) VALUES
(9361,-8800,-290,76,0.39,0,'OldNorthshireJail'),
(9362,-8628.39,-479,43.6,4.71,0,'OldNorthshireTombs');
UPDATE `creature` SET `position_z` = 76.2 WHERE `guid` = 80131 AND `id1` = 69 AND ABS(`position_x` - (-8827.58)) < 0.5 AND ABS(`position_z` - 79.3608) < 0.5;
UPDATE `creature` SET `position_z` = 74.1 WHERE `guid` = 80132 AND `id1` = 721 AND ABS(`position_x` - (-8795.52)) < 0.5 AND ABS(`position_z` - 76.1108) < 0.5;
UPDATE `creature` SET `position_z` = 74.5 WHERE `guid` = 80136 AND `id1` = 69 AND ABS(`position_x` - (-8836.19)) < 0.5 AND ABS(`position_z` - 76.6022) < 0.5;
COMMIT;
SELECT (SELECT COUNT(*) FROM `areatrigger` WHERE `entry` IN (8002, 8003)) AS `areatrigger`, (SELECT COUNT(*) FROM `areatrigger_teleport` WHERE `ID` IN (8002, 8003)) AS `areatrigger_teleport`, (SELECT COUNT(*) FROM `instance_template` WHERE `map` = 936) AS `instance_template`, (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (2300565, 2300566)) AS `gameobject_template`, (SELECT COUNT(*) FROM `gameobject_template_locale` WHERE `entry` IN (2300565, 2300566) AND `locale` = 'zhCN') AS `gameobject_template_locale`, (SELECT COUNT(*) FROM `gameobject` WHERE `guid` IN (7912000, 7912001, 7912003, 7912004)) AS `gameobject`, (SELECT COUNT(*) FROM `graveyard_zone` WHERE `GhostZone` = 16306) AS `graveyard_zone`, (SELECT COUNT(*) FROM `game_tele` WHERE `id` IN (9361, 9362)) AS `game_tele`;
