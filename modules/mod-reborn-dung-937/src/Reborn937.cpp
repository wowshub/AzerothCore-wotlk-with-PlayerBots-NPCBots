// mod-reborn-dung-937: glue for the ported "Road to De Other Side" (map 937) on our core.
// Normal level scaling also covers the "Vaults of the Inquisition" (map 936, CoAVaults.cpp).
// The boss and trash scripts next to this file come from Conquest-of-AzerothCore/azerothcore-wotlk-coa
// (GNU AGPL v3), commit c4c5b38bce22d320c5da9dfa2648e15dc124508a. This file replaces the three things
// upstream does with CoA-only systems: Normal level scaling, Drak'math's arena leash, the breath cone.

#include "AllCreatureScript.h"
#include "AllMapScript.h"
#include "Creature.h"
#include "CreatureAI.h"
#include "Map.h"
#include "Player.h"
#include "ScriptMgr.h"
#include "SpellScript.h"
#include "SpellScriptLoader.h"
#include <algorithm>
#include <cmath>
#include <vector>

namespace
{
constexpr uint32 MAP_ROAD_TO_DE_OTHER_SIDE = 937;
constexpr uint32 MAP_VAULTS_OF_THE_INQUISITION = 936;
constexpr uint32 NPC_DRAKMATH = 162715;
constexpr uint8 NORMAL_MIN_LEVEL = 15;
constexpr uint8 AUTHORED_LEVEL = 60;
constexpr uint8 LOWEST_AUTHORED_COMBAT_LEVEL = 58;
constexpr float DRAKMATH_LEASH = 22.0f;
constexpr float BREATH_CONE = float(M_PI) / 6.0f;       // 30 degrees, the cone the client draws

bool IsScaledNormal(Map const* map)
{
    return map && (map->GetId() == MAP_ROAD_TO_DE_OTHER_SIDE || map->GetId() == MAP_VAULTS_OF_THE_INQUISITION)
        && map->GetDifficulty() == DUNGEON_DIFFICULTY_NORMAL;
}

// Normal follows the characters inside, between level 15 and the authored 60. Game masters only count when alone.
uint8 PartyLevel(Map* map)
{
    uint8 players = 0;
    uint8 masters = 0;
    for (auto const& reference : map->GetPlayers())
    {
        Player* player = reference.GetSource();
        if (!player)
            continue;
        uint8& best = player->IsGameMaster() ? masters : players;
        best = std::max<uint8>(best, player->GetLevel());
    }
    uint8 const level = players ? players : masters;
    return level ? std::clamp<uint8>(level, NORMAL_MIN_LEVEL, AUTHORED_LEVEL) : 0;
}

bool Scales(CreatureTemplate const* info, Creature const* creature)
{
    return info && creature && !creature->IsPet() && !creature->GetOwnerGUID().IsPlayer()
        && info->maxlevel >= LOWEST_AUTHORED_COMBAT_LEVEL && info->maxlevel <= AUTHORED_LEVEL;
}
}

class reborn_937_level : public AllCreatureScript
{
public:
    reborn_937_level() : AllCreatureScript("reborn_937_level") { }

    void OnBeforeCreatureSelectLevel(CreatureTemplate const* info, Creature* creature, uint8& level) override
    {
        if (!creature || !IsScaledNormal(creature->FindMap()) || !Scales(info, creature))
            return;
        uint8 const party = PartyLevel(creature->GetMap());
        if (!party || party >= AUTHORED_LEVEL)
            return;
        int32 const below = int32(AUTHORED_LEVEL) - int32(level);    // trash stays one or two levels under the bosses
        level = uint8(std::max<int32>(1, int32(party) - below));
    }

    void OnAllCreatureUpdate(Creature* creature, uint32 /*diff*/) override
    {
        if (creature->GetMapId() != MAP_ROAD_TO_DE_OTHER_SIDE || creature->GetEntry() != NPC_DRAKMATH
            || !creature->IsAlive() || !creature->IsInCombat() || !creature->AI() || creature->IsInEvadeMode())
            return;
        Position const home = creature->GetHomePosition();
        Unit const* victim = creature->GetVictim();
        // The web doors have no server collision: reset instead of following a target out of the arena.
        if (creature->GetExactDist2d(&home) > DRAKMATH_LEASH || (victim && victim->GetExactDist2d(&home) > DRAKMATH_LEASH))
            creature->AI()->EnterEvadeMode();
    }
};

class reborn_937_party : public AllMapScript
{
public:
    reborn_937_party() : AllMapScript("reborn_937_party") { }

    // A character entering later may raise the level: re-level the creatures that are not fighting.
    void OnPlayerEnterAll(Map* map, Player* /*player*/) override
    {
        if (!IsScaledNormal(map))
            return;
        uint8 const party = PartyLevel(map);
        if (!party)
            return;
        std::vector<Creature*> creatures;
        for (auto const& pair : map->GetCreatureBySpawnIdStore())
            creatures.push_back(pair.second);
        for (Creature* creature : creatures)
        {
            CreatureTemplate const* info = creature->GetCreatureTemplate();
            if (!creature->IsAlive() || creature->IsInCombat() || !Scales(info, creature))
                continue;
            uint8 const wanted = uint8(std::max<int32>(1, int32(party) - (int32(AUTHORED_LEVEL) - int32(info->maxlevel))));
            if (std::abs(int32(creature->GetLevel()) - int32(wanted)) > 1)
                creature->SelectLevel();
        }
    }
};

// Venomous Breath (256908): the DBC cone is 54 degrees, the client draws about 30.
class spell_reborn_937_breath_cone : public SpellScript
{
    PrepareSpellScript(spell_reborn_937_breath_cone);

    void Narrow(std::list<WorldObject*>& targets)
    {
        Unit* caster = GetCaster();
        targets.remove_if([caster](WorldObject* target) { return !caster->HasInArc(BREATH_CONE, target); });
    }

    void Register() override
    {
        OnObjectAreaTargetSelect += SpellObjectAreaTargetSelectFn(spell_reborn_937_breath_cone::Narrow, EFFECT_0, TARGET_UNIT_CONE_ENEMY_54);
        OnObjectAreaTargetSelect += SpellObjectAreaTargetSelectFn(spell_reborn_937_breath_cone::Narrow, EFFECT_1, TARGET_UNIT_CONE_ENEMY_54);
    }
};

void AddSC_Reborn937()
{
    new reborn_937_level();
    new reborn_937_party();
    RegisterSpellScript(spell_reborn_937_breath_cone);
}
