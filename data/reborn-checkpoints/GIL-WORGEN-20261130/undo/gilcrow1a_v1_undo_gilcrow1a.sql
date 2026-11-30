-- 撤销 GILCROW1A：停 worldserver，删除 lua_scripts/RebornGilneasCrows.lua，在 acore_world 执行本文件，再启动。
SET NAMES utf8mb4;
UPDATE `creature_template_addon` SET `bytes1` = 1, `emote` = 455 WHERE `entry` = 50260;
UPDATE `creature_addon` SET `bytes1` = 0, `emote` = 455 WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 50260);
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 50260;
