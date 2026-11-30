-- GIL8C V1 安装前检查(只读，acore_world)。应为 1、12。
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 9210082) AS ship_template_must_be_1,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL8A 42141') AS grunts_must_be_12;
