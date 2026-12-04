# mod-reborn-dung-937

CoAVaults.cpp (Vaults of the Inquisition, map 936): from the same upstream repository (GNU AGPL v3),
commit 164d19f9b5082bef9a5f00e7edad44668e63d649. Added by package N1C.
Adapted to our core: CreatureData::id1 (two places), Unit::CalculateDamage without the target argument.

Road to De Other Side (map 937) boss and trash scripts.

CoAOtherSide*.cpp / CoAOtherSideDamage.h: taken from Conquest-of-AzerothCore/azerothcore-wotlk-coa
(GNU AGPL v3), commit c4c5b38bce22d320c5da9dfa2648e15dc124508a.
CoACreatureScaling.h, AscensionDungeonRelease.h: empty stand-ins for CoA-only systems.
Reborn937.cpp: Normal level scaling, Drak'math arena leash, breath cone.
World data and DBC rows come with the COA937C package.
CoAOtherSideEmbryo.cpp has one RebornWOW change: players knocked off the arena during the fight are
pulled back for 30% of their health (RescueFallen). Everything else in the CoAOtherSide files is upstream.
