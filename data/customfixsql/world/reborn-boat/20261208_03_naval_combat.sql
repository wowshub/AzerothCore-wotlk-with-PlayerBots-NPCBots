-- NAVAL1A (world database): pirate ships, shell marker, skill scripts, bosses moved to the shore. Safe to run twice.
SET NAMES utf8mb4;

DELETE FROM creature_template WHERE entry = 9190080;
DROP TEMPORARY TABLE IF EXISTS naval_ct;
CREATE TEMPORARY TABLE naval_ct LIKE creature_template;
INSERT INTO naval_ct SELECT * FROM creature_template WHERE entry = 9190005;
UPDATE naval_ct SET entry = 9190080, name = 'Blacksail Raider', subname = '', gossip_menu_id = 0, minlevel = 60, maxlevel = 60,
    faction = 14, npcflag = 0, speed_run = 1.6, unit_class = 1, VehicleId = 0, HealthModifier = 10, RegenHealth = 1,
    flags_extra = 64, AIName = '', ScriptName = 'npc_reborn_pirate_ship';
INSERT INTO creature_template SELECT * FROM naval_ct;
DROP TEMPORARY TABLE naval_ct;

DELETE FROM creature_template_model WHERE CreatureID = 9190080;
INSERT INTO creature_template_model (CreatureID, Idx, CreatureDisplayID, DisplayScale, Probability, VerifiedBuild)
VALUES (9190080, 0, 24946, 1, 1, 0);

DELETE FROM creature_template_locale WHERE entry = 9190080 AND locale = 'zhCN';
INSERT INTO creature_template_locale (entry, locale, Name, Title, VerifiedBuild) VALUES (9190080, 'zhCN', '黑帆劫掠船', '', 0);

DELETE FROM creature WHERE guid IN (9190170, 9190171);
INSERT INTO creature (guid, id1, map, spawnMask, phaseMask, position_x, position_y, position_z, orientation, spawntimesecs,
    wander_distance, curhealth, curmana, MovementType, Comment) VALUES
(9190170, 9190080, 12900, 1, 1, -450, 150, 0, 0, 120, 0, 1, 0, 0, 'NAVAL1A practice pirate (south)'),
(9190171, 9190080, 12900, 1, 1, 250, -450, 0, 0, 120, 0, 1, 0, 0, 'NAVAL1A practice pirate (north-east)');

DELETE FROM gameobject_template WHERE entry = 9190080;
INSERT INTO gameobject_template (entry, type, displayId, name, size) VALUES (9190080, 5, 6860, 'Incoming Shells', 1);
DELETE FROM gameobject_template_locale WHERE entry = 9190080 AND locale = 'zhCN';
INSERT INTO gameobject_template_locale (entry, locale, name, castBarCaption, VerifiedBuild) VALUES (9190080, 'zhCN', '炮击落点', '', 0);

DELETE FROM spell_script_names WHERE ScriptName IN ('spell_reborn_naval_gun', 'spell_reborn_naval_splash', 'spell_reborn_naval_button',
    'spell_reborn_naval_aim_cannon', 'spell_reborn_naval_aim_gun', 'spell_reborn_naval_gun_button', 'spell_reborn_naval_shell');
INSERT INTO spell_script_names (spell_id, ScriptName) VALUES
(57542, 'spell_reborn_naval_gun'), (57387, 'spell_reborn_naval_aim_cannon'), (62635, 'spell_reborn_naval_gun'),
(62636, 'spell_reborn_naval_aim_cannon'), (62635, 'spell_reborn_naval_shell'), (51673, 'spell_reborn_naval_splash'),
(37920, 'spell_reborn_naval_button'), (34619, 'spell_reborn_naval_button'), (1557, 'spell_reborn_naval_button');

-- The island bosses stand 15 yards behind the beach so cannons can reach them (they were in the island centres).
UPDATE creature SET position_x = 464.7, position_y = -69.1, position_z = 3.83, orientation = 3.56
    WHERE guid = 9190101 AND id1 = 391 AND map = 12900;
UPDATE creature SET position_x = -374.1, position_y = -607.5, position_z = 3.62, orientation = 1.78
    WHERE guid = 9190123 AND id1 = 5343 AND map = 12900;
UPDATE creature SET position_x = 186.5, position_y = 605.1, position_z = 3.84, orientation = 4.88
    WHERE guid = 9190145 AND id1 = 9190043 AND map = 12900;
