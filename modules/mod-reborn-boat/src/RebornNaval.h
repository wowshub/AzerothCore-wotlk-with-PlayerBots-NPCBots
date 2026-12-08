/*
 * NAVAL1A, part 1: numbers, hull state and gold upgrades.
 * Included by RebornBoat.cpp INSIDE its anonymous namespace (it uses Hull, SEA_MAP and the boat helpers),
 * so this file has no includes and no namespace of its own.
 */

constexpr uint32 NAVAL_PIRATE = 9190080;        // AI pirate ship (creature)
constexpr uint32 NAVAL_DANGER_FIRST = 9190086;  // 9190086-9190093: red "enemy shells land here" rings by radius
constexpr uint32 NAVAL_SPLASH = 51673;          // explosion shown where enemy shells land
constexpr uint32 NAVAL_BOSSES[] = { 391, 5343, 9190043 };   // island bosses, only on the trial sea

constexpr uint32 SPELL_NAVAL_CANNON = 57387;    // slot 1: cannon, click the spot with the mouse (hit spell 57542)
constexpr uint32 SPELL_NAVAL_GUN = 62636;       // slot 2: quick light shell at the clicked spot, costs ammo
constexpr uint32 SPELL_NAVAL_GUN_HIT = 62635;
constexpr uint32 NAVAL_GUN_AMMO = 10;
constexpr int32 NAVAL_ACTION_DODGE = 1;
constexpr uint32 NAVAL_RING_FIRST = 9190081;     // 9190081-9190085: impact circles by radius
constexpr uint32 SPELL_NAVAL_BOOST = 37920;     // slot 4
constexpr uint32 SPELL_NAVAL_REPAIR = 34619;    // slot 5
constexpr uint32 SPELL_NAVAL_GEAR = 1557;       // slot 6: slow / cruise / full

constexpr uint32 NAVAL_MAX_UPGRADE = 5;
constexpr uint32 NAVAL_AMMO = 100;

// RebornBoat.Naval.<name> in worldserver.conf, ".reload config" applies it.
inline uint32 NavalOption(char const* name, uint32 fallback)
{
    return sConfigMgr->GetOption<uint32>(std::string("RebornBoat.Naval.") + name, fallback, false);
}

inline bool NavalEnabled()
{
    return NavalOption("Enable", 1) != 0;
}

// Health of an ordinary creature of this level: damage and hit points here are all multiples of it.
inline uint32 NavalUnitHealth(uint8 level)
{
    uint8 const capped = std::min<uint8>(std::max<uint8>(level, 1), 80);
    CreatureBaseStats const* stats = sObjectMgr->GetCreatureBaseStats(capped, CLASS_WARRIOR);
    uint8 const expansion = capped > 70 ? 2 : capped > 60 ? 1 : 0;
    return std::max<uint32>(100, stats->BaseHealth[expansion]);
}

// 0 small, 1 medium, 2 large
inline uint32 NavalSize(Hull const& hull)
{
    return hull.length < 15.0f ? 0 : hull.length < 40.0f ? 1 : 2;
}

// A number that differs by boat size: "RebornBoat.Naval.<name>Small / Medium / Large".
inline uint32 NavalBySize(char const* name, uint32 size, uint32 forSmall, uint32 forMedium, uint32 forLarge)
{
    static char const* const SIZES[3] = { "Small", "Medium", "Large" };
    uint32 const fallback[3] = { forSmall, forMedium, forLarge };
    size = std::min<uint32>(size, 2);
    return NavalOption((std::string(name) + SIZES[size]).c_str(), fallback[size]);
}

struct NavalUpgrade
{
    uint32 cannon = 0;
    uint32 hull = 0;
};

inline NavalUpgrade LoadUpgrade(Player* player, Hull const& hull)
{
    NavalUpgrade upgrade;
    if (QueryResult result = CharacterDatabase.Query("SELECT cannon, hull FROM reborn_boat_upgrade WHERE account = {} AND boat = {}",
        player->GetSession()->GetAccountId(), hull.id))
    {
        upgrade.cannon = std::min<uint32>(result->Fetch()[0].Get<uint8>(), NAVAL_MAX_UPGRADE);
        upgrade.hull = std::min<uint32>(result->Fetch()[1].Get<uint8>(), NAVAL_MAX_UPGRADE);
    }
    return upgrade;
}

// Gold for going from `level` to `level + 1`.
inline uint32 UpgradePrice(Hull const& hull, uint32 level)
{
    static uint32 const BASE[3] = { 50, 150, 500 };
    return std::min<uint32>(MAX_GOLD, (BASE[NavalSize(hull)] << level) * NavalOption("UpgradePricePct", 100) / 100);
}

inline float UpgradeFactor(uint32 level)
{
    return 1.0f + level * NavalOption("UpgradeStepPct", 7) / 100.0f;
}

struct NavalState
{
    bool armed = false;             // weapons fitted (trial sea only)
    uint32 cannon = 0;              // upgrade levels of this hull
    uint32 size = 0;                // 0 small, 1 medium, 2 large
    uint32 armor = 0;               // percent of incoming damage stopped
    uint32 gear = 1;                // 0 slow, 1 cruise, 2 full
    uint32 boostMs = 0;
    uint32 repairTicks = 0;
    uint32 calm = 0;                // seconds since the hull was last hit
    uint32 timer = 1000;
    float lastX = 0.0f, lastY = 0.0f;
    float speedX = 0.0f, speedY = 0.0f;     // yards per second, for the enemies' aim
    std::unordered_map<ObjectGuid, uint32> bossTimers;
};

// How far the guns throw. Cannon upgrades add a little.
inline float NavalRange(NavalState const& naval, bool gun)
{
    uint32 const base = gun ? NavalBySize("GunRange", naval.size, 50, 60, 70) : NavalBySize("CannonRange", naval.size, 60, 75, 95);
    return base * (100.0f + naval.cannon * NavalOption("RangeStepPct", 2)) / 100.0f;
}

// The big gun of a larger boat cannot be turned on something right alongside.
inline float NavalMinRange(NavalState const& naval, bool gun)
{
    return gun ? 0.0f : float(NavalBySize("MinRange", naval.size, 0, 6, 12));
}

// The boat AI carries the state so the spell scripts and the enemies can reach it.
struct NavalHullAI : public NullCreatureAI
{
    explicit NavalHullAI(Creature* creature) : NullCreatureAI(creature) { }

    NavalState naval;
};

inline NavalHullAI* HullAI(Unit* unit)
{
    Creature* creature = unit ? unit->ToCreature() : nullptr;
    if (!creature || !FindHull(creature->GetEntry()))
        return nullptr;
    return dynamic_cast<NavalHullAI*>(creature->AI());
}

inline void NavalSpeed(Creature* boat, NavalState const& naval)
{
    float factor = naval.gear == 0 ? NavalOption("SlowPct", 50) / 100.0f
        : naval.gear == 2 ? NavalOption("FullPct", 170) / 100.0f : 1.0f;
    if (naval.boostMs)
        factor = std::max(factor, NavalOption("BoostPct", 240) / 100.0f);

    // In a fight speed goes by size, not by the shop figure: smaller boats are quicker.
    float const size = NavalBySize("Speed", naval.size, 120, 100, 85) / 100.0f;
    float const base = NavalOption("SpeedBasePct", 220) / 100.0f;
    factor *= size;

    // A boat sits in the water, so the client may move it with its swim speed as well as its run speed: change
    // both, forwards and backwards. SetSpeed itself does nothing when the value is already current.
    boat->SetSpeed(MOVE_RUN, base * factor, true);
    boat->SetSpeed(MOVE_SWIM, base * factor, true);
    boat->SetSpeed(MOVE_RUN_BACK, factor, true);
    boat->SetSpeed(MOVE_SWIM_BACK, factor, true);
}

// Fits weapons, hull points and ammunition. Must run before the captain boards, which sends the action bar.
inline void ArmBoat(Creature* boat, Player* captain, Hull const& hull, float healthPct)
{
    NavalHullAI* ai = HullAI(boat);
    if (!ai)
        return;

    NavalUpgrade const upgrade = LoadUpgrade(captain, hull);
    ai->naval.armed = true;
    ai->naval.cannon = upgrade.cannon;
    ai->naval.lastX = boat->GetPositionX();
    ai->naval.lastY = boat->GetPositionY();

    boat->SetLevel(captain->GetLevel(), false);

    uint32 const size = NavalSize(hull);
    ai->naval.size = size;
    ai->naval.armor = std::min<uint32>(NavalOption("ArmorCap", 40),
        NavalBySize("Armor", size, 0, 8, 15) + upgrade.hull * NavalOption("ArmorPerLevel", 2));
    uint32 const health = uint32(NavalUnitHealth(captain->GetLevel())
        * NavalBySize("Hull", size, 8, 11, 15) * UpgradeFactor(upgrade.hull));
    boat->SetCreateHealth(health);
    boat->SetMaxHealth(health);
    boat->SetHealth(std::max<uint32>(1, uint32(health * std::min(100.0f, healthPct) / 100.0f)));
    boat->SetRegeneratingHealth(false);

    boat->setPowerType(POWER_ENERGY);
    boat->SetMaxPower(POWER_ENERGY, NAVAL_AMMO);
    boat->SetPower(POWER_ENERGY, NAVAL_AMMO);
    boat->SetRegeneratingPower(false);

    for (uint8 i = 0; i < MAX_CREATURE_SPELLS; ++i)
        boat->m_spells[i] = 0;
    boat->m_spells[0] = SPELL_NAVAL_CANNON;
    boat->m_spells[1] = SPELL_NAVAL_GUN;
    boat->m_spells[3] = SPELL_NAVAL_BOOST;
    boat->m_spells[4] = SPELL_NAVAL_REPAIR;
    boat->m_spells[5] = SPELL_NAVAL_GEAR;
    NavalSpeed(boat, ai->naval);
}

// Hull health (percent) to carry over when a boat is launched again in the same fight.
inline std::unordered_map<ObjectGuid, float>& CarriedHealth()
{
    static std::unordered_map<ObjectGuid, float> carried;
    return carried;
}

// owner -> time until which a new boat may not be launched on the sea
inline std::unordered_map<ObjectGuid, time_t>& SunkUntil()
{
    static std::unordered_map<ObjectGuid, time_t> until;
    return until;
}

// Returns false (and says why) when the upgrade cannot be bought.
inline bool BuyUpgrade(Player* player, Hull const& hull, bool cannon)
{
    ChatHandler handler(player->GetSession());
    if (!OwnedBoats(player).count(hull.id))
    {
        handler.SendSysMessage("你还没有这艘船。");
        return false;
    }

    NavalUpgrade upgrade = LoadUpgrade(player, hull);
    uint32& level = cannon ? upgrade.cannon : upgrade.hull;
    if (level >= NAVAL_MAX_UPGRADE)
    {
        handler.SendSysMessage("这一项已经升到最高级。");
        return false;
    }

    uint32 const price = UpgradePrice(hull, level) * GOLD;
    if (!player->HasEnoughMoney(price))
    {
        handler.SendSysMessage("金币不够。");
        return false;
    }

    ++level;
    player->ModifyMoney(-int32(price));
    CharacterDatabase.DirectExecute("REPLACE INTO reborn_boat_upgrade (account, boat, cannon, hull) VALUES ({}, {}, {}, {})",
        player->GetSession()->GetAccountId(), hull.id, upgrade.cannon, upgrade.hull);
    handler.PSendSysMessage("{}的{}升到 {} 级。重新召唤船后生效。", hull.name, cannon ? "船炮" : "船体", level);
    return true;
}
