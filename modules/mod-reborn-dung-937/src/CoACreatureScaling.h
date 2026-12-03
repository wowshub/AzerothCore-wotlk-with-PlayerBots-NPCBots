// Shim: our core has no CoA creature scaling. Dungeon Scale (our own module) already adjusts spell damage.
#ifndef REBORN_937_CREATURE_SCALING_SHIM_H
#define REBORN_937_CREATURE_SCALING_SHIM_H
class Unit;
class SpellInfo;
namespace CreatureScaling
{
    inline float SpellDamageMultiplier(Unit const*, Unit const*, SpellInfo const*) { return 1.0f; }
}
#endif
