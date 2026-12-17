// WHDESE3B: scoped Desecrate body and incoming dodge/parry readiness, no Quickdraw active/talents.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellAuraEffects.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
namespace
{
constexpr uint32 Desecrate = 9005054, Ready = 9005055, Watcher = 9005056;
constexpr uint32 Incoming = PROC_FLAG_TAKEN_MELEE_AUTO_ATTACK | PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS |
    PROC_FLAG_TAKEN_RANGED_AUTO_ATTACK | PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS;
struct CounterTier { uint32 id, level; };
constexpr CounterTier CounterTiers[] = {{Desecrate,17},{9005057,24},{9005058,32},{9005059,40},{9005060,48},{9005061,56}};
uint32 CounterLevel(SpellInfo const* info)
{
    if (info)
        for (auto const& tier : CounterTiers)
            if (info->Id == tier.id)
                return tier.level;
    return 0;
}
bool CounterContract(SpellInfo const* info)
{
    uint32 level = CounterLevel(info);
    return level && info->SpellFamilyName == 21 && info->SpellLevel == level &&
        info->Effects[EFFECT_0].IsEffect(SPELL_EFFECT_NORMALIZED_WEAPON_DMG) && info->CasterAuraSpell == Ready;
}
bool CounterPrefix(uint32 id)
{
    SpellInfo const* cursor = sSpellMgr->GetSpellInfo(Desecrate);
    for (uint8 i = 0; i < 6; ++i)
    {
        if (!cursor || sSpellMgr->GetSpellInfo(cursor->Id) != cursor ||
            cursor->Id != CounterTiers[i].id || !CounterContract(cursor) ||
            cursor->GetRank() != i + 1 || cursor->GetFirstRankSpell()->Id != Desecrate)
            return false;
        if (cursor->Id == id)
            return true;
        cursor = cursor->GetNextRankSpell();
    }
    return false;
}

bool Eligible(Player* player)
{
    return player && player->getClass() == CLASS_WITCH_HUNTER && player->GetLevel() >= 17 &&
        player->IsAlive() && player->HasSpell(Desecrate);
}
void ClearWindow(Player* player)
{
    if (player)
        player->RemoveAurasDueToSpell(Ready);
}
void SyncWatcher(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER)
        return;
    if (!Eligible(player))
    {
        ClearWindow(player);
        player->RemoveAurasDueToSpell(Watcher);
        return;
    }
    if (!player->HasAura(Watcher) && CounterContract(sSpellMgr->GetSpellInfo(Desecrate)) &&
        sSpellMgr->GetSpellInfo(Ready) && sSpellMgr->GetSpellInfo(Watcher))
        player->CastSpell(player, Watcher, TRIGGERED_FULL_MASK);
}
void GrantCounter(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || player->GetLevel() < 17)
        return;
    if (!CounterContract(sSpellMgr->GetSpellInfo(Desecrate)) || !sSpellMgr->GetSpellInfo(Ready) ||
        !sSpellMgr->GetSpellInfo(Watcher))
    {
        LOG_ERROR("module", "WHDESE3B: complete counter contract missing; grant skipped");
        return;
    }
    // Desecrate's original subclass1378 requires a two-handed weapon.
    // Complete one native supported route rather than weakening the ability's weapon restriction.
    SpellInfo const* proficiency = sSpellMgr->GetSpellInfo(202);
    if (!proficiency || !proficiency->Effects[EFFECT_1].IsEffect(SPELL_EFFECT_PROFICIENCY) ||
        proficiency->EquippedItemClass != ITEM_CLASS_WEAPON ||
        proficiency->EquippedItemSubClassMask != (1u << ITEM_SUBCLASS_WEAPON_SWORD2))
    {
        LOG_ERROR("module", "WHDESE3B: native two-handed sword202 contract missing; grant skipped");
        return;
    }
    if (!player->HasSpell(202))
        player->learnSpell(202);
    for (auto const& tier : CounterTiers)
        if (player->GetLevel() >= tier.level && !player->HasSpell(tier.id))
        {
            if (CounterPrefix(tier.id))
                player->learnSpell(tier.id);
            else
                LOG_ERROR("module", "WHDESE3B: incomplete counter prefix {}; grant skipped", tier.id);
        }
    SyncWatcher(player);
}
bool IncomingAvoid(Player* player, ProcEventInfo& event)
{
    return Eligible(player) && event.GetActionTarget() == player && event.GetActor() &&
        event.GetActor() != player && (event.GetTypeMask() & Incoming) &&
        (event.GetHitMask() & (PROC_HIT_DODGE | PROC_HIT_PARRY));
}
SpellCastResult CounterCheck(Unit* caster, SpellInfo const* info)
{
    Player* player = caster ? caster->ToPlayer() : nullptr;
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || !CounterContract(info))
        return SPELL_FAILED_BAD_TARGETS;
    if (player->GetLevel() < CounterLevel(info))
        return SPELL_FAILED_LOWLEVEL;
    return Eligible(player) && player->HasAura(Ready) ? SPELL_CAST_OK : SPELL_FAILED_CASTER_AURASTATE;
}
class RebornWitchHunterCounter : public PlayerScript
{
public:
    RebornWitchHunterCounter() : PlayerScript("RebornWitchHunterCounter", {PLAYERHOOK_ON_LOGIN,
        PLAYERHOOK_ON_LEVEL_CHANGED, PLAYERHOOK_ON_UPDATE, PLAYERHOOK_ON_LEARN_SPELL,
        PLAYERHOOK_ON_FORGOT_SPELL, PLAYERHOOK_ON_LOGOUT}) { }
    void OnPlayerLogin(Player* player) override
    {
        // A reactive window is not an offline stored charge.
        ClearWindow(player);
        player->RemoveAurasDueToSpell(Watcher);
        GrantCounter(player);
    }
    void OnPlayerLevelChanged(Player* player, uint8) override { GrantCounter(player); }
    void OnPlayerUpdate(Player* player, uint32) override { SyncWatcher(player); }
    void OnPlayerLearnSpell(Player* player, uint32 id) override
    {
        if (id == Desecrate)
            SyncWatcher(player);
    }
    void OnPlayerForgotSpell(Player* player, uint32 id) override
    {
        if (id == Desecrate)
        {
            ClearWindow(player);
            player->RemoveAurasDueToSpell(Watcher);
        }
    }
    void OnPlayerLogout(Player* player) override
    {
        ClearWindow(player);
        player->RemoveAurasDueToSpell(Watcher);
    }
};
class aura_reborn_whdese1a_avoid : public AuraScript
{
    PrepareAuraScript(aura_reborn_whdese1a_avoid);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({Desecrate, Ready, Watcher}); }
    bool Check(ProcEventInfo& event) { return IncomingAvoid(GetTarget()->ToPlayer(), event); }
    void Proc(AuraEffect const*, ProcEventInfo& event)
    {
        PreventDefaultAction();
        Player* player = GetTarget()->ToPlayer();
        if (IncomingAvoid(player, event))
            player->CastSpell(player, Ready, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_reborn_whdese1a_avoid::Check);
        OnEffectProc += AuraEffectProcFn(aura_reborn_whdese1a_avoid::Proc, EFFECT_0, SPELL_AURA_DUMMY);
    }
};
class spell_reborn_whdese1a : public SpellScript
{
    PrepareSpellScript(spell_reborn_whdese1a);
    bool Validate(SpellInfo const* info) override
    {
        return CounterContract(info) && ValidateSpellInfo({Ready, Watcher});
    }
    SpellCastResult Check() { return CounterCheck(GetCaster(), GetSpellInfo()); }
    void Consume() { ClearWindow(GetCaster()->ToPlayer()); }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whdese1a::Check);
        // One successful cast consumes once, not once per target. Failed pre-cast checks do not consume.
        AfterCast += SpellCastFn(spell_reborn_whdese1a::Consume);
    }
};
}
void AddRebornWitchHunterCounterScripts()
{
    new RebornWitchHunterCounter();
    RegisterSpellScript(spell_reborn_whdese1a);
    RegisterSpellScript(aura_reborn_whdese1a_avoid);
}
