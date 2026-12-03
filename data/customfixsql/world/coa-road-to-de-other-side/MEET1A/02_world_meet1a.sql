-- MEET1A: meeting stones outside three new dungeons (server only, repeatable).
DELETE FROM `gameobject` WHERE `Comment` LIKE 'MEET1A%%';
DELETE FROM `gameobject_template` WHERE `entry` IN (9372011,9372012,9372013);
INSERT INTO `gameobject_template` (`entry`,`type`,`displayId`,`name`,`size`,`Data0`,`Data1`,`Data2`) VALUES
(9372011,23,5491,'集结石 Meeting Stone',1,15,255,16300),
(9372012,23,5491,'集结石 Meeting Stone',1,15,255,16110),
(9372013,23,5491,'集结石 Meeting Stone',1,70,255,16359);
SELECT COALESCE(MAX(`guid`),0) INTO @g FROM `gameobject`;
INSERT INTO `gameobject` (`guid`,`id`,`map`,`spawnMask`,`phaseMask`,`position_x`,`position_y`,`position_z`,`orientation`,`rotation0`,`rotation1`,`rotation2`,`rotation3`,`spawntimesecs`,`animprogress`,`state`,`Comment`) VALUES
(@g+1,9372011,1,1,1,-251.0,-4176.0,54.9,5.600,0,0,0.334988,-0.942222,120,255,1,'MEET1A 9372011'),
(@g+2,9372012,1,1,1,1722.0,-1264.0,159.8,4.700,0,0,0.711473,-0.702713,120,255,1,'MEET1A 9372012'),
(@g+3,9372013,12694,1,1,-1422.0,1555.0,1138.4,0.000,0,0,0.000000,1.000000,120,255,1,'MEET1A 9372013');
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (9372011,9372012,9372013) AND `type`=23) AS templates_must_be_3, (SELECT COUNT(*) FROM `gameobject` WHERE `Comment` LIKE 'MEET1A%') AS stones_must_be_3;
