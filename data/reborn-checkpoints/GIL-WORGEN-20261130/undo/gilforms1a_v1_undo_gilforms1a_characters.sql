-- 撤销 GILFORMS1A(在 acore_characters 执行)。先删除 lua_scripts/RebornWorgenForms.lua 并停服。
-- 第一句收回种族 124 角色学到的“双形态”，第二句删掉记录表。
DELETE `s` FROM `character_spell` AS `s` JOIN `characters` AS `c` ON `c`.`guid` = `s`.`guid` WHERE `c`.`race` = 124 AND `s`.`spell` = 68996;
DROP TABLE IF EXISTS `reborn_worgen_forms`;
