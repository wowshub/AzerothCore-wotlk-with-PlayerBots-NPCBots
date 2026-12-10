-- NAVAL3A (world database): enemy gunboat 9190081 and flagship 9190082, made like the raider 9190080 from boat models. Safe to run twice.
SET NAMES utf8mb4;

DELETE FROM creature_template WHERE entry IN (9190081, 9190082);
DROP TEMPORARY TABLE IF EXISTS naval_ct;
CREATE TEMPORARY TABLE naval_ct LIKE creature_template;
INSERT INTO naval_ct SELECT * FROM creature_template WHERE entry = 9190064;
UPDATE naval_ct SET entry = 9190081, name = 'Blacksail Gunboat', subname = '', gossip_menu_id = 0, minlevel = 60, maxlevel = 60,
    faction = 14, npcflag = 0, speed_run = 1.9, unit_class = 1, VehicleId = 0, HealthModifier = 4, RegenHealth = 1,
    flags_extra = 64, AIName = '', ScriptName = 'npc_reborn_pirate_ship';
INSERT INTO creature_template SELECT * FROM naval_ct;
DELETE FROM naval_ct;
INSERT INTO naval_ct SELECT * FROM creature_template WHERE entry = 9190068;
UPDATE naval_ct SET entry = 9190082, name = 'Blacksail Flagship', subname = '', gossip_menu_id = 0, minlevel = 60, maxlevel = 60,
    faction = 14, npcflag = 0, speed_run = 1.5, unit_class = 1, VehicleId = 0, HealthModifier = 30, RegenHealth = 1,
    `rank` = 3, flags_extra = 64, AIName = '', ScriptName = 'npc_reborn_pirate_ship';
INSERT INTO creature_template SELECT * FROM naval_ct;
DROP TEMPORARY TABLE naval_ct;

DELETE FROM creature_template_model WHERE CreatureID IN (9190081, 9190082);
INSERT INTO creature_template_model (CreatureID, Idx, CreatureDisplayID, DisplayScale, Probability, VerifiedBuild)
SELECT 9190081, Idx, CreatureDisplayID, DisplayScale, Probability, VerifiedBuild FROM creature_template_model WHERE CreatureID = 9190064;
INSERT INTO creature_template_model (CreatureID, Idx, CreatureDisplayID, DisplayScale, Probability, VerifiedBuild)
SELECT 9190082, Idx, CreatureDisplayID, DisplayScale, Probability, VerifiedBuild FROM creature_template_model WHERE CreatureID = 9190068;

DELETE FROM creature_template_locale WHERE entry IN (9190081, 9190082) AND locale = 'zhCN';
INSERT INTO creature_template_locale (entry, locale, Name, Title, VerifiedBuild) VALUES
(9190081, 'zhCN', '黑帆炮艇', '', 0), (9190082, 'zhCN', '黑帆旗舰', '', 0);
