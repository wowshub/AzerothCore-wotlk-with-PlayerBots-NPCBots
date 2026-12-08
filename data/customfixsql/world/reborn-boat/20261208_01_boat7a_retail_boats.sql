-- BOAT7A V1 (world database): 24 retail boats. Needs BOAT1A, BOAT2A and SHIPA1 SQL. Safe to run again.
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190050, `name` = 'Worgen Rowboat', `VehicleId` = 9620, `speed_run` = 1.7;
DELETE FROM `creature_template` WHERE `entry` = 9190050;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190051, `name` = 'Draenei Boat', `VehicleId` = 9621, `speed_run` = 1.7;
DELETE FROM `creature_template` WHERE `entry` = 9190051;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190052, `name` = 'Troll Rowboat', `VehicleId` = 9622, `speed_run` = 1.9;
DELETE FROM `creature_template` WHERE `entry` = 9190052;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190053, `name` = 'Amani Canoe', `VehicleId` = 9623, `speed_run` = 2.0;
DELETE FROM `creature_template` WHERE `entry` = 9190053;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190054, `name` = 'Blood Troll Canoe', `VehicleId` = 9624, `speed_run` = 2.0;
DELETE FROM `creature_template` WHERE `entry` = 9190054;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190055, `name` = 'Tuskarr Boat', `VehicleId` = 9625, `speed_run` = 1.9;
DELETE FROM `creature_template` WHERE `entry` = 9190055;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190056, `name` = 'Kul Tiran Barge', `VehicleId` = 9626, `speed_run` = 1.6;
DELETE FROM `creature_template` WHERE `entry` = 9190056;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190057, `name` = 'Arathor Boat', `VehicleId` = 9627, `speed_run` = 2.0;
DELETE FROM `creature_template` WHERE `entry` = 9190057;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190058, `name` = 'Nightborne Gondola', `VehicleId` = 9628, `speed_run` = 2.0;
DELETE FROM `creature_template` WHERE `entry` = 9190058;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190059, `name` = 'Troll War Canoe', `VehicleId` = 9629, `speed_run` = 2.2;
DELETE FROM `creature_template` WHERE `entry` = 9190059;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190060, `name` = 'Ethereal Boat', `VehicleId` = 9630, `speed_run` = 2.3;
DELETE FROM `creature_template` WHERE `entry` = 9190060;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190061, `name` = 'Fae Boat', `VehicleId` = 9631, `speed_run` = 2.2;
DELETE FROM `creature_template` WHERE `entry` = 9190061;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190062, `name` = 'Love Boat', `VehicleId` = 9632, `speed_run` = 2.0;
DELETE FROM `creature_template` WHERE `entry` = 9190062;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190063, `name` = 'Goblin Surfboard', `VehicleId` = 9633, `speed_run` = 3.0;
DELETE FROM `creature_template` WHERE `entry` = 9190063;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190064, `name` = 'Goblin Riverboat', `VehicleId` = 9634, `speed_run` = 2.4;
DELETE FROM `creature_template` WHERE `entry` = 9190064;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190065, `name` = 'Ghostly Skiff', `VehicleId` = 9635, `speed_run` = 2.4;
DELETE FROM `creature_template` WHERE `entry` = 9190065;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190002;
UPDATE `tmp_boat` SET `entry` = 9190066, `name` = 'Alliance Mechanical Ship', `VehicleId` = 9636, `speed_run` = 2.8;
DELETE FROM `creature_template` WHERE `entry` = 9190066;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190007;
UPDATE `tmp_boat` SET `entry` = 9190067, `name` = 'Vrykul Ghost Ship', `VehicleId` = 9637, `speed_run` = 2.5;
DELETE FROM `creature_template` WHERE `entry` = 9190067;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190007;
UPDATE `tmp_boat` SET `entry` = 9190068, `name` = 'Pirate Ship', `VehicleId` = 9638, `speed_run` = 3.0;
DELETE FROM `creature_template` WHERE `entry` = 9190068;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190007;
UPDATE `tmp_boat` SET `entry` = 9190069, `name` = 'Forsaken Warship', `VehicleId` = 9639, `speed_run` = 3.0;
DELETE FROM `creature_template` WHERE `entry` = 9190069;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190007;
UPDATE `tmp_boat` SET `entry` = 9190070, `name` = 'Alliance Galleon', `VehicleId` = 9640, `speed_run` = 3.0;
DELETE FROM `creature_template` WHERE `entry` = 9190070;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190007;
UPDATE `tmp_boat` SET `entry` = 9190071, `name` = 'Horde Galleon', `VehicleId` = 9641, `speed_run` = 3.0;
DELETE FROM `creature_template` WHERE `entry` = 9190071;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190007;
UPDATE `tmp_boat` SET `entry` = 9190072, `name` = 'Alliance Flagship', `VehicleId` = 9642, `speed_run` = 3.2;
DELETE FROM `creature_template` WHERE `entry` = 9190072;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;
CREATE TEMPORARY TABLE `tmp_boat` AS SELECT * FROM `creature_template` WHERE `entry` = 9190007;
UPDATE `tmp_boat` SET `entry` = 9190073, `name` = 'Kul Tiran Battleship', `VehicleId` = 9643, `speed_run` = 3.2;
DELETE FROM `creature_template` WHERE `entry` = 9190073;
INSERT INTO `creature_template` SELECT * FROM `tmp_boat`;
DROP TEMPORARY TABLE IF EXISTS `tmp_boat`;

DELETE FROM `creature_template_model` WHERE `CreatureID` IN (9190050, 9190051, 9190052, 9190053, 9190054, 9190055, 9190056, 9190057, 9190058, 9190059, 9190060, 9190061, 9190062, 9190063, 9190064, 9190065, 9190066, 9190067, 9190068, 9190069, 9190070, 9190071, 9190072, 9190073);
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`, `VerifiedBuild`) VALUES
(9190050, 0, 719009, 1, 1, 0),
(9190051, 0, 719010, 1, 1, 0),
(9190052, 0, 719011, 1, 1, 0),
(9190053, 0, 719012, 1, 1, 0),
(9190054, 0, 719013, 1, 1, 0),
(9190055, 0, 719014, 1, 1, 0),
(9190056, 0, 719015, 1, 1, 0),
(9190057, 0, 719016, 1, 1, 0),
(9190058, 0, 719017, 1, 1, 0),
(9190059, 0, 719018, 1, 1, 0),
(9190060, 0, 719019, 1, 1, 0),
(9190061, 0, 719020, 1, 1, 0),
(9190062, 0, 719021, 1, 1, 0),
(9190063, 0, 719022, 1, 1, 0),
(9190064, 0, 719023, 1, 1, 0),
(9190065, 0, 719024, 1, 1, 0),
(9190066, 0, 719025, 2, 1, 0),
(9190067, 0, 719026, 1, 1, 0),
(9190068, 0, 719027, 1, 1, 0),
(9190069, 0, 719028, 1, 1, 0),
(9190070, 0, 719029, 1, 1, 0),
(9190071, 0, 719030, 1, 1, 0),
(9190072, 0, 719031, 1, 1, 0),
(9190073, 0, 719032, 1, 1, 0);

DELETE FROM `creature_model_info` WHERE `DisplayID` IN (719009, 719010, 719011, 719012, 719013, 719014, 719015, 719016, 719017, 719018, 719019, 719020, 719021, 719022, 719023, 719024, 719025, 719026, 719027, 719028, 719029, 719030, 719031, 719032);
INSERT INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES
(719009, 1, 0, 2, 0),
(719010, 1, 0, 2, 0),
(719011, 1, 0, 2, 0),
(719012, 1, 0, 2, 0),
(719013, 1, 0, 2, 0),
(719014, 1, 0, 2, 0),
(719015, 1, 0, 2, 0),
(719016, 1, 0, 2, 0),
(719017, 1, 0, 2, 0),
(719018, 1, 0, 2, 0),
(719019, 1, 0, 2, 0),
(719020, 1, 0, 2, 0),
(719021, 1, 0, 2, 0),
(719022, 1, 0, 2, 0),
(719023, 1, 0, 2, 0),
(719024, 1, 0, 2, 0),
(719025, 1, 0, 2, 0),
(719026, 5, 0, 2, 0),
(719027, 5, 0, 2, 0),
(719028, 5, 0, 2, 0),
(719029, 5, 0, 2, 0),
(719030, 5, 0, 2, 0),
(719031, 5, 0, 2, 0),
(719032, 5, 0, 2, 0);

DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` IN (9190050, 9190051, 9190052, 9190053, 9190054, 9190055, 9190056, 9190057, 9190058, 9190059, 9190060, 9190061, 9190062, 9190063, 9190064, 9190065, 9190066, 9190067, 9190068, 9190069, 9190070, 9190071, 9190072, 9190073);
INSERT INTO `npc_spellclick_spells` (`npc_entry`, `spell_id`, `cast_flags`, `user_type`) VALUES
(9190050, 46598, 1, 0),
(9190051, 46598, 1, 0),
(9190052, 46598, 1, 0),
(9190053, 46598, 1, 0),
(9190054, 46598, 1, 0),
(9190055, 46598, 1, 0),
(9190056, 46598, 1, 0),
(9190057, 46598, 1, 0),
(9190058, 46598, 1, 0),
(9190059, 46598, 1, 0),
(9190060, 46598, 1, 0),
(9190061, 46598, 1, 0),
(9190062, 46598, 1, 0),
(9190063, 46598, 1, 0),
(9190064, 46598, 1, 0),
(9190065, 46598, 1, 0),
(9190066, 46598, 1, 0),
(9190067, 46598, 1, 0),
(9190068, 46598, 1, 0),
(9190069, 46598, 1, 0),
(9190070, 46598, 1, 0),
(9190071, 46598, 1, 0),
(9190072, 46598, 1, 0),
(9190073, 46598, 1, 0);

DELETE FROM `creature_template_locale` WHERE `entry` IN (9190050, 9190051, 9190052, 9190053, 9190054, 9190055, 9190056, 9190057, 9190058, 9190059, 9190060, 9190061, 9190062, 9190063, 9190064, 9190065, 9190066, 9190067, 9190068, 9190069, 9190070, 9190071, 9190072, 9190073) AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`, `VerifiedBuild`) VALUES
(9190050, 'zhCN', '狼人划艇', '', 0),
(9190051, 'zhCN', '德莱尼小船', '', 0),
(9190052, 'zhCN', '巨魔划艇', '', 0),
(9190053, 'zhCN', '阿曼尼独木舟', '', 0),
(9190054, 'zhCN', '鲜血巨魔独木舟', '', 0),
(9190055, 'zhCN', '海象人船', '', 0),
(9190056, 'zhCN', '库尔提拉斯驳船', '', 0),
(9190057, 'zhCN', '阿拉索小船', '', 0),
(9190058, 'zhCN', '夜之子贡多拉', '', 0),
(9190059, 'zhCN', '巨魔大独木舟', '', 0),
(9190060, 'zhCN', '虚灵船', '', 0),
(9190061, 'zhCN', '仙灵小舟', '', 0),
(9190062, 'zhCN', '情人节爱心船', '', 0),
(9190063, 'zhCN', '地精冲浪板', '', 0),
(9190064, 'zhCN', '地精内河船', '', 0),
(9190065, 'zhCN', '幽灵渔艇', '', 0),
(9190066, 'zhCN', '联盟机械船', '', 0),
(9190067, 'zhCN', '维库幽灵船', '', 0),
(9190068, 'zhCN', '海盗船', '', 0),
(9190069, 'zhCN', '被遗忘者战舰', '', 0),
(9190070, 'zhCN', '联盟帆船', '', 0),
(9190071, 'zhCN', '部落帆船', '', 0),
(9190072, 'zhCN', '联盟旗舰', '', 0),
(9190073, 'zhCN', '库尔提拉斯战列舰', '', 0);

UPDATE `reborn_boat_catalog` SET `entry` = 9190050, `draft` = 1.0 WHERE `id` = 9;
UPDATE `reborn_boat_catalog` SET `entry` = 9190051, `draft` = 1.0 WHERE `id` = 10;
UPDATE `reborn_boat_catalog` SET `entry` = 9190052, `draft` = 1.0 WHERE `id` = 11;
UPDATE `reborn_boat_catalog` SET `entry` = 9190053, `draft` = 1.0 WHERE `id` = 12;
UPDATE `reborn_boat_catalog` SET `entry` = 9190054, `draft` = 1.5 WHERE `id` = 13;
UPDATE `reborn_boat_catalog` SET `entry` = 9190055, `draft` = 1.0 WHERE `id` = 14;
UPDATE `reborn_boat_catalog` SET `entry` = 9190056, `draft` = 1.5 WHERE `id` = 15;
UPDATE `reborn_boat_catalog` SET `entry` = 9190057, `draft` = 1.5 WHERE `id` = 16;
UPDATE `reborn_boat_catalog` SET `entry` = 9190058, `draft` = 1.0 WHERE `id` = 17;
UPDATE `reborn_boat_catalog` SET `entry` = 9190059, `draft` = 1.5 WHERE `id` = 18;
UPDATE `reborn_boat_catalog` SET `entry` = 9190060, `draft` = 1.0 WHERE `id` = 19;
UPDATE `reborn_boat_catalog` SET `entry` = 9190061, `draft` = 1.0 WHERE `id` = 20;
UPDATE `reborn_boat_catalog` SET `entry` = 9190062, `draft` = 1.0 WHERE `id` = 21;
UPDATE `reborn_boat_catalog` SET `entry` = 9190063, `draft` = 1.0 WHERE `id` = 22;
UPDATE `reborn_boat_catalog` SET `entry` = 9190064, `draft` = 1.5 WHERE `id` = 23;
UPDATE `reborn_boat_catalog` SET `entry` = 9190065, `draft` = 1.0 WHERE `id` = 24;
UPDATE `reborn_boat_catalog` SET `entry` = 9190066, `draft` = 1.0 WHERE `id` = 25;
UPDATE `reborn_boat_catalog` SET `entry` = 9190067, `draft` = 3.0 WHERE `id` = 26;
UPDATE `reborn_boat_catalog` SET `entry` = 9190068, `draft` = 3.0 WHERE `id` = 27;
UPDATE `reborn_boat_catalog` SET `entry` = 9190069, `draft` = 3.0 WHERE `id` = 28;
UPDATE `reborn_boat_catalog` SET `entry` = 9190070, `draft` = 3.0 WHERE `id` = 29;
UPDATE `reborn_boat_catalog` SET `entry` = 9190071, `draft` = 3.0 WHERE `id` = 30;
UPDATE `reborn_boat_catalog` SET `entry` = 9190072, `draft` = 3.0 WHERE `id` = 31;
UPDATE `reborn_boat_catalog` SET `entry` = 9190073, `draft` = 3.0 WHERE `id` = 32;
