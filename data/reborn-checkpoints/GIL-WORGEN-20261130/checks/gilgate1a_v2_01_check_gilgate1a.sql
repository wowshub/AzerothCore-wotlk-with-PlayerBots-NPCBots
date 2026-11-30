-- GILGATE1A：安装前检查(只读)。在 acore_world 执行。
SET NAMES utf8mb4;
SELECT '1 狼人城门模型已装(GIL2A V4)，应为 1' AS item, COUNT(*) AS result FROM `gameobject_template` WHERE `entry` = 195581 AND `displayId` = 712003
UNION ALL SELECT '2 新物体编号被别人占用，应为 0', COUNT(*) FROM `gameobject_template` WHERE `entry` = 9195581 AND `name` NOT IN ('Gilneas City Gate 吉尔尼斯城门(军事区南桥)', 'Gilneas City Gate 吉尔尼斯城门(军事区)')
UNION ALL SELECT '3 吉尔尼斯墓地点(GIL1A)，应为 13', COUNT(*) FROM `game_graveyard` WHERE `ID` BETWEEN 127000 AND 127012 AND `Map` = 12654
UNION ALL SELECT '4 墓地区域链接(GIL1A)，应为 17', COUNT(*) FROM `graveyard_zone` WHERE `ID` BETWEEN 127000 AND 127012
UNION ALL SELECT '5 原有灵魂医者(GIL1A)，应为 7', COUNT(*) FROM `creature` WHERE `map` = 12654 AND `id1` = 6491 AND `Comment` <> 'GILGATE1A healer';
