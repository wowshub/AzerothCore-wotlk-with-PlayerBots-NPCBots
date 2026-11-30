-- 撤销 ZEPH1A (acore_world，停服执行)
DELETE FROM `creature` WHERE `map` = 12991 AND `Comment` = 'ZEPH1A healer';
DELETE FROM `graveyard_zone` WHERE `ID` BETWEEN 127100 AND 127103;
DELETE FROM `game_graveyard` WHERE `ID` BETWEEN 127100 AND 127103 AND `Map` = 12991;
DELETE FROM `game_tele` WHERE `name` IN ('ZephrasIsle', 'ZephrasSouth');
