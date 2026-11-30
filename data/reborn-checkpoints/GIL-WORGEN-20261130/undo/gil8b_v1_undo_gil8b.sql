-- 撤销 GIL8B (停服执行，acore_world)
SET NAMES utf8mb4;
DELETE FROM `creature_template` WHERE `entry` IN (9196511, 9196512);
DELETE FROM `creature_template_locale` WHERE `entry` IN (9196511, 9196512) AND `locale` = 'zhCN';
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (9196511, 9196512);
DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (9196511, 9196512);
UPDATE `creature_template` SET `minlevel` = 15, `maxlevel` = 15, `faction` = 11, `npcflag` = 0, `unit_flags` = 770, `DamageModifier` = 1, `HealthModifier` = 1 WHERE `entry` = 38218;
UPDATE `creature_template` SET `unit_flags` = 512 WHERE `entry` IN (38331, 38420);
UPDATE `gameobject_template` SET `type` = 5 WHERE `entry` = 195578;
DELETE FROM `gameobject_template_addon` WHERE `entry` = 195578;
UPDATE `quest_template` SET `LogDescription` = '找城门边的克雷南·阿朗纳斯进入战场(或自己走过去)。在军事区击败腐血怪，然后赶到大教堂广场。' WHERE `ID` = 24904;
UPDATE `quest_template_locale` SET `Objectives` = '找城门边的克雷南·阿朗纳斯进入战场(或自己走过去)。在军事区击败腐血怪，然后赶到大教堂广场。' WHERE `ID` = 24904 AND `locale` = 'zhCN';
