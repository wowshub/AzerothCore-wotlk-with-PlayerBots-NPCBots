-- GIL8B V1 安装前检查(只读，acore_world)。最后一行应为 0、1、1、1。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (9196511, 9196512) AND `name` NOT IN ('Forsaken Defender 被遗忘者守军', 'Gilneas Militia 吉尔尼斯民兵')) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 38218) AS liam_must_be_1,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 195578) AS gate_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 24904) AS quest_must_be_1;
