-- N1A undo. WORLD database.
START TRANSACTION;
DELETE FROM `areatrigger` WHERE `entry` IN (8002, 8003);
DELETE FROM `areatrigger_teleport` WHERE `ID` IN (8002, 8003);
DELETE FROM `instance_template` WHERE `map` = 936;
DELETE FROM `gameobject_template` WHERE `entry` IN (2300565, 2300566);
DELETE FROM `gameobject_template_locale` WHERE `entry` IN (2300565, 2300566) AND `locale` = 'zhCN';
DELETE FROM `gameobject` WHERE `guid` IN (7912000, 7912001, 7912003, 7912004);
DELETE FROM `graveyard_zone` WHERE `GhostZone` = 16306;
DELETE FROM `game_tele` WHERE `id` IN (9361, 9362);
UPDATE `creature` SET `position_z` = 79.3608 WHERE `guid` = 80131 AND `id1` = 69 AND ABS(`position_x` - (-8827.58)) < 0.5 AND ABS(`position_z` - 76.2) < 0.5;
UPDATE `creature` SET `position_z` = 76.1108 WHERE `guid` = 80132 AND `id1` = 721 AND ABS(`position_x` - (-8795.52)) < 0.5 AND ABS(`position_z` - 74.1) < 0.5;
UPDATE `creature` SET `position_z` = 76.6022 WHERE `guid` = 80136 AND `id1` = 69 AND ABS(`position_x` - (-8836.19)) < 0.5 AND ABS(`position_z` - 74.5) < 0.5;
COMMIT;
