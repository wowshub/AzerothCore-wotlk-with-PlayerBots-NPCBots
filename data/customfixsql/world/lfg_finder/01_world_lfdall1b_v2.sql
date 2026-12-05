-- LFDALL1B V2 (2026-12-04, Claude) 候选：审判庭地窖、通往彼岸之路、新月林地、夺目谷加入地下城查找器。world 库，可重复执行。
SET NAMES utf8mb4;
START TRANSACTION;
DELETE FROM `lfgdungeons_dbc` WHERE `ID` IN (300, 301, 302, 303);
INSERT INTO `lfgdungeons_dbc` (`ID`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_zhTW`, `Name_Lang_Mask`, `MinLevel`, `MaxLevel`, `Target_Level`, `Target_Level_Min`, `Target_Level_Max`, `MapID`, `Difficulty`, `Flags`, `TypeID`, `Faction`, `TextureFilename`, `ExpansionLevel`, `Order_Index`, `Group_Id`) VALUES (300, '审判庭地窖', '审判庭地窖', '审判庭地窖', 16712190, 15, 80, 60, 15, 80, 936, 0, 3, 1, -1, 'SCARLETMONASTERY', 0, 0, 12);
INSERT INTO `lfgdungeons_dbc` (`ID`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_zhTW`, `Name_Lang_Mask`, `MinLevel`, `MaxLevel`, `Target_Level`, `Target_Level_Min`, `Target_Level_Max`, `MapID`, `Difficulty`, `Flags`, `TypeID`, `Faction`, `TextureFilename`, `ExpansionLevel`, `Order_Index`, `Group_Id`) VALUES (301, '通往彼岸之路', '通往彼岸之路', '通往彼岸之路', 16712190, 15, 80, 60, 15, 80, 937, 0, 3, 1, -1, 'ZULFARAK', 0, 0, 12);
INSERT INTO `lfgdungeons_dbc` (`ID`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_zhTW`, `Name_Lang_Mask`, `MinLevel`, `MaxLevel`, `Target_Level`, `Target_Level_Min`, `Target_Level_Max`, `MapID`, `Difficulty`, `Flags`, `TypeID`, `Faction`, `TextureFilename`, `ExpansionLevel`, `Order_Index`, `Group_Id`) VALUES (302, '新月林地', '新月林地', '新月林地', 16712190, 32, 40, 35, 32, 40, 802, 0, 3, 1, -1, 'MARAUDON', 0, 0, 13);
INSERT INTO `lfgdungeons_dbc` (`ID`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_zhTW`, `Name_Lang_Mask`, `MinLevel`, `MaxLevel`, `Target_Level`, `Target_Level_Min`, `Target_Level_Max`, `MapID`, `Difficulty`, `Flags`, `TypeID`, `Faction`, `TextureFilename`, `ExpansionLevel`, `Order_Index`, `Group_Id`) VALUES (303, '夺目谷', '夺目谷', '夺目谷', 16712190, 80, 83, 80, 80, 83, 12859, 0, 3, 1, -1, 'SUNKENTEMPLE', 0, 0, 14);
DELETE FROM `lfg_dungeon_template` WHERE `dungeonId` IN (300, 301, 302, 303);
INSERT INTO `lfg_dungeon_template` (`dungeonId`, `name`, `position_x`, `position_y`, `position_z`, `orientation`) VALUES
(300, '审判庭地窖 Vaults of the Inquisition', -6658.54, -5565.0, 175.2, 4.712389),
(301, '通往彼岸之路 Road to De Other Side', 479.81, -233.07, 174.3, 4.15317),
(302, '新月林地 Crescent Grove', 579.13, 90.7, 276.8, 3.4),
(303, '夺目谷 The Blinding Vale', 1280.0, 2137.0, 84.0, 4.89);
DELETE FROM `dungeonencounter_dbc` WHERE `ID` IN (899, 900, 901);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (899, 936, 0, 0, 0, '欺诈者的显现 The Deceiver''s Presence', '欺诈者的显现 The Deceiver''s Presence', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (900, 937, 0, 0, 0, '嵌合胚胎 Chimeric Embryo', '嵌合胚胎 Chimeric Embryo', 16712190, 0);
INSERT INTO `dungeonencounter_dbc` (`ID`, `MapID`, `Difficulty`, `OrderIndex`, `Bit`, `Name_Lang_enUS`, `Name_Lang_zhCN`, `Name_Lang_Mask`, `SpellIconID`) VALUES (901, 802, 0, 0, 0, '拉克西斯大师 Master Raxxieth', '拉克西斯大师 Master Raxxieth', 16712190, 0);
DELETE FROM `instance_encounters` WHERE `entry` IN (899, 900, 901);
INSERT INTO `instance_encounters` (`entry`, `creditType`, `creditEntry`, `lastEncounterDungeon`, `comment`) VALUES
(899, 0, 162704, 300, 'LFDALL1B Vaults of the Inquisition final boss'),
(900, 0, 162716, 301, 'LFDALL1B Road to De Other Side final boss'),
(901, 0, 9280110, 302, 'LFDALL1B Crescent Grove final boss');
UPDATE `instance_encounters` SET `lastEncounterDungeon` = 303 WHERE `entry` = 898 AND `creditEntry` = 247676;
COMMIT;
SELECT (SELECT COUNT(*) FROM `lfgdungeons_dbc` WHERE `ID` IN (300, 301, 302, 303)) AS dungeons_must_be_4,
       (SELECT COUNT(*) FROM `lfg_dungeon_template` WHERE `dungeonId` IN (300, 301, 302, 303)) AS arrivals_must_be_4,
       (SELECT COUNT(*) FROM `dungeonencounter_dbc` WHERE `ID` IN (899, 900, 901)) AS encounters_must_be_3,
       (SELECT COUNT(*) FROM `instance_encounters` WHERE `lastEncounterDungeon` IN (300, 301, 302, 303)) AS finals_must_be_4;
