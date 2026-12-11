-- WORLD DATABASE. HOUSERT1A V1: three retail houses (trial).
SET NAMES utf8mb4;
REPLACE INTO `gameobject_template` (`entry`,`type`,`displayId`,`name`,`size`) VALUES (9231001,14,941301,'Founder''s Point cottage',1);
REPLACE INTO `reborn_housing_catalog` (`catalog_id`,`gobject_entry`,`name_zh`,`name_en`,`category`,`enabled`) VALUES (12001,9231001,'小型·创始者之地小屋','Founder''s Point cottage','house_s',1);
REPLACE INTO `reborn_housing_recipe` (`catalog_id`,`tier`,`gold_copper`,`m1_item`,`m1_count`,`m2_item`,`m2_count`,`m3_item`,`m3_count`,`source_zh`,`rarity`,`ways`) VALUES (12001,1,500000,4470,20,2835,20,0,0,'房屋建筑：石料和金属锭靠采矿或拍卖行，木料找商人',1,3);
REPLACE INTO `gameobject_template` (`entry`,`type`,`displayId`,`name`,`size`) VALUES (9231002,14,941302,'Exile''s Reach house',1);
REPLACE INTO `reborn_housing_catalog` (`catalog_id`,`gobject_entry`,`name_zh`,`name_en`,`category`,`enabled`) VALUES (12002,9231002,'中型·流放者之岛宅邸','Exile''s Reach house','house_m',1);
REPLACE INTO `reborn_housing_recipe` (`catalog_id`,`tier`,`gold_copper`,`m1_item`,`m1_count`,`m2_item`,`m2_count`,`m3_item`,`m3_count`,`source_zh`,`rarity`,`ways`) VALUES (12002,2,1000000,4470,40,2836,30,2841,10,'房屋建筑：石料和金属锭靠采矿或拍卖行，木料找商人',2,3);
REPLACE INTO `gameobject_template` (`entry`,`type`,`displayId`,`name`,`size`) VALUES (9231003,14,941303,'Gilneas townhouse',1);
REPLACE INTO `reborn_housing_catalog` (`catalog_id`,`gobject_entry`,`name_zh`,`name_en`,`category`,`enabled`) VALUES (12003,9231003,'大型·吉尔尼斯联排楼','Gilneas townhouse','house_l',1);
REPLACE INTO `reborn_housing_recipe` (`catalog_id`,`tier`,`gold_copper`,`m1_item`,`m1_count`,`m2_item`,`m2_count`,`m3_item`,`m3_count`,`source_zh`,`rarity`,`ways`) VALUES (12003,3,1500000,4470,60,2838,40,3575,20,'房屋建筑：石料和金属锭靠采矿或拍卖行，木料找商人',3,3);

-- WORLD DATABASE. HOUSEBASE2A V3: Redridge chapel foundation twin.
REPLACE INTO `gameobject_template` (`entry`,`type`,`displayId`,`name`,`size`) VALUES (9220607,14,941249,'HOUSEBASE 10607',1);
