-- undo FADE1A V1
DELETE FROM `graveyard_zone` WHERE `GhostZone` = 16202;
DELETE FROM `game_graveyard` WHERE `ID` IN (190700, 190701, 190702, 190703, 190704, 190705) AND `Map` = 907;
DELETE FROM `creature` WHERE `id1` = 6491 AND `map` = 907;
DELETE FROM `game_tele` WHERE `name` IN ('FadingIsland', 'FadingConcord', 'FadingFastfuse', 'FadingFavorTown', 'FadingDuskglen', 'FadingBurrow', 'FadingEyirhold', 'FadingPilgrims', 'FadingSalthillyen', 'FadingPeak') AND `map` = 907;
