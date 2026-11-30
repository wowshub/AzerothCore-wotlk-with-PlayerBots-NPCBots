-- GIL8D V1 安装前检查(只读，acore_world)。应为 1、1。
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 42141) AS grunt_template_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 26706) AS quest_must_be_1;
