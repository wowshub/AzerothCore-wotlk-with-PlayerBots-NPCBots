-- GIL3A V1 安装前检查(只读，acore_world)。最后一行应为 0、0、8、1、1。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (35077, 50371, 9214154) AND `name` NOT IN ('Lord Darius Crowley 达利乌斯·克罗雷领主', 'Captain Broderick 布罗德里克队长', 'Rooftop Held 坚守屋顶')) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129) AND `LogTitle` NOT IN ('Old Divisions 旧日恩怨', 'While You''re At It 顺手的事', 'The Prison Rooftop 监狱屋顶', 'By the Skin of His Teeth 命悬一线', 'Brothers In Arms 手足同袍')) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (14286, 14285, 14287, 14290, 14288, 14289, 14291, 9214286) AND `QuestSortID` = 4755) AS batch2_safety_quests_must_be_8,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 35115) AS godfrey_must_be_1,
       (SELECT COUNT(*) FROM `creature_model_info` WHERE `DisplayID` = 712020) AS broderick_look_must_be_1;
