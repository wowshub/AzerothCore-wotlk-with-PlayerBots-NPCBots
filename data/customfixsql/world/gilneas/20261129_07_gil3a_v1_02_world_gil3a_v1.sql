-- GIL3A V1 (Claude) - 吉尔尼斯第三批前半：监狱线 5 个任务 + 第二批任务接续。前提：GIL2B V1 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。
-- 重装 GIL2B 的 SQL 会断开接续，需要再执行本文件。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature_template` WHERE `entry` IN (35077, 50371, 9214154);
INSERT INTO `creature_template` (`entry`, `name`, `subname`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `rank`, `DamageModifier`, `BaseAttackTime`, `RangeAttackTime`, `unit_class`, `unit_flags`, `unit_flags2`, `type`, `lootid`, `mingold`, `maxgold`, `AIName`, `MovementType`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `ExperienceModifier`, `RegenHealth`, `flags_extra`) VALUES
(35077, 'Lord Darius Crowley 达利乌斯·克罗雷领主', '', 10, 10, 0, 11, 2, 1, 1.14286, 0, 1, 2000, 2000, 1, 770, 2048, 7, 0, 0, 0, '', 0, 1, 1, 1, 0, 1, 0),
(50371, 'Captain Broderick 布罗德里克队长', '', 10, 10, 0, 11, 2, 1, 1.14286, 0, 1, 2000, 2000, 1, 770, 2048, 7, 0, 0, 0, '', 0, 1, 1, 1, 0, 1, 0),
(9214154, 'Rooftop Held 坚守屋顶', '', 1, 1, 0, 35, 0, 1, 1.14286, 0, 1, 2000, 2000, 1, 33554432, 2048, 10, 0, 0, 0, '', 0, 1, 1, 1, 0, 1, 128);
DELETE FROM `creature_template_locale` WHERE `entry` IN (35077, 50371, 9214154) AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES
(35077, 'zhCN', '达利乌斯·克罗雷领主', ''),
(50371, 'zhCN', '布罗德里克队长', ''),
(9214154, 'zhCN', '坚守屋顶', '');
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (35077, 50371, 9214154);
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES
(35077, 0, 712035, 1, 1),
(50371, 0, 712020, 1, 1),
(9214154, 0, 11686, 1, 1);
DELETE FROM `creature_model_info` WHERE `DisplayID` = 712035;
INSERT INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES
(712035, 0.306, 1.5, 0, 0);
DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (35077, 50371, 9214154);
INSERT INTO `creature_equip_template` (`CreatureID`, `ID`, `ItemID1`, `ItemID2`, `ItemID3`) VALUES
(50371, 1, 12944, 2445, 0);
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` LIKE 'GIL3A %';
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 50371, 12654, 1, 1, 1, -1755.070, 1418.040, 24.114, 0.3491, 120, 0, 0, 'GIL3A 50371'),
(@g + 2, 35077, 12654, 1, 1, 0, -1679.730, 1442.120, 52.370, 0.7505, 120, 0, 0, 'GIL3A 35077');
UPDATE `creature_template` SET `npcflag` = `npcflag` | 2 WHERE `entry` = 35115;
DELETE FROM `quest_template` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129);
DELETE FROM `quest_template_addon` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129);
DELETE FROM `quest_offer_reward` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129);
DELETE FROM `quest_request_items` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129);
DELETE FROM `quest_template_locale` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129) AND `locale` = 'zhCN';
DELETE FROM `quest_offer_reward_locale` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129) AND `locale` = 'zhCN';
DELETE FROM `quest_request_items_locale` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129) AND `locale` = 'zhCN';
INSERT INTO `quest_template` (`ID`, `QuestType`, `QuestLevel`, `MinLevel`, `QuestSortID`, `RewardNextQuest`, `RewardXPDifficulty`, `RewardMoney`, `Flags`, `AllowableRaces`, `LogTitle`, `LogDescription`, `QuestDescription`, `QuestCompletionLog`, `RequiredNpcOrGo1`, `RequiredNpcOrGoCount1`, `ObjectiveText1`, `RequiredNpcOrGo2`, `RequiredNpcOrGoCount2`, `ObjectiveText2`) VALUES
(14157, 2, 4, 1, 4755, 28850, 1, 25, 0, 0, 'Old Divisions 旧日恩怨', '跟吉尔尼斯城石卫监狱里的布罗德里克队长谈一谈。', '达利乌斯·克罗雷领主有过许多称呼。叛军。叛徒。恐怖分子。$B$B内战之前，我称他为……朋友。$B$B他起兵反抗我，我从未因此责怪他。一道石墙把他的土地和人民与吉尔尼斯隔开……可我们别无选择。$B$B无论如何……现在我们需要的正是克罗雷这样的人。$B$B进入石卫监狱，向布罗德里克队长打听克罗雷的下落。我本想派自己人去，可旧怨还没有化解。$B$BLord Darius Crowley has been called many things. Rebel. Traitor. Terrorist.$B$BBefore the civil war I called him... friend.$B$BI never blamed him for leading an insurrection against me. His land and people were separated from Gilneas by a stone wall... but we had no choice.$B$BRegardless... Crowley is exactly the type of person we need now.$B$BEnter Stoneward Prison and ask Captain Broderick about Crowley''s whereabouts. I''d send my own men, but there''s still bad blood.', '', 0, 0, '', 0, 0, ''),
(24930, 2, 4, 1, 4755, 0, 4, 60, 0, 0, 'While You''re At It 顺手的事', '杀死5只血牙狼人。', '格雷迈恩国王想让你冒着生命危险去救一个出了名的叛徒，我没意见。$B$B既然你要出去，那就顺便做点有用的事，把这些该死的跳蚤袋子杀掉几只。$B$BFine by me if King Greymane wants you to risk your life to rescue a known traitor.$B$BDo me a favor and do something useful while you''re out there and kill these cursed fleabags.', '', 35118, 5, '', 0, 0, ''),
(28850, 2, 4, 1, 4755, 14154, 1, 25, 0, 0, 'The Prison Rooftop 监狱屋顶', '到石卫监狱楼上跟达利乌斯·克罗雷领主谈一谈。', '我真不明白国王为什么要浪费时间去救他那条命。你要是愿意拼上性命，那就请便吧。$B$B克罗雷和他的手下躲在楼上，说不定正在密谋对付国王呢！$B$BI don''t understand why the king wants to waste time saving his hide, but if you want to risk your life, then be my guest.$B$BCrowley and his men are holed up upstairs, probably plotting against the king as we speak!', '', 0, 0, '', 0, 0, ''),
(14154, 2, 4, 1, 4755, 26129, 5, 100, 0, 0, 'By the Skin of His Teeth 命悬一线', '在监狱屋顶挡住狼人2分钟，并杀死10只狼人幼崽。', '有只脏兮兮的跳蚤袋子把邓普西伤得不轻。不替他止住血，我们没法挪动他。$B$B帮我们挡住这些杂种。只要几分钟就够了，$G兄弟:姐妹;！$B$BOne of those mangy fleabags got Dempsey real good. We cannot move him until we stabilize his bleeding.$B$BGive us a hand holding back these mongrels. A couple of minutes is all we need, $Gbrother:sister;!', '', 35456, 10, '', 9214154, 1, '坚守屋顶2分钟'),
(26129, 2, 4, 1, 4755, 0, 1, 25, 0, 0, 'Brothers In Arms 手足同袍', '到吉尔尼斯城军事区跟吉恩·格雷迈恩国王谈一谈。', '听着，$N。内战以来，我头一次赞同格雷迈恩。现在该放下我们的争执了。$B$B这些野兽根本不在乎你是叛军还是王党。$B$B替我给格雷迈恩带个话：我的人会加入他。$B$B离这儿不远，约书亚家的地窖里有个安全屋。我的弟兄们在那里藏了一些重炮。$B$B告诉国王，我的军火库现在听他调遣。$B$BListen, $n. For the first time since the civil war I agree with Greymane. Now is the time to put aside our quarrel.$B$BIt sure doesn''t look like these beasts care much whether you''re a rebel or a royal.$B$BSend word back to Greymane. My men will join his.$B$BThere''s a safehouse not far from here, in Josiah''s cellar. My lads stashed some heavy artillery there.$B$BTell our king that my arsenals are now at his disposal.', '', 0, 0, '', 0, 0, '');
INSERT INTO `quest_template_addon` (`ID`, `PrevQuestID`, `AllowableClasses`) VALUES
(14157, 0, 0),
(24930, 0, 0),
(28850, 14157, 0),
(14154, 28850, 0),
(26129, 14154, 0);
INSERT INTO `quest_template_locale` (`ID`, `locale`, `Title`, `Details`, `Objectives`, `ObjectiveText1`, `ObjectiveText2`) VALUES
(14157, 'zhCN', '旧日恩怨', '达利乌斯·克罗雷领主有过许多称呼。叛军。叛徒。恐怖分子。$B$B内战之前，我称他为……朋友。$B$B他起兵反抗我，我从未因此责怪他。一道石墙把他的土地和人民与吉尔尼斯隔开……可我们别无选择。$B$B无论如何……现在我们需要的正是克罗雷这样的人。$B$B进入石卫监狱，向布罗德里克队长打听克罗雷的下落。我本想派自己人去，可旧怨还没有化解。', '跟吉尔尼斯城石卫监狱里的布罗德里克队长谈一谈。', '', ''),
(24930, 'zhCN', '顺手的事', '格雷迈恩国王想让你冒着生命危险去救一个出了名的叛徒，我没意见。$B$B既然你要出去，那就顺便做点有用的事，把这些该死的跳蚤袋子杀掉几只。', '杀死5只血牙狼人。', '', ''),
(28850, 'zhCN', '监狱屋顶', '我真不明白国王为什么要浪费时间去救他那条命。你要是愿意拼上性命，那就请便吧。$B$B克罗雷和他的手下躲在楼上，说不定正在密谋对付国王呢！', '到石卫监狱楼上跟达利乌斯·克罗雷领主谈一谈。', '', ''),
(14154, 'zhCN', '命悬一线', '有只脏兮兮的跳蚤袋子把邓普西伤得不轻。不替他止住血，我们没法挪动他。$B$B帮我们挡住这些杂种。只要几分钟就够了，$G兄弟:姐妹;！', '在监狱屋顶挡住狼人2分钟，并杀死10只狼人幼崽。', '', '坚守屋顶2分钟'),
(26129, 'zhCN', '手足同袍', '听着，$N。内战以来，我头一次赞同格雷迈恩。现在该放下我们的争执了。$B$B这些野兽根本不在乎你是叛军还是王党。$B$B替我给格雷迈恩带个话：我的人会加入他。$B$B离这儿不远，约书亚家的地窖里有个安全屋。我的弟兄们在那里藏了一些重炮。$B$B告诉国王，我的军火库现在听他调遣。', '到吉尔尼斯城军事区跟吉恩·格雷迈恩国王谈一谈。', '', '');
INSERT INTO `quest_offer_reward` (`ID`, `Emote1`, `RewardText`) VALUES
(14157, 1, '格雷迈恩想救克罗雷？他疯了吗？$B$BGreymane wants to save Crowley?  Has he gone mad?'),
(24930, 1, '要不是亲眼看见你宰了几只脏东西，我还以为我交代的事你没办呢。$B$B看样子，我们连它们的零头都没打掉。$B$BIf I hadn''t seen you kill a few of the mangy things with my own eyes, I''d think you did not complete the task I asked of you.$B$BIt looks like we''re hardly putting a dent in their numbers.'),
(28850, 1, '格雷迈恩说得对。这些野兽才不管我们的政治立场。$B$B吉尔尼斯必须团结一致。$B$BGreymane''s right.  These beasts do not give a damn about our politics.$B$BGilneas needs to stand together.'),
(14154, 1, '我们成功了，$N。多亏了你，一个好人活了下来。$B$BWe did it, $N.  Thanks to you a good man has survived.'),
(26129, 1, '叛军军火库？就在我自己的城里？$B$B克罗雷这家伙到底想干什么？$B$BRebel arsenals?  In my own city?$B$BWhat in the bloody hell was Crowley up to?');
INSERT INTO `quest_offer_reward_locale` (`ID`, `locale`, `RewardText`) VALUES
(14157, 'zhCN', '格雷迈恩想救克罗雷？他疯了吗？'),
(24930, 'zhCN', '要不是亲眼看见你宰了几只脏东西，我还以为我交代的事你没办呢。$B$B看样子，我们连它们的零头都没打掉。'),
(28850, 'zhCN', '格雷迈恩说得对。这些野兽才不管我们的政治立场。$B$B吉尔尼斯必须团结一致。'),
(14154, 'zhCN', '我们成功了，$N。多亏了你，一个好人活了下来。'),
(26129, 'zhCN', '叛军军火库？就在我自己的城里？$B$B克罗雷这家伙到底想干什么？');
INSERT INTO `quest_request_items` (`ID`, `EmoteOnComplete`, `EmoteOnIncomplete`, `CompletionText`) VALUES
(14154, 0, 0, '快撑住了！小心点，不然我们会失去他！$B$BGetting there!  Careful or we''ll lose him!'),
(24930, 0, 0, '什么事，$N？$B$BWhat is it then, $N?');
INSERT INTO `quest_request_items_locale` (`ID`, `locale`, `CompletionText`) VALUES
(14154, 'zhCN', '快撑住了！小心点，不然我们会失去他！'),
(24930, 'zhCN', '什么事，$N？');
DELETE FROM `creature_queststarter` WHERE `quest` IN (14157, 24930, 28850, 14154, 26129);
INSERT INTO `creature_queststarter` (`id`, `quest`) VALUES
(35077, 14154),
(35077, 26129),
(35112, 14157),
(35115, 24930),
(50371, 28850);
DELETE FROM `creature_questender` WHERE `quest` IN (14157, 24930, 28850, 14154, 26129);
INSERT INTO `creature_questender` (`id`, `quest`) VALUES
(35077, 14154),
(35077, 28850),
(35112, 26129),
(35115, 24930),
(50371, 14157);
DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 19 AND `SourceEntry` = 24930;
INSERT INTO `conditions` (`SourceTypeOrReferenceId`, `SourceGroup`, `SourceEntry`, `SourceId`, `ElseGroup`, `ConditionTypeOrReference`, `ConditionTarget`, `ConditionValue1`, `ConditionValue2`, `ConditionValue3`, `NegativeCondition`, `ErrorType`, `ErrorTextId`, `ScriptName`, `Comment`) VALUES
(19, 0, 24930, 0, 0, 47, 0, 14157, 74, 0, 0, 0, 0, '', 'GIL3A offer once Old Divisions is taken');
UPDATE `quest_template` SET `RewardNextQuest` = 14266 WHERE `ID` = 14265;
UPDATE `quest_template` SET `RewardNextQuest` = 14286 WHERE `ID` = 14266;
UPDATE `quest_template` SET `RewardNextQuest` = 14272 WHERE `ID` = 14269;
UPDATE `quest_template` SET `RewardNextQuest` = 14285 WHERE `ID` = 14272;
UPDATE `quest_template` SET `RewardNextQuest` = 14274 WHERE `ID` = 14273;
UPDATE `quest_template` SET `RewardNextQuest` = 14287 WHERE `ID` = 14274;
UPDATE `quest_template` SET `RewardNextQuest` = 14276 WHERE `ID` = 14275;
UPDATE `quest_template` SET `RewardNextQuest` = 14290 WHERE `ID` = 14276;
UPDATE `quest_template` SET `RewardNextQuest` = 14281 WHERE `ID` = 14277;
UPDATE `quest_template` SET `RewardNextQuest` = 14288 WHERE `ID` = 14281;
UPDATE `quest_template` SET `RewardNextQuest` = 14279 WHERE `ID` = 14278;
UPDATE `quest_template` SET `RewardNextQuest` = 14289 WHERE `ID` = 14279;
UPDATE `quest_template` SET `RewardNextQuest` = 14283 WHERE `ID` = 14280;
UPDATE `quest_template` SET `RewardNextQuest` = 14291 WHERE `ID` = 14283;
UPDATE `quest_template` SET `RewardNextQuest` = 14157 WHERE `ID` IN (14286, 14285, 14287, 14290, 14288, 14289, 14291, 9214286);
UPDATE `quest_template_addon` SET `NextQuestID` = 14157 WHERE `ID` IN (14286, 14285, 14287, 14290, 14288, 14289, 14291, 9214286);
DELETE FROM `quest_poi` WHERE `QuestID` IN (14157, 24930, 28850, 14154, 26129);
DELETE FROM `quest_poi_points` WHERE `QuestID` IN (14157, 24930, 28850, 14154, 26129);
INSERT INTO `quest_poi` (`QuestID`, `id`, `ObjectiveIndex`, `MapID`, `WorldMapAreaId`, `Floor`, `Priority`, `Flags`) VALUES
(14157, 0, -1, 12654, 20431, 0, 0, 1),
(24930, 0, -1, 12654, 20431, 0, 0, 1),
(24930, 1, 0, 12654, 20431, 0, 0, 1),
(28850, 0, -1, 12654, 20431, 0, 0, 1),
(14154, 0, -1, 12654, 20431, 0, 0, 1),
(14154, 1, 0, 12654, 20431, 0, 0, 1),
(26129, 0, -1, 12654, 20431, 0, 0, 1);
INSERT INTO `quest_poi_points` (`QuestID`, `Idx1`, `Idx2`, `X`, `Y`) VALUES
(14157, 0, 0, -1755, 1418),
(24930, 0, 0, -1767, 1353),
(24930, 1, 0, -1768, 1384),
(24930, 1, 1, -1682, 1384),
(24930, 1, 2, -1682, 1450),
(24930, 1, 3, -1768, 1450),
(28850, 0, 0, -1680, 1442),
(14154, 0, 0, -1680, 1442),
(14154, 1, 0, -1695, 1432),
(14154, 1, 1, -1665, 1432),
(14154, 1, 2, -1665, 1462),
(14154, 1, 3, -1695, 1462),
(26129, 0, 0, -1768, 1348);
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (35077, 50371, 9214154)) AS creature_template_must_be_3,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` LIKE 'GIL3A %') AS creature_must_be_2,
       (SELECT COUNT(*) FROM `creature_model_info` WHERE `DisplayID` = 712035) AS creature_model_info_must_be_1,
       (SELECT COUNT(*) FROM `creature_template_model` WHERE `CreatureID` IN (35077, 50371, 9214154)) AS creature_template_model_must_be_3,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (14157, 24930, 28850, 14154, 26129)) AS quest_template_must_be_5,
       (SELECT COUNT(*) FROM `creature_queststarter` WHERE `quest` IN (14157, 24930, 28850, 14154, 26129)) AS creature_queststarter_must_be_5,
       (SELECT COUNT(*) FROM `creature_questender` WHERE `quest` IN (14157, 24930, 28850, 14154, 26129)) AS creature_questender_must_be_5,
       (SELECT COUNT(*) FROM `conditions` WHERE `SourceTypeOrReferenceId` = 19 AND `SourceEntry` = 24930) AS conditions_must_be_1,
       (SELECT COUNT(*) FROM `quest_poi` WHERE `QuestID` IN (14157, 24930, 28850, 14154, 26129)) AS quest_poi_must_be_7,
       (SELECT COUNT(*) FROM `quest_template_addon` WHERE `ID` IN (14286, 14285, 14287, 14290, 14288, 14289, 14291, 9214286) AND `NextQuestID` = 14157) AS class_quests_lead_on_must_be_8;
