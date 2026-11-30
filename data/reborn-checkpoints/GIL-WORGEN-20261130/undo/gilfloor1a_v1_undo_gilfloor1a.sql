-- 撤销 GILFLOOR1A：停 worldserver，在 acore_world 执行；另把撤销目录里的 vmaps / mmaps 覆盖回去。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL4A 35627';
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 35627, 12654, 1, 1, 0, -1502.000, 1604.000, 20.810, 0.7036, 30, 0, 0, 'GIL4A 35627'),
(@g + 2, 35627, 12654, 1, 1, 0, -1524.000, 1626.000, 20.926, 2.7031, 30, 0, 0, 'GIL4A 35627'),
(@g + 3, 35627, 12654, 1, 1, 0, -1568.000, 1594.000, 28.294, 2.2900, 30, 0, 0, 'GIL4A 35627'),
(@g + 4, 35627, 12654, 1, 1, 0, -1550.000, 1564.000, 29.343, 1.5326, 30, 0, 0, 'GIL4A 35627'),
(@g + 5, 35627, 12654, 1, 1, 0, -1502.000, 1584.000, 21.601, 0.4460, 30, 0, 0, 'GIL4A 35627'),
(@g + 6, 35627, 12654, 1, 1, 0, -1512.000, 1568.000, 23.956, 4.7822, 30, 0, 0, 'GIL4A 35627'),
(@g + 7, 35627, 12654, 1, 1, 0, -1562.000, 1612.000, 20.810, 1.5708, 30, 0, 0, 'GIL4A 35627'),
(@g + 8, 35627, 12654, 1, 1, 0, -1506.000, 1612.000, 20.810, 1.8326, 30, 0, 0, 'GIL4A 35627'),
(@g + 9, 35627, 12654, 1, 1, 0, -1516.000, 1622.000, 20.826, 3.8746, 30, 0, 0, 'GIL4A 35627'),
(@g + 10, 35627, 12654, 1, 1, 0, -1552.000, 1622.000, 20.926, 4.9742, 30, 0, 0, 'GIL4A 35627'),
(@g + 11, 35627, 12654, 1, 1, 0, -1558.000, 1618.000, 20.969, 3.4383, 30, 0, 0, 'GIL4A 35627');
UPDATE `creature` SET `position_x` = -1534.000, `position_y` = 1594.000, `position_z` = 26.468, `orientation` = 0.3029 WHERE `map` = 12654 AND `id1` = 35566 AND `Comment` = 'GIL4A 35566';
UPDATE `quest_template` SET `LogDescription` = REPLACE(`LogDescription`, '到光明黎明大教堂里跟达利乌斯·克罗雷领主谈一谈。', '到光明黎明大教堂门前广场跟达利乌斯·克罗雷领主谈一谈。') WHERE `ID` = 14221;
UPDATE `quest_template_locale` SET `Objectives` = REPLACE(`Objectives`, '到光明黎明大教堂里跟达利乌斯·克罗雷领主谈一谈。', '到光明黎明大教堂门前广场跟达利乌斯·克罗雷领主谈一谈。') WHERE `ID` = 14221;
UPDATE `quest_template` SET `QuestDescription` = REPLACE(`QuestDescription`, '撤进大教堂，向头儿报到。', '撤到大教堂门前，向头儿报到。') WHERE `ID` = 14221;
UPDATE `quest_template_locale` SET `Details` = REPLACE(`Details`, '撤进大教堂，向头儿报到。', '撤到大教堂门前，向头儿报到。') WHERE `ID` = 14221;
UPDATE `quest_offer_reward` SET `RewardText` = REPLACE(`RewardText`, '该撤进教堂重整了。', '该撤到教堂门前重整了。') WHERE `ID` = 14218;
UPDATE `quest_offer_reward_locale` SET `RewardText` = REPLACE(`RewardText`, '该撤进教堂重整了。', '该撤到教堂门前重整了。') WHERE `ID` = 14218;
DELETE FROM `quest_poi_points` WHERE `QuestID` IN (14221, 14222);
INSERT INTO `quest_poi_points` (`QuestID`, `Idx1`, `Idx2`, `X`, `Y`) VALUES
(14221, 0, 0, -1534, 1594),
(14222, 0, 0, -1534, 1594),
(14222, 1, 0, -1568, 1564),
(14222, 1, 1, -1502, 1564),
(14222, 1, 2, -1502, 1626),
(14222, 1, 3, -1568, 1626);
