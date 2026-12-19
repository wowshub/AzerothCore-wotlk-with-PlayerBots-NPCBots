// WFORGE1B: the 11 Northshire Worldforged pickups are chests again (as upstream: type 3 + gameobject_loot_template),
// so the client shows the normal loot window. Once per character, kept in the pickup module's table
// `character_reborn_pickup` (the chest's loot is shared, so the opener is remembered until the chest is emptied).
#include "ScriptMgr.h"
#include "GameObject.h"
#include "GameObjectAI.h"
#include "Player.h"
#include "Chat.h"
#include "WorldSession.h"
#include "DatabaseEnv.h"
#include "Log.h"
#include "Map.h"
#include "Group.h"
#include "LootMgr.h"
#include <mutex>
#include <unordered_map>

void RebornPickupMarkLooted(uint32 charGuid, uint32 spawnId);

namespace
{
    std::mutex g_wfMutex;
    std::unordered_map<ObjectGuid::LowType, ObjectGuid::LowType> g_opener;   // chest spawn id -> character guid

    class RebornWorldforgedChest : public GameObjectScript
    {
    public:
        RebornWorldforgedChest() : GameObjectScript("reborn_worldforged_chest") { }

        bool OnGossipHello(Player* player, GameObject* go) override
        {
            if (!player || !go || !go->GetSpawnId())
                return false;
            ObjectGuid::LowType const spawnId = go->GetSpawnId();
            ObjectGuid::LowType const charGuid = player->GetGUID().GetCounter();
            LOG_INFO("module", "mod-reborn-pickups WFORGE1B: {} uses chest entry {} spawn {} (distance {:.1f})", player->GetName(), go->GetEntry(), spawnId, player->GetDistance(go));
            if (QueryResult r = CharacterDatabase.Query("SELECT 1 FROM `character_reborn_pickup` WHERE `guid` = {} AND `spawn_id` = {}", charGuid, spawnId))
            {
                ChatHandler(player->GetSession()).SendSysMessage("你已经拾取过这件世界锻造物品了。 You have already taken this Worldforged item.");
                player->GetSession()->SendAreaTriggerMessage("你已经拾取过了 You have already taken this");
                // WFORGE1B V5: a loot error (not only a release) resets the client's "looting" state, so the next click no longer says "in use"
                player->SendLootRelease(go->GetGUID());
                return true;
            }
            {
                std::lock_guard<std::mutex> lock(g_wfMutex);
                g_opener[spawnId] = charGuid;
            }
            LOG_INFO("module", "mod-reborn-pickups WFORGE1B: runtime template type {} lockId {} chestLoot {} consumable {}", uint32(go->GetGOInfo()->type), go->GetGOInfo()->GetLockId(), go->GetGOInfo()->GetLootId(), uint32(go->GetGOInfo()->chest.consumable));
            LOG_INFO("module", "mod-reborn-pickups WFORGE1B: before loot: lootState {} spawned {} withinDist {} group {} lootMethod {}", uint32(go->getLootState()), go->isSpawned() ? 1 : 0,
                     go->IsWithinDistInMap(player) ? 1 : 0, player->GetGroup() ? 1 : 0, player->GetGroup() ? uint32(player->GetGroup()->GetLootMethod()) : 99u);
            ObjectGuid const goGuid = go->GetGUID();
            Player* p = player;
            player->m_Events.AddEventAtOffset([p, goGuid, spawnId]()
            {
                GameObject* g = p->GetMap() ? p->GetMap()->GetGameObject(goGuid) : nullptr;
                LOG_INFO("module", "mod-reborn-pickups WFORGE1B: 600ms after click spawn {}: go {} lootState {} items {} unlooted {} playerLootGuid {}", spawnId, g ? 1 : 0,
                         g ? uint32(g->getLootState()) : 99u, g ? uint32(g->loot.items.size()) : 0u, g ? uint32(g->loot.unlootedCount) : 0u, p->GetLootGUID().IsEmpty() ? 0 : 1);
            }, 600ms);
            return false;
        }

        void OnLootStateChanged(GameObject* go, uint32 state, Unit* /*unit*/) override
        {
            if (go && go->GetSpawnId())
                LOG_INFO("module", "mod-reborn-pickups WFORGE1B: chest spawn {} loot state {} (loot items {}, unlooted {})", go->GetSpawnId(), state, go->loot.items.size(), go->loot.unlootedCount);
            if (!go || state != GO_JUST_DEACTIVATED || !go->GetSpawnId())
                return;
            ObjectGuid::LowType const spawnId = go->GetSpawnId();
            ObjectGuid::LowType charGuid = 0;
            {
                std::lock_guard<std::mutex> lock(g_wfMutex);
                auto it = g_opener.find(spawnId);
                if (it == g_opener.end())
                    return;
                charGuid = it->second;
                g_opener.erase(it);
            }
            CharacterDatabase.Execute("INSERT IGNORE INTO `character_reborn_pickup` (`guid`, `spawn_id`, `item_id`) VALUES ({}, {}, {})",
                                      charGuid, spawnId, go->GetEntry());
            RebornPickupMarkLooted(static_cast<uint32>(charGuid), static_cast<uint32>(spawnId));
        }
    };
}

void AddRebornWorldforgedChest()
{
    new RebornWorldforgedChest();
}
