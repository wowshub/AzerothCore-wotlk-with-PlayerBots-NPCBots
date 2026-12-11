-- NAVAL6A V2: four graveyards with a spirit healer on the trial sea (map 12900). Safe to run twice.
DELETE FROM `creature` WHERE `map` = 12900 AND `id1` = 6491;
DELETE FROM `game_graveyard` WHERE `ID` BETWEEN 129001 AND 129004;

INSERT INTO `game_graveyard` (`ID`, `Map`, `x`, `y`, `z`, `Comment`) VALUES
(129001, 12900, 8.0, 8.0, 0.3, 'NAVAL6A middle of the sea'),
(129002, 12900, 620.0, 0.0, 28.5, 'NAVAL6A north island'),
(129003, 12900, -350.0, -720.0, 18.5, 'NAVAL6A south-east island'),
(129004, 12900, 150.0, 820.0, 36.5, 'NAVAL6A west island');

INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `curhealth`, `Comment`) VALUES
(12900901, 6491, 12900, 1, 1, 14.0, 8.0, 0.3, 3.14, 300, 1, 'NAVAL6A spirit healer middle of the sea'),
(12900902, 6491, 12900, 1, 1, 626.0, 0.0, 28.5, 3.14, 300, 1, 'NAVAL6A spirit healer north island'),
(12900903, 6491, 12900, 1, 1, -344.0, -720.0, 18.5, 3.14, 300, 1, 'NAVAL6A spirit healer south-east island'),
(12900904, 6491, 12900, 1, 1, 156.0, 820.0, 36.5, 3.14, 300, 1, 'NAVAL6A spirit healer west island');

-- expect 4 and 4
SELECT (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` BETWEEN 129001 AND 129004) AS graveyards,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12900 AND `id1` = 6491) AS spirit_healers;
