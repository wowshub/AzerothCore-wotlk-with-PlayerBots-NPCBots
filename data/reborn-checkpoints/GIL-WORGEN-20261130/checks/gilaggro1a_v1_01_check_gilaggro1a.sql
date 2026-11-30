-- GILAGGRO1A：安装前检查(只读)。在 acore_world 执行。
SET NAMES utf8mb4;
SELECT '1 第一批狼人刷新点(GIL2A)，应为 54' AS item, COUNT(*) AS result FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL2A 34884'
UNION ALL SELECT '2 第二批狼人刷新点(GIL2B)，应为 22', COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` IN ('GIL2B 35118', 'GIL2B 35456', 'GIL2B 35457', 'GIL2B 35916')
UNION ALL SELECT '3 狼人模板，应为 5', COUNT(*) FROM `creature_template` WHERE `entry` IN (34884, 35118, 35456, 35457, 35916);
