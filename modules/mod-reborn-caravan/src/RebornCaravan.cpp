// CART1A: rideable road caravan (Goldshire <-> Northshire). Behaviour reference: jealous-sound/azerothcore-wotlk-coa 65e2fb1,
// src/server/coa/AscensionCaravanCarts.cpp (cart AI, grid preload, passenger save). The ferry half of that file is not used here.
//
// The cart is a vehicle creature on a waypoint path. The Caravan Master sits in seat 1, the draft horses in seats 2 and 3
// (vehicle_template_accessory), riders board through spell click 46598 into a passenger seat and cannot steer, so the cart
// keeps its road. The horses loop the Run animation (aura 992478) while it moves and are tied to the driver with a Rope Beam.
#include "CombatAI.h"
#include "CreatureScript.h"
#include "DBCStores.h"
#include "GridDefines.h"
#include "Log.h"
#include "Map.h"
#include "MapMgr.h"
#include "ObjectAccessor.h"
#include "ObjectMgr.h"
#include "Player.h"
#include "ScriptMgr.h"
#include "Vehicle.h"
#include "WaypointMgr.h"
#include <algorithm>
#include <array>
#include <set>
#include <utility>
#include <vector>

namespace
{
constexpr std::array<uint32, 1> CartEntries = { 50476 };
constexpr uint32 SPELL_RUN_STATE = 992478;
constexpr uint32 SPELL_REINS = 43785;
constexpr int8 DRIVER_SEAT = 1;

bool IsCartEntry(uint32 entry)
{
    return std::find(CartEntries.begin(), CartEntries.end(), entry) != CartEntries.end();
}

struct npc_reborn_caravan_cart : public VehicleAI
{
    explicit npc_reborn_caravan_cart(Creature* creature) : VehicleAI(creature) { }

    void PassengerBoarded(Unit*, int8, bool apply) override
    {
        if (apply)
            HarnessBeasts();
    }

    void WaypointReached(uint32 nodeId, uint32 pathId) override
    {
        if (StopsAt(nodeId, pathId))
            for (Creature* beast : Beasts())
                beast->RemoveAurasDueToSpell(SPELL_RUN_STATE);
    }

    void WaypointStarted(uint32, uint32) override
    {
        for (Creature* beast : Beasts())
            if (!beast->HasAura(SPELL_RUN_STATE))
                beast->AddAura(SPELL_RUN_STATE, beast);
    }

private:
    static bool StopsAt(uint32 nodeId, uint32 pathId)
    {
        WaypointPath const* path = sWaypointMgr->GetPath(pathId);
        if (!path)
            return false;
        auto node = std::find_if(path->Nodes.begin(), path->Nodes.end(),
            [nodeId](WaypointNode const& n) { return n.Id == nodeId; });
        return node != path->Nodes.end() && node->Delay > 0;
    }

    std::vector<Creature*> Beasts() const
    {
        std::vector<Creature*> beasts;
        Vehicle* kit = me->GetVehicleKit();
        if (!kit)
            return beasts;
        for (auto const& [seatId, seat] : kit->Seats)
        {
            if (seatId == DRIVER_SEAT)
                continue;
            if (Unit* passenger = kit->GetPassenger(seatId))
                if (Creature* beast = passenger->ToCreature())
                    beasts.push_back(beast);
        }
        return beasts;
    }

    void HarnessBeasts()
    {
        Vehicle* kit = me->GetVehicleKit();
        Unit* driver = kit ? kit->GetPassenger(DRIVER_SEAT) : nullptr;
        if (!driver || !driver->IsCreature())
            return;
        for (Creature* beast : Beasts())
            if (!beast->GetCurrentSpell(CURRENT_CHANNELED_SPELL))
                beast->CastSpell(driver, SPELL_REINS, true);
    }
};

// The cart runs its road also when nobody is near: load the grid it stands in once, when the world starts.
class RebornCaravanGrids : public WorldScript
{
public:
    RebornCaravanGrids() : WorldScript("RebornCaravanGrids", { WORLDHOOK_ON_BEFORE_WORLD_INITIALIZED }) { }

    void OnBeforeWorldInitialized() override
    {
        uint32 carts = 0;
        std::set<std::pair<uint32, uint32>> grids;
        for (auto const& [spawnId, spawn] : sObjectMgr->GetAllCreatureData())
        {
            if (!IsCartEntry(spawn.id1))
                continue;
            MapEntry const* mapEntry = sMapStore.LookupEntry(spawn.mapid);
            if (!mapEntry || mapEntry->Instanceable() || !Acore::IsValidMapCoord(spawn.posX, spawn.posY))
                continue;
            ++carts;
            if (grids.emplace(spawn.mapid, Acore::ComputeGridCoord(spawn.posX, spawn.posY).GetId()).second)
                sMapMgr->CreateBaseMap(spawn.mapid)->LoadGrid(spawn.posX, spawn.posY);
        }
        LOG_INFO("server.loading", ">> Loaded {} grids for {} caravan cart spawns", grids.size(), carts);
    }
};

// A saved rider is stored at the cart's position, not at the stale position from before boarding.
class RebornCaravanPassengerSave : public PlayerScript
{
public:
    RebornCaravanPassengerSave() : PlayerScript("RebornCaravanPassengerSave", { PLAYERHOOK_ON_SAVE }) { }

    void OnPlayerSave(Player* player) override
    {
        Unit* cart = player->GetVehicleBase();
        if (!cart || !cart->IsCreature() || !IsCartEntry(cart->GetEntry()))
            return;
        player->Relocate(cart->GetPositionX(), cart->GetPositionY(), cart->GetPositionZ(), player->GetOrientation());
    }
};
}

void AddSC_mod_reborn_caravan()
{
    RegisterCreatureAI(npc_reborn_caravan_cart);
    new RebornCaravanGrids();
    new RebornCaravanPassengerSave();
}
