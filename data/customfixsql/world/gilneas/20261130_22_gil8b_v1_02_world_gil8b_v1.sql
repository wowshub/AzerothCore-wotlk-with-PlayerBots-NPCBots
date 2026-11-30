-- GIL8B V1 (Claude) - 吉尔尼斯城之战：利亚姆开城门带队进攻。前提：GIL8A V1 已装。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
DELETE FROM `creature_template` WHERE `entry` IN (9196511, 9196512);
INSERT INTO `creature_template` (`entry`, `name`, `subname`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `detection_range`, `rank`, `DamageModifier`, `BaseAttackTime`, `RangeAttackTime`, `unit_class`, `unit_flags`, `unit_flags2`, `type`, `lootid`, `mingold`, `maxgold`, `AIName`, `MovementType`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `ExperienceModifier`, `RegenHealth`, `flags_extra`) VALUES
(9196511, 'Forsaken Defender 被遗忘者守军', '', 14, 14, 0, 14, 0, 1, 1.14286, 16, 0, 0.35, 2000, 2000, 1, 0, 2048, 6, 0, 5, 15, '', 0, 0.6, 1, 1, 0.5, 1, 100663296),
(9196512, 'Gilneas Militia 吉尔尼斯民兵', '', 15, 15, 0, 11, 0, 1, 1.14286, 20, 0, 0.7, 2000, 2000, 1, 0, 2048, 7, 0, 0, 0, '', 0, 8, 1, 1, 0, 1, 0);
DELETE FROM `creature_template_locale` WHERE `entry` IN (9196511, 9196512) AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES
(9196511, 'zhCN', '被遗忘者守军', ''),
(9196512, 'zhCN', '吉尔尼斯民兵', '');
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (9196511, 9196512);
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES
(9196511, 0, 22532, 1, 1),
(9196511, 1, 22533, 1, 1),
(9196511, 2, 22534, 1, 1),
(9196512, 0, 712003, 1, 1),
(9196512, 1, 712004, 1, 1),
(9196512, 2, 712029, 1, 1);
DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (9196511, 9196512);
INSERT INTO `creature_equip_template` (`CreatureID`, `ID`, `ItemID1`, `ItemID2`, `ItemID3`) VALUES
(9196511, 1, 1895, 0, 0),
(9196512, 1, 5305, 1984, 2552);
UPDATE `creature_template` SET `minlevel` = 20, `maxlevel` = 20, `faction` = 11, `npcflag` = 1, `unit_flags` = 0, `DamageModifier` = 1.5, `HealthModifier` = 60 WHERE `entry` = 38218;
UPDATE `creature_template` SET `unit_flags` = 0 WHERE `entry` IN (38331, 38420);
UPDATE `gameobject_template` SET `type` = 0, `Data0` = 0, `Data1` = 0, `Data2` = 0, `Data3` = 0 WHERE `entry` = 195578;
DELETE FROM `gameobject_template_addon` WHERE `entry` = 195578;
INSERT INTO `gameobject_template_addon` (`entry`, `faction`, `flags`) VALUES (195578, 0, 16);
UPDATE `quest_template` SET `LogDescription` = '和城门前的利亚姆王子对话，打开城门，跟着大军一路进攻：在军事区击败腐血怪，打到大教堂广场。(掉队了也可以找克雷南直接进战场)' WHERE `ID` = 24904;
UPDATE `quest_template_locale` SET `Objectives` = '和城门前的利亚姆王子对话，打开城门，跟着大军一路进攻：在军事区击败腐血怪，打到大教堂广场。(掉队了也可以找克雷南直接进战场)' WHERE `ID` = 24904 AND `locale` = 'zhCN';
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (9196511, 9196512)) AS new_creatures_must_be_2,
       (SELECT COUNT(*) FROM `creature_template_model` WHERE `CreatureID` IN (9196511, 9196512)) AS models_must_be_6,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 38218 AND `npcflag` = 1 AND `unit_flags` = 0) AS liam_must_be_1,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 195578 AND `type` = 0) AS gate_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 24904 AND `LogDescription` = '和城门前的利亚姆王子对话，打开城门，跟着大军一路进攻：在军事区击败腐血怪，打到大教堂广场。(掉队了也可以找克雷南直接进战场)') AS quest_must_be_1;
