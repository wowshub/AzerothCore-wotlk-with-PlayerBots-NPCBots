// WHFIX1A: fail visibly if the matching CMake configuration was not regenerated.
#if !defined(REBORN_WH_TALENT_BUILD) || REBORN_WH_TALENT_BUILD != 20261105
#error WHFIX1A requires CMake Configure/Generate before rebuilding modules and worldserver
#endif
// WHTAL9A: two owned common talents. Browsing a spec never activates it.
#include "ScriptMgr.h"
#include "RebornWitchHunterTrainerOnly.h"
#include "Player.h"
#include "WorldSession.h"
#include "Chat.h"
#include "CommandScript.h"
#include "DatabaseEnv.h"
#include "Transaction.h"
#include "DataMap.h"
#include "SpellMgr.h"
#include "SpellInfo.h"
#include "SpellScript.h"
#include "SpellAuraEffects.h"
#include "Log.h"
#include "GameTime.h"
#include "Timer.h"
#include "SpellAuras.h"
#include "DBCStores.h"
#include "MotionMaster.h"
#include "Spell.h"
#include <cmath>
#include <algorithm>
#include "RebornWitchHunterTalentData.h"
#include "RebornWitchHunterNodeLayout.h"
#include <cstdio>
#include <sstream>
#include <atomic>
#include <chrono>
#include <string>
using namespace Acore::ChatCommands;
namespace
{
constexpr uint32 Night = 9005067, Survival = 9005068, Training1 = 9005069, Training2 = 9005070, Hatred = 9005071, Restore = 9005072, Sleepless = 9005073, NightHunter = 9005074, DayHunter = 9005075, Night2 = 9005076, Witchblood = 9005077, Vault = 9005078, NightWalker = 9005079, Strategist = 9005080, StrategistRestore = 9005081, DarkSouls = 9005082, ResetCopper = 100000;
constexpr char Key[] = "Reborn.WHTAL9A";
bool storageReady = false;
std::atomic<uint32> serial{1};
struct State : DataMap::Base
{
    bool loaded = false, stored = false, busy = false, quote = false;
    uint32 revision = 0, tick = 0, quoteToken = 0, quoteRevision = 0;
    uint32 spec = 0;
    WHB::Build build;
    std::chrono::steady_clock::time_point quoteTime{};
};
bool Hunter(Player* p) { return p && p->getClass() == CLASS_WITCH_HUNTER; }
// Talent node ids (nodes.csv) and the spells an opened node grants at each rank.
constexpr uint32 NodeStalker = 34538, NodeSleepless = 7424, NodeWitchblood = 6413, NodeVault = 29150,
    NodeNightWalker = 34592, NodeStrategist = 7588;
struct Grant { uint32 node, rank, spell; };
constexpr Grant Grants[] = {
    {NodeStalker, 1, Night}, {NodeStalker, 2, Night2}, {7451, 1, Survival}, {6415, 1, Training1}, {6415, 2, Training2},
    {6457, 1, Hatred}, {NodeSleepless, 1, Sleepless}, {NodeWitchblood, 1, Witchblood}, {NodeVault, 1, Vault},
    {NodeNightWalker, 1, NightWalker}, {NodeStrategist, 1, Strategist}, {11218, 1, DarkSouls},
    // WHSKILL6A passives
    {6610, 1, 9005194}, {29953, 1, 9005195}, {7063, 1, 9005196}, {6613, 1, 9005197}, {6613, 2, 9005198},
    // WHSKILL7A passives
    {30851, 1, 9005212}, {30851, 2, 9005213}, {29951, 1, 9005214}, {29951, 2, 9005215}, {7598, 1, 9005216}, {12546, 1, 9005217}, {4589, 1, 9005218}, {4552, 1, 9005219}, {30853, 1, 9005220}, {30853, 2, 9005221}, {31213, 1, 9005222}, {7579, 1, 9005223},
    // WHSKILL8A passives
    {34541, 1, 9005224}, {34547, 1, 9005226}, {34544, 1, 9005228}, {6625, 1, 9005230}, {4319, 1, 9005232}, {7605, 1, 9005234}, {7604, 1, 9005236}, {11393, 1, 9005238}, {5393, 1, 9005239}, {34546, 1, 9005240}, {7553, 1, 9005241}, {7571, 1, 9005243}, {7064, 1, 9005245}, {7574, 1, 9005247}, {7061, 1, 9005249}, {7061, 2, 9005250}, {7596, 1, 9005251}, {30661, 1, 9005252}, {30661, 2, 9005253}, {7074, 1, 9005254},
    // WHSKILL9A passives
    {9580, 1, 9005262}, {9751, 1, 9005264}, {7594, 1, 9005265}, {7592, 1, 9005266}, {7585, 1, 9005267}, {7589, 1, 9005269}, {7595, 1, 9005271}, {7597, 1, 9005272}, {4550, 1, 9005274}, {7587, 1, 9005275}, {7630, 1, 9005277}, {29904, 1, 9005279}, {7583, 1, 9005280}, {4317, 1, 9005281}, {12852, 1, 9005282}, {6618, 1, 9005284},
    // WHSKILL11A passives
    {4012, 1, 9005400}, {4318, 1, 9005401}, {7068, 1, 9005402}, {6857, 1, 9005403}, {7590, 1, 9005404}, {7601, 1, 9005408}, {34550, 1, 9005410}, {34550, 2, 9005411}, {7580, 1, 9005415}, {7582, 1, 9005417}, {11375, 1, 9005419},
    // WHCOM1A passives (official ids)
    {9417, 1, 300572}, {7599, 1, 301338}, {7096, 1, 504677}, {7096, 2, 504891}};
// WHNODE1A: actives with spell ranks. One point in the node teaches every rank the level allows.
// Kept apart from Grants: Load() does not lock a player who learned one of these by GM command.
struct Ranked { uint32 node, spell, level; };
constexpr Ranked RankedGrants[] = {
    // WHSKILL11A: bought with talent points, as upstream does
    {11197, 9005083, 31}, {11197, 9005084, 38}, {11197, 9005085, 46}, {11197, 9005086, 54}, {11197, 9005087, 60}, {11197, 9005088, 68}, {11197, 9005089, 76},
    {29901, 9005101, 31}, {29901, 9005102, 38}, {29901, 9005103, 46}, {29901, 9005104, 54}, {29901, 9005105, 60},
    {29907, 9005111, 17}, {29907, 9005112, 24}, {29907, 9005113, 32}, {29907, 9005114, 40}, {29907, 9005115, 48}, {29907, 9005116, 56}, {29907, 9005117, 60},
    {7066, 9005136, 29},
    {12263, 9005150, 6},
    {34545, 9005405, 10},
    {29947, 9005255, 10}, {29949, 9005259, 10}, {7633, 9005260, 10},
    {7577, 9005199, 27}, {7577, 9005200, 36}, {7577, 9005201, 44}, {7577, 9005202, 52}, {7577, 9005203, 60}, {7577, 9005204, 68},
    {7586, 9005206, 17}, {7586, 9005207, 24}, {7586, 9005208, 32}, {7586, 9005209, 40}, {7586, 9005210, 48}, {7586, 9005211, 56},
    {29988, 9005178, 17}, {29988, 9005179, 22}, {29988, 9005180, 30}, {29988, 9005181, 38}, {29988, 9005182, 46}, {29988, 9005183, 54}, {29988, 9005184, 60},
    {7575, 9005185, 17}, {7575, 9005186, 24}, {7575, 9005187, 32}, {7575, 9005188, 40}, {7575, 9005189, 48}, {7575, 9005190, 56}, {7575, 9005191, 60},
    {6614, 9005193, 10},
    {7097, 9005161, 13}, {7097, 9005162, 18}, {7097, 9005163, 26}, {7097, 9005164, 34}, {7097, 9005165, 42}, {7097, 9005166, 50}, {7097, 9005167, 58},
    {29950, 9005160, 10},
    {7569, 9005169, 15}, {7569, 9005170, 26}, {7569, 9005171, 36}, {7569, 9005172, 46}, {7569, 9005173, 56},
    {7584, 9005174, 25},
    // WHCOM1A actives: Burrow Bolt, Brand of the Unworthy, Inquisitor's Trap
    {6622, 802269, 10}, {34588, 9005420, 14}, {6326, 681445, 10},
};
// Granted by level before WHSKILL11A: taken back from characters that have not spent the point.
bool BoughtNode(uint32 node)
{
    return node == 11197 || node == 29901 || node == 29907 || node == 7066 || node == 12263;
}
bool Eligible(WHB::Build const& build, uint32 level)
{
    return (!build.Total() || level >= 10) && build.Valid(level, WHT1::AE(level), WHT1::TE(level));
}
bool BookContract()
{
    for (uint32 id = 9200; id <= 9204; ++id)
    {
        auto line = sSkillLineStore.LookupEntry(id);
        if (!line || line->categoryId != SKILL_CATEGORY_CLASS) return false;
        for (uint32 race : {1u, 4u, 5u})
            if (!GetSkillRaceClassInfo(id, race, CLASS_WITCH_HUNTER)) return false;
    }
    return true;
}
void EnsureBookSkills(Player* p)
{
    if (!Hunter(p) || !BookContract()) return;
    for (uint32 id = 9200; id <= 9204; ++id)
        if (!p->HasSkill(id)) p->SetSkill(id, 0, 1, 1);
}
bool Contract()
{
    auto n = sSpellMgr->GetSpellInfo(Night);
    auto n2 = sSpellMgr->GetSpellInfo(Night2);
    auto s = sSpellMgr->GetSpellInfo(Survival);
    auto t1 = sSpellMgr->GetSpellInfo(Training1);
    auto t2 = sSpellMgr->GetSpellInfo(Training2);
    bool training = t1 && t2;
    for (auto spell : {t1, t2})
        training = training && spell && spell->SpellFamilyName == 21 && spell->IsPassive() &&
            spell->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_DAMAGE_PERCENT_DONE) && spell->Effects[EFFECT_0].MiscValue == 1 &&
            spell->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_PARRY_PERCENT) &&
            spell->Effects[EFFECT_0].BasePoints == (spell == t1 ? 2 : 5) &&
            spell->Effects[EFFECT_1].BasePoints == (spell == t1 ? 2 : 5);
    auto h = sSpellMgr->GetSpellInfo(Hatred);
    auto e = sSpellMgr->GetSpellInfo(Restore);
    auto proc = sSpellMgr->GetSpellProcEntry(Hatred);
    bool hatred = h && e && h->IsPassive() && h->SpellFamilyName == 21 && e->SpellFamilyName == 21 &&
        h->Effects[EFFECT_0].IsAura(SPELL_AURA_PROC_TRIGGER_SPELL) && h->Effects[EFFECT_0].TriggerSpell == Restore &&
        e->Effects[EFFECT_0].Effect == SPELL_EFFECT_ENERGIZE_PCT && e->Effects[EFFECT_0].BasePoints == 4 && e->Effects[EFFECT_0].MiscValue == POWER_MANA &&
        e->Effects[EFFECT_1].Effect == SPELL_EFFECT_ENERGIZE && e->Effects[EFFECT_1].BasePoints == 99 && e->Effects[EFFECT_1].MiscValue == POWER_RAGE &&
        proc && proc->ProcFlags == 349524 && proc->SpellTypeMask == PROC_SPELL_TYPE_DAMAGE &&
        proc->SpellPhaseMask == PROC_SPELL_PHASE_HIT && proc->HitMask == PROC_HIT_CRITICAL &&
        proc->Cooldown == std::chrono::milliseconds(3000) && proc->Chance == 100 && proc->Charges == 0 &&
        proc->AttributesMask == PROC_ATTR_TRIGGERED_CAN_PROC && proc->DisableEffectsMask == 0 &&
        proc->ProcsPerMinute == 0 && proc->SchoolMask == 0 && proc->SpellFamilyName == 0 &&
        proc->SpellFamilyMask[0] == 0 && proc->SpellFamilyMask[1] == 0 && proc->SpellFamilyMask[2] == 0;
    auto parent = sSpellMgr->GetSpellInfo(Sleepless);
    auto night = sSpellMgr->GetSpellInfo(NightHunter);
    auto day = sSpellMgr->GetSpellInfo(DayHunter);
    bool clock = parent && night && day && parent->IsPassive() && parent->SpellFamilyName == 21 &&
        parent->GetDuration() == -1 && parent->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) &&
        parent->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) &&
        !parent->Effects[EFFECT_0].TriggerSpell && !parent->Effects[EFFECT_1].TriggerSpell &&
        night->GetDuration() == 30000 && day->GetDuration() == 30000 &&
        night->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE) &&
        night->Effects[EFFECT_0].BasePoints == 3 && night->Effects[EFFECT_0].MiscValue == STAT_AGILITY &&
        !night->Effects[EFFECT_1].Effect && day->Effects[EFFECT_0].IsAura(SPELL_AURA_HASTE_SPELLS) &&
        day->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_MELEE_RANGED_HASTE) &&
        day->Effects[EFFECT_0].BasePoints == 2 && day->Effects[EFFECT_1].BasePoints == 2;
    auto tonic = sSpellMgr->GetSpellInfo(Witchblood);
    bool witchblood = sSpellMgr->IsSpellMemberOfSpellGroup(9005020, SpellGroup(9005020)) &&
        sSpellMgr->IsSpellMemberOfSpellGroup(9005023, SpellGroup(9005020)) &&
        sSpellMgr->IsSpellMemberOfSpellGroup(Witchblood, SpellGroup(9005020)) &&
        sSpellMgr->GetSpellGroupStackRule(SpellGroup(9005020)) == SPELL_GROUP_STACK_RULE_EXCLUSIVE &&
        tonic && !tonic->IsPassive() && tonic->SpellFamilyName == 21 && tonic->SpellLevel == 10 &&
        tonic->GetDuration() == 10000 && tonic->RecoveryTime == 120000 &&
        tonic->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN) &&
        tonic->Effects[EFFECT_0].BasePoints == -61 && tonic->Effects[EFFECT_0].MiscValue == 126 &&
        tonic->Effects[EFFECT_1].Effect == SPELL_EFFECT_DISPEL && tonic->Effects[EFFECT_1].MiscValue == DISPEL_CURSE &&
        tonic->Effects[EFFECT_1].BasePoints == 29;
    auto vault = sSpellMgr->GetSpellInfo(Vault);
    auto walker = sSpellMgr->GetSpellInfo(NightWalker);
    bool mobility = vault && walker && !vault->IsPassive() && walker->IsPassive() &&
        vault->SpellFamilyName == 21 && walker->SpellFamilyName == 21 &&
        vault->SpellLevel == 10 && walker->SpellLevel == 10 &&
        vault->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) && vault->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) &&
        walker->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) && walker->Effects[EFFECT_0].BasePoints == 2 &&
        vault->GetDuration() == 600 && walker->GetDuration() == -1 &&
        vault->PowerType == POWER_RAGE && vault->ManaCost == 150 &&
        vault->RecoveryTime == 12000 && vault->StartRecoveryTime == 1500;
    auto strategist = sSpellMgr->GetSpellInfo(Strategist);
    auto replenish = sSpellMgr->GetSpellInfo(StrategistRestore);
    bool strategy = strategist && replenish && strategist->IsPassive() && strategist->SpellFamilyName == 21 &&
        strategist->SpellLevel == 10 && strategist->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) &&
        strategist->Effects[EFFECT_0].TriggerSpell == 0 && strategist->GetDuration() == -1 &&
        replenish->SpellFamilyName == 21 && replenish->Effects[EFFECT_0].Effect == SPELL_EFFECT_ENERGIZE_PCT &&
        replenish->Effects[EFFECT_0].BasePoints == 4 && replenish->Effects[EFFECT_0].MiscValue == POWER_MANA;
    auto souls = sSpellMgr->GetSpellInfo(DarkSouls);
    bool duration = souls && souls->IsPassive() && souls->SpellFamilyName == 21 && souls->SpellLevel == 10 &&
        souls->GetDuration() == -1 && souls->Effects[EFFECT_0].IsAura(SPELL_AURA_ADD_FLAT_MODIFIER) &&
        souls->Effects[EFFECT_0].BasePoints == -1 && souls->Effects[EFFECT_1].IsAura(SPELL_AURA_ADD_FLAT_MODIFIER) &&
        souls->Effects[EFFECT_1].BasePoints == 4999 && souls->Effects[EFFECT_1].MiscValue == 1 &&
        souls->Effects[EFFECT_1].SpellClassMask == flag96(0, 0, 512);
    return duration && strategy && mobility && witchblood && n2 && n2->IsPassive() && n2->SpellFamilyName == 21 && n2->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_CRIT_PCT) && n2->Effects[EFFECT_1].BasePoints == 5 && BookContract() && clock && hatred && training && n && s && n->SpellFamilyName == 21 && s->SpellFamilyName == 21 &&
        n->IsPassive() && s->IsPassive() &&
        n->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_CRIT_PCT) && n->Effects[EFFECT_1].BasePoints == 2 &&
        s->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_AURA_DURATION_BY_DISPEL) &&
        s->Effects[EFFECT_0].BasePoints == -31 && s->Effects[EFFECT_0].MiscValue == 3;
}
// WHSPEC1A: 10 Boltslinger, 11 Houndmaster, 12 Inquisition, 97 Black Knight (Data.lua tab specs).
bool SpecValid(uint32 spec) { return spec == 10 || spec == 11 || spec == 12 || spec == 97; }
// WHS1|guid|spec, sent ahead of every WHB1 reply so the WHB1 format stays unchanged.
// WHB1|nonce|guid|revision|layout|build|level|ae|te|active|loaded|resetGold|token|status
void Reply(Player* p, uint32 nonce, char const* status, uint32 token = 0)
{
    auto s = p->CustomData.GetDefault<State>(Key);
    ChatHandler(p->GetSession()).PSendSysMessage("WHS1|{}|{}", p->GetGUID().GetCounter(), s->spec);
    ChatHandler(p->GetSession()).PSendSysMessage("WHB1|{}|{}|{}|{}|{}|{}|{}|{}|{}|{}|10|{}|{}",
        nonce, p->GetGUID().GetCounter(), s->revision, WHB::Hash, s->build.Hex(), p->GetLevel(),
        WHT1::AE(p->GetLevel()), WHT1::TE(p->GetLevel()),
        s->loaded && Eligible(s->build, p->GetLevel()) ? 1 : 0, s->loaded ? 1 : 0, token, status);
}
// The receipt is committed with the talent rows AND native gold snapshot.
// Recovery locks the same character row; it cannot race an unresolved COMMIT.
bool Recover(Player* p, std::string const& operation, bool& committed)
{
    auto q = CharacterDatabase.Query("CALL reborn_wht2_recover({},{},'{}')",
        p->GetGUID().GetCounter(), p->GetSession()->GetAccountId(), operation);
    if (!q) return false;
    auto f = q->Fetch();
    committed = f[1].Get<uint32>() == 1;
    if (f[0].Get<uint32>() == 1) p->SetMoney(f[2].Get<uint32>());
    return operation.empty() || f[0].Get<uint32>() != 0;
}
bool Load(Player* p)
{
    auto s = p->CustomData.GetDefault<State>(Key);
    auto q = CharacterDatabase.Query(
        "SELECT COUNT(*),COALESCE(MAX(account),0),COALESCE(MAX(revision),0),COALESCE(MAX(spec),0),"
        "(SELECT COALESCE(GROUP_CONCAT(node_id,':',`rank` SEPARATOR ' '),'') FROM reborn_wh_t2_nodes WHERE guid={}) "
        "FROM reborn_wh_t2_state WHERE guid={}", p->GetGUID().GetCounter(), p->GetGUID().GetCounter());
    s->loaded = false;
    if (!q) return false;
    auto f = q->Fetch();
    s->stored = f[0].Get<uint32>() == 1;
    uint32 const spec = f[3].Get<uint32>();
    if ((spec && !SpecValid(spec)) || f[2].Get<uint32>() >= 2000000000 ||
        (s->stored && f[1].Get<uint32>() != p->GetSession()->GetAccountId())) return false;
    WHB::Build build;
    std::istringstream rows(f[4].Get<std::string>());
    std::string row;
    while (rows >> row)
    {
        unsigned id = 0, rank = 0;
        if (std::sscanf(row.c_str(), "%u:%u", &id, &rank) != 2) return false;
        int const index = WHB::Build::Index(id);
        if (index < 0 || !rank || rank > WHB::Nodes[index].cap) return false;
        build.ranks[index] = uint8(rank);
    }
    if (!s->stored)
    {
        if (build.Total()) return false;
        for (Grant const& grant : Grants)
            if (p->HasSpell(grant.spell)) return false;
    }
    s->revision = f[2].Get<uint32>(); s->build = build; s->spec = spec;
    s->loaded = Contract();
    return s->loaded;
}
bool NightHour(uint32 hour) { return hour < 6 || hour >= 18; }
void ClearDayNight(Player* player)
{
    if (!Hunter(player)) return;
    player->RemoveAurasDueToSpell(NightHunter, player->GetGUID());
    player->RemoveAurasDueToSpell(DayHunter, player->GetGUID());
}
void MaintainDayNight(Player* player)
{
    if (!Hunter(player)) return;
    auto state = player->CustomData.GetDefault<State>(Key);
    if (!state->loaded || !state->build.Rank(NodeSleepless) || !Eligible(state->build, player->GetLevel()) ||
        !player->IsAlive() || !player->IsInWorld() || !player->HasSpell(Sleepless) ||
        !player->HasAura(Sleepless, player->GetGUID()))
    { ClearDayNight(player); return; }
    bool night = NightHour(Acore::Time::GetHours(GameTime::GetGameTime()));
    uint32 selected = night ? NightHunter : DayHunter;
    player->RemoveAurasDueToSpell(night ? DayHunter : NightHunter, player->GetGUID());
    if (Aura* aura = player->GetAura(selected, player->GetGUID()))
        aura->RefreshDuration(); // PR4878: refresh instead of allowing a30s gap or recasting every tick.
    else
        player->CastSpell(player, selected, TRIGGERED_FULL_MASK);
}

void Sync(Player* p)
{
    auto s = p->CustomData.GetDefault<State>(Key);
    if (!s->loaded || !Contract()) return;
    bool const eligible = Eligible(s->build, p->GetLevel());
    // Remove all inactive ranks first, then grant; neither upgrade nor downgrade stacks ranks.
    if (s->stored)
        for (Grant const& grant : Grants)
            if (!eligible || s->build.Rank(grant.node) != grant.rank)
            {
                if (p->HasSpell(grant.spell)) p->removeSpell(grant.spell, 255, false);
                p->RemoveAurasDueToSpell(grant.spell);
            }
    if (eligible && p->IsAlive())
        for (Grant const& grant : Grants)
            if (s->build.Rank(grant.node) == grant.rank)
            {
                if (!p->HasSpell(grant.spell)) p->learnSpell(grant.spell);
                if (grant.spell != Witchblood && grant.spell != Vault && !p->HasAura(grant.spell))
                    p->CastSpell(p, grant.spell, TRIGGERED_FULL_MASK);
            }
    for (Ranked const& grant : RankedGrants)
    {
        if (eligible && s->build.Rank(grant.node) && p->GetLevel() >= grant.level)
        {
            // WHTRAIN1A V2: the talent gives rank 1; ranks the trainer sells are bought with gold.
            if (p->IsAlive() && !p->HasSpell(grant.spell) && !WHTRAIN1A::BuyFromTrainer(p, grant.spell) && sSpellMgr->GetSpellInfo(grant.spell))
                p->learnSpell(grant.spell);
        }
        else if ((s->stored || BoughtNode(grant.node)) && p->HasSpell(grant.spell))
            p->removeSpell(grant.spell, 255, false);
    }
    MaintainDayNight(p);
}
bool Ready(Player* p, uint32 nonce, bool mutation)
{
    if (!Hunter(p) || nonce > 2000000000) return false;
    if (!storageReady) { Reply(p, nonce, "schema"); return false; }
    auto s = p->CustomData.GetDefault<State>(Key);
    if (s->busy) { Reply(p, nonce, "busy"); return false; }
    if (mutation && (!p->IsAlive() || p->IsInCombat() || p->IsNonMeleeSpellCast(false) ||
        p->GetVehicle() || p->IsInFlight())) { Reply(p, nonce, "unsafe"); return false; }
    bool committed = false;
    if (!Recover(p, "", committed) || !Load(p)) { Reply(p, nonce, "database"); return false; }
    Sync(p); return true;
}
bool Query(ChatHandler* h, uint32 nonce)
{
    auto p = h->GetSession()->GetPlayer(); if (Ready(p, nonce, false)) Reply(p, nonce, "ok"); return true;
}
bool Write(Player* p, uint32 nonce, uint32 revision, WHB::Build const& target, bool reset)
{
    if (!Ready(p, nonce, true)) return true;
    auto s = p->CustomData.GetDefault<State>(Key);
    if (revision != s->revision) { Reply(p, nonce, "stale"); return true; }
    if (!reset && (!Eligible(target, p->GetLevel()) || !target.Keeps(s->build)))
    { Reply(p, nonce, "invalid"); return true; }
    if (reset && (!s->build.Total() || target.Total())) { Reply(p, nonce, "invalid"); return true; }
    if (!reset && target == s->build) { Reply(p, nonce, "ok"); return true; }
    uint32 cost = reset ? ResetCopper : 0, before = p->GetMoney();
    if (before < cost) { Reply(p, nonce, "money"); return true; }
    auto stamp = std::chrono::duration_cast<std::chrono::milliseconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();
    std::string operation = std::to_string(p->GetGUID().GetCounter()) + "-" +
        std::to_string(stamp) + "-" + std::to_string(serial.fetch_add(1));
    s->busy = true;
    auto prepared = CharacterDatabase.Query("CALL reborn_wht2_prepare('{}',{},{},{},'{}',{},{},{})", operation,
        p->GetGUID().GetCounter(), p->GetSession()->GetAccountId(), revision, target.Json(), uint32(reset), uint32(p->GetLevel()), before);
    if (!prepared)
    {
        bool ignored = false;
        if (!Recover(p, "", ignored))
        { s->loaded = false; p->GetSession()->KickPlayer("WHTAL9A database recovery required"); }
        s->busy = false; Load(p); Reply(p, nonce, "database"); return true;
    }
    // Never call a worker with a retained Player*. Native SaveGoldToDB appends values.
    p->ModifyMoney(-int32(cost));
    if (p->GetMoney() != before - cost)
    {
        bool ignored = false;
        if (!Recover(p, operation, ignored))
        {
            s->loaded = false; s->busy = false; Reply(p, nonce, "uncertain");
            p->GetSession()->KickPlayer("WHTAL9A gold recovery unavailable"); return true;
        }
        s->busy = false;
        Reply(p, nonce, "money"); return true;
    }
    auto tx = CharacterDatabase.BeginTransaction();
    tx->Append("CALL reborn_wht2_apply('{}',{},{})", operation,
        p->GetGUID().GetCounter(), p->GetSession()->GetAccountId());
    p->SaveGoldToDB(tx);
    auto result = CharacterDatabase.AsyncCommitTransaction(tx);
    bool acknowledged = result.m_future.get();
    bool committed = false;
    if (!Recover(p, operation, committed))
    {
        s->loaded = false; s->busy = false;
        // An unresolved durable intent is repaired before the next successful login.
        Reply(p, nonce, "uncertain");
        p->GetSession()->KickPlayer("WHTAL9A unresolved database operation; receipt recovery on login");
        return true;
    }
    s->busy = false;
    if (!Load(p)) { Reply(p, nonce, "database"); return true; }
    Sync(p);
    if (!acknowledged && committed)
        LOG_WARN("module", "WHTAL9A receipt confirmed a committed operation after missing acknowledgement: {}", operation);
    Reply(p, nonce, committed ? (reset ? "reset" : "saved") : "database");
    return true;
}
bool Save(ChatHandler* h, uint32 nonce, uint32 revision, uint32 spec, std::string hex)
{
    auto p = h->GetSession()->GetPlayer(); if (!Hunter(p)) return true;
    WHB::Build target;
    if (spec != 0 || !WHB::Build::ParseHex(hex, target)) { Reply(p, nonce, "invalid"); return true; }
    return Write(p, nonce, revision, target, false);
}
// The choice lives in reborn_wh_t2_state.spec. Talent rows and gold are not touched.
bool SetSpec(ChatHandler* h, uint32 nonce, uint32 revision, uint32 spec)
{
    auto p = h->GetSession()->GetPlayer(); if (!Ready(p, nonce, true)) return true;
    auto s = p->CustomData.GetDefault<State>(Key);
    if (revision != s->revision) { Reply(p, nonce, "stale"); return true; }
    if (!SpecValid(spec) || p->GetLevel() < 10) { Reply(p, nonce, "invalid"); return true; }
    if (s->spec == spec) { Reply(p, nonce, "ok"); return true; }
    CharacterDatabase.DirectExecute(
        "INSERT INTO reborn_wh_t2_state(guid,account,revision,spec) VALUES({},{},1,{}) ON DUPLICATE KEY UPDATE "
        "spec=IF(account={} AND revision={},{},spec), revision=IF(account={} AND revision={},revision+1,revision)",
        p->GetGUID().GetCounter(), p->GetSession()->GetAccountId(), spec,
        p->GetSession()->GetAccountId(), revision, spec, p->GetSession()->GetAccountId(), revision);
    if (!Load(p) || s->spec != spec) { Reply(p, nonce, "database"); return true; }
    Sync(p);
    Reply(p, nonce, "spec");
    return true;
}
bool Quote(ChatHandler* h, uint32 nonce, uint32 revision)
{
    auto p = h->GetSession()->GetPlayer(); if (!Ready(p, nonce, true)) return true;
    auto s = p->CustomData.GetDefault<State>(Key); s->quote = false;
    if (s->revision != revision || !s->build.Total()) { Reply(p, nonce, "stale"); return true; }
    s->quoteRevision = revision; s->quoteToken = (serial.fetch_add(1) % 1999999999u) + 1u;
    s->quoteTime = std::chrono::steady_clock::now(); s->quote = true;
    Reply(p, nonce, "quote", s->quoteToken); return true;
}
bool Reset(ChatHandler* h, uint32 nonce, uint32 revision, uint32 token)
{
    auto p = h->GetSession()->GetPlayer(); if (!Hunter(p)) return true;
    auto s = p->CustomData.GetDefault<State>(Key);
    bool valid = s->quote && s->quoteToken == token && s->quoteRevision == revision &&
        std::chrono::steady_clock::now() - s->quoteTime <= std::chrono::seconds(60);
    s->quote = false;
    if (!valid) { Reply(p, nonce, "stale"); return true; }
    return Write(p, nonce, revision, WHB::Build{}, true);
}
struct TrainingParryLease
{
    bool captured = false, hadParry = false, hadNativeSpell = false, hadOtherAura = false;
    void Capture(Player* player, AuraEffect const* self)
    {
        if (!player || captured)
            return;
        captured = true;
        hadParry = player->CanParry();
        hadNativeSpell = player->HasSpell(3127);
        hadOtherAura = false;
        for (AuraEffect const* other : player->GetAuraEffectsByType(SPELL_AURA_MOD_PARRY_PERCENT))
            if (other != self)
                hadOtherAura = true;
    }
    void Release(Player* player)
    {
        if (!player || !captured)
            return;
        captured = false;
        // This effect is already unregistered by the core before removal callbacks.
        // Preserve a currently learned native capability or any remaining parry aura.
        if (player->HasSpell(3127) || player->HasAuraType(SPELL_AURA_MOD_PARRY_PERCENT))
            return;
        // If an observed native owner was lost during the buff, do not resurrect it.
        // An original capability with no observable native owner is left unchanged.
        if (!hadParry || hadNativeSpell || hadOtherAura)
            player->SetCanParry(false);
    }
};
class aura_reborn_whtraining2a : public AuraScript
{
    PrepareAuraScript(aura_reborn_whtraining2a);
    TrainingParryLease lease;
    bool Validate(SpellInfo const* info) override { return info && (info->Id == Training1 || info->Id == Training2) && Contract(); }
    void Before(AuraEffect const* effect, AuraEffectHandleModes)
    {
        lease.Capture(GetTarget()->ToPlayer(), effect);
    }
    void After(AuraEffect const*, AuraEffectHandleModes)
    {
        lease.Release(GetTarget()->ToPlayer());
    }
    void Register() override
    {
        OnEffectApply += AuraEffectApplyFn(aura_reborn_whtraining2a::Before, EFFECT_1, SPELL_AURA_MOD_PARRY_PERCENT, AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK);
        AfterEffectRemove += AuraEffectRemoveFn(aura_reborn_whtraining2a::After, EFFECT_1, SPELL_AURA_MOD_PARRY_PERCENT, AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK);
    }
};
// Positive outgoing critical damage only. Native proc preparation owns the shared 3s ICD.
bool HatredEvent(Player* player, ProcEventInfo& event)
{
    return Hunter(player) && player->IsAlive() && event.GetActor() == player &&
        event.GetDamageInfo() && event.GetDamageInfo()->GetDamage() > 0 &&
        (event.GetTypeMask() & 349524u) && (event.GetHitMask() & PROC_HIT_CRITICAL);
}
class aura_reborn_whhatred3a : public AuraScript
{
    PrepareAuraScript(aura_reborn_whhatred3a);
    bool Validate(SpellInfo const* info) override { return info && info->Id == Hatred && Contract(); }
    bool Check(ProcEventInfo& event) { return HatredEvent(GetTarget()->ToPlayer(), event); }
    void Proc(AuraEffect const*, ProcEventInfo& event)
    {
        PreventDefaultAction();
        Player* player = GetTarget()->ToPlayer();
        if (HatredEvent(player, event)) player->CastSpell(player, Restore, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_reborn_whhatred3a::Check);
        OnEffectProc += AuraEffectProcFn(aura_reborn_whhatred3a::Proc, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};
class aura_reborn_whsleepless4a : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsleepless4a);
    bool Validate(SpellInfo const* info) override { return info && info->Id == Sleepless && Contract(); }
    void Periodic(AuraEffect const*, bool& periodic, int32& amplitude) { periodic = true; amplitude = 500; }
    void Tick(AuraEffect const*) { PreventDefaultAction(); MaintainDayNight(GetTarget()->ToPlayer()); }
    void Applied(AuraEffect const*, AuraEffectHandleModes) { MaintainDayNight(GetTarget()->ToPlayer()); }
    void Removed(AuraEffect const*, AuraEffectHandleModes) { ClearDayNight(GetTarget()->ToPlayer()); }
    void Register() override
    {
        DoEffectCalcPeriodic += AuraEffectCalcPeriodicFn(aura_reborn_whsleepless4a::Periodic, EFFECT_0, SPELL_AURA_DUMMY);
        OnEffectPeriodic += AuraEffectPeriodicFn(aura_reborn_whsleepless4a::Tick, EFFECT_0, SPELL_AURA_DUMMY);
        AfterEffectApply += AuraEffectApplyFn(aura_reborn_whsleepless4a::Applied, EFFECT_0, SPELL_AURA_DUMMY, AURA_EFFECT_HANDLE_REAL_OR_REAPPLY_MASK);
        AfterEffectRemove += AuraEffectRemoveFn(aura_reborn_whsleepless4a::Removed, EFFECT_0, SPELL_AURA_DUMMY, AURA_EFFECT_HANDLE_REAL);
    }
};

class Commands final : public CommandScript
{
public:
    Commands() : CommandScript("RebornWitchHunterTalentsCommands") { }
    ChatCommandTable GetCommands() const override
    {
        static ChatCommandTable children = {
            {"state", Query, SEC_PLAYER, Console::No}, {"save", Save, SEC_PLAYER, Console::No},
            {"quote", Quote, SEC_PLAYER, Console::No}, {"reset", Reset, SEC_PLAYER, Console::No},
            {"spec", SetSpec, SEC_PLAYER, Console::No}};
        static ChatCommandTable root = {{"whtalent", children}};
        return root;
    }
};
bool WitchbloodReady(Player* p)
{
    if (!Hunter(p) || !storageReady || !Contract() || !p->IsAlive() || !p->HasSpell(Witchblood)) return false;
    auto s = p->CustomData.GetDefault<State>(Key);
    return s->loaded && s->build.Rank(NodeWitchblood) && Eligible(s->build, p->GetLevel());
}
class spell_reborn_whwitchblood6a final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whwitchblood6a);
    bool Validate(SpellInfo const* info) override { return info && info->Id == Witchblood && Contract(); }
    SpellCastResult Check() { return WitchbloodReady(GetCaster() ? GetCaster()->ToPlayer() : nullptr) ? SPELL_CAST_OK : SPELL_FAILED_CANT_DO_THAT_RIGHT_NOW; }
    void Register() override { OnCheckCast += SpellCheckCastFn(spell_reborn_whwitchblood6a::Check); }
};

float VaultAngle(bool forward, bool backward, bool left, bool right)
{
    float x = float(forward) - float(backward), y = float(left) - float(right);
    return x || y ? std::atan2(y, x) : 0.0f;
}
float VaultDistance(float rate, float extra) { return 15.0f * rate + extra; }
bool VaultReady(Player* p)
{
    if (!Hunter(p) || !storageReady || !Contract() || !p->IsAlive() || !p->IsInWorld() || !p->HasSpell(Vault)) return false;
    auto s = p->CustomData.GetDefault<State>(Key);
    return s->loaded && s->build.Rank(NodeVault) && Eligible(s->build, p->GetLevel());
}
bool VaultPlan(Player* p, Position& end, float& speed)
{
    if (!VaultReady(p) || p->HasUnitState(UNIT_STATE_ROOT) || p->HasUnitFlag(UNIT_FLAG_DISABLE_MOVE) ||
        p->HasUnitMovementFlag(MOVEMENTFLAG_ROOT) || p->GetVehicle() || p->GetTransport() || p->IsInFlight()) return false;
    auto type = p->GetMotionMaster()->GetMotionSlotType(MOTION_SLOT_CONTROLLED);
    if (type != NULL_MOTION_TYPE && type != DISTRACT_MOTION_TYPE) return false;
    auto state = p->CustomData.GetDefault<State>(Key);
    float extra = 0.0f;
    if (state->build.Rank(NodeNightWalker) && p->HasSpell(NightWalker))
        if (AuraEffect const* effect = p->GetAuraEffect(NightWalker, EFFECT_0, p->GetGUID())) extra = float(effect->GetAmount());
    float rate = p->GetSpeedRate(MOVE_RUN);
    float distance = VaultDistance(rate, extra);
    speed = 12.0f * p->GetSpeed(MOVE_RUN);
    if (!std::isfinite(rate) || rate <= 0 || !std::isfinite(extra) || extra < 0 ||
        !std::isfinite(distance) || distance <= 0 || !std::isfinite(speed) || speed <= 0) return false;
    float angle = VaultAngle(p->HasUnitMovementFlag(MOVEMENTFLAG_FORWARD), p->HasUnitMovementFlag(MOVEMENTFLAG_BACKWARD),
        p->HasUnitMovementFlag(MOVEMENTFLAG_STRAFE_LEFT), p->HasUnitMovementFlag(MOVEMENTFLAG_STRAFE_RIGHT));
    end = p->GetPosition();
    p->MovePositionToFirstCollision(end, distance, angle);
    if (!std::isfinite(end.GetPositionX()) || !std::isfinite(end.GetPositionY()) || !std::isfinite(end.GetPositionZ())) return false;
    float travelled = std::hypot(end.GetPositionX() - p->GetPositionX(), end.GetPositionY() - p->GetPositionY());
    return travelled >= 0.1f && travelled <= distance + 1.0f;
}
void VaultGlobalCooldown(Player* p, SpellInfo const* info)
{
    // Local backport of PR1164 semantics for this cast-while-casting spell only.
    if (!p || !info || p->GetCommandStatus(CHEAT_COOLDOWN) || p->GetGlobalCooldownMgr().HasGlobalCooldown(info)) return;
    int32 gcd = int32(info->StartRecoveryTime);
    p->ApplySpellMod(info->Id, SPELLMOD_GLOBAL_COOLDOWN, gcd);
    p->GetGlobalCooldownMgr().AddGlobalCooldown(info, std::clamp(gcd, 1000, 1500));
}
// Only the saved owner's successfully dispatched Vault can energize; the passive itself has no proc.
void StrategistReward(Player* p)
{
    if (!VaultReady(p) || !p->HasSpell(Strategist)) return;
    auto state = p->CustomData.GetDefault<State>(Key);
    if (!state->build.Rank(NodeStrategist) || !p->GetAuraEffect(Strategist, EFFECT_0, p->GetGUID())) return;
    p->CastSpell(p, StrategistRestore, TRIGGERED_FULL_MASK);
}
class spell_reborn_whvault7a final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whvault7a);
    bool moved = false;
    bool Validate(SpellInfo const* info) override { return info && info->Id == Vault && Contract(); }
    SpellCastResult Check()
    {
        Player* p = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (!VaultReady(p) || GetSpell()->HasTriggeredCastFlag(TRIGGERED_IGNORE_GCD)) return SPELL_FAILED_CANT_DO_THAT_RIGHT_NOW;
        if (p->HasUnitState(UNIT_STATE_ROOT) || p->HasUnitMovementFlag(MOVEMENTFLAG_ROOT)) return SPELL_FAILED_ROOTED;
        Position end; float speed;
        return VaultPlan(p, end, speed) ? SPELL_CAST_OK : SPELL_FAILED_NOPATH;
    }
    void Dash()
    {
        Player* p = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (!p || GetSpell()->HasTriggeredCastFlag(TRIGGERED_IGNORE_GCD)) return;
        VaultGlobalCooldown(p, GetSpellInfo());
        Position end; float speed;
        if (moved || !VaultPlan(p, end, speed)) return;
        moved = true;
        sScriptMgr->AnticheatSetUnderACKmount(p);
        p->GetMotionMaster()->MoveCharge(end.GetPositionX(), end.GetPositionY(), end.GetPositionZ(), speed);
        StrategistReward(p);
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whvault7a::Check);
        AfterCast += SpellCastFn(spell_reborn_whvault7a::Dash);
    }
};

// The database node table must describe the same opened talents as this build.
bool LayoutMatches()
{
    auto q = CharacterDatabase.Query("SELECT node_id,cap,ae,te,min_level FROM reborn_wh_t2_node_def");
    if (!q || q->GetRowCount() != WHB::Count) return false;
    do
    {
        auto f = q->Fetch();
        int const i = WHB::Build::Index(f[0].Get<uint32>());
        if (i < 0) return false;
        WHB::Node const& n = WHB::Nodes[i];
        if (f[1].Get<uint32>() != n.cap || f[2].Get<uint32>() != n.ae || f[3].Get<uint32>() != n.te || f[4].Get<uint32>() != n.level)
            return false;
    } while (q->NextRow());
    WHB::Build all, back;
    for (unsigned i = 0; i < WHB::Count; ++i) all.ranks[i] = uint8(WHB::Nodes[i].cap);
    return WHB::Build::ParseHex(all.Hex(), back) && back == all;
}

class Startup final : public WorldScript
{
public:
    Startup() : WorldScript("RebornWitchHunterTalentsStartup") { }
    void OnStartup() override
    {
        auto q = CharacterDatabase.Query("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN('reborn_wh_t2_state','reborn_wh_t2_nodes','reborn_wh_t2_intents','reborn_wh_t2_node_def') AND ENGINE='InnoDB'");
        auto r = CharacterDatabase.Query("SELECT COUNT(*) FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA=DATABASE() AND ROUTINE_TYPE='PROCEDURE' AND ROUTINE_NAME IN('reborn_wht2_prepare','reborn_wht2_apply','reborn_wht2_recover')");
        auto bindings = WorldDatabase.Query("SELECT COUNT(DISTINCT spell_id) FROM spell_script_names WHERE spell_id IN(9005069,9005070) AND ScriptName='aura_reborn_whtraining2a'");
        auto hatredBinding = WorldDatabase.Query("SELECT COUNT(*) FROM spell_script_names WHERE spell_id=9005071 AND ScriptName='aura_reborn_whhatred3a'");
        auto clockBinding = WorldDatabase.Query("SELECT COUNT(*) FROM spell_script_names WHERE spell_id=9005073 AND ScriptName='aura_reborn_whsleepless4a'");
        auto activeBindings = WorldDatabase.Query("SELECT COUNT(*) FROM spell_script_names WHERE (spell_id=9005077 AND ScriptName='spell_reborn_whwitchblood6a') OR (spell_id=9005078 AND ScriptName='spell_reborn_whvault7a')");
        storageReady = activeBindings && activeBindings->Fetch()[0].Get<uint32>() == 2 && clockBinding && clockBinding->Fetch()[0].Get<uint32>() == 1 &&
            hatredBinding && hatredBinding->Fetch()[0].Get<uint32>() == 1 && bindings && bindings->Fetch()[0].Get<uint32>() == 2 &&
            q && q->Fetch()[0].Get<uint32>() == 4 && r && r->Fetch()[0].Get<uint32>() == 3 && LayoutMatches();
        LOG_INFO("module", "WHSPEC1A loaded build={} layout={} storage_ready={} data_contract={}",
            REBORN_WH_TALENT_BUILD, WHB::Hash, storageReady, Contract());
        if (!storageReady || !Contract()) LOG_ERROR("module", "WHTAL9A storage/data incomplete; talent purchases disabled");
    }
};
class Lifecycle final : public PlayerScript
{
public:
    Lifecycle() : PlayerScript("RebornWitchHunterTalentsLifecycle", {
        PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED, PLAYERHOOK_ON_UPDATE}) { }
    void OnPlayerLogin(Player* p) override
    {
        EnsureBookSkills(p);
        if (!Hunter(p) || !storageReady) return;
        bool ignored = false;
        if (!Recover(p, "", ignored))
        { p->GetSession()->KickPlayer("WHTAL9A receipt recovery unavailable"); return; }
        if (Load(p)) Sync(p);
    }
    void OnPlayerLevelChanged(Player* p, uint8) override { if (Hunter(p)) Sync(p); }
    void OnPlayerUpdate(Player* p, uint32 diff) override
    {
        if (!Hunter(p)) return;
        auto s = p->CustomData.GetDefault<State>(Key); s->tick += diff;
        if (s->tick < 1000 || s->busy) return;
        s->tick = 0; Sync(p);
    }
};
}
void AddRebornWitchHunterTalentsScripts()
{ RegisterSpellScript(spell_reborn_whvault7a); RegisterSpellScript(spell_reborn_whwitchblood6a); new Startup(); new Commands(); new Lifecycle(); RegisterSpellScript(aura_reborn_whtraining2a); RegisterSpellScript(aura_reborn_whhatred3a); RegisterSpellScript(aura_reborn_whsleepless4a); }
