-- TOTAL2 (2026-12-18, Claude) candidate, NOT user-tested. WORLD database. Stop worldserver, run, restart, delete client Cache.
-- Sources: jealous-sound/azerothcore-wotlk-coa 65e2fb1 (rev_20260924_50 caravans; witch hunter Defenses/Completion/Summons); official repack databases.sql.gz (Worldforged).
SET NAMES utf8mb4;
START TRANSACTION;
-- ===== WHCOM1A: Inquisition completion (traps, script names, Damned ranks)
DELETE FROM `creature_template_locale` WHERE `entry` IN (506251, 506253);
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (506251, 506253);
DELETE FROM `creature_template` WHERE `entry` IN (506251, 506253);
INSERT INTO `creature_template` (`entry`, `name`, `minlevel`, `maxlevel`, `faction`, `unit_class`, `type`, `BaseAttackTime`, `RangeAttackTime`, `ScriptName`) VALUES
(506251, '审判官陷阱 Inquisitor''s Trap', 1, 1, 35, 1, 11, 2000, 2000, 'npc_reborn_whcom1a_trap'),
(506253, '天谴陷阱 Scourge Trap', 1, 1, 35, 1, 11, 2000, 2000, 'npc_reborn_whcom1a_trap');
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES
(506251, 0, 462514, 1, 1),
(506253, 0, 462514, 1, 1);
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES
(506251, 'zhCN', '审判官陷阱', NULL),
(506253, 'zhCN', '天谴陷阱', NULL);
DELETE FROM `creature_model_info` WHERE `DisplayID` = 462514;
INSERT INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES
(462514, 0.5, 1, 2, 0);
DELETE FROM `spell_script_names` WHERE `ScriptName` IN ('aura_reborn_whcom1a_damned', 'aura_reborn_whcom1a_unworthy', 'spell_reborn_whcom1a_brand', 'spell_reborn_whcom1a_burrow', 'spell_reborn_whcom1a_damned_hit', 'spell_reborn_whcom1a_scourge_damage');
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(802269, 'spell_reborn_whcom1a_burrow'),
(807683, 'spell_reborn_whcom1a_damned_hit'),
(681457, 'spell_reborn_whcom1a_scourge_damage'),
(9005420, 'aura_reborn_whcom1a_unworthy'),
(562390, 'spell_reborn_whcom1a_brand'),
(562573, 'spell_reborn_whcom1a_brand'),
(9005420, 'spell_reborn_whcom1a_brand'),
(807682, 'spell_reborn_whcom1a_brand'),
(807705, 'spell_reborn_whcom1a_brand'),
(807706, 'spell_reborn_whcom1a_brand'),
(807707, 'spell_reborn_whcom1a_brand'),
(807708, 'spell_reborn_whcom1a_brand'),
(807709, 'spell_reborn_whcom1a_brand'),
(807710, 'spell_reborn_whcom1a_brand'),
(807682, 'aura_reborn_whcom1a_damned'),
(807705, 'aura_reborn_whcom1a_damned'),
(807706, 'aura_reborn_whcom1a_damned'),
(807707, 'aura_reborn_whcom1a_damned'),
(807708, 'aura_reborn_whcom1a_damned'),
(807709, 'aura_reborn_whcom1a_damned'),
(807710, 'aura_reborn_whcom1a_damned');
DELETE FROM `spell_ranks` WHERE `first_spell_id` = 807682;
INSERT INTO `spell_ranks` (`first_spell_id`, `spell_id`, `rank`) VALUES
(807682, 807682, 1),
(807682, 807705, 2),
(807682, 807706, 3),
(807682, 807707, 4),
(807682, 807708, 5),
(807682, 807709, 6),
(807682, 807710, 7);

-- ===== CART1A: Goldshire <-> Northshire road caravan (upstream rev_20260924_50, Elwynn rows only)
DELETE FROM `creature_template_locale` WHERE `entry` IN (50476, 314872, 314871);
DELETE FROM `creature_template_addon` WHERE `entry` IN (314872, 314871);
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (50476, 314872, 314871);
DELETE FROM `creature_template` WHERE `entry` IN (50476, 314872, 314871);
INSERT INTO `creature_template` (`entry`, `name`, `subname`, `IconName`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `BaseAttackTime`, `RangeAttackTime`, `unit_class`, `unit_flags`, `unit_flags2`, `type`, `type_flags`, `VehicleId`, `AIName`, `MovementType`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `RegenHealth`, `flags_extra`, `ScriptName`) VALUES
(50476, '艾尔文商队马车 Elwynn Caravan Cart', NULL, 'vehichleCursor', 1, 1, 0, 12, 16777216, 1, 1.14286, 2000, 2000, 1, 768, 2048, 9, 2048, 1532, '', 0, 1, 1, 1, 1, 8194, 'npc_reborn_caravan_cart'),
(314872, '人类商队领队 Human Caravan Master', NULL, NULL, 1, 1, 0, 12, 0, 1, 1.14286, 2000, 2000, 1, 768, 2048, 7, 0, 0, '', 0, 1, 1, 1, 1, 8194, ''),
(314871, '棕马 Brown Horse', NULL, NULL, 1, 1, 0, 12, 0, 1, 1.14286, 2000, 2000, 1, 768, 2048, 7, 0, 0, '', 0, 1, 1, 1, 1, 8194, '');
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES
(50476, 0, 50440, 1, 1),
(314872, 0, 3274, 1, 1),
(314871, 0, 2404, 1, 1);
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES
(50476, 'zhCN', '艾尔文商队马车', NULL),
(314872, 'zhCN', '人类商队领队', NULL),
(314871, 'zhCN', '棕马', NULL);
INSERT INTO `creature_template_addon` (`entry`, `path_id`, `mount`, `bytes1`, `bytes2`, `emote`, `visibilityDistanceType`, `auras`) VALUES
(314872, 0, 0, 0, 0, 0, 3, NULL),
(314871, 0, 0, 0, 0, 0, 3, '992478');
DELETE FROM `creature_model_info` WHERE `DisplayID` = 50440;
INSERT INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES
(50440, 2.37, 1.5, 2, 0);
DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` = 50476;
INSERT INTO `npc_spellclick_spells` (`npc_entry`, `spell_id`, `cast_flags`, `user_type`) VALUES
(50476, 46598, 1, 1);
DELETE FROM `conditions` WHERE `SourceGroup` = 50476 AND `SourceTypeOrReferenceId` = 18 AND `SourceEntry` = 46598;
INSERT INTO `conditions` (`SourceTypeOrReferenceId`, `SourceGroup`, `SourceEntry`, `SourceId`, `ElseGroup`, `ConditionTypeOrReference`, `ConditionTarget`, `ConditionValue1`, `ConditionValue2`, `ConditionValue3`, `NegativeCondition`, `ErrorType`, `ErrorTextId`, `ScriptName`, `Comment`) VALUES
(18, 50476, 46598, 0, 0, 106, 0, 0, 0, 0, 1, 0, 0, '', 'Elwynn Caravan Cart - refuse boarding while in combat');
DELETE FROM `vehicle_template_accessory` WHERE `entry` = 50476;
INSERT INTO `vehicle_template_accessory` (`entry`, `accessory_entry`, `seat_id`, `minion`, `description`, `summontype`, `summontimer`) VALUES
(50476, 314872, 1, 1, 'Human Caravan Master', 8, 0),
(50476, 314871, 2, 1, 'Brown Horse', 8, 0),
(50476, 314871, 3, 1, 'Brown Horse', 8, 0);
DELETE FROM `creature_addon` WHERE `guid` = 9006000;
DELETE FROM `creature` WHERE `guid` = 9006000;
INSERT INTO `creature` (`guid`, `id1`, `map`, `zoneId`, `areaId`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `currentwaypoint`, `curhealth`, `curmana`, `MovementType`, `npcflag`, `unit_flags`, `dynamicflags`, `ScriptName`, `VerifiedBuild`, `CreateObject`, `Comment`) VALUES
(9006000, 50476, 0, 0, 0, 1, 1, 0, -9416, 23, 57.142, 6.038, 60, 0, 0, 1, 0, 2, 0, 0, 0, '', NULL, 0, 'Elwynn caravan, Goldshire market road stop (Goldshire <-> Northshire)');
INSERT INTO `creature_addon` (`guid`, `path_id`, `mount`, `bytes1`, `bytes2`, `emote`, `visibilityDistanceType`, `auras`) VALUES
(9006000, 900600000, 0, 0, 0, 0, 3, NULL);
DELETE FROM `waypoint_data` WHERE `id` = 900600000;
INSERT INTO `waypoint_data` (`id`, `point`, `position_x`, `position_y`, `position_z`, `orientation`, `velocity`, `delay`, `smoothTransition`, `move_type`, `action`, `action_chance`, `wpguid`) VALUES
(900600000, 1, -9416, 23, 57.142, 6.038, 14, 45000, 1, 1, 0, 100, 0),
(900600000, 2, -9404, 20, 57.953, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 3, -9393, 14, 58.717, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 4, -9382, 12, 59.26, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 5, -9371, 11, 59.794, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 6, -9360, 10, 60.623, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 7, -9349, 7, 61.333, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 8, -9338, 2, 62.174, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 9, -9328, -3, 63.021, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 10, -9319, -9, 63.256, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 11, -9310, -20, 63.574, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 12, -9303, -31, 64.651, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 13, -9295, -43, 65.547, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 14, -9289, -55, 66.481, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 15, -9282, -66, 67.071, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 16, -9274, -74, 68.133, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 17, -9265, -81, 68.808, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 18, -9256, -92, 70.066, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 19, -9246, -96, 70.488, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 20, -9236, -101, 70.763, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 21, -9226, -106, 71.144, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 22, -9215, -110, 71.107, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 23, -9204, -113, 71.068, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 24, -9193, -114, 71.008, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 25, -9182, -115, 71.003, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 26, -9171, -113, 71.779, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 27, -9161, -108, 72.7, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 28, -9151, -103, 73.805, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 29, -9141, -96, 75.191, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 30, -9131, -89, 76.995, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 31, -9121, -84, 79.153, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 32, -9111, -77, 81.715, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 33, -9101, -69, 83.65, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 34, -9091, -60, 85.132, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 35, -9081, -52, 86.914, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 36, -9071.4, -44, 87.991, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 37, -9061, -43.3, 88.266, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 38, -9054, -45, 88.409, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 39, -9049, -51, 88.217, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 40, -9047.5, -60, 88.147, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 41, -9048, -70, 88.138, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 42, -9050, -81, 88.161, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 43, -9049.5, -91, 87.982, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 44, -9045, -97.5, 88.02, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 45, -9036, -101, 87.734, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 46, -9027, -100, 87.471, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 47, -9020, -96.5, 87.03, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 48, -9014, -91, 86.549, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 49, -9005, -86.5, 86.13, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 50, -8997, -86, 85.752, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 51, -8990, -90, 85.534, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 52, -8984.8, -97.6, 85.527, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 53, -8978, -106, 84.867, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 54, -8968, -113, 84.022, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 55, -8957, -114, 83.559, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 56, -8947, -112, 83.043, 3.3, 14, 45000, 1, 1, 0, 100, 0),
(900600000, 57, -8957, -114, 83.559, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 58, -8968, -113, 84.022, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 59, -8978, -106, 84.867, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 60, -8984.8, -97.6, 85.527, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 61, -8990, -90, 85.534, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 62, -8997, -86, 85.752, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 63, -9005, -86.5, 86.13, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 64, -9014, -91, 86.549, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 65, -9020, -96.5, 87.03, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 66, -9027, -100, 87.471, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 67, -9036, -101, 87.734, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 68, -9045, -97.5, 88.02, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 69, -9049.5, -91, 87.982, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 70, -9050, -81, 88.161, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 71, -9048, -70, 88.138, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 72, -9047.5, -60, 88.147, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 73, -9049, -51, 88.217, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 74, -9054, -45, 88.409, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 75, -9061, -43.3, 88.266, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 76, -9071.4, -44, 87.991, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 77, -9081, -52, 86.914, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 78, -9091, -60, 85.132, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 79, -9101, -69, 83.65, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 80, -9111, -77, 81.715, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 81, -9121, -84, 79.153, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 82, -9131, -89, 76.995, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 83, -9141, -96, 75.191, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 84, -9151, -103, 73.805, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 85, -9161, -108, 72.7, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 86, -9171, -113, 71.779, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 87, -9182, -115, 71.003, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 88, -9193, -114, 71.008, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 89, -9204, -113, 71.068, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 90, -9215, -110, 71.107, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 91, -9226, -106, 71.144, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 92, -9236, -101, 70.763, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 93, -9246, -96, 70.488, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 94, -9256, -92, 70.066, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 95, -9265, -81, 68.808, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 96, -9274, -74, 68.133, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 97, -9282, -66, 67.071, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 98, -9289, -55, 66.481, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 99, -9295, -43, 65.547, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 100, -9303, -31, 64.651, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 101, -9310, -20, 63.574, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 102, -9319, -9, 63.256, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 103, -9328, -3, 63.021, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 104, -9338, 2, 62.174, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 105, -9349, 7, 61.333, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 106, -9360, 10, 60.623, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 107, -9371, 11, 59.794, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 108, -9382, 12, 59.26, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 109, -9393, 14, 58.717, NULL, 14, 0, 1, 1, 0, 100, 0),
(900600000, 110, -9404, 20, 57.953, NULL, 14, 0, 1, 1, 0, 100, 0);

-- ===== WFORGE1A: 11 Worldforged pickups around Northshire (official guids; items and models from the CoA repack)
DELETE FROM `reborn_pickup` WHERE `spawn_id` IN (6940013, 6940032, 6940063, 6940319, 6940345, 6940368, 6940503, 6940832, 6940835, 6941326, 6941333);
DELETE FROM `gameobject` WHERE `guid` IN (6940013, 6940032, 6940063, 6940319, 6940345, 6940368, 6940503, 6940832, 6940835, 6941326, 6941333);
DELETE FROM `gameobject_template_locale` WHERE `entry` BETWEEN 9301101 AND 9301111;
DELETE FROM `gameobject_template` WHERE `entry` BETWEEN 9301101 AND 9301111;
DELETE FROM `item_template_locale` WHERE `ID` IN (450511, 450512, 450513, 450514, 450657, 450983, 521161, 824382, 824383, 824385, 1450513);
DELETE FROM `item_template` WHERE `entry` IN (450511, 450512, 450513, 450514, 450657, 450983, 521161, 824382, 824383, 824385, 1450513);
INSERT INTO `item_template` (`entry`, `class`, `subclass`, `SoundOverrideSubclass`, `name`, `displayid`, `Quality`, `Flags`, `FlagsExtra`, `BuyCount`, `BuyPrice`, `SellPrice`, `InventoryType`, `AllowableClass`, `AllowableRace`, `ItemLevel`, `RequiredLevel`, `RequiredSkill`, `RequiredSkillRank`, `requiredspell`, `requiredhonorrank`, `RequiredCityRank`, `RequiredReputationFaction`, `RequiredReputationRank`, `maxcount`, `stackable`, `ContainerSlots`, `stat_type1`, `stat_value1`, `stat_type2`, `stat_value2`, `stat_type3`, `stat_value3`, `stat_type4`, `stat_value4`, `stat_type5`, `stat_value5`, `stat_type6`, `stat_value6`, `stat_type7`, `stat_value7`, `stat_type8`, `stat_value8`, `stat_type9`, `stat_value9`, `stat_type10`, `stat_value10`, `ScalingStatDistribution`, `ScalingStatValue`, `dmg_min1`, `dmg_max1`, `dmg_type1`, `dmg_min2`, `dmg_max2`, `dmg_type2`, `armor`, `holy_res`, `fire_res`, `nature_res`, `frost_res`, `shadow_res`, `arcane_res`, `delay`, `ammo_type`, `RangedModRange`, `spellid_1`, `spelltrigger_1`, `spellcharges_1`, `spellppmRate_1`, `spellcooldown_1`, `spellcategory_1`, `spellcategorycooldown_1`, `spellid_2`, `spelltrigger_2`, `spellcharges_2`, `spellppmRate_2`, `spellcooldown_2`, `spellcategory_2`, `spellcategorycooldown_2`, `spellid_3`, `spelltrigger_3`) VALUES
(450511, 4, 0, -1, '坚毅宝石 Gem of Fortitude', 431, 2, 8, 0, 1, 200, 40, 2, -1, -1, 8, 3, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 7, 1, 4, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(450512, 4, 0, -1, '迪菲亚特制水桶 Defias Special Bucket', 291536, 2, 8, 0, 1, 205, 41, 23, -1, -1, 8, 3, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 3, 1, 31, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 303093, 0, 0, 0, 90000, 1141, 10000, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(450513, 1, 0, -1, '蜡渍布袋 Wax Stained Bag', 291530, 2, 8, 0, 1, 0, 0, 18, -1, -1, 10, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(450514, 4, 1, -1, '亡者行者 Deadman Walkers', 291533, 2, 8, 0, 1, 200, 40, 8, -1, -1, 8, 3, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 6, 1, 7, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 11, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(450657, 4, 1, -1, '水纹护腕 Water Wraps', 20683, 2, 8, 0, 1, 170, 34, 9, -1, -1, 8, 3, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 5, 1, 7, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(450983, 2, 10, -1, '学徒法杖 Apprentice Staff', 291531, 2, 8, 0, 1, 360, 72, 17, -1, -1, 8, 3, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 45, 3, 5, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 11.6978, 16.5719, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3000, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(521161, 4, 1, -1, '高等精灵长裤 Highborne Trousers', 291534, 2, 8, 0, 1, 1540, 308, 7, -1, -1, 16, 11, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 45, 3, 6, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 22, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(824382, 2, 18, -1, '北郡旧式连弩 Old Northshire Bolter', 739, 2, 8, 0, 1, 290, 58, 26, -1, -1, 8, 3, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 32, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 13, 19, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2800, 2, 100, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(824383, 4, 2, -1, '旧园艺手套 Old Gardening Gloves', 291532, 2, 8, 0, 1, 200, 40, 10, -1, -1, 8, 3, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 4, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(824385, 4, 0, -1, '被遗忘的典籍 Forsaken Tome', 291535, 2, 8, 0, 1, 210, 42, 23, -1, -1, 8, 3, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 45, 1, 6, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0),
(1450513, 1, 0, -1, '冒险者遗失的布袋 Adventurer''s Lost Sack', 291530, 2, 8, 0, 1, 0, 0, 18, -1, -1, 10, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0);
INSERT INTO `item_template_locale` (`ID`, `locale`, `Name`, `Description`) VALUES
(450511, 'zhCN', '坚毅宝石', '世界锻造'),
(450512, 'zhCN', '迪菲亚特制水桶', '世界锻造
谁插队，谁去倒桶。'),
(450513, 'zhCN', '蜡渍布袋', '世界锻造'),
(450514, 'zhCN', '亡者行者', '世界锻造'),
(450657, 'zhCN', '水纹护腕', '世界锻造'),
(450983, 'zhCN', '学徒法杖', '世界锻造'),
(521161, 'zhCN', '高等精灵长裤', '世界锻造'),
(824382, 'zhCN', '北郡旧式连弩', '世界锻造'),
(824383, 'zhCN', '旧园艺手套', '世界锻造'),
(824385, 'zhCN', '被遗忘的典籍', '世界锻造
我坦白，我不属于任何哲学。我属于真实的世界。因为现实容不下任何意识形态。那些不过是抽象之物，是我们出于害怕提出没有答案承诺的问题而拥抱的慰藉。'),
(1450513, 'zhCN', '冒险者遗失的布袋', '世界锻造');
INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `unk1`, `size`, `Data0`, `Data1`, `Data2`, `Data3`) VALUES
(9301101, 10, 7679, '遗忘的布袋 Forgotten Sack', '', '', '', 0.65, 0, 0, 0, 0),
(9301102, 10, 1034276, '联盟坚毅宝石 Alliance Gem of Fortitude', '', '', '', 0.8, 0, 0, 0, 0),
(9301103, 10, 1010931, '学徒法杖 Apprentice Staff', '', '', '', 1, 0, 0, 0, 0),
(9301104, 10, 357, '古老的坟墓 Old Grave ', '', '', '', 1, 0, 0, 0, 0),
(9301105, 10, 1021882, '迪菲亚特制水桶 Defias Special Bucket', '', '', '', 0.8, 0, 0, 0, 0),
(9301106, 10, 49, '被翻动的泥土 Disturbed Dirt', '', '', '', 1, 0, 0, 0, 0),
(9301107, 10, 515676, '烧焦的典籍 Scorched Tome', '', '', '', 1, 0, 0, 0, 0),
(9301108, 10, 20, '被翻动的泥土 Disturbed Dirt', '', '', '', 1, 0, 0, 0, 0),
(9301109, 10, 526821, '北郡旧式连弩 Old Northshire Bolter', '', '', '', 1, 0, 0, 0, 0),
(9301110, 10, 10, '浸水的箱子 Waterlogged Chest', '', '', '', 1, 0, 0, 0, 0),
(9301111, 10, 1017819, '蜡渍布袋 Wax Stained Bag', '', '', '', 0.6, 0, 0, 0, 0);
INSERT INTO `gameobject_template_locale` (`entry`, `locale`, `name`, `castBarCaption`) VALUES
(9301101, 'zhCN', '遗忘的布袋', ''),
(9301102, 'zhCN', '联盟坚毅宝石', ''),
(9301103, 'zhCN', '学徒法杖', ''),
(9301104, 'zhCN', '古老的坟墓', ''),
(9301105, 'zhCN', '迪菲亚特制水桶', ''),
(9301106, 'zhCN', '被翻动的泥土', ''),
(9301107, 'zhCN', '烧焦的典籍', ''),
(9301108, 'zhCN', '被翻动的泥土', ''),
(9301109, 'zhCN', '北郡旧式连弩', ''),
(9301110, 'zhCN', '浸水的箱子', ''),
(9301111, 'zhCN', '蜡渍布袋', '');
INSERT INTO `gameobject` (`guid`, `id`, `map`, `zoneId`, `areaId`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `ScriptName`, `VerifiedBuild`, `Comment`) VALUES
(6940013, 9301101, 0, 0, 0, 1, 1, -9039.97, -46.1094, 89.7974, 1.54941, 0, 0, 0.699505, 0.714627, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 90636 Forgotten Sack)'),
(6940032, 9301102, 0, 0, 0, 1, 1, -8679.24, -186.195, 92.8899, 1.55124, 0, 0, 0.700159, 0.713987, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 90217 Alliance Gem of Fortitude)'),
(6940063, 9301103, 0, 0, 0, 1, 1, -9123.89, -224.307, 75.1132, 0.407834, 0.367571, -0.527557, 0.155097, 0.750014, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 95670 Apprentice Staff)'),
(6940319, 9301104, 0, 0, 0, 1, 1, -8687.84, -298.035, 84.9991, 4.1604, 0, 0, 0.873035, -0.487657, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 90215 Old Grave )'),
(6940345, 9301105, 0, 0, 0, 1, 1, -9142.85, -288.969, 72.1588, 2.44525, 0, 0, 0.939998, 0.341179, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 90216 Defias Special Bucket)'),
(6940368, 9301106, 0, 0, 0, 1, 1, -8768.69, -321.371, 71, 1.23915, -0.049922, -0.114983, 0.576107, 0.807705, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 518303 Disturbed Dirt)'),
(6940503, 9301107, 0, 0, 0, 1, 1, -8717.24, -312.592, 83.1574, 4.75589, 0, 0, 0.691561, -0.722318, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 520063 Scorched Tome)'),
(6940832, 9301108, 0, 0, 0, 1, 1, -8820.32, -325.287, 70.5499, 1.09727, 0, 0, 0.521523, 0.853237, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 520065 Disturbed Dirt)'),
(6940835, 9301109, 0, 0, 0, 1, 1, -8801.51, -399.379, 75.957, 0.326804, 0, 0, 0.162676, 0.98668, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 520064 Old Northshire Bolter)'),
(6941326, 9301110, 0, 0, 0, 1, 1, -8753.86, -395.783, 68.2627, 3.07379, -0.159594, 0.077255, 0.98359, 0.033357, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 95613 Waterlogged Chest)'),
(6941333, 9301111, 0, 0, 0, 1, 1, -8769.05, -174.09, 83.937, 1.43194, 0, 0, 0.65635, 0.754457, 300, 255, 1, '', NULL, 'WFORGE1A Worldforged pickup (official guid, template 90214 Wax Stained Bag)');
INSERT INTO `reborn_pickup` (`spawn_id`, `item_id`, `count`, `note`) VALUES
(6940013, 1450513, 1, 'WFORGE1A Forgotten Sack'),
(6940032, 450511, 1, 'WFORGE1A Alliance Gem of Fortitude'),
(6940063, 450983, 1, 'WFORGE1A Apprentice Staff'),
(6940319, 450514, 1, 'WFORGE1A Old Grave '),
(6940345, 450512, 1, 'WFORGE1A Defias Special Bucket'),
(6940368, 521161, 1, 'WFORGE1A Disturbed Dirt'),
(6940503, 824385, 1, 'WFORGE1A Scorched Tome'),
(6940832, 824383, 1, 'WFORGE1A Disturbed Dirt'),
(6940835, 824382, 1, 'WFORGE1A Old Northshire Bolter'),
(6941326, 450657, 1, 'WFORGE1A Waterlogged Chest'),
(6941333, 450513, 1, 'WFORGE1A Wax Stained Bag');
COMMIT;
