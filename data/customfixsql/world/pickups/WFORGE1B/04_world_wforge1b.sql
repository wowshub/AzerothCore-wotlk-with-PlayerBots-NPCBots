-- WFORGE1B: 11 个世界锻造拾取点改回箱子(type 3 + gameobject_loot_template),点开显示战利品窗口
UPDATE `gameobject_template` SET `type`=3, `Data0`=57, `Data1`=`entry`, `Data2`=0, `Data3`=0, `Data10`=1, `ScriptName`='reborn_worldforged_chest' WHERE `entry` IN (9301101,9301102,9301103,9301104,9301105,9301106,9301107,9301108,9301109,9301110,9301111);
DELETE FROM `gameobject_loot_template` WHERE `Entry` IN (9301101,9301102,9301103,9301104,9301105,9301106,9301107,9301108,9301109,9301110,9301111);
INSERT INTO `gameobject_loot_template` (`Entry`,`Item`,`Reference`,`Chance`,`QuestRequired`,`LootMode`,`GroupId`,`MinCount`,`MaxCount`,`Comment`) VALUES
(9301101,1450513,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301102,450511,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301103,450983,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301104,450514,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301105,450512,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301106,521161,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301107,824385,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301108,824383,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301109,824382,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301110,450657,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot'),
(9301111,450513,0,100,0,1,0,1,1,'WFORGE1B worldforged chest loot');
DELETE FROM `reborn_pickup` WHERE `spawn_id` IN (6940013,6940032,6940063,6940319,6940345,6940368,6940503,6940832,6940835,6941326,6941333);
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (9301101,9301102,9301103,9301104,9301105,9301106,9301107,9301108,9301109,9301110,9301111) AND `type`=3 AND `Data0`=57) AS chests, (SELECT COUNT(*) FROM `gameobject_loot_template` WHERE `Entry` IN (9301101,9301102,9301103,9301104,9301105,9301106,9301107,9301108,9301109,9301110,9301111)) AS loot_rows, (SELECT COUNT(*) FROM `reborn_pickup` WHERE `spawn_id` IN (6940013,6940032,6940063,6940319,6940345,6940368,6940503,6940832,6940835,6941326,6941333)) AS pickup_rows_left;
