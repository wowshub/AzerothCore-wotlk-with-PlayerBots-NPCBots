-- FADEQ1A V3 (Claude) - 咸鳍头目移到破船旁的平台。前提：FADEQ1A V2 已装。停 worldserver 后在 acore_world 执行，可重复执行。最后一行应为 1、1、1。
SET NAMES utf8mb4;
UPDATE `creature` SET `position_x` = 286.110, `position_y` = -3184.940, `position_z` = -6.360, `orientation` = 5.1400, `wander_distance` = 0, `MovementType` = 0 WHERE `id1` = 9270106 AND `map` = 907 AND `Comment` = 'FADEQ1A 9270106';
UPDATE `quest_poi_points` SET `X` = 286, `Y` = -3185 WHERE `QuestID` = 927011 AND `Idx1` = 1;
UPDATE `quest_template` SET `LogDescription` = '到锯齿海岸西南头搁浅的破船旁击杀咸鳍头目。', `QuestDescription` = '鱼人不会自己想到去挖石头。有个大个子在领着它们，水手们叫它咸鳍头目。$B$B它守在锯齿海岸西南头，那艘搁浅破船旁边的平地上。这家伙比手下结实得多，带足药水和面包再去。' WHERE `ID` = 927011;
UPDATE `quest_template_locale` SET `Objectives` = '到锯齿海岸西南头搁浅的破船旁击杀咸鳍头目。', `Details` = '鱼人不会自己想到去挖石头。有个大个子在领着它们，水手们叫它咸鳍头目。$B$B它守在锯齿海岸西南头，那艘搁浅破船旁边的平地上。这家伙比手下结实得多，带足药水和面包再去。' WHERE `ID` = 927011 AND `locale` = 'zhCN';
SELECT (SELECT COUNT(*) FROM `creature` WHERE `id1` = 9270106 AND `map` = 907 AND ABS(`position_x` - 286.11) < 0.1 AND ABS(`position_y` + 3184.94) < 0.1) AS chief_at_new_spot_must_be_1,
       (SELECT COUNT(*) FROM `quest_poi_points` WHERE `QuestID` = 927011 AND `Idx1` = 1 AND `X` = 286 AND `Y` = -3185) AS map_mark_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 927011 AND `LogDescription` = '到锯齿海岸西南头搁浅的破船旁击杀咸鳍头目。') AS quest_text_must_be_1;
