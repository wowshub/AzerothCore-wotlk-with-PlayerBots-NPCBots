# mod-reborn-dung-937

Road to De Other Side (map 937) boss and trash scripts.

CoAOtherSide*.cpp / CoAOtherSideDamage.h: taken from Conquest-of-AzerothCore/azerothcore-wotlk-coa
(GNU AGPL v3), commit c4c5b38bce22d320c5da9dfa2648e15dc124508a.
CoACreatureScaling.h, AscensionDungeonRelease.h: empty stand-ins for CoA-only systems.
Reborn937.cpp: Normal level scaling, Drak'math arena leash, breath cone.
World data and DBC rows come with the COA937C package.
CoAOtherSideEmbryo.cpp has one RebornWOW change: players knocked off the arena during the fight are
pulled back for 30% of their health (RescueFallen). Everything else in the CoAOtherSide files is upstream.
