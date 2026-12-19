-- WFORGE2A: move the 11 Worldforged chests to NEW template entries (old + 100), so the client has never cached them as type 10.
-- Spawn ids (gameobject.guid) do not change, so the per-character "already taken" ledger stays valid.
DROP TEMPORARY TABLE IF EXISTS `tmp_wf_t`;
CREATE TEMPORARY TABLE `tmp_wf_t` AS SELECT * FROM `gameobject_template` WHERE `entry` BETWEEN 9301101 AND 9301111;
UPDATE `tmp_wf_t` SET `entry` = `entry` + 100, `Data1` = `Data1` + 100;
INSERT INTO `gameobject_template` SELECT * FROM `tmp_wf_t`;

DROP TEMPORARY TABLE IF EXISTS `tmp_wf_l`;
CREATE TEMPORARY TABLE `tmp_wf_l` AS SELECT * FROM `gameobject_loot_template` WHERE `Entry` BETWEEN 9301101 AND 9301111;
UPDATE `tmp_wf_l` SET `Entry` = `Entry` + 100;
INSERT INTO `gameobject_loot_template` SELECT * FROM `tmp_wf_l`;

DROP TEMPORARY TABLE IF EXISTS `tmp_wf_loc`;
CREATE TEMPORARY TABLE `tmp_wf_loc` AS SELECT * FROM `gameobject_template_locale` WHERE `entry` BETWEEN 9301101 AND 9301111;
UPDATE `tmp_wf_loc` SET `entry` = `entry` + 100;
INSERT INTO `gameobject_template_locale` SELECT * FROM `tmp_wf_loc`;

UPDATE `gameobject` SET `id` = `id` + 100 WHERE `id` BETWEEN 9301101 AND 9301111;

DELETE FROM `gameobject_template_locale` WHERE `entry` BETWEEN 9301101 AND 9301111;
DELETE FROM `gameobject_loot_template` WHERE `Entry` BETWEEN 9301101 AND 9301111;
DELETE FROM `gameobject_template` WHERE `entry` BETWEEN 9301101 AND 9301111;

-- check: 11 / 11 / 11 / 0
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` BETWEEN 9301201 AND 9301211 AND `type` = 3) AS templates,
       (SELECT COUNT(*) FROM `gameobject_loot_template` WHERE `Entry` BETWEEN 9301201 AND 9301211) AS loot,
       (SELECT COUNT(*) FROM `gameobject` WHERE `id` BETWEEN 9301201 AND 9301211) AS spawns,
       (SELECT COUNT(*) FROM `gameobject` WHERE `id` BETWEEN 9301101 AND 9301111) AS old_spawns_left;
