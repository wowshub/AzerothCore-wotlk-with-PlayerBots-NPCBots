/*
 * mod-reborn-arena-pick (ARENAPICK1A)
 *
 * A player can prefer one arena map (or "random" = 0). Rules for non-rated arena queues:
 *   - a group is only put in the same match as groups that prefer the same map or prefer random;
 *   - when the match is created the map is the preferred one (all-random matches keep the core's random draw).
 * The preference lives in memory only; the client addon sends it again on login and before queueing.
 *
 * Client -> server (addon whisper to self, LANG_ADDON):  "RAP\tPICK\t<battleground type id | 0>"   "RAP\tLIST"
 * Server -> client (LANG_ADDON, like the DC addon):       "RAP\tLIST\t<id,id,...>"   "RAP\tOK\t<id>"
 *
 * Needs the core hook OnBeforeSelectArenaMap (ARENAPICK1A core patch).
 */

#include <algorithm>
#include <mutex>
#include <string>
#include <unordered_map>
#include <vector>

#include "BattlegroundMgr.h"
#include "BattlegroundQueue.h"
#include "Chat.h"
#include "Config.h"
#include "Player.h"
#include "PlayerScript.h"
#include "ScriptMgr.h"
#include "AllBattlegroundScript.h"
#include "WorldSession.h"

namespace
{
    std::mutex g_lock;
    std::unordered_map<uint64, uint32> g_pick;                 // player guid counter -> arena battleground type id (0 = random)
    std::unordered_map<uint64, uint32> g_poolMap;              // (queue pointer ^ bracket) -> map fixed by the groups added so far

    bool Enabled() { return sConfigMgr->GetOption<bool>("ArenaPick.Enable", true); }

    uint32 GroupPick(GroupQueueInfo const* group)
    {
        if (!group)
            return 0;
        for (ObjectGuid const& guid : group->Players)
        {
            auto it = g_pick.find(guid.GetRawValue());
            if (it != g_pick.end() && it->second)
                return it->second;
        }
        return 0;
    }

    bool IsConcreteArena(uint32 id)
    {
        if (id == 0 || id == BATTLEGROUND_AA)
            return false;
        Battleground* t = sBattlegroundMgr->GetBattlegroundTemplate(BattlegroundTypeId(id));
        return t && t->isArena();
    }

    void SendPayload(Player* player, std::string const& payload)
    {
        WorldPacket data;
        ChatHandler::BuildChatPacket(data, CHAT_MSG_PARTY, LANG_ADDON, player->GetGUID(), ObjectGuid::Empty, payload, CHAT_TAG_NONE, player->GetName());
        player->GetSession()->SendPacket(&data);
    }

    std::string ListPayload()
    {
        std::string ids;
        for (uint32 id = 1; id < 64; ++id)
            if (IsConcreteArena(id))
                ids += (ids.empty() ? "" : ",") + std::to_string(id);
        return "RAP\tLIST\t" + ids;
    }
}

class ArenaPickPlayerScript : public PlayerScript
{
public:
    ArenaPickPlayerScript() : PlayerScript("ArenaPickPlayerScript", { PLAYERHOOK_ON_BEFORE_SEND_CHAT_MESSAGE, PLAYERHOOK_ON_LOGOUT }) { }

    void OnPlayerBeforeSendChatMessage(Player* player, uint32& type, uint32& lang, std::string& msg) override
    {
        if (!player || lang != LANG_ADDON || type != CHAT_MSG_WHISPER || msg.compare(0, 4, "RAP\t") != 0)
            return;
        if (!Enabled())
            return;

        std::string const body = msg.substr(4);
        if (body == "LIST")
        {
            SendPayload(player, ListPayload());
            return;
        }
        if (body.compare(0, 5, "PICK\t") == 0)
        {
            uint32 id = uint32(strtoul(body.c_str() + 5, nullptr, 10));
            if (id != 0 && !IsConcreteArena(id))
                id = 0;
            {
                std::lock_guard<std::mutex> g(g_lock);
                if (id)
                    g_pick[player->GetGUID().GetRawValue()] = id;
                else
                    g_pick.erase(player->GetGUID().GetRawValue());
            }
            SendPayload(player, "RAP\tOK\t" + std::to_string(id));
        }
    }

    void OnPlayerLogout(Player* player) override
    {
        if (!player)
            return;
        std::lock_guard<std::mutex> g(g_lock);
        g_pick.erase(player->GetGUID().GetRawValue());
    }
};

class ArenaPickBattlegroundScript : public AllBattlegroundScript
{
public:
    ArenaPickBattlegroundScript() : AllBattlegroundScript("ArenaPickBattlegroundScript",
        { ALLBATTLEGROUNDHOOK_IS_CHECK_NORMAL_MATCH, ALLBATTLEGROUNDHOOK_CAN_ADD_GROUP_TO_MATCHING_POOL, ALLBATTLEGROUNDHOOK_ON_BEFORE_SELECT_ARENA_MAP }) { }

    static uint64 PoolKey(BattlegroundQueue* queue, BattlegroundBracketId bracket)
    {
        return uint64(reinterpret_cast<uintptr_t>(queue)) ^ (uint64(bracket) << 56);
    }

    // The core calls this at the start of every pool fill. We only use it to reset our per-queue state, and never take over the match check.
    bool IsCheckNormalMatch(BattlegroundQueue* queue, Battleground* /*bgTemplate*/, BattlegroundBracketId bracket_id, uint32 /*minPlayers*/, uint32 /*maxPlayers*/) override
    {
        if (Enabled())
        {
            std::lock_guard<std::mutex> g(g_lock);
            g_poolMap[PoolKey(queue, bracket_id)] = 0;
        }
        return false;
    }

    bool CanAddGroupToMatchingPool(BattlegroundQueue* queue, GroupQueueInfo* group, uint32 /*poolPlayerCount*/, Battleground* /*bg*/, BattlegroundBracketId bracketId) override
    {
        if (!Enabled() || !group || !group->ArenaType || group->IsRated)
            return true;
        std::lock_guard<std::mutex> g(g_lock);
        uint32 const pick = GroupPick(group);
        if (!pick)
            return true;                                   // random groups fit any map
        uint64 const key = PoolKey(queue, bracketId);
        uint32& fixed = g_poolMap[key];
        if (fixed && fixed != pick)
            return false;                                  // wants another map than the one this match is fixed to
        fixed = pick;
        return true;
    }

    void OnBeforeSelectArenaMap(uint8 arenaType, std::vector<GroupQueueInfo*> const& groups, BattlegroundTypeId& outBgTypeId) override
    {
        if (!Enabled() || !arenaType)
            return;
        std::lock_guard<std::mutex> g(g_lock);
        for (GroupQueueInfo const* group : groups)
        {
            if (group->IsRated)
                return;
            if (uint32 const pick = GroupPick(group))
            {
                outBgTypeId = BattlegroundTypeId(pick);
                return;
            }
        }
    }
};

void AddSC_mod_reborn_arena_pick()
{
    new ArenaPickPlayerScript();
    new ArenaPickBattlegroundScript();
}
