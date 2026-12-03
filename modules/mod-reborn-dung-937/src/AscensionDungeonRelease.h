// Shim: CoA's release checkpoints are not ported; ghosts use the map graveyard.
#ifndef REBORN_937_DUNGEON_RELEASE_SHIM_H
#define REBORN_937_DUNGEON_RELEASE_SHIM_H
#include "Define.h"
class Map;
struct Position;
inline void CoASetDungeonReleaseStart(Map*, Position const&) { }
inline void CoAAddDungeonReleaseCheckpoint(uint32, uint32, Position const&) { }
#endif
