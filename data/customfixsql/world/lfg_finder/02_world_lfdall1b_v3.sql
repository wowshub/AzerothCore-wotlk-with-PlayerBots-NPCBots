-- LFDALL1B V3 (2026-12-04, Claude) 候选：四个新副本补齐首领名单(查找器进度 x/y)。world 库，可重复执行。
SET NAMES utf8mb4;
START TRANSACTION;
DELETE FROM `dungeonencounter_dbc` WHERE `ID` IN (899, 900, 901, 902, 903, 904, 905, 906, 907, 908, 909, 910, 911, 912, 913);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (899, 936, 0, 0, 2, '欺诈者的显现 The Deceiver''s Presence', '欺诈者的显现 The Deceiver''s Presence', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (900, 937, 0, 0, 2, '嵌合胚胎 Chimeric Embryo', '嵌合胚胎 Chimeric Embryo', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (901, 802, 0, 0, 8, '拉克西斯大师 Master Raxxieth', '拉克西斯大师 Master Raxxieth', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (902, 936, 0, 0, 0, '无情回响 Merciless Echo', '无情回响 Merciless Echo', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (903, 936, 0, 0, 1, '暗烛陛下 His Majesty Darkandle', '暗烛陛下 His Majesty Darkandle', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (904, 937, 0, 0, 0, '暗影猎手穆扎 Muzah, the Shadow Hunter', '暗影猎手穆扎 Muzah, the Shadow Hunter', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (905, 937, 0, 0, 1, '邪王德拉克玛斯 Drak''math the Sinister King', '邪王德拉克玛斯 Drak''math the Sinister King', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (906, 802, 0, 0, 0, '看守者活根', '看守者活根', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (907, 802, 0, 0, 1, '看守者树影', '看守者树影', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (908, 802, 0, 0, 2, '“独眼”长老', '“独眼”长老', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (909, 802, 0, 0, 3, '黑喉长老', '黑喉长老', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (910, 802, 0, 0, 4, '林地看护者恩格瑞斯', '林地看护者恩格瑞斯', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (911, 802, 0, 0, 5, '守护者拉纳索斯', '守护者拉纳索斯', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (912, 802, 0, 0, 6, '高阶女祭司阿拉西娅', '高阶女祭司阿拉西娅', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (913, 802, 0, 0, 7, '欺诈者菲内克提斯', '欺诈者菲内克提斯', 16712190, 0);
DELETE FROM `instance_encounters` WHERE `entry` IN (899, 900, 901, 902, 903, 904, 905, 906, 907, 908, 909, 910, 911, 912, 913);
INSERT INTO `instance_encounters` (`entry`, `creditType`, `creditEntry`, `lastEncounterDungeon`, `comment`) VALUES
(899, 0, 162704, 300, 'LFDALL1B boss map 936'),
(900, 0, 162716, 301, 'LFDALL1B boss map 937'),
(901, 0, 9280110, 302, 'LFDALL1B boss map 802'),
(902, 0, 162700, 0, 'LFDALL1B boss map 936'),
(903, 0, 162703, 0, 'LFDALL1B boss map 936'),
(904, 0, 162711, 0, 'LFDALL1B boss map 937'),
(905, 0, 162715, 0, 'LFDALL1B boss map 937'),
(906, 0, 9280128, 0, 'LFDALL1B boss map 802'),
(907, 0, 9280129, 0, 'LFDALL1B boss map 802'),
(908, 0, 9280105, 0, 'LFDALL1B boss map 802'),
(909, 0, 9280106, 0, 'LFDALL1B boss map 802'),
(910, 0, 9280107, 0, 'LFDALL1B boss map 802'),
(911, 0, 9280109, 0, 'LFDALL1B boss map 802'),
(912, 0, 9280108, 0, 'LFDALL1B boss map 802'),
(913, 0, 9280111, 0, 'LFDALL1B boss map 802');
COMMIT;
SELECT (SELECT COUNT(*) FROM `dungeonencounter_dbc` WHERE `ID` BETWEEN 899 AND 913) AS encounters_must_be_15,
       (SELECT COUNT(*) FROM `instance_encounters` WHERE `entry` BETWEEN 899 AND 913) AS bosses_must_be_15,
       (SELECT COUNT(*) FROM `instance_encounters` WHERE `lastEncounterDungeon` IN (300, 301, 302, 303)) AS finals_must_be_4;
