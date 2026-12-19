// EXPLORE1A step 1: the exploration catalogue = one list of everything a character can "find" in the world.
//
// A catalogue row describes ONE placed pickup, whatever it looks like and however it is collected:
//   kind  0 = visible object (goober template, handed out directly by mod-reborn-pickups)
//         1 = chest (type 3 template, the client shows the loot window; e.g. the Worldforged pickups)
//   mode  0 = loot window, 1 = direct (kept separately from kind so a chest-look can later be handed out directly)
// "Collected" is not stored twice: it is read from the existing ledger `character_reborn_pickup` (guid, spawn_id), which both the
// direct pickups and the Worldforged chests already write. The catalogue only adds the information the collection panel needs
// (area, item, where, how it looks). Rows are created from the two existing sources at startup and by `.explore sync`.
//
// GM / player commands:
//   .explore sync    add catalogue rows for pickups/chests that are not in the catalogue yet; refresh area ids
//   .explore list    this map's points with your collected state (GM)
//   .explore near    the nearest point within 40 yards: what it is and whether you have it
//   .explore stats   per area: collected / total for you
#include "Chat.h"
#include "CommandScript.h"
#include "DatabaseEnv.h"
#include "GameObject.h"
#include "Log.h"
#include "Map.h"
#include "MapMgr.h"
#include "ObjectMgr.h"
#include "Player.h"
#include "ScriptMgr.h"
#include "WorldSession.h"
#include <cmath>
#include <map>
#include <set>
#include <string>

using namespace Acore::ChatCommands;

namespace
{
    void EnsureExploreTable()
    {
        WorldDatabase.DirectExecute("CREATE TABLE IF NOT EXISTS `reborn_explore_point` ("
            "`spawn_id` INT UNSIGNED NOT NULL, `kind` TINYINT UNSIGNED NOT NULL DEFAULT 0, `mode` TINYINT UNSIGNED NOT NULL DEFAULT 1, "
            "`item_id` INT UNSIGNED NOT NULL DEFAULT 0, `map` SMALLINT UNSIGNED NOT NULL DEFAULT 0, `area_id` INT UNSIGNED NOT NULL DEFAULT 0, "
            "`source` VARCHAR(16) NOT NULL DEFAULT 'GM', `name` VARCHAR(120) NOT NULL DEFAULT '', "
            "`created` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY (`spawn_id`), KEY `idx_map` (`map`, `area_id`)) "
            "ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");
    }

    // returns how many rows were added
    uint32 SyncCatalogue()
    {
        uint32 added = 0;
        // a missing table or column would abort the server on a failed query: check first
        if (!WorldDatabase.Query("SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'reborn_pickup' AND COLUMN_NAME = 'repeat_mode'"))
            return 0;
        // visible-object pickups that can be taken once (reborn_pickup.mode = 0)
        if (QueryResult r = WorldDatabase.Query(
                "SELECT g.`guid`, g.`map`, g.`position_x`, g.`position_y`, g.`position_z`, p.`item_id`, t.`name` "
                "FROM `reborn_pickup` p JOIN `gameobject` g ON g.`guid` = p.`spawn_id` JOIN `gameobject_template` t ON t.`entry` = g.`id` "
                "LEFT JOIN `reborn_explore_point` e ON e.`spawn_id` = g.`guid` WHERE e.`spawn_id` IS NULL AND p.`repeat_mode` = 0"))
        {
            do
            {
                Field* f = r->Fetch();
                uint32 const area = sMapMgr->GetAreaId(PHASEMASK_NORMAL, f[1].Get<uint32>(), f[2].Get<float>(), f[3].Get<float>(), f[4].Get<float>());
                std::string name = f[6].Get<std::string>();
                WorldDatabase.EscapeString(name);
                WorldDatabase.DirectExecute("INSERT IGNORE INTO `reborn_explore_point` (`spawn_id`,`kind`,`mode`,`item_id`,`map`,`area_id`,`source`,`name`) VALUES ({},0,1,{},{},{},'GM','{}')",
                                            f[0].Get<uint32>(), f[5].Get<uint32>(), f[1].Get<uint32>(), area, name);
                ++added;
            } while (r->NextRow());
        }
        // Worldforged chests (type 3, script reborn_worldforged_chest): item = first row of the chest's own loot table
        if (QueryResult r = WorldDatabase.Query(
                "SELECT g.`guid`, g.`map`, g.`position_x`, g.`position_y`, g.`position_z`, "
                "IFNULL((SELECT l.`Item` FROM `gameobject_loot_template` l WHERE l.`Entry` = t.`Data1` LIMIT 1), 0), t.`name` "
                "FROM `gameobject` g JOIN `gameobject_template` t ON t.`entry` = g.`id` "
                "LEFT JOIN `reborn_explore_point` e ON e.`spawn_id` = g.`guid` WHERE e.`spawn_id` IS NULL AND t.`type` = 3 AND t.`ScriptName` = 'reborn_worldforged_chest'"))
        {
            do
            {
                Field* f = r->Fetch();
                uint32 const area = sMapMgr->GetAreaId(PHASEMASK_NORMAL, f[1].Get<uint32>(), f[2].Get<float>(), f[3].Get<float>(), f[4].Get<float>());
                std::string name = f[6].Get<std::string>();
                WorldDatabase.EscapeString(name);
                WorldDatabase.DirectExecute("INSERT IGNORE INTO `reborn_explore_point` (`spawn_id`,`kind`,`mode`,`item_id`,`map`,`area_id`,`source`,`name`) VALUES ({},1,0,{},{},{},'CoA','{}')",
                                            f[0].Get<uint32>(), f[5].Get<uint32>(), f[1].Get<uint32>(), area, name);
                ++added;
            } while (r->NextRow());
        }
        // area ids that were unknown at startup (the continent was not loaded yet)
        if (QueryResult r = WorldDatabase.Query(
                "SELECT e.`spawn_id`, g.`map`, g.`position_x`, g.`position_y`, g.`position_z` FROM `reborn_explore_point` e JOIN `gameobject` g ON g.`guid` = e.`spawn_id` WHERE e.`area_id` = 0"))
        {
            do
            {
                Field* f = r->Fetch();
                uint32 const area = sMapMgr->GetAreaId(PHASEMASK_NORMAL, f[1].Get<uint32>(), f[2].Get<float>(), f[3].Get<float>(), f[4].Get<float>());
                if (area)
                    WorldDatabase.DirectExecute("UPDATE `reborn_explore_point` SET `area_id` = {} WHERE `spawn_id` = {}", area, f[0].Get<uint32>());
            } while (r->NextRow());
        }
        // rows whose spawn no longer exists
        WorldDatabase.DirectExecute("DELETE e FROM `reborn_explore_point` e LEFT JOIN `gameobject` g ON g.`guid` = e.`spawn_id` WHERE g.`guid` IS NULL");
        return added;
    }

    std::set<uint32> CollectedBy(Player* p)
    {
        std::set<uint32> out;
        if (QueryResult r = CharacterDatabase.Query("SELECT `spawn_id` FROM `character_reborn_pickup` WHERE `guid` = {}", p->GetGUID().GetCounter()))
            do { out.insert((*r)[0].Get<uint32>()); } while (r->NextRow());
        return out;
    }

    char const* KindName(uint32 kind) { return kind ? "箱子 chest" : "可见物件 object"; }
    char const* ModeName(uint32 mode) { return mode ? "直接拿 direct" : "拾取窗口 loot window"; }

    class RebornExploreWorldScript : public WorldScript
    {
    public:
        RebornExploreWorldScript() : WorldScript("RebornExploreWorldScript", { WORLDHOOK_ON_STARTUP }) { }
        void OnStartup() override
        {
            EnsureExploreTable();
            uint32 const n = SyncCatalogue();
            LOG_INFO("server.loading", ">> mod-reborn-pickups EXPLORE1A: exploration catalogue ready, {} new points.", n);
        }
    };

    class RebornExploreCommands : public CommandScript
    {
    public:
        RebornExploreCommands() : CommandScript("RebornExploreCommands") { }

        ChatCommandTable GetCommands() const override
        {
            static ChatCommandTable sub =
            {
                { "sync",  HandleSync,  SEC_GAMEMASTER, Console::No },
                { "list",  HandleList,  SEC_GAMEMASTER, Console::No },
                { "near",  HandleNear,  SEC_GAMEMASTER, Console::No },
                { "stats", HandleStats, SEC_PLAYER,     Console::No }
            };
            static ChatCommandTable root = { { "explore", sub } };
            return root;
        }

        static bool HandleSync(ChatHandler* handler)
        {
            EnsureExploreTable();
            uint32 const n = SyncCatalogue();
            uint32 total = 0;
            if (QueryResult r = WorldDatabase.Query("SELECT COUNT(*) FROM `reborn_explore_point`"))
                total = (*r)[0].Get<uint32>();
            handler->PSendSysMessage("探索图鉴已同步：新增 {} 个，共 {} 个。", n, total);
            return true;
        }

        static bool HandleList(ChatHandler* handler)
        {
            Player* p = handler->GetSession() ? handler->GetSession()->GetPlayer() : nullptr;
            if (!p)
                return false;
            std::set<uint32> const mine = CollectedBy(p);
            QueryResult r = WorldDatabase.Query("SELECT `spawn_id`,`kind`,`mode`,`item_id`,`area_id`,`name` FROM `reborn_explore_point` WHERE `map` = {} ORDER BY `area_id`,`spawn_id`", p->GetMapId());
            uint32 n = 0;
            if (r)
                do
                {
                    Field* f = r->Fetch();
                    ++n;
                    handler->PSendSysMessage("{} spawn {} | {} | {} | 物品 {} | 区域 {} | {}", mine.count(f[0].Get<uint32>()) ? "[已拿]" : "[未拿]", f[0].Get<uint32>(),
                                             KindName(f[1].Get<uint32>()), ModeName(f[2].Get<uint32>()), f[3].Get<uint32>(), f[4].Get<uint32>(), f[5].Get<std::string>());
                } while (r->NextRow());
            handler->PSendSysMessage("本地图共 {} 个探索点。", n);
            return true;
        }

        static bool HandleNear(ChatHandler* handler)
        {
            Player* p = handler->GetSession() ? handler->GetSession()->GetPlayer() : nullptr;
            if (!p)
                return false;
            QueryResult r = WorldDatabase.Query("SELECT e.`spawn_id`,e.`kind`,e.`mode`,e.`item_id`,e.`area_id`,e.`name`,g.`position_x`,g.`position_y`,g.`position_z` "
                                                "FROM `reborn_explore_point` e JOIN `gameobject` g ON g.`guid` = e.`spawn_id` WHERE e.`map` = {}", p->GetMapId());
            float best = 40.0f;
            bool found = false;
            uint32 spawn = 0, kind = 0, mode = 0, item = 0, area = 0;
            std::string name;
            if (r)
                do
                {
                    Field* f = r->Fetch();
                    float const dx = f[6].Get<float>() - p->GetPositionX(), dy = f[7].Get<float>() - p->GetPositionY(), dz = f[8].Get<float>() - p->GetPositionZ();
                    float const d = std::sqrt(dx * dx + dy * dy + dz * dz);
                    if (d < best)
                    {
                        best = d; found = true;
                        spawn = f[0].Get<uint32>(); kind = f[1].Get<uint32>(); mode = f[2].Get<uint32>(); item = f[3].Get<uint32>(); area = f[4].Get<uint32>(); name = f[5].Get<std::string>();
                    }
                } while (r->NextRow());
            if (!found)
            {
                handler->PSendSysMessage("40 码内没有探索点。");
                return true;
            }
            bool const have = CollectedBy(p).count(spawn) > 0;
            handler->PSendSysMessage("最近：spawn {}（{:.1f} 码）{} | {} | {} | 物品 {} | 区域 {} | {}", spawn, best, have ? "[你已拿]" : "[你未拿]", KindName(kind), ModeName(mode), item, area, name);
            return true;
        }

        static bool HandleStats(ChatHandler* handler)
        {
            Player* p = handler->GetSession() ? handler->GetSession()->GetPlayer() : nullptr;
            if (!p)
                return false;
            std::set<uint32> const mine = CollectedBy(p);
            std::map<uint32, std::pair<uint32, uint32>> perArea;   // area -> (collected, total)
            if (QueryResult r = WorldDatabase.Query("SELECT `spawn_id`,`area_id` FROM `reborn_explore_point`"))
                do
                {
                    Field* f = r->Fetch();
                    auto& s = perArea[f[1].Get<uint32>()];
                    ++s.second;
                    if (mine.count(f[0].Get<uint32>()))
                        ++s.first;
                } while (r->NextRow());
            uint32 c = 0, t = 0;
            for (auto const& [area, s] : perArea)
            {
                handler->PSendSysMessage("区域 {}：{} / {}", area, s.first, s.second);
                c += s.first; t += s.second;
            }
            handler->PSendSysMessage("探索图鉴合计：{} / {}", c, t);
            return true;
        }
    };
}

void AddRebornExplore()
{
    new RebornExploreWorldScript();
    new RebornExploreCommands();
}
