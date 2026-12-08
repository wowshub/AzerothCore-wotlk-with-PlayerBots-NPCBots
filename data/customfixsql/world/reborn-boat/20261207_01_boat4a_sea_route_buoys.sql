-- BOAT4A V1 (world database): sea route buoys. Safe to run again.
DELETE FROM `gameobject` WHERE `guid` BETWEEN 9190030 AND 9190037 AND `id` IN (9190030, 9190031);
DELETE FROM `gameobject_template` WHERE `entry` IN (9190030, 9190031);
INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `unk1`, `size`) VALUES
(9190030, 5, 6366, '出海航标 Sea Route Buoy', '', '', '', 2.5),
(9190031, 5, 3272, '航标光柱 Buoy Light', '', '', '', 1);
DELETE FROM `gameobject_template_locale` WHERE `entry` IN (9190030, 9190031) AND `locale` = 'zhCN';
INSERT INTO `gameobject_template_locale` (`entry`, `locale`, `name`, `castBarCaption`) VALUES
(9190030, 'zhCN', '出海航标', ''),
(9190031, 'zhCN', '航标光柱', '');
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
(9190030, 9190030, 0, 1, 4294967295, -8303, 1602, 0, 0, 0, 1, 300, 100, 1, 'BOAT4A Stormwind Harbor buoy'),
(9190031, 9190031, 0, 1, 4294967295, -8303, 1602, 0, 0, 0, 1, 300, 100, 1, 'BOAT4A Stormwind Harbor light'),
(9190032, 9190030, 0, 1, 4294967295, -14298, 800, 0, 0, 0, 1, 300, 100, 1, 'BOAT4A Booty Bay buoy'),
(9190033, 9190031, 0, 1, 4294967295, -14298, 800, 0, 0, 0, 1, 300, 100, 1, 'BOAT4A Booty Bay light'),
(9190034, 9190030, 1, 1, 4294967295, -1020, -3994, 0, 0, 0, 1, 300, 100, 1, 'BOAT4A Ratchet buoy'),
(9190035, 9190031, 1, 1, 4294967295, -1020, -3994, 0, 0, 0, 1, 300, 100, 1, 'BOAT4A Ratchet light'),
(9190036, 9190030, 12900, 1, 4294967295, -90, 0, 0, 0, 0, 1, 300, 100, 1, 'BOAT4A trial sea return buoy'),
(9190037, 9190031, 12900, 1, 4294967295, -90, 0, 0, 0, 0, 1, 300, 100, 1, 'BOAT4A trial sea return light');
