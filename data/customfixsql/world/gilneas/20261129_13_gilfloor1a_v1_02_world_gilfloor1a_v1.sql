-- GILFLOOR1A V1 (Claude) - 克罗雷领主和狂暴猎手回到大教堂内的原版位置。前提：GIL4A V1 已装，并已覆盖本包的 vmaps / mmaps。
-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。重装 GIL4A 的 SQL 后需要再执行本文件。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL4A 35627';
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 35627, 12654, 1, 1, 0, -1552.230, 1566.480, 29.271, 0.7036, 30, 0, 0, 'GIL4A 35627'),
(@g + 2, 35627, 12654, 1, 1, 0, -1603.010, 1530.480, 29.280, 2.2900, 30, 0, 0, 'GIL4A 35627'),
(@g + 3, 35627, 12654, 1, 1, 0, -1597.550, 1535.830, 29.276, 0.4460, 30, 0, 0, 'GIL4A 35627'),
(@g + 4, 35627, 12654, 1, 1, 0, -1580.630, 1524.780, 29.279, 4.7822, 30, 0, 0, 'GIL4A 35627'),
(@g + 5, 35627, 12654, 1, 1, 0, -1595.380, 1512.050, 29.295, 1.5708, 30, 0, 0, 'GIL4A 35627'),
(@g + 6, 35627, 12654, 1, 1, 0, -1586.360, 1507.820, 29.279, 1.8326, 30, 0, 0, 'GIL4A 35627'),
(@g + 7, 35627, 12654, 1, 1, 0, -1586.750, 1540.690, 29.277, 3.8746, 30, 0, 0, 'GIL4A 35627'),
(@g + 8, 35627, 12654, 1, 1, 0, -1571.540, 1537.550, 29.263, 4.9742, 30, 0, 0, 'GIL4A 35627'),
(@g + 9, 35627, 12654, 1, 1, 0, -1601.520, 1520.150, 29.297, 0.8203, 30, 0, 0, 'GIL4A 35627'),
(@g + 10, 35627, 12654, 1, 1, 0, -1609.700, 1527.160, 29.279, 5.9690, 30, 0, 0, 'GIL4A 35627'),
(@g + 11, 35627, 12654, 1, 1, 0, -1561.540, 1553.110, 29.279, 3.2987, 30, 0, 0, 'GIL4A 35627');
UPDATE `creature` SET `position_x` = -1619.700, `position_y` = 1498.030, `position_z` = 32.850, `orientation` = 0.7854 WHERE `map` = 12654 AND `id1` = 35566 AND `Comment` = 'GIL4A 35566';
UPDATE `quest_template` SET `LogDescription` = REPLACE(`LogDescription`, '到光明黎明大教堂门前广场跟达利乌斯·克罗雷领主谈一谈。', '到光明黎明大教堂里跟达利乌斯·克罗雷领主谈一谈。') WHERE `ID` = 14221;
UPDATE `quest_template_locale` SET `Objectives` = REPLACE(`Objectives`, '到光明黎明大教堂门前广场跟达利乌斯·克罗雷领主谈一谈。', '到光明黎明大教堂里跟达利乌斯·克罗雷领主谈一谈。') WHERE `ID` = 14221;
UPDATE `quest_template` SET `QuestDescription` = REPLACE(`QuestDescription`, '撤到大教堂门前，向头儿报到。', '撤进大教堂，向头儿报到。') WHERE `ID` = 14221;
UPDATE `quest_template_locale` SET `Details` = REPLACE(`Details`, '撤到大教堂门前，向头儿报到。', '撤进大教堂，向头儿报到。') WHERE `ID` = 14221;
UPDATE `quest_offer_reward` SET `RewardText` = REPLACE(`RewardText`, '该撤到教堂门前重整了。', '该撤进教堂重整了。') WHERE `ID` = 14218;
UPDATE `quest_offer_reward_locale` SET `RewardText` = REPLACE(`RewardText`, '该撤到教堂门前重整了。', '该撤进教堂重整了。') WHERE `ID` = 14218;
DELETE FROM `quest_poi_points` WHERE `QuestID` IN (14221, 14222);
INSERT INTO `quest_poi_points` (`QuestID`, `Idx1`, `Idx2`, `X`, `Y`) VALUES
(14221, 0, 0, -1620, 1498),
(14222, 0, 0, -1620, 1498),
(14222, 1, 0, -1610, 1508),
(14222, 1, 1, -1552, 1508),
(14222, 1, 2, -1552, 1566),
(14222, 1, 3, -1610, 1566);
SELECT (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL4A 35627') AS frenzied_must_be_11,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `id1` = 35566 AND ROUND(`position_x`) = -1620) AS crowley_inside_must_be_1;
