-- LFDALL1B V3 撤销：回到 V2 的 3 个末首领(world 库)
SET NAMES utf8mb4;
START TRANSACTION;
DELETE FROM `dungeonencounter_dbc` WHERE `ID` IN (899, 900, 901, 902, 903, 904, 905, 906, 907, 908, 909, 910, 911, 912, 913);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (899, 936, 0, 0, 0, '欺诈者的显现 The Deceiver''s Presence', '欺诈者的显现 The Deceiver''s Presence', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (900, 937, 0, 0, 0, '嵌合胚胎 Chimeric Embryo', '嵌合胚胎 Chimeric Embryo', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (901, 802, 0, 0, 0, '拉克西斯大师 Master Raxxieth', '拉克西斯大师 Master Raxxieth', 16712190, 0);
DELETE FROM `instance_encounters` WHERE `entry` IN (899, 900, 901, 902, 903, 904, 905, 906, 907, 908, 909, 910, 911, 912, 913);
INSERT INTO `instance_encounters` (`entry`, `creditType`, `creditEntry`, `lastEncounterDungeon`, `comment`) VALUES
(899, 0, 162704, 300, 'LFDALL1B boss map 936'),
(900, 0, 162716, 301, 'LFDALL1B boss map 937'),
(901, 0, 9280110, 302, 'LFDALL1B boss map 802');
COMMIT;
