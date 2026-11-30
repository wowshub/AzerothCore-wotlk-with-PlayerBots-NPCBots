-- 撤销 GIL1A (acore_world，停服执行)
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL1A healer';
DELETE FROM `graveyard_zone` WHERE `ID` BETWEEN 127000 AND 127012;
DELETE FROM `game_graveyard` WHERE `ID` BETWEEN 127000 AND 127012 AND `Map` = 12654;
DELETE FROM `game_tele` WHERE `name` = 'RetailGilneas';
