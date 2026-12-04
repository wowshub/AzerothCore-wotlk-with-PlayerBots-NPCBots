-- N1A V3: meeting stone at the Vaults of the Inquisition entrance (old Northshire tombs). WORLD database. Re-runnable.
SET NAMES utf8mb4;
START TRANSACTION;
DELETE FROM `gameobject_template` WHERE `entry` = 9372014;
DELETE FROM `gameobject_template_locale` WHERE `entry` = 9372014 AND `locale` = 'zhCN';
DELETE FROM `gameobject` WHERE `guid` = 7912010;
INSERT INTO `gameobject_template` (`entry`,`type`,`displayId`,`name`,`size`,`Data0`,`Data1`,`Data2`) VALUES
(9372014,23,5491,'集结石 Meeting Stone',1,10,255,16306);
INSERT INTO `gameobject_template_locale` (`entry`,`locale`,`name`,`castBarCaption`) VALUES
(9372014,'zhCN','集结石',''); 
INSERT INTO `gameobject` (`guid`,`id`,`map`,`spawnMask`,`phaseMask`,`position_x`,`position_y`,`position_z`,`orientation`,`rotation0`,`rotation1`,`rotation2`,`rotation3`,`spawntimesecs`,`animprogress`,`state`,`Comment`) VALUES
(7912010,9372014,0,1,1,-8613.0,-452.0,54.1,1.5708,0,0,0.707107,0.707107,120,255,1,'N1A V3 meeting stone');
COMMIT;
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 9372014) AS `gameobject_template`, (SELECT COUNT(*) FROM `gameobject_template_locale` WHERE `entry` = 9372014 AND `locale` = 'zhCN') AS `gameobject_template_locale`, (SELECT COUNT(*) FROM `gameobject` WHERE `guid` = 7912010) AS `gameobject`;
