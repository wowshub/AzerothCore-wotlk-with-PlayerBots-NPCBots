-- GILKOROTH1A V1 (Claude)：吉尔尼斯"先打个招呼"巢穴里的崩山者克洛斯(36294)，原版外形，数值调成单人可打。
-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
-- 执行前应为 0(不为 0 表示这个编号已被别的内容占用，停下告诉我)
SELECT COUNT(*) AS foreign_entry_must_be_0 FROM `creature_template` WHERE `entry` = 36294 AND `name` NOT LIKE 'Koroth%';
DELETE FROM `creature_template` WHERE `entry` = 36294;
INSERT INTO `creature_template` (`entry`, `name`, `subname`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `detection_range`, `rank`, `DamageModifier`, `BaseAttackTime`, `RangeAttackTime`, `unit_class`, `unit_flags`, `unit_flags2`, `type`, `lootid`, `mingold`, `maxgold`, `AIName`, `MovementType`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `ExperienceModifier`, `RegenHealth`, `flags_extra`, `KillCredit1`) VALUES
(36294, 'Koroth the Hillbreaker 崩山者克洛斯', '', 11, 11, 0, 14, 0, 1, 1.14286, 8, 0, 0.6, 2400, 2000, 1, 512, 2048, 7, 36294, 80, 160, 'SmartAI', 0, 3.5, 1, 1, 2, 1, 100663296, 0);
DELETE FROM `creature_template_locale` WHERE `entry` = 36294 AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES (36294, 'zhCN', '崩山者克洛斯', '');
DELETE FROM `creature_template_model` WHERE `CreatureID` = 36294;
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES (36294, 0, 712045, 1, 1);
DELETE FROM `creature_model_info` WHERE `DisplayID` = 712045;
INSERT INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES (712045, 2, 8, 0, 0);
DELETE FROM `creature_text` WHERE `CreatureID` = 36294;
INSERT INTO `creature_text` (`CreatureID`, `GroupID`, `ID`, `Text`, `Type`, `Language`, `Probability`, `Emote`, `Duration`, `Sound`, `BroadcastTextId`, `TextRange`, `comment`) VALUES
(36294, 0, 0, '谁敢碰克洛斯的旗帜！？ Who dares to touch Koroth''s banner!?', 14, 0, 100, 0, 0, 0, 0, 0, 'Koroth aggro'),
(36294, 1, 0, '你这个小毛贼！克洛斯要砸烂你的脸！ You puny thief! Koroth smash your face in!', 14, 0, 100, 0, 0, 0, 0, 0, 'Koroth half health');
DELETE FROM `creature_text_locale` WHERE `CreatureID` = 36294 AND `Locale` = 'zhCN';
INSERT INTO `creature_text_locale` (`CreatureID`, `GroupID`, `ID`, `Locale`, `Text`) VALUES
(36294, 0, 0, 'zhCN', '谁敢碰克洛斯的旗帜！？'),
(36294, 1, 0, 'zhCN', '你这个小毛贼！克洛斯要砸烂你的脸！');
DELETE FROM `smart_scripts` WHERE `entryorguid` = 36294 AND `source_type` = 0;
INSERT INTO `smart_scripts` (`entryorguid`, `source_type`, `id`, `link`, `event_type`, `event_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `event_param5`, `event_param6`, `action_type`, `action_param1`, `action_param2`, `action_param3`, `action_param4`, `action_param5`, `action_param6`, `target_type`, `target_param1`, `target_param2`, `target_param3`, `target_param4`, `target_x`, `target_y`, `target_z`, `target_o`, `comment`) VALUES
(36294, 0, 0, 0, 4, 0, 100, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 'Koroth - on aggro - yell'),
(36294, 0, 1, 0, 2, 0, 100, 1, 0, 50, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 'Koroth - half health - yell once');
DELETE FROM `creature_loot_template` WHERE `Entry` = 36294;
INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES
(36294, 7073, 0, 60, 0, 1, 0, 1, 2, 'GILKOROTH1A'),
(36294, 7074, 0, 50, 0, 1, 0, 1, 2, 'GILKOROTH1A'),
(36294, 4541, 0, 40, 0, 1, 0, 1, 3, 'GILKOROTH1A'),
(36294, 1179, 0, 40, 0, 1, 0, 1, 3, 'GILKOROTH1A');
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILKOROTH1A';
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
SELECT IF(@g + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room, do not continue') AS guid_check;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 36294, 12654, 1, 1, 0, -2253.900, 1964.610, 101.100, 3.1416, 120, 0, 0, 'GILKOROTH1A');
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 36294) AS template_must_be_1,
       (SELECT COUNT(*) FROM `creature_text` WHERE `CreatureID` = 36294) AS texts_must_be_2,
       (SELECT COUNT(*) FROM `smart_scripts` WHERE `entryorguid` = 36294 AND `source_type` = 0) AS scripts_must_be_2,
       (SELECT COUNT(*) FROM `creature_loot_template` WHERE `Entry` = 36294) AS loot_must_be_4,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILKOROTH1A') AS spawn_must_be_1;
