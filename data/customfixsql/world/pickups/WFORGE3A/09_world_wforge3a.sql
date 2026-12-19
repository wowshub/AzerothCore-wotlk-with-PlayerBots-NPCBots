-- WFORGE3A: three more Northshire pickups from the official CoA list (all new template entries, never cached by the client as another type)
--   9301212 Brother's Cherry Pie  -> Minor Healing Potion 118 (official reward unknown: our choice)
--   9301213 Eagan's Water Pouch   -> Refreshing Spring Water 159 x1-5 (official placeholder loot)
--   9301214 Worn Shovel           -> Kobold's Shovel 1195 (two-hand mace, level 3; official reward unknown: our choice)
--   9301215 Cherry Pie prop (the visible pie on the table, type 5, no script)
-- Guard: the entries/guids must be free.
DROP TEMPORARY TABLE IF EXISTS `tmp_wf3`;
CREATE TEMPORARY TABLE `tmp_wf3` AS SELECT * FROM `gameobject_template` WHERE `entry` = 9301205;
UPDATE `tmp_wf3` SET `entry` = 9301212, `displayId` = 980926, `size` = 1, `name` = '约书亚的樱桃派 Brother''s Cherry Pie', `Data1` = 9301212;
INSERT INTO `gameobject_template` SELECT * FROM `tmp_wf3`;
UPDATE `tmp_wf3` SET `entry` = 9301213, `displayId` = 1033132, `name` = '伊根的水袋 Eagan''s Water Pouch', `Data1` = 9301213;
INSERT INTO `gameobject_template` SELECT * FROM `tmp_wf3`;
UPDATE `tmp_wf3` SET `entry` = 9301214, `displayId` = 515102, `name` = '磨损的铲子 Worn Shovel', `Data1` = 9301214;
INSERT INTO `gameobject_template` SELECT * FROM `tmp_wf3`;
DROP TEMPORARY TABLE IF EXISTS `tmp_wf3p`;
CREATE TEMPORARY TABLE `tmp_wf3p` AS SELECT * FROM `gameobject_template` WHERE `entry` = 9301205;
UPDATE `tmp_wf3p` SET `entry` = 9301215, `type` = 5, `displayId` = 5493, `size` = 3, `name` = '樱桃派 Cherry Pie prop', `castBarCaption` = '', `ScriptName` = '';
UPDATE `tmp_wf3p` SET `Data0`=0,`Data1`=0,`Data2`=0,`Data3`=0,`Data4`=0,`Data5`=0,`Data6`=0,`Data7`=0,`Data8`=0,`Data9`=0,`Data10`=0,`Data11`=0,`Data12`=0,`Data13`=0,`Data14`=0,`Data15`=0,`Data16`=0,`Data17`=0,`Data18`=0,`Data19`=0,`Data20`=0,`Data21`=0,`Data22`=0,`Data23`=0;
INSERT INTO `gameobject_template` SELECT * FROM `tmp_wf3p`;

INSERT INTO `gameobject_template_locale` (`entry`, `locale`, `Name`, `CastBarCaption`, `VerifiedBuild`) VALUES
(9301212, 'zhCN', '约书亚的樱桃派', '', NULL), (9301213, 'zhCN', '伊根的水袋', '', NULL), (9301214, 'zhCN', '磨损的铲子', '', NULL), (9301215, 'zhCN', '樱桃派', '', NULL);

INSERT INTO `gameobject_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES
(9301212, 118, 0, 100, 0, 1, 0, 1, 1, 'WFORGE3A Brother''s Cherry Pie: Minor Healing Potion'),
(9301213, 159, 0, 100, 0, 1, 0, 1, 5, 'WFORGE3A Eagan''s Water Pouch: Refreshing Spring Water (official placeholder)'),
(9301214, 1195, 0, 100, 0, 1, 0, 1, 1, 'WFORGE3A Worn Shovel: Kobold''s Shovel');

-- spawns (the shovel is at terrain height +0.3 of OUR map: the official z 89.9 is underground here; check with .go xyz -8627.79 -108.21 123.27 0)
INSERT INTO `gameobject` (`guid`, `id`, `map`, `zoneId`, `areaId`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`) VALUES
(9301301, 9301212, 0, 0, 0, 1, 1, -8900.61, -110.8, 82.485, 4.1568, 0, 0, 0.873912, -0.486084, 300, 255, 1),
(9301302, 9301213, 0, 0, 0, 1, 1, -8867.34, -165.09, 81.31, 6.1806, 0, 0, 0.051247, -0.998686, 300, 255, 1),
(9301303, 9301214, 0, 0, 0, 1, 1, -8627.79, -108.21, 123.27, 1.09413, 0, 0, 0.519765, 0.854306, 300, 255, 1),
(9301304, 9301215, 0, 0, 0, 1, 1, -8900.61, -110.8, 82.485, 4.1568, 0, 0, 0.873912, -0.486084, 300, 100, 1);

SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` BETWEEN 9301212 AND 9301215) AS templates,
       (SELECT COUNT(*) FROM `gameobject_loot_template` WHERE `Entry` BETWEEN 9301212 AND 9301214) AS loot,
       (SELECT COUNT(*) FROM `gameobject` WHERE `guid` BETWEEN 9301301 AND 9301304) AS spawns;
