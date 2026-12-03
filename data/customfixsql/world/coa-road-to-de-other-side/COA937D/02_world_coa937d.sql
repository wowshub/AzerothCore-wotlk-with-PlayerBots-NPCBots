-- COA937D: kill achievements only count when a criteria data row exists (type 12 = dungeon difficulty).
-- 61641 / 64000 repair the Blinding Vale and Crescent Grove achievements shipped earlier.
DELETE FROM `achievement_criteria_data` WHERE `criteria_id` IN (61641,64000,64020,64021,64022,64023,64024,64025,64026,64058,64059,64060,64061,64062,64063,64064);
INSERT INTO `achievement_criteria_data` (`criteria_id`,`type`,`value1`,`value2`,`ScriptName`) VALUES
(61641,12,0,0,''),
(64000,12,0,0,''),
(64020,12,0,0,''),
(64021,12,0,0,''),
(64022,12,0,0,''),
(64023,12,0,0,''),
(64024,12,0,0,''),
(64025,12,0,0,''),
(64026,12,0,0,''),
(64058,12,1,0,''),
(64059,12,1,0,''),
(64060,12,1,0,''),
(64061,12,1,0,''),
(64062,12,1,0,''),
(64063,12,1,0,''),
(64064,12,1,0,'');
SELECT COUNT(*), SUM(`value1`) FROM `achievement_criteria_data` WHERE `criteria_id` IN (61641,64000,64020,64021,64022,64023,64024,64025,64026,64058,64059,64060,64061,64062,64063,64064);
