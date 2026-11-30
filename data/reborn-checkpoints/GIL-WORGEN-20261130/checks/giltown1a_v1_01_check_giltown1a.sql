-- GILTOWN1A 安装前检查(只读，acore_world)。结果应为 23、9。
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (914, 5492, 5517, 26329, 5484, 26330, 331, 906, 5506, 11867, 11865, 11866, 11069, 29194, 1198, 1668, 5510, 4231, 1291, 1295, 1294, 1213, 791)) AS npcs_found_must_be_23,
       (SELECT COUNT(DISTINCT `entry`) FROM `npc_vendor` WHERE `entry` IN (1198, 1668, 5510, 4231, 1291, 1295, 1294, 1213, 791)) AS vendors_with_goods_must_be_9;
