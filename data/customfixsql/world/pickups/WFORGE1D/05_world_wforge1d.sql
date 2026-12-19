-- WFORGE1D: 世界锻造箱子改为"消耗型"(Data3=1),与原版破损的箱子 2843 和宝箱 990200 一致
UPDATE `gameobject_template` SET `Data3`=1 WHERE `entry` BETWEEN 9301101 AND 9301111 AND `type`=3;
SELECT COUNT(*) AS consumable_chests FROM `gameobject_template` WHERE `entry` BETWEEN 9301101 AND 9301111 AND `type`=3 AND `Data3`=1;
