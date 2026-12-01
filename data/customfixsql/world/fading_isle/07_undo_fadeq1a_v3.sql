-- 撤销 FADEQ1A V3：回到 V2 的位置和文字 (停服执行，acore_world)。
SET NAMES utf8mb4;
UPDATE `creature` SET `position_x` = 369.422, `position_y` = -3362.222, `position_z` = -8.279, `orientation` = 0.5501, `wander_distance` = 3, `MovementType` = 1 WHERE `id1` = 9270106 AND `map` = 907 AND `Comment` = 'FADEQ1A 9270106';
UPDATE `quest_poi_points` SET `X` = 369, `Y` = -3362 WHERE `QuestID` = 927011 AND `Idx1` = 1;
UPDATE `quest_template` SET `LogDescription` = '到锯齿海岸击杀咸鳍头目。', `QuestDescription` = '鱼人不会自己想到去挖石头。有个大个子在领着它们，水手们叫它咸鳍头目。$B$B它待在锯齿海岸最南头靠水的地方。这家伙比手下结实得多，带足药水和面包再去。' WHERE `ID` = 927011;
UPDATE `quest_template_locale` SET `Objectives` = '到锯齿海岸击杀咸鳍头目。', `Details` = '鱼人不会自己想到去挖石头。有个大个子在领着它们，水手们叫它咸鳍头目。$B$B它待在锯齿海岸最南头靠水的地方。这家伙比手下结实得多，带足药水和面包再去。' WHERE `ID` = 927011 AND `locale` = 'zhCN';
