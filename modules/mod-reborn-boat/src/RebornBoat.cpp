/*
 * mod-reborn-boat (BOAT4A): drivable boats, a trial sea (map 12900) and sea routes.
 * - Shipwright NPC: buy boats one by one (account wide) and choose one (per character).
 *   Boats come from world.reborn_boat_catalog (read at startup). Price and level can be overridden in
 *   worldserver.conf: RebornBoat.Price.<key> / RebornBoat.Level.<key> (".reload config" applies them).
 * - Addon protocol, prefix RBSHIP (RebornBoatShop).
 * - ".boat" summons your hull on nearby water and seats you at the helm; ".boat" again puts it away.
 * - ".boat float" brings a sunken boat back to the surface (the addon button does the same). This also
 *   happens by itself (RebornBoat.AutoFloat = 0 turns that off). Nobody drowns while aboard.
 * - ".boat crew" calls nearby party bots aboard. GMs may use ".boat <catalog id>" to try any boat.
 * - GM: ".boat sea" sails to the trial sea, ".boat home" returns. Sailing past its edge brings you back to the middle.
 * - Sea routes: sail your boat to the buoy off Stormwind Harbor, Booty Bay or Ratchet to reach the trial sea,
 *   and to the buoy there to sail back. ".boat route" tells you where the nearest buoy is.
 * - NAVAL1A: on the trial sea boats carry weapons, hull points and gold upgrades; AI pirate ships and
 *   the island bosses shoot back (RebornNaval*.h).
 */
#include "CharacterCache.h"
#include "Chat.h"
#include "CommandScript.h"
#include "Config.h"
#include "Creature.h"
#include "CreatureScript.h"
#include "DBCStores.h"
#include "DatabaseEnv.h"
#include "GameGraveyard.h"
#include "GameTime.h"
#include "Group.h"
#include "Log.h"
#include "Map.h"
#include "MapMgr.h"
#include "MotionMaster.h"
#include "ObjectMgr.h"
#include "ObjectAccessor.h"
#include "PassiveAI.h"
#include "Player.h"
#include "PlayerScript.h"
#include "ScriptedGossip.h"
#include "SpellAuraDefines.h"
#include "SpellAuraEffects.h"
#include "SpellAuras.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "SpellScript.h"
#include "SpellScriptLoader.h"
#include "StringFormat.h"
#include "TemporarySummon.h"
#include "UnitScript.h"
#include "Vehicle.h"
#include "WorldPacket.h"
#include "WorldScript.h"
#include "WorldSession.h"
#include <algorithm>
#include <cmath>
#include <mutex>
#include <memory>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using namespace Acore::ChatCommands;

namespace
{
    constexpr uint32 SHIPWRIGHT_TEXT = 9190020;
    constexpr float CREW_RANGE = 40.0f;
    constexpr uint32 SEA_MAP = 12900;
    constexpr uint32 ARENA_MAP = 12901;     // NAVAL7A: open water without islands, for matches
    constexpr uint8 ARENA_LEVEL = 80;

    inline bool IsNavalSea(uint32 mapId) { return mapId == SEA_MAP || mapId == ARENA_MAP; }
    bool ArenaBusy(ObjectGuid guid);        // RebornNavalArena.h
    constexpr float SEA_EDGE = 1450.0f;     // the sea has terrain out to 1600 yards from its middle
    constexpr float BUOY_RANGE = 20.0f;
    constexpr uint32 BUOY_SECONDS = 3;      // stay this long beside a buoy to set sail
    constexpr uint32 SPELL_BREATHE = 11789; // passive water breathing, never saved to the character
    constexpr float SUNK_DEPTH = 1.5f;      // a hull this far under the surface has sunk
    constexpr uint32 SUNK_CHECKS = 2;       // seconds it has to stay there
    constexpr time_t FLOAT_COOLDOWN = 15;   // seconds between automatic refloats of one captain
    // Stock "Water Walk" aura (permanent, not broken by damage), worn by the boat itself.
    // The core keeps the water walking flag in the helmsman's movement packets only while the unit he
    // drives has such an aura; without it everyone else sees the boat dip under the water and jump back.
    // Boats sailed by playerbots move on server splines, look right already and do not get it.
    constexpr uint32 SPELL_BOAT_WATER_WALK = 10665;

    // Buoy positions must match the gameobject spawns in the BOAT4A SQL. +X is north, +Y is west.
    struct Port
    {
        uint32 map;
        float buoyX, buoyY;
        float backX, backY, backO;      // where you arrive when sailing back, facing the harbor
        char const* name;
    };

    Port const PORTS[] =
    {
        { 0, -8303.0f, 1602.0f, -8303.0f, 1547.0f, 4.71f, "暴风城港口" },
        { 0, -14298.0f, 800.0f, -14298.0f, 745.0f, 4.71f, "藏宝海湾" },
        { 1, -1020.0f, -3994.0f, -1010.0f, -3940.0f, 1.39f, "棘齿城" }
    };
    constexpr float SEA_BUOY_X = -90.0f;
    constexpr float SEA_BUOY_Y = 0.0f;

    constexpr char ADDON_PREFIX[] = "RBSHIP\t";
    constexpr uint32 MAX_GOLD = 200000;
    constexpr uint32 PAGE_SIZE = 12;        // boats per gossip page (the client menu holds 32 lines)

    struct Hull
    {
        uint32 id = 0;
        std::string key;
        uint32 entry = 0;       // 0: not imported yet
        std::string name;
        uint32 gold = 0;        // catalog defaults, see Price() and Level()
        uint32 level = 1;
        uint32 seats = 1;
        float speed = 1.0f, length = 0.0f, width = 0.0f, height = 0.0f;
        float draft = 1.0f;     // least water depth in yards
    };

    // Filled once at startup and never changed afterwards, so pointers into it stay valid.
    std::vector<Hull> sCatalog;

    void LoadCatalog()
    {
        sCatalog.clear();
        QueryResult result = WorldDatabase.Query("SELECT id, boat_key, entry, name_zh, price_gold, level, seats, speed, "
            "length, width, height, draft FROM reborn_boat_catalog WHERE enabled = 1 ORDER BY id");
        if (!result)
        {
            LOG_ERROR("server.loading", "mod-reborn-boat: reborn_boat_catalog is empty or missing (run the SHIPA1 SQL).");
            return;
        }

        do
        {
            Field* field = result->Fetch();
            Hull hull;
            hull.id = field[0].Get<uint32>();
            hull.key = field[1].Get<std::string>();
            hull.entry = field[2].Get<uint32>();
            hull.name = field[3].Get<std::string>();
            hull.gold = field[4].Get<uint32>();
            hull.level = field[5].Get<uint32>();
            hull.seats = field[6].Get<uint32>();
            hull.speed = field[7].Get<float>();
            hull.length = field[8].Get<float>();
            hull.width = field[9].Get<float>();
            hull.height = field[10].Get<float>();
            hull.draft = field[11].Get<float>();
            if (hull.entry && !sObjectMgr->GetCreatureTemplate(hull.entry))
            {
                LOG_ERROR("server.loading", "mod-reborn-boat: boat {} has no creature_template {}.", hull.key, hull.entry);
                hull.entry = 0;
            }
            sCatalog.push_back(std::move(hull));
        } while (result->NextRow());

        LOG_INFO("server.loading", "mod-reborn-boat: {} boats in the catalog.", sCatalog.size());
    }

    Hull const* FindHull(uint32 entry)
    {
        for (Hull const& hull : sCatalog)
            if (entry && hull.entry == entry)
                return &hull;
        return nullptr;
    }

    Hull const* FindById(uint32 id)
    {
        for (Hull const& hull : sCatalog)
            if (hull.id == id)
                return &hull;
        return nullptr;
    }

    // The boat GM sea tests use when nothing is chosen: the longship.
    Hull const* FallbackHull()
    {
        return FindHull(9190001);
    }

    uint32 Override(std::string const& name, uint32 fallback, uint32 maximum)
    {
        int32 const value = sConfigMgr->GetOption<int32>(name, -1, false);
        return value < 0 ? fallback : std::min<uint32>(uint32(value), maximum);
    }

    uint32 Price(Hull const& hull) { return Override("RebornBoat.Price." + hull.key, hull.gold, MAX_GOLD); }
    uint32 Level(Hull const& hull) { return Override("RebornBoat.Level." + hull.key, hull.level, 255); }

    std::unordered_set<uint32> OwnedBoats(Player* player)
    {
        std::unordered_set<uint32> owned;
        if (QueryResult result = CharacterDatabase.Query("SELECT boat FROM reborn_boat_owned WHERE account = {}",
            player->GetSession()->GetAccountId()))
        {
            do
                owned.insert(result->Fetch()[0].Get<uint32>());
            while (result->NextRow());
        }
        return owned;
    }

    Hull const* ChosenHull(Player* player)
    {
        QueryResult result = CharacterDatabase.Query("SELECT entry FROM reborn_boat_choice WHERE guid = {}",
            player->GetGUID().GetCounter());
        return result ? FindHull(result->Fetch()[0].Get<uint32>()) : nullptr;
    }

    void ChooseHull(Player* player, Hull const& hull)
    {
        CharacterDatabase.DirectExecute("REPLACE INTO reborn_boat_choice (guid, entry) VALUES ({}, {})",
            player->GetGUID().GetCounter(), hull.entry);
    }

    // Returns an empty string on success, otherwise the protocol error code.
    char const* BuyBoat(Player* player, Hull const& hull)
    {
        if (!hull.entry)
            return "UNAVAILABLE";
        if (OwnedBoats(player).count(hull.id))
            return "OWNED";
        if (player->GetLevel() < Level(hull))
            return "LEVEL";

        uint32 const price = Price(hull) * GOLD;
        if (!player->HasEnoughMoney(price))
            return "MONEY";

        player->ModifyMoney(-int32(price));
        CharacterDatabase.DirectExecute("INSERT IGNORE INTO reborn_boat_owned (account, boat) VALUES ({}, {})",
            player->GetSession()->GetAccountId(), hull.id);
        ChooseHull(player, hull);
        return "";
    }

    char const* SetBoat(Player* player, Hull const& hull)
    {
        if (!hull.entry)
            return "UNAVAILABLE";
        if (!OwnedBoats(player).count(hull.id))
            return "NOTOWNED";

        ChooseHull(player, hull);
        return "";
    }

    char const* ErrorText(std::string const& code)
    {
        if (code == "LEVEL")
            return "等级不够。";
        if (code == "MONEY")
            return "金币不够。";
        if (code == "OWNED")
            return "你已经拥有这艘船。";
        if (code == "NOTOWNED")
            return "你还没有买这艘船。";
        return "这艘船还没有开放。";
    }

    // owner -> boat
    std::unordered_map<ObjectGuid, ObjectGuid> sBoats;

    Creature* FindBoat(Player* player)
    {
        auto itr = sBoats.find(player->GetGUID());
        if (itr == sBoats.end())
            return nullptr;

        return ObjectAccessor::GetCreatureOrPetOrVehicle(*player, itr->second);
    }

    bool RemoveBoat(Player* player)
    {
        Creature* boat = FindBoat(player);
        sBoats.erase(player->GetGUID());
        if (!boat)
            return false;

        LOG_INFO("module", "mod-reborn-boat: removing the boat of {} at {:.1f} {:.1f} {:.1f}, hull {:.0f}%, captain alive {}",
            player->GetName(), boat->GetPositionX(), boat->GetPositionY(), boat->GetPositionZ(), boat->GetHealthPct(),
            player->IsAlive());

        if (Vehicle* kit = boat->GetVehicleKit())
            kit->RemoveAllPassengers();

        boat->DespawnOrUnsummon();
        return true;
    }

#include "RebornNaval.h"
#include "RebornNavalWar.h"

    // Looks for deep enough water under the player or a short way ahead (so it also works from a dock or beach).
    bool FindWater(Player* player, float draft, Position& out)
    {
        Map* map = player->GetMap();
        float const o = player->GetOrientation();
        for (float dist : { 0.0f, 8.0f, 14.0f, 20.0f, 28.0f })
        {
            float const x = player->GetPositionX() + std::cos(o) * dist;
            float const y = player->GetPositionY() + std::sin(o) * dist;
            LiquidData const liquid = map->GetLiquidData(player->GetPhaseMask(), x, y, player->GetPositionZ(),
                player->GetCollisionHeight(), {});
            if (liquid.Status == LIQUID_MAP_NO_WATER || liquid.Level <= INVALID_HEIGHT)
                continue;
            if (liquid.Level - liquid.DepthLevel < draft)
                continue;
            float const above = player->GetPositionZ() - liquid.Level;
            if (above > 12.0f || above < -6.0f)
                continue;

            out.Relocate(x, y, liquid.Level, o);
            return true;
        }
        return false;
    }

    bool IsEmpty(Vehicle& kit)
    {
        for (uint8 seat = 0; seat < MAX_VEHICLE_SEATS; ++seat)
            if (kit.GetPassenger(seat))
                return false;
        return true;
    }

    // Party bots near the boat take the free passenger seats. Returns how many were told to board.
    uint32 CallCrew(Player* owner, Creature* boat)
    {
        Group* group = owner->GetGroup();
        Vehicle* kit = boat->GetVehicleKit();
        if (!group || !kit)
            return 0;

        uint32 boarded = 0;
        for (GroupReference* ref = group->GetFirstMember(); ref; ref = ref->next())
        {
            Player* member = ref->GetSource();
            if (!member || member == owner || !member->GetSession()->IsBot() || !member->IsInMap(boat))
                continue;
            if (!member->IsAlive() || member->IsInCombat() || member->GetVehicle() || !member->IsWithinDist(boat, CREW_RANGE))
                continue;
            if (!kit->GetAvailableSeatCount())
                break;

            member->RemoveAurasByType(SPELL_AURA_MOUNTED);
            member->EnterVehicle(boat, -1);
            ++boarded;
        }
        return boarded;
    }

    // relaunch: the same voyage putting the boat back (arrival, refloat), allowed in a fight.
    Creature* SummonBoat(Player* player, Hull const& hull, bool relaunch = false)
    {
        ChatHandler handler(player->GetSession());

        if (!player->IsAlive() || (!relaunch && player->IsInCombat()) || player->GetVehicle() || player->GetTransport() || player->IsInFlight()
            || player->GetMap()->IsDungeon() || player->GetMap()->IsBattlegroundOrArena())
        {
            handler.SendSysMessage("现在不能召唤船（死亡、战斗、载具、飞行中，或在副本和战场里）。");
            return nullptr;
        }

        if (!relaunch && ArenaBusy(player->GetGUID()))
        {
            handler.SendSysMessage("比赛中不能重新召唤船。");
            return nullptr;
        }

        bool const naval = IsNavalSea(player->GetMapId()) && NavalEnabled();
        if (naval && !relaunch)
        {
            time_t const left = SunkUntil()[player->GetGUID()] - GameTime::GetGameTime().count();
            if (left > 0)
            {
                handler.PSendSysMessage("船刚被击沉，{} 秒后才能再下水。", uint32(left));
                return nullptr;
            }
        }

        Position pos;
        if (!FindWater(player, hull.draft, pos))
        {
            handler.SendSysMessage("脚下和前方没有足够深的水。请面向水面，站在岸边、码头或水里；大船需要更深的水。");
            return nullptr;
        }

        player->RemoveAurasByType(SPELL_AURA_MOUNTED);

        TempSummon* boat = player->SummonCreature(hull.entry, pos, TEMPSUMMON_MANUAL_DESPAWN);
        if (!boat)
        {
            handler.SendSysMessage("召唤失败：请确认船只的 SQL 已执行。");
            return nullptr;
        }

        sBoats[player->GetGUID()] = boat->GetGUID();
        boat->SetWaterWalking(true);
        if (!player->GetSession()->IsBot() && !boat->AddAura(SPELL_BOAT_WATER_WALK, boat))
            LOG_ERROR("module", "mod-reborn-boat: water walk aura {} not applied to boat {}; others will see it bob",
                SPELL_BOAT_WATER_WALK, hull.entry);
        if (naval)
        {
            auto carried = CarriedHealth().find(player->GetGUID());
            ArmBoat(boat, player, hull, carried != CarriedHealth().end() ? carried->second : 100.0f);
            StartGuard(player, boat);
        }
        CarriedHealth().erase(player->GetGUID());
        player->EnterVehicle(boat, 0);
        handler.PSendSysMessage("{}已下水。W/S 前后，A/D 转向；再输入 .boat 收回。", hull.name);
        return boat;
    }

    // Nearest buoy on the player's map: false when this map has none.
    bool NearestBuoy(WorldObject const* from, float& x, float& y, char const*& name)
    {
        if (from->GetMapId() == SEA_MAP)
        {
            x = SEA_BUOY_X;
            y = SEA_BUOY_Y;
            name = "返航";
            return true;
        }

        float best = -1.0f;
        for (Port const& port : PORTS)
        {
            if (port.map != from->GetMapId())
                continue;
            float const d = from->GetExactDist2d(port.buoyX, port.buoyY);
            if (best < 0.0f || d < best)
            {
                best = d;
                x = port.buoyX;
                y = port.buoyY;
                name = port.name;
            }
        }
        return best >= 0.0f;
    }

    void TellRoute(Player* player)
    {
        ChatHandler handler(player->GetSession());
        float x = 0.0f, y = 0.0f;
        char const* name = "";
        if (!NearestBuoy(player, x, y, name))
        {
            handler.SendSysMessage("这块大陆没有航标。航标在暴风城港口、藏宝海湾和棘齿城的外海。");
            return;
        }

        static char const* const DIRECTIONS[8] = { "北", "西北", "西", "西南", "南", "东南", "东", "东北" };
        float angle = std::atan2(y - player->GetPositionY(), x - player->GetPositionX());
        if (angle < 0.0f)
            angle += 2.0f * float(M_PI);
        uint32 const sector = uint32(angle / (float(M_PI) / 4.0f) + 0.5f) % 8;
        handler.PSendSysMessage("最近的航标（{}）：{}方向约 {} 码。开船到光柱旁停几秒即可启航。",
            name, DIRECTIONS[sector], uint32(player->GetExactDist2d(x, y)));
    }

    // Where each sailor was before ".boat sea".
    std::unordered_map<ObjectGuid, WorldLocation> sHomes;

    // After the teleport: launch the boat once the captain has arrived, then seat those who sailed along.
    void LaunchAfterArrival(Player* captain, Hull const* hull, uint32 mapId, std::vector<ObjectGuid> crew, uint32 tries)
    {
        captain->m_Events.AddEventAtOffset([captain, hull, mapId, crew, tries]()
        {
            if (!captain->IsInWorld() || captain->IsBeingTeleported() || captain->GetMapId() != mapId)
            {
                if (tries)
                    LaunchAfterArrival(captain, hull, mapId, crew, tries - 1);
                return;
            }

            if (captain->GetVehicle() || !SummonBoat(captain, *hull, true))
                return;

            for (uint32 delay : { 2000u, 6000u })
                captain->m_Events.AddEventAtOffset([captain, crew]()
                {
                    Creature* boat = FindBoat(captain);
                    Vehicle* kit = boat ? boat->GetVehicleKit() : nullptr;
                    if (!kit)
                        return;
                    for (ObjectGuid const& guid : crew)
                    {
                        Player* mate = ObjectAccessor::GetPlayer(*boat, guid);
                        if (mate && mate->IsAlive() && !mate->IsInCombat() && !mate->GetVehicle()
                            && mate->IsWithinDist(boat, CREW_RANGE) && kit->GetAvailableSeatCount())
                            mate->EnterVehicle(boat, -1);
                    }
                }, Milliseconds(delay));
        }, 3000ms);
    }

    // Water surface in the column the unit is in.
    bool SurfaceAt(Unit const* unit, float& level)
    {
        LiquidData const liquid = unit->GetMap()->GetLiquidData(unit->GetPhaseMask(), unit->GetPositionX(),
            unit->GetPositionY(), unit->GetPositionZ(), unit->GetCollisionHeight(), {});
        if (liquid.Status == LIQUID_MAP_NO_WATER || liquid.Level <= INVALID_HEIGHT)
            return false;

        level = liquid.Level;
        return true;
    }

    bool IsSunk(Unit const* unit)
    {
        float level = 0.0f;
        return SurfaceAt(unit, level) && level - unit->GetPositionZ() > SUNK_DEPTH;
    }

    // Takes the captain and everyone aboard to another water and puts them back on the boat.
    void Voyage(Player* captain, Hull const& hull, WorldLocation const& dest)
    {
        std::vector<ObjectGuid> crew;
        if (Creature* boat = FindBoat(captain))
            if (Vehicle* kit = boat->GetVehicleKit())
                for (uint8 seat = 0; seat < MAX_VEHICLE_SEATS; ++seat)
                    if (Unit* unit = kit->GetPassenger(seat))
                        if (unit->ToPlayer() && unit != captain)
                            crew.push_back(unit->GetGUID());

        std::vector<Player*> mates;
        for (ObjectGuid const& guid : crew)
            if (Player* mate = ObjectAccessor::GetPlayer(*captain, guid))
                mates.push_back(mate);

        // A refloat or sea-edge return must not repair the hull for free.
        if (Creature* boat = FindBoat(captain))
            if (boat->GetMapId() == dest.GetMapId() && boat->IsAlive())
                CarriedHealth()[captain->GetGUID()] = boat->GetHealthPct();

        RemoveBoat(captain);
        if (!captain->TeleportTo(dest))
        {
            ChatHandler(captain->GetSession()).SendSysMessage("无法启航：请确认 BOAT3A 的 Map.dbc 和地图文件已安装。");
            return;
        }

        for (Player* mate : mates)
            mate->TeleportTo(dest);

        LaunchAfterArrival(captain, &hull, dest.GetMapId(), crew, 20);
    }

    void SailToSea(Player* player, Hull const& hull)
    {
        Voyage(player, hull, WorldLocation(SEA_MAP, 0.0f, 0.0f, 0.5f, 0.0f));
    }

    WorldLocation PortArrival(Port const& port)
    {
        return WorldLocation(port.map, port.backX, port.backY, 0.5f, port.backO);
    }

    // Water walking only holds a hull that is above the water, so a sunken one is launched again on top.
    bool Refloat(Player* captain)
    {
        Creature* boat = FindBoat(captain);
        Hull const* hull = boat ? FindHull(boat->GetEntry()) : nullptr;
        float level = 0.0f;
        if (!hull || !boat->IsAlive() || !captain->IsAlive() || captain->IsBeingTeleported()
            || (captain->GetVehicleBase() != boat && !captain->IsWithinDist(boat, CREW_RANGE))
            || !SurfaceAt(boat, level))
            return false;

        Voyage(captain, *hull, WorldLocation(boat->GetMapId(), boat->GetPositionX(), boat->GetPositionY(),
            level + 0.5f, boat->GetOrientation()));
        return true;
    }

    // captain -> time of the last automatic refloat
    std::unordered_map<ObjectGuid, time_t> sFloated;

    // Where this sailor came from; after a server restart, the harbor of their side.
    WorldLocation HomeOf(Player* player)
    {
        auto itr = sHomes.find(player->GetGUID());
        if (itr != sHomes.end())
            return itr->second;
        return PortArrival(PORTS[player->GetTeamId() == TEAM_HORDE ? 2 : 0]);
    }
}

namespace
{
    void SendShop(Player* player, std::string const& text)
    {
        WorldPacket data;
        ChatHandler::BuildChatPacket(data, CHAT_MSG_WHISPER, LANG_ADDON, player, player, std::string(ADDON_PREFIX) + text);
        player->GetSession()->SendPacket(&data);
    }

    // The ranking window: RKB board / RKR place name class sunk lost best duelWon duelLost team (top 20)
    // / RKM place(0 = not listed) sunk lost streak best duelWon duelLost listed allianceSunk hordeSunk / RKE board
    // team: 0 Alliance, 1 Horde
    // Boards 3, 4, 5 (1v1, 2v2, 5v5): the same lines with rating, wins, losses in the places of sunk, lost, best.
    void SendArenaRank(Player* player, uint32 board)
    {
        uint32 const bracket = board == 3 ? 1 : board == 4 ? 2 : 5;
        std::vector<ArenaRow> const rows = ArenaRanked(bracket);
        ObjectGuid::LowType const self = player->GetGUID().GetCounter();
        SendShop(player, Acore::StringFormat("RKB\t{}", board));
        uint32 myPlace = 0;
        for (std::size_t i = 0; i < rows.size(); ++i)
        {
            if (rows[i].first == self)
                myPlace = uint32(i + 1);
            if (i >= 20)
                continue;
            ArenaRecord const& r = rows[i].second;
            if (CharacterCacheEntry const* who = sCharacterCache->GetCharacterCacheByGuid(ObjectGuid::Create<HighGuid::Player>(rows[i].first)))
                SendShop(player, Acore::StringFormat("RKR\t{}\t{}\t{}\t{}\t{}\t{}\t0\t0\t{}", i + 1, who->Name,
                    uint32(who->Class), r.rating, r.wins, r.losses, uint32(Player::TeamIdForRace(who->Race))));
        }
        ArenaRecord const mine = MyArena(bracket, self);
        std::pair<uint32, uint32> const sides = FactionSinkings();
        SendShop(player, Acore::StringFormat("RKM\t{}\t{}\t{}\t{}\t0\t0\t0\t{}\t{}\t{}", myPlace, mine.rating, mine.wins,
            mine.losses, rows.size(), sides.first, sides.second));
        SendShop(player, Acore::StringFormat("RKE\t{}", board));
    }

    void SendRank(Player* player, uint32 board)
    {
        if (board >= 3)
        {
            SendArenaRank(player, board);
            return;
        }
        std::vector<WarRow> const rows = Ranked(board);
        ObjectGuid::LowType const self = player->GetGUID().GetCounter();
        SendShop(player, Acore::StringFormat("RKB\t{}", board));
        uint32 myPlace = 0;
        for (std::size_t i = 0; i < rows.size(); ++i)
        {
            if (rows[i].first == self)
                myPlace = uint32(i + 1);
            if (i >= 20)
                continue;
            WarRecord const& r = rows[i].second;
            if (CharacterCacheEntry const* who = sCharacterCache->GetCharacterCacheByGuid(ObjectGuid::Create<HighGuid::Player>(rows[i].first)))
                SendShop(player, Acore::StringFormat("RKR\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}", i + 1, who->Name,
                    uint32(who->Class), r.sunk, r.lost, r.best, r.duelWon, r.duelLost,
                    uint32(Player::TeamIdForRace(who->Race))));
        }
        WarRecord const mine = MyWar(self);
        std::pair<uint32, uint32> const sides = FactionSinkings();
        SendShop(player, Acore::StringFormat("RKM\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}", myPlace, mine.sunk, mine.lost,
            mine.streak, mine.best, mine.duelWon, mine.duelLost, rows.size(), sides.first, sides.second));
        SendShop(player, Acore::StringFormat("RKE\t{}", board));
    }

    // BEGIN count / SHIP id key entry gold level seats speed*10 length*10 width*10 height*10 owned current available / END copper level
    void SendList(Player* player)
    {
        std::unordered_set<uint32> const owned = OwnedBoats(player);
        Hull const* chosen = ChosenHull(player);
        SendShop(player, Acore::StringFormat("BEGIN\t{}", sCatalog.size()));
        for (Hull const& hull : sCatalog)
            SendShop(player, Acore::StringFormat("SHIP\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",
                hull.id, hull.key, hull.entry, Price(hull), Level(hull), hull.seats,
                uint32(hull.speed * 10.0f + 0.5f), uint32(hull.length * 10.0f + 0.5f),
                uint32(hull.width * 10.0f + 0.5f), uint32(hull.height * 10.0f + 0.5f),
                owned.count(hull.id) ? 1 : 0, chosen == &hull ? 1 : 0, hull.entry ? 1 : 0));
        SendShop(player, Acore::StringFormat("END\t{}\t{}", player->GetMoney(), uint32(player->GetLevel())));
    }

    // UPG boat owned levels(4) prices(4, 0 = maxed) hp attack armor dodge speed*10 ramDamage stunMs range gunRange money steps(8)
    void SendUpgrades(Player* player, uint32 boatId)
    {
        Hull const* hull = FindById(boatId);
        if (!hull)
            return;
        bool const owned = OwnedBoats(player).count(boatId) != 0;
        NavalUpgrade upgrade = owned ? LoadUpgrade(player, *hull) : NavalUpgrade();
        NavalStats const stats = StatsOf(*hull, upgrade, player->GetLevel());
        uint32 prices[4];
        for (uint32 part = 0; part < 4; ++part)
        {
            uint32 const level = UpgradeLevelOf(upgrade, part);
            prices[part] = level >= NAVAL_MAX_UPGRADE ? 0 : UpgradePrice(*hull, level);
        }
        SendShop(player, Acore::StringFormat("UPG\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",
            boatId, owned ? 1 : 0, upgrade.cannon, upgrade.hull, upgrade.sail, upgrade.ram, prices[0], prices[1], prices[2], prices[3],
            stats.hp, stats.attack, stats.armor, stats.dodge, stats.speedX10, stats.ramDamage, stats.stunMs, stats.range, stats.gunRange,
            uint32(player->GetMoney() / GOLD),
            NavalOption("UpgradeStepPct", 7), NavalOption("ArmorPerLevel", 2), NavalOption("HullDodgePct", 2), NavalOption("UpgradeStepPct", 7),
            NavalOption("RangeStepPct", 2), NavalOption("SailStepPct", 4), NavalOption("RamStepPct", 10), NavalOption("RamStunStepMs", 300)));
    }

    void HandleShopMessage(Player* player, std::string const& body)
    {
        std::string const verb = body.substr(0, body.find('\t'));
        uint32 const id = verb.size() < body.size() ? uint32(strtoul(body.c_str() + verb.size() + 1, nullptr, 10)) : 0;

        if (verb == "LIST")
            SendList(player);
        else if (verb == "BUY" || verb == "SET")
        {
            Hull const* hull = FindById(id);
            std::string const error = !hull ? "UNAVAILABLE" : verb == "BUY" ? BuyBoat(player, *hull) : SetBoat(player, *hull);
            if (error.empty())
            {
                SendShop(player, Acore::StringFormat("OK\t{}\t{}", verb, id));
                SendList(player);
            }
            else
                SendShop(player, "ERR\t" + error);
        }
        else if (verb == "SUMMON")
        {
            Hull const* hull = ChosenHull(player);
            if (!hull)
                SendShop(player, "ERR\tNOTOWNED");
            else if (RecallRefused(player))
                SendShop(player, "ERR\tSUMMON");
            else
            {
                RemoveBoat(player);
                SendShop(player, SummonBoat(player, *hull) ? "OK\tSUMMON\t0" : "ERR\tSUMMON");
            }
        }
        else if (verb == "DISMISS")
        {
            if (!RecallRefused(player))
            {
                RemoveBoat(player);
                SendShop(player, "OK\tDISMISS\t0");
            }
        }
        else if (verb == "UPG")
            SendUpgrades(player, id);
        else if (verb == "UPGBUY")
        {
            // UPGBUY <TAB> boat <TAB> part
            size_t const second = body.find('\t', verb.size() + 1);
            uint32 const part = second == std::string::npos ? 9 : uint32(strtoul(body.c_str() + second + 1, nullptr, 10));
            if (Hull const* hull = FindById(id))
                BuyUpgrade(player, *hull, part);
            SendUpgrades(player, id);
            SendShop(player, "OK\tUPGBUY\t0");
        }
        else if (verb == "ROUTE")
            TellRoute(player);
        else if (verb == "FLOAT")
            SendShop(player, Refloat(player) ? "OK\tFLOAT\t0" : "ERR\tFLOAT");
        // anything else is our own reply echoing back
    }
}

#include "RebornNavalCombat.h"
#include "RebornNavalExpedition.h"
#include "RebornNavalHonors.h"
#include "RebornNavalArena.h"

struct npc_reborn_boatAI : public NavalHullAI
{
    explicit npc_reborn_boatAI(Creature* creature) : NavalHullAI(creature) { }

    // Taking a hit drops the boat out of full speed.
    void DamageTaken(Unit* attacker, uint32& damage, DamageEffectType /*type*/, SpellSchoolMask /*school*/) override
    {
        if (!naval.armed || !damage || attacker == me)
            return;
        if (HullAI(attacker))
            naval.foeHit = GameTime::GetGameTime().count();
        damage = std::max<uint32>(1, damage * (100 - std::min<uint32>(naval.armor, 90)) / 100);
        if (me->GetMapId() == ARENA_MAP)
            ArenaHit(me, OwnerGuid(), damage);
        naval.calm = 0;
        if (naval.gear == 2)
        {
            naval.gear = 1;
            NavalSpeed(me, naval);
        }
    }

    // Sunk: everyone goes into the water and the captain waits before launching again.
    void JustDied(Unit* killer) override
    {
        LOG_INFO("module", "mod-reborn-boat: boat {} sunk by {} at {:.1f} {:.1f} {:.1f}", me->GetName(),
            killer ? killer->GetName() : "unknown", me->GetPositionX(), me->GetPositionY(), me->GetPositionZ());
        ObjectGuid const owner = OwnerGuid();
        // NAVAL6A: a player boat sunk by another player is told to everybody on the sea.
        Player* sunkBy = killer ? killer->GetCharmerOrOwnerPlayerOrPlayerItself() : nullptr;
        Player* sailor = ObjectAccessor::GetPlayer(*me, owner);
        if (naval.armed && sunkBy && sailor && sunkBy != sailor)
        {
            SeaNews(me->GetMap(), Acore::StringFormat("【海战】{} 击沉了 {} 的船！", sunkBy->GetName(), sailor->GetName()));
            WarSinking(me, sailor, sunkBy, killer->ToCreature());
            NavalHonors(sunkBy);
        }
        else if (naval.armed)
            WarStreakOver(owner);
        if (Vehicle* kit = me->GetVehicleKit())
            kit->RemoveAllPassengers();
        auto itr = sBoats.find(owner);
        if (itr != sBoats.end() && itr->second == me->GetGUID())
            sBoats.erase(itr);
        if (naval.armed)
        {
            uint32 const wait = NavalOption("SunkSeconds", 60);
            SunkUntil()[owner] = GameTime::GetGameTime().count() + wait;
            if (Player* captain = ObjectAccessor::GetPlayer(*me, owner))
            {
                ChatHandler(captain->GetSession()).PSendSysMessage("你的船被击沉了！{} 秒后可以重新下水。", wait);
                SendShop(captain, Acore::StringFormat("SUNK\t{}", wait));
            }
        }
        me->DespawnOrUnsummon(5s);
    }

    ObjectGuid OwnerGuid() const
    {
        TempSummon const* summon = me->ToTempSummon();
        return summon ? summon->GetSummonerGUID() : ObjectGuid::Empty;
    }

    void UpdateAI(uint32 diff) override
    {
        if (naval.armed && me->IsAlive())
        {
            if (naval.boostMs)
            {
                naval.boostMs -= std::min(naval.boostMs, diff);
                if (!naval.boostMs)
                    NavalSpeed(me, naval);
            }
            if (naval.timer > diff)
                naval.timer -= diff;
            else
            {
                naval.timer = 1000;
                NavalTick(this, me);
            }
        }

        if (_checkTimer > diff)
        {
            _checkTimer -= diff;
            return;
        }
        _checkTimer = 1000;

        // Only a boat with its owner at the helm sails anywhere.
        Vehicle* kit = me->GetVehicleKit();
        Unit* helm = kit ? kit->GetPassenger(0) : nullptr;
        Player* captain = helm ? helm->ToPlayer() : nullptr;
        Hull const* hull = FindHull(me->GetEntry());

        // Evading and the like strip auras.
        if (captain && !captain->GetSession()->IsBot() && !me->HasAura(SPELL_BOAT_WATER_WALK))
            me->AddAura(SPELL_BOAT_WATER_WALK, me);

        _sunk = IsSunk(me) ? _sunk + 1 : 0;
        if (_sunk >= SUNK_CHECKS && sConfigMgr->GetOption<bool>("RebornBoat.AutoFloat", true, false))
        {
            if (captain && captain->GetGUID() == OwnerGuid())
            {
                time_t const now = GameTime::GetGameTime().count();
                if (now - sFloated[captain->GetGUID()] >= FLOAT_COOLDOWN)
                {
                    sFloated[captain->GetGUID()] = now;
                    Float(captain);
                    return;
                }
            }
            else if (kit && IsEmpty(*kit))
            {
                me->DespawnOrUnsummon(1s);      // left behind under water, e.g. after a disconnect
                _checkTimer = 10000;
                return;
            }
        }

        if (!captain || !hull || captain->GetGUID() != OwnerGuid())
        {
            _beside = 0;
            return;
        }

        if (me->GetMapId() == SEA_MAP
            && (std::fabs(me->GetPositionX()) >= SEA_EDGE || std::fabs(me->GetPositionY()) >= SEA_EDGE))
        {
            Depart(captain, hull, WorldLocation(SEA_MAP, 0.0f, 0.0f, 0.5f, 0.0f), "再往外就是海域尽头了，把你送回中央。");
            return;
        }

        float x = 0.0f, y = 0.0f;
        char const* name = "";
        if (!NearestBuoy(me, x, y, name))
            return;

        float const distance = me->GetExactDist2d(x, y);
        if (distance > BUOY_RANGE)
        {
            if (_beside)
                ChatHandler(captain->GetSession()).SendSysMessage("已离开航标，取消启航。");
            _beside = 0;
            if (distance > BUOY_RANGE + 10.0f)
                _armed = true;      // a boat launched beside a buoy must leave it first
            return;
        }

        if (!_armed || captain->IsInCombat())
            return;

        if (!_beside)
            ChatHandler(captain->GetSession()).PSendSysMessage("{}秒后启航，开远一点可以取消。", BUOY_SECONDS);

        if (++_beside <= BUOY_SECONDS)
            return;

        if (me->GetMapId() == SEA_MAP)
        {
            Depart(captain, hull, HomeOf(captain), "返航。");
            return;
        }

        for (Port const& port : PORTS)
            if (port.map == me->GetMapId() && port.buoyX == x && port.buoyY == y)
            {
                sHomes[captain->GetGUID()] = PortArrival(port);
                Depart(captain, hull, WorldLocation(SEA_MAP, 0.0f, 0.0f, 0.5f, 0.0f), "启航！前方是试验海域。");
                return;
            }
    }

    // Leaves one tick later: the voyage removes this boat, which must not happen inside its own update.
    void Depart(Player* captain, Hull const* hull, WorldLocation const& dest, char const* text)
    {
        _checkTimer = 10000;
        _beside = 0;
        _armed = false;
        ObjectGuid const boatGuid = me->GetGUID();
        captain->m_Events.AddEventAtOffset([captain, hull, dest, text, boatGuid]()
        {
            Creature* boat = FindBoat(captain);
            if (!captain->IsInWorld() || !boat || boat->GetGUID() != boatGuid)
                return;
            ChatHandler(captain->GetSession()).SendSysMessage(text);
            Voyage(captain, *hull, dest);
        }, 100ms);
    }

    // Same reason as Depart: refloating removes this boat.
    void Float(Player* captain)
    {
        _checkTimer = 10000;
        _sunk = 0;
        ObjectGuid const boatGuid = me->GetGUID();
        captain->m_Events.AddEventAtOffset([captain, boatGuid]()
        {
            Creature* boat = FindBoat(captain);
            if (!captain->IsInWorld() || !boat || boat->GetGUID() != boatGuid)
                return;
            LOG_INFO("module", "mod-reborn-boat: automatic refloat for {}, boat at {:.1f} {:.1f} {:.1f}",
                captain->GetName(), boat->GetPositionX(), boat->GetPositionY(), boat->GetPositionZ());
            if (Refloat(captain))
                ChatHandler(captain->GetSession()).SendSysMessage("船沉到水下了，已浮回水面。");
        }, 100ms);
    }

    // Boarding finishes a tick later, so everything here runs after a short delay and checks again.
    void PassengerBoarded(Unit* passenger, int8 seatId, bool apply) override
    {
        Creature* boat = me;
        ObjectGuid const owner = OwnerGuid();
        ObjectGuid const who = passenger->GetGUID();

        // Nobody drowns while aboard, even if the hull goes under.
        if (passenger->IsPlayer())
        {
            if (apply)
                me->AddAura(SPELL_BREATHE, passenger);
            else
                passenger->RemoveAurasDueToSpell(SPELL_BREATHE, me->GetGUID());
        }

        if (!apply)
        {
            if (who == owner && naval.armed)
                if (Player* captain = passenger->ToPlayer())
                    SendShop(captain, "SEAOFF");

            // The captain left the helm: party bots get off too.
            if (who == owner)
                boat->m_Events.AddEventAtOffset([boat]()
                {
                    Vehicle* kit = boat->GetVehicleKit();
                    if (!kit)
                        return;
                    for (uint8 seat = 1; seat < MAX_VEHICLE_SEATS; ++seat)
                        if (Unit* unit = kit->GetPassenger(seat))
                            if (Player* player = unit->ToPlayer())
                                if (player->GetSession()->IsBot())
                                    player->ExitVehicle();
                }, 200ms);
            return;
        }

        if (seatId != 0)
            return;

        if (who != owner)
        {
            // Only the owner takes the helm; others move to a passenger seat.
            boat->m_Events.AddEventAtOffset([boat, who]()
            {
                Player* player = ObjectAccessor::GetPlayer(*boat, who);
                if (!player || player->GetVehicleBase() != boat)
                    return;
                player->ExitVehicle();
                if (Vehicle* kit = boat->GetVehicleKit())
                    if (kit->GetAvailableSeatCount() > 1)
                        player->EnterVehicle(boat, 1);
            }, 200ms);
            return;
        }

        // The driver's client controls the boat now and needs the water walking packet again.
        for (uint32 delay : { 200u, 1000u })
            boat->m_Events.AddEventAtOffset([boat]() { boat->SetWaterWalking(true); }, Milliseconds(delay));

        boat->m_Events.AddEventAtOffset([boat, who]()
        {
            if (Player* captain = ObjectAccessor::GetPlayer(*boat, who))
                if (captain->GetVehicleBase() == boat)
                    CallCrew(captain, boat);
        }, 1500ms);
    }

private:
    uint32 _checkTimer = 1000;
    uint32 _beside = 0;
    uint32 _sunk = 0;
    bool _armed = false;
};

class npc_reborn_boat : public CreatureScript
{
public:
    npc_reborn_boat() : CreatureScript("npc_reborn_boat") { }

    CreatureAI* GetAI(Creature* creature) const override
    {
        return new npc_reborn_boatAI(creature);
    }
};

class npc_reborn_shipwright : public CreatureScript
{
public:
    npc_reborn_shipwright() : CreatureScript("npc_reborn_shipwright") { }

    enum : uint32
    {
        SENDER_BUY = 1,
        SENDER_CHOOSE = 2,
        SENDER_ROUTE = 3,
        SENDER_PAGE = 4,
        SENDER_WINDOW = 5,
        SENDER_UPGRADE_MENU = 6,
        SENDER_UPGRADE = 7
    };

    static void ShowPage(Player* player, Creature* creature, uint32 page)
    {
        std::unordered_set<uint32> const owned = OwnedBoats(player);
        Hull const* chosen = ChosenHull(player);

        std::vector<Hull const*> boats;
        for (Hull const& hull : sCatalog)
            if (hull.entry)
                boats.push_back(&hull);
        std::sort(boats.begin(), boats.end(), [](Hull const* a, Hull const* b) { return Price(*a) < Price(*b); });

        uint32 const pages = std::max<uint32>(1, (uint32(boats.size()) + PAGE_SIZE - 1) / PAGE_SIZE);
        page = std::min(page, pages - 1);

        ClearGossipMenuFor(player);
        AddGossipItemFor(player, GOSSIP_ICON_VENDOR, "打开购船界面（需要 RebornBoatShop 插件）", SENDER_WINDOW, 0);
        for (uint32 i = page * PAGE_SIZE; i < boats.size() && i < (page + 1) * PAGE_SIZE; ++i)
        {
            Hull const& hull = *boats[i];
            if (owned.count(hull.id))
            {
                std::string text = "选择：" + hull.name;
                if (chosen == &hull)
                    text += "（当前）";
                AddGossipItemFor(player, GOSSIP_ICON_CHAT, text, SENDER_CHOOSE, hull.id);
            }
            else
            {
                std::string const text = Acore::StringFormat("购买：{}  {} 金 / {} 级 / {} 座",
                    hull.name, Price(hull), Level(hull), hull.seats);
                AddGossipItemFor(player, GOSSIP_ICON_MONEY_BAG, text, SENDER_BUY, hull.id,
                    "确定购买" + hull.name + "吗？", Price(hull) * GOLD, false);
            }
        }

        if (page + 1 < pages)
            AddGossipItemFor(player, GOSSIP_ICON_CHAT, "下一页", SENDER_PAGE, page + 1);
        if (page)
            AddGossipItemFor(player, GOSSIP_ICON_CHAT, "上一页", SENDER_PAGE, page - 1);
        AddGossipItemFor(player, GOSSIP_ICON_TRAINER, "改装当前船只（船炮 / 船体）", SENDER_UPGRADE_MENU, 0);
        AddGossipItemFor(player, GOSSIP_ICON_TAXI, "出海的航标在哪里？", SENDER_ROUTE, 0);
        SendGossipMenuFor(player, SHIPWRIGHT_TEXT, creature->GetGUID());
    }

    // Gold buys cannon and hull levels for the chosen boat.
    static void ShowUpgrades(Player* player, Creature* creature)
    {
        ClearGossipMenuFor(player);
        if (Hull const* hull = ChosenHull(player))
        {
            NavalUpgrade const upgrade = LoadUpgrade(player, *hull);
            for (uint32 part = 0; part < 4; ++part)
            {
                uint32 const level = UpgradeLevelOf(upgrade, part);
                char const* const name = UpgradePartName(part);
                if (level >= NAVAL_MAX_UPGRADE)
                {
                    AddGossipItemFor(player, GOSSIP_ICON_CHAT, Acore::StringFormat("{} {}：已满级", hull->name, name),
                        SENDER_UPGRADE_MENU, 0);
                    continue;
                }
                uint32 const price = UpgradePrice(*hull, level);
                std::string const text = Acore::StringFormat("{} {} {} 级 -> {} 级  {} 金", hull->name, name, level, level + 1, price);
                AddGossipItemFor(player, GOSSIP_ICON_MONEY_BAG, text, SENDER_UPGRADE, part, "确定升级吗？", price * GOLD, false);
            }
        }
        else
            ChatHandler(player->GetSession()).SendSysMessage("请先购买并选择一艘船。");
        AddGossipItemFor(player, GOSSIP_ICON_CHAT, "返回", SENDER_PAGE, 0);
        SendGossipMenuFor(player, SHIPWRIGHT_TEXT, creature->GetGUID());
    }

    bool OnGossipHello(Player* player, Creature* creature) override
    {
        ShowPage(player, creature, 0);
        return true;
    }

    bool OnGossipSelect(Player* player, Creature* creature, uint32 sender, uint32 action) override
    {
        if (sender == SENDER_PAGE)
        {
            ShowPage(player, creature, action);
            return true;
        }

        if (sender == SENDER_UPGRADE_MENU || sender == SENDER_UPGRADE)
        {
            if (sender == SENDER_UPGRADE)
                if (Hull const* hull = ChosenHull(player))
                    BuyUpgrade(player, *hull, action);
            ShowUpgrades(player, creature);
            return true;
        }

        ClearGossipMenuFor(player);
        ChatHandler handler(player->GetSession());

        if (sender == SENDER_ROUTE)
            TellRoute(player);
        else if (sender == SENDER_WINDOW)
            SendShop(player, "OPEN");
        else if (Hull const* hull = FindById(action))
        {
            std::string const error = sender == SENDER_BUY ? BuyBoat(player, *hull) : SetBoat(player, *hull);
            if (!error.empty())
                handler.SendSysMessage(ErrorText(error));
            else
                handler.PSendSysMessage("{}{}。到水边面向水面输入 .boat 召唤。",
                    sender == SENDER_BUY ? "购买成功，当前船只：" : "已选择", hull->name);
        }

        CloseGossipMenuFor(player);
        return true;
    }
};

class reborn_boat_commandscript : public CommandScript
{
public:
    reborn_boat_commandscript() : CommandScript("reborn_boat_commandscript") { }

    ChatCommandTable GetCommands() const override
    {
        static ChatCommandTable boatCommands =
        {
            { "crew", HandleCrew, SEC_PLAYER, Console::No },
            { "route", HandleRoute, SEC_PLAYER, Console::No },
            { "float", HandleFloat, SEC_PLAYER, Console::No },
            { "sea",  HandleSea,  SEC_GAMEMASTER, Console::No },
            { "home", HandleHome, SEC_GAMEMASTER, Console::No },
            { "enemy", HandleEnemy, SEC_GAMEMASTER, Console::No },
            { "expedition", HandleExpedition, SEC_PLAYER, Console::No },
            { "ringtest", HandleRingTest, SEC_PLAYER, Console::No },
            { "duel", HandleDuel, SEC_PLAYER, Console::No },
            { "rank", HandleRank, SEC_PLAYER, Console::No },
            { "arena", HandleArena, SEC_PLAYER, Console::No },
            { "pvp",  HandlePvp,  SEC_PLAYER, Console::No },
            { "",     HandleBoat, SEC_PLAYER, Console::No }
        };
        static ChatCommandTable commands =
        {
            { "boat", boatCommands }
        };
        return commands;
    }

    // .boat expedition [easy|normal|hard|stop]: the captain starts (or gives up) the sea expedition.
    static bool HandleExpedition(ChatHandler* handler, Optional<std::string> what)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;
        std::string const word = what ? *what : "";
        uint32 const level = (word == "easy" || word == "简单") ? 0 : (word == "hard" || word == "困难") ? 2 : 1;
        std::string const error = word == "stop" ? ExpeditionStop(player) : ExpeditionStart(player, level);
        if (!error.empty())
            handler->SendSysMessage(error);
        return error.empty();
    }

    // .boat duel: click the other captain, then type it. The stock mounted duel (spell 62875) does the rest:
    // the usual request window, countdown and flag; the loser's boat stops at 1 hp instead of sinking.
    static bool HandleDuel(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        Player* target = handler->getSelectedPlayer();
        if (!player || !NavalOption("Duel", 1))
            return false;
        // NAVAL6A V2: clicking the other boat works too.
        if (!target)
            if (Unit* picked = handler->getSelectedUnit())
                if (HullAI(picked))
                    target = Captain(picked->ToCreature());
        Creature* mine = FindBoat(player);
        Creature* theirs = target ? FindBoat(target) : nullptr;
        if (!target || target == player)
            handler->SendSysMessage("先点选对方船长（鼠标点他的船或名字），再输入 .boat duel。");
        else if (player->GetMapId() != SEA_MAP || target->GetMapId() != SEA_MAP || !mine || !theirs || !Captain(mine) || !Captain(theirs))
            handler->SendSysMessage("决斗双方都要在试炼海域，并且都已驾船。");
        else if (player->duel || target->duel)
            handler->SendSysMessage("你或对方已经在决斗或有决斗邀请。");
        else if (mine->GetExactDist2d(theirs) > 120.0f)
            handler->SendSysMessage("两条船离得太远，请先靠近到 120 码以内。");
        else
        {
            player->CastSpell(target, 62875, true);
            handler->SendSysMessage(player->duel ? "已发出船决斗邀请，等待对方接受。" : "决斗没能发起（区域不允许或对方屏蔽了你）。");
        }
        return true;
    }

    // .boat arena [join [1|2|5] | leave | invite | accept | decline]: the sea arena.
    static bool HandleArena(ChatHandler* handler, Optional<std::string> what, Optional<uint32> size)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;
        std::string const word = what.value_or("join");
        if (word == "join")
            ArenaJoin(player, size.value_or(1));
        else if (word == "leave")
            ArenaLeave(player);
        else if (word == "invite")
            ArenaInvite(player);
        else if (word == "accept" || word == "decline")
            ArenaAccept(player, word == "accept");
        else
            handler->SendSysMessage("用法：.boat arena join [1|2|5] | leave | invite | accept | decline");
        return true;
    }

    static bool HandleRank(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;
        TellRank(handler, player);
        return true;
    }

    // .boat pvp: where the war zone is and whether it is open. GMs open or close it with ".boat pvp on|off".
    static bool HandlePvp(ChatHandler* handler, Optional<std::string> what)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;
        if (what)
        {
            if (player->GetSession()->GetSecurity() < SEC_GAMEMASTER)
            {
                handler->SendSysMessage("只有 GM 能开关海战战区。");
                return true;
            }
            if (*what != "on" && *what != "off")
            {
                handler->SendSysMessage("用法：.boat pvp [on|off]");
                return true;
            }
            sPvpOverride = *what == "on" ? 1 : 0;
        }
        handler->PSendSysMessage("海战战区：{}。位置：中央航标{}约 {} 码、{}约 {} 码处，半径 {} 码。",
            NavalPvpOn() ? "开放中" : "关闭",
            NavalZoneX() >= 0.0f ? "北" : "南", uint32(std::fabs(NavalZoneX())),
            NavalZoneY() >= 0.0f ? "西" : "东", uint32(std::fabs(NavalZoneY())), uint32(NavalZoneRadius()));
        if (player->GetMapId() == SEA_MAP)
            handler->PSendSysMessage("你离战区中心 {} 码，{}。", uint32(player->GetExactDist2d(NavalZoneX(), NavalZoneY())),
                InWarZone(player) ? "现在在战区里" : "在安全区");
        return true;
    }

    // .boat ringtest: five red rings in a row 25 yards ahead of you (left to right), each at a different height
    // above the water: 0.3, 1, 2, 4, 8 yards. Tell which ones you can see; that picks RebornBoat.Naval.RingLift.
    static bool HandleRingTest(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;
        Unit* base = player->GetVehicleBase() ? player->GetVehicleBase() : player;
        float const o = base->GetOrientation();
        float const fx = base->GetPositionX() + std::cos(o) * 45.0f;
        float const fy = base->GetPositionY() + std::sin(o) * 45.0f;
        float z = base->GetPositionZ();
        LiquidData const liquid = player->GetMap()->GetLiquidData(player->GetPhaseMask(), fx, fy, z, 2.0f, {});
        if (liquid.Status != LIQUID_MAP_NO_WATER && liquid.Level > INVALID_HEIGHT)
            z = liquid.Level;
        static float const LIFTS[5] = { 0.3f, 1.0f, 2.0f, 4.0f, 8.0f };
        // left to right as seen from the boat: step along the boat's left (o + 90 degrees)
        for (uint32 i = 0; i < 5; ++i)
        {
            float const side = (2.0f - float(i)) * 25.0f;
            player->SummonGameObject(NAVAL_DANGER_FIRST + 3, fx + std::cos(o + float(M_PI) / 2) * side,
                fy + std::sin(o + float(M_PI) / 2) * side, z + LIFTS[i], 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 40);
        }
        handler->SendSysMessage("前方 45 码处有 5 个红圈（左→右），离水面高度依次为 0.3 / 1 / 2 / 4 / 8 码，保留 40 秒。告诉我你能看到哪几个。");
        return true;
    }

    // .boat enemy [raider|gunboat|flagship]: an enemy ship appears 80 yards ahead (test help).
    static bool HandleEnemy(ChatHandler* handler, Optional<std::string> kind)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;
        if (player->GetMapId() != SEA_MAP)
        {
            handler->SendSysMessage("只能在无尽之海召唤敌船。");
            return false;
        }

        std::string const what = kind ? *kind : "flagship";
        uint32 const entry = what == "raider" ? NAVAL_PIRATE : what == "gunboat" ? NAVAL_GUNBOAT : what == "flagship" ? NAVAL_FLAGSHIP : 0;
        if (!entry)
        {
            handler->SendSysMessage("用法：.boat enemy raider|gunboat|flagship");
            return false;
        }

        float const angle = player->GetOrientation();
        float const x = player->GetPositionX() + std::cos(angle) * 80.0f;
        float const y = player->GetPositionY() + std::sin(angle) * 80.0f;
        float z = player->GetPositionZ();
        LiquidData const liquid = player->GetMap()->GetLiquidData(player->GetPhaseMask(), x, y, z, 2.0f, {});
        if (liquid.Status != LIQUID_MAP_NO_WATER && liquid.Level > INVALID_HEIGHT)
            z = liquid.Level;

        TempSummon* ship = player->SummonCreature(entry, x, y, z, angle + float(M_PI), TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 900000);
        if (!ship)
        {
            handler->SendSysMessage("召唤失败。");
            return false;
        }
        ship->SetHomePosition(x, y, z, angle + float(M_PI));
        handler->PSendSysMessage("已在前方 80 码召唤 {}，15 分钟后消失。", ship->GetName());
        return true;
    }

    static bool HandleBoat(ChatHandler* handler, Optional<uint32> number)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;

        bool const gm = handler->GetSession()->GetSecurity() >= SEC_GAMEMASTER;

        if (!number && RecallRefused(player))
            return true;

        if (!number && RemoveBoat(player))
        {
            handler->SendSysMessage("船已收回。");
            return true;
        }

        Hull const* hull = nullptr;
        if (number)
        {
            Hull const* picked = FindById(*number);
            if (!gm || !picked || !picked->entry)
            {
                handler->SendSysMessage("只有 GM 可以用编号试船，且这艘船必须已经开放。");
                return true;
            }
            RemoveBoat(player);
            hull = picked;
        }
        else
        {
            hull = ChosenHull(player);
            if (!hull && gm)
                hull = FallbackHull();
        }

        if (!hull)
        {
            handler->SendSysMessage("你还没有船。请到暴风城港口、藏宝海湾或棘齿城找造船师。");
            return true;
        }

        SummonBoat(player, *hull);
        return true;
    }

    static bool HandleSea(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;

        if (!player->IsAlive() || player->IsInCombat() || player->IsInFlight())
        {
            handler->SendSysMessage("现在不能出海。");
            return true;
        }

        Hull const* hull = ChosenHull(player);
        if (!hull)
            hull = FallbackHull();
        if (!hull)
        {
            handler->SendSysMessage("船只目录没有载入。");
            return true;
        }

        if (player->GetMapId() != SEA_MAP)
            sHomes[player->GetGUID()] = WorldLocation(player->GetMapId(), player->GetPositionX(), player->GetPositionY(),
                player->GetPositionZ(), player->GetOrientation());

        SailToSea(player, *hull);
        return true;
    }

    static bool HandleHome(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;

        RemoveBoat(player);
        auto itr = sHomes.find(player->GetGUID());
        if (itr != sHomes.end())
            player->TeleportTo(itr->second);
        else
            player->TeleportTo(0, -8302.0f, 1402.0f, 5.4f, 5.36f);      // Stormwind Harbor
        return true;
    }

    static bool HandleRoute(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;

        TellRoute(player);
        return true;
    }

    static bool HandleFloat(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;

        handler->SendSysMessage(Refloat(player) ? "船只复位中，几秒后回到水面。"
            : "无法复位：你要活着、在自己的船上或旁边，并且船在水域里。");
        return true;
    }

    static bool HandleCrew(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        if (!player)
            return false;

        Creature* boat = FindBoat(player);
        if (!boat)
        {
            handler->SendSysMessage("你的船不在附近。");
            return true;
        }

        handler->PSendSysMessage("{} 名队友机器人上船。", CallCrew(player, boat));
        return true;
    }
};

// NAVAL6A V2: a sea fight is between hulls. Whoever rides a boat on the trial sea takes no damage; what tried to
// hurt them goes to the log, at most once in five seconds per rider.
class reborn_boat_unitscript : public UnitScript
{
public:
    reborn_boat_unitscript() : UnitScript("reborn_boat_unitscript", true, { UNITHOOK_ON_DAMAGE }) { }

    void OnDamage(Unit* attacker, Unit* victim, uint32& damage) override
    {
        if (!damage || !victim || !victim->IsPlayer() || !IsNavalSea(victim->GetMapId()))
            return;
        if (!HullAI(victim->GetVehicleBase()) || !NavalOption("ProtectRiders", 1))
            return;

        thread_local std::unordered_map<ObjectGuid::LowType, uint32> told;     // the sea and arena maps run apart
        uint32 const now = uint32(GameTime::GetGameTime().count());
        uint32& last = told[victim->GetGUID().GetCounter()];
        if (now >= last + 5)
        {
            last = now;
            LOG_INFO("module", "mod-reborn-boat: kept {} damage off {} aboard; attacker {} (entry {}, {})", damage,
                victim->GetName(), attacker ? attacker->GetName() : "none", attacker ? attacker->GetEntry() : 0,
                !attacker ? "-" : attacker == victim ? "self or environment" : attacker->IsPlayer() ? "player" : "creature");
        }
        damage = 0;
    }
};

class reborn_boat_playerscript : public PlayerScript
{
public:
    reborn_boat_playerscript() : PlayerScript("reborn_boat_playerscript",
        { PLAYERHOOK_ON_BEFORE_LOGOUT, PLAYERHOOK_ON_BEFORE_TELEPORT, PLAYERHOOK_ON_BEFORE_SEND_CHAT_MESSAGE,
          PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_PLAYER_JUST_DIED, PLAYERHOOK_ON_DUEL_END, PLAYERHOOK_ON_BEFORE_CHOOSE_GRAVEYARD }) { }

    // NAVAL6A V2: dying on the trial sea releases to the nearest of its own four spirit healers (middle of the
    // sea and the three islands) instead of the faction's default graveyard on the mainland.
    void OnPlayerBeforeChooseGraveyard(Player* player, TeamId /*teamId*/, bool nearCorpse, uint32& graveyardOverride) override
    {
        if (!player || graveyardOverride)
            return;
        WorldLocation const from = nearCorpse ? player->GetCorpseLocation() : player->GetWorldLocation();
        if (from.GetMapId() != SEA_MAP)
            return;
        float best = 0.0f;
        for (uint32 id = 129001; id <= 129004; ++id)
            if (GraveyardStruct const* grave = sGraveyard->GetGraveyard(id))    // missing until the SQL is run
            {
                float const away = from.GetExactDist2d(grave->x, grave->y);
                if (!graveyardOverride || away < best)
                {
                    graveyardOverride = id;
                    best = away;
                }
            }
    }

    // NAVAL8A: after a boat duel both boats go back to full hull and ammunition.
    void OnPlayerDuelEnd(Player* winner, Player* loser, DuelCompleteType type) override
    {
        if (type == DUEL_WON && winner && loser && HullAI(FindBoat(winner)) && HullAI(FindBoat(loser)))
        {
            WarDuel(winner, loser);
            NavalHonors(winner);
        }
        for (Player* side : { winner, loser })
            if (Creature* boat = side ? FindBoat(side) : nullptr)
                if (HullAI(boat))
                {
                    boat->SetFullHealth();
                    boat->SetPower(POWER_ENERGY, boat->GetMaxPower(POWER_ENERGY));
                    HullAI(boat)->naval.foeHit = 0;
                }
    }

    // A dead captain's boat goes away (a moment later, after the engine has finished with the death).
    void OnPlayerJustDied(Player* player) override
    {
        player->m_Events.AddEventAtOffset([player]()
        {
            if (!player->IsAlive())
                RemoveBoat(player);
        }, 500ms);
    }

    // RebornBoatShop talks to us with an addon whisper to itself.
    void OnPlayerBeforeSendChatMessage(Player* player, uint32& type, uint32& lang, std::string& msg) override
    {
        if (!player || lang != LANG_ADDON || type != CHAT_MSG_WHISPER || msg.rfind(ADDON_PREFIX, 0) != 0)
            return;
        std::string const body = msg.substr(sizeof(ADDON_PREFIX) - 1);
        // The expedition panel's start and quit buttons: EXPSTART <0 easy|1 normal|2 hard>, EXPSTOP.
        if (body.rfind("EXPSTART", 0) == 0 || body == "EXPSTOP")
        {
            std::string const error = body == "EXPSTOP" ? ExpeditionStop(player)
                : ExpeditionStart(player, std::min<uint32>(2, uint32(strtoul(body.c_str() + 8, nullptr, 10))));
            if (!error.empty())
                ChatHandler(player->GetSession()).SendSysMessage(error);
            return;
        }
        // NAVAL7A: the arena buttons.
        bool const join = body == "AQJOIN" || body.rfind("AQJOIN\t", 0) == 0;
        if (join || body == "AQLEAVE" || body == "AINVITE" || body == "AACC" || body == "ADEC")
        {
            if (join)
                ArenaJoin(player, body.size() > 7 ? uint32(strtoul(body.c_str() + 7, nullptr, 10)) : 1);
            else if (body == "AQLEAVE")
                ArenaLeave(player);
            else if (body == "AINVITE")
                ArenaInvite(player);
            else
                ArenaAccept(player, body == "AACC");
            return;
        }
        // The ranking window asks for one board: RANK <0 sinkings|1 best run|2 duels|3, 4, 5 arena 1v1, 2v2, 5v5>.
        if (body.rfind("RANK\t", 0) == 0)
        {
            SendRank(player, std::min<uint32>(5, uint32(strtoul(body.c_str() + 5, nullptr, 10))));
            return;
        }
        HandleShopMessage(player, body);
    }

    void OnPlayerLogin(Player* player) override
    {
        NavalHonors(player);
        ArenaLogin(player);
    }

    void OnPlayerBeforeLogout(Player* player) override
    {
        RemoveBoat(player);
    }

    bool OnPlayerBeforeTeleport(Player* player, uint32 mapid, float /*x*/, float /*y*/, float /*z*/, float /*orientation*/,
        uint32 /*options*/, Unit* /*target*/) override
    {
        // Leaving the map: the boat cannot follow.
        if (mapid != player->GetMapId())
            RemoveBoat(player);
        return true;
    }
};

class reborn_boat_worldscript : public WorldScript
{
public:
    reborn_boat_worldscript() : WorldScript("reborn_boat_worldscript", { WORLDHOOK_ON_STARTUP }) { }

    void OnStartup() override
    {
        LoadCatalog();
        LoadWarRecords();
    }
};

void AddSC_mod_reborn_boat()
{
    new reborn_boat_worldscript();
    new npc_reborn_boat();
    new npc_reborn_shipwright();
    new reborn_boat_commandscript();
    new reborn_boat_playerscript();
    new reborn_boat_unitscript();
    AddSC_reborn_naval();
    AddSC_reborn_expedition();
    AddSC_reborn_arena();
}
