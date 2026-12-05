-- LFDALL1B 撤销(world 库)
START TRANSACTION;
DELETE FROM `lfgdungeons_dbc` WHERE `ID` IN (300, 301, 302, 303);
DELETE FROM `lfg_dungeon_template` WHERE `dungeonId` IN (300, 301, 302, 303);
DELETE FROM `dungeonencounter_dbc` WHERE `ID` IN (899, 900, 901);
DELETE FROM `instance_encounters` WHERE `entry` IN (899, 900, 901);
UPDATE `instance_encounters` SET `lastEncounterDungeon` = 0 WHERE `entry` = 898 AND `lastEncounterDungeon` = 303;
COMMIT;
