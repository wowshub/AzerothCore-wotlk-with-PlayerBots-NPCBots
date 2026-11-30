-- GILCROW1A：安装前检查(只读)。在 acore_world 执行。
SET NAMES utf8mb4;
SELECT '1 乌鸦模板(GIL2A)，应为 1' AS item, COUNT(*) AS result FROM `creature_template` WHERE `entry` = 50260 AND `type` = 1
UNION ALL SELECT '2 地图 12654 的乌鸦刷新(GIL2A + GIL2B)，应为 40', COUNT(*) FROM `creature` WHERE `map` = 12654 AND `id1` = 50260
UNION ALL SELECT '3 这些乌鸦的单体附加数据，应为 40', COUNT(*) FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 50260)
UNION ALL SELECT '4 别的来源写过飞行设置，应为 0', COUNT(*) FROM `creature_template_movement` WHERE `CreatureId` = 50260 AND `Flight` <> 1;
