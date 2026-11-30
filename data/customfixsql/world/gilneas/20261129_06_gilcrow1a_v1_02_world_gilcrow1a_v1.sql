-- GILCROW1A V1 (Claude) - 地图 12654 的吉尔尼斯乌鸦：收翅蹲地、允许离地飞行。停 worldserver，在 acore_world 执行，再启动。可重复执行。
-- 重装 GIL2A 或 GIL2B 的安装 SQL 会改回扑翅动作，需要再执行本文件。
SET NAMES utf8mb4;
UPDATE `creature_template_addon` SET `bytes1` = 1, `emote` = 0 WHERE `entry` = 50260;
UPDATE `creature_addon` SET `bytes1` = 1, `emote` = 0 WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 50260);
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 50260;
INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`, `Rooted`, `Chase`, `Random`, `InteractionPauseTimer`) VALUES
(50260, 1, 1, 1, 0, 0, 0, 0);
SELECT (SELECT COUNT(*) FROM `creature_template_addon` WHERE `entry` = 50260 AND `bytes1` = 1 AND `emote` = 0) AS template_pose_must_be_1,
       (SELECT COUNT(*) FROM `creature_addon` WHERE `bytes1` = 1 AND `emote` = 0 AND `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 50260)) AS spawn_pose_must_be_40,
       (SELECT COUNT(*) FROM `creature_template_movement` WHERE `CreatureId` = 50260 AND `Flight` = 1) AS flight_row_must_be_1;
