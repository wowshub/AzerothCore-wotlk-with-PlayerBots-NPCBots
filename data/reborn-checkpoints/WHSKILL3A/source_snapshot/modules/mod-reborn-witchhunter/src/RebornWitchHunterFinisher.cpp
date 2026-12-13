// WHFIN1A: Stake, Flames of Sin and Quickdraw.
// Behaviour reference: jealous-sound/azerothcore-wotlk-coa 609b3416 (AscensionWitchHunterFlames/Events/Abilities),
// values from the CoA 2026-09-30 client Spell.dbc. Re-implemented for the private 9005000 id block.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellAuraEffects.h"
#include "SpellAuras.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
#include "Random.h"
namespace
{
constexpr uint32 FlamesBuff = 9005097, FlamesDamage = 9005098, QuickReady = 9005099, QuickWatcher = 9005100;
constexpr int32 FlamesExtension = 3000;
// Witch hunters fight with a weapon in each hand from the start (CoA design; upstream issue 11521).
constexpr uint32 DualWield = 674;
struct Tier { uint32 id, level; };
constexpr Tier StakeTiers[] = {{9005083,31},{9005084,38},{9005085,46},{9005086,54},{9005087,60},{9005088,68},{9005089,76}};
constexpr Tier QuickTiers[] = {{9005090,17},{9005091,22},{9005092,30},{9005093,38},{9005094,46},{9005095,54},{9005096,60}};
// WHSKILL2A
constexpr Tier JudgementTiers[] = {{9005101,31},{9005102,38},{9005103,46},{9005104,54},{9005105,60}};
constexpr Tier PommelTiers[] = {{9005106,12}};
constexpr Tier MockeryTiers[] = {{9005108,10}};
constexpr Tier RegenTiers[] = {{9005110,8}};
// WHSKILL3A
constexpr Tier EdgeTiers[] = {{9005111,17},{9005112,24},{9005113,32},{9005114,40},{9005115,48},{9005116,56},{9005117,60}};
constexpr Tier GuardTiers[] = {{9005120,14}};
constexpr Tier EscapeTiers[] = {{9005121,16}};
constexpr Tier InquisitorEdictTiers[] = {{9005122,12},{9005123,24},{9005124,38},{9005125,52},{9005126,60}};
constexpr Tier WitchingEdictTiers[] = {{9005127,38},{9005128,48},{9005129,58}};
constexpr Tier KnightEdictTiers[] = {{9005130,40},{9005131,50},{9005132,60}};
constexpr Tier GreaterInquisitorTiers[] = {{9005133,60}};
constexpr Tier GreaterWitchingTiers[] = {{9005134,58}};
constexpr Tier GreaterKnightTiers[] = {{9005135,60}};

template <size_t N>
uint32 TierLevel(Tier const (&tiers)[N], uint32 id)
{
    for (auto const& tier : tiers)
        if (tier.id == id)
            return tier.level;
    return 0;
}

bool Contract(SpellInfo const* info, uint32 level)
{
    return info && level && info->SpellFamilyName == 21 && info->SpellLevel == level;
}

bool IsHunter(Unit const* unit)
{
    return unit && unit->IsPlayer() && unit->getClass() == CLASS_WITCH_HUNTER;
}

template <size_t N>
void GrantTiers(Player* player, Tier const (&tiers)[N], char const* label)
{
    for (auto const& tier : tiers)
    {
        if (player->GetLevel() < tier.level)
            return;
        if (player->HasSpell(tier.id))
            continue;
        if (!Contract(sSpellMgr->GetSpellInfo(tier.id), tier.level))
        {
            LOG_ERROR("module", "WHFIN1A: {} spell {} missing or mismatched; higher ranks skipped", label, tier.id);
            return;
        }
        player->learnSpell(tier.id);
    }
}

bool HasQuickdraw(Player* player)
{
    for (auto const& tier : QuickTiers)
        if (player->HasSpell(tier.id))
            return true;
    return false;
}

void SyncQuickWatcher(Player* player)
{
    if (!player || !IsHunter(player))
        return;
    if (!player->IsAlive() || !HasQuickdraw(player))
    {
        player->RemoveAurasDueToSpell(QuickReady);
        player->RemoveAurasDueToSpell(QuickWatcher);
        return;
    }
    if (!player->HasAura(QuickWatcher) && sSpellMgr->GetSpellInfo(QuickWatcher) && sSpellMgr->GetSpellInfo(QuickReady))
        player->CastSpell(player, QuickWatcher, TRIGGERED_FULL_MASK);
}

void Grant(Player* player)
{
    if (!player || !IsHunter(player))
        return;
    if (!player->HasSpell(DualWield) && sSpellMgr->GetSpellInfo(DualWield))
        player->learnSpell(DualWield);
    GrantTiers(player, QuickTiers, "Quickdraw");
    GrantTiers(player, StakeTiers, "Stake");
    GrantTiers(player, JudgementTiers, "Fiery Judgement");
    GrantTiers(player, PommelTiers, "Pommel Smash");
    GrantTiers(player, MockeryTiers, "Vicious Mockery");
    GrantTiers(player, RegenTiers, "Dark Regeneration");
    GrantTiers(player, EdgeTiers, "Purifier's Edge");
    GrantTiers(player, GuardTiers, "Guard Strike");
    GrantTiers(player, EscapeTiers, "Daring Escape");
    GrantTiers(player, InquisitorEdictTiers, "Inquisitor's Edict");
    GrantTiers(player, WitchingEdictTiers, "Witching Edict");
    GrantTiers(player, KnightEdictTiers, "Knight's Edict");
    GrantTiers(player, GreaterInquisitorTiers, "Greater Inquisitor's Edict");
    GrantTiers(player, GreaterWitchingTiers, "Greater Witching Edict");
    GrantTiers(player, GreaterKnightTiers, "Greater Knight's Edict");
    SyncQuickWatcher(player);
}

void GrantOrExtendFlames(Unit* caster)
{
    if (!caster || !caster->IsAlive() || !sSpellMgr->GetSpellInfo(FlamesBuff))
        return;
    if (Aura* aura = caster->GetAura(FlamesBuff, caster->GetGUID()))
    {
        int32 duration = std::max(0, aura->GetDuration()) + FlamesExtension;
        if (duration > aura->GetMaxDuration())
            aura->SetMaxDuration(duration);
        aura->SetDuration(duration);
    }
    else
        caster->CastCustomSpell(FlamesBuff, SPELLVALUE_AURA_DURATION, FlamesExtension, caster, TRIGGERED_FULL_MASK);
}

class RebornWitchHunterFinisher final : public PlayerScript
{
public:
    RebornWitchHunterFinisher() : PlayerScript("RebornWitchHunterFinisher", {PLAYERHOOK_ON_LOGIN,
        PLAYERHOOK_ON_LEVEL_CHANGED, PLAYERHOOK_ON_UPDATE, PLAYERHOOK_ON_LOGOUT}) { }
    void OnPlayerLogin(Player* player) override
    {
        // Neither the reaction window nor the buff is meant to survive a relog.
        player->RemoveAurasDueToSpell(QuickReady);
        player->RemoveAurasDueToSpell(QuickWatcher);
        Grant(player);
    }
    void OnPlayerLevelChanged(Player* player, uint8) override { Grant(player); }
    void OnPlayerUpdate(Player* player, uint32) override { SyncQuickWatcher(player); }
    void OnPlayerLogout(Player* player) override
    {
        player->RemoveAurasDueToSpell(QuickReady);
        player->RemoveAurasDueToSpell(QuickWatcher);
    }
};

class spell_reborn_whfin1a_stake : public SpellScript
{
    PrepareSpellScript(spell_reborn_whfin1a_stake);
    bool Validate(SpellInfo const* info) override
    {
        return Contract(info, TierLevel(StakeTiers, info->Id)) && ValidateSpellInfo({FlamesBuff, FlamesDamage});
    }
    SpellCastResult Check()
    {
        Unit* caster = GetCaster();
        if (!IsHunter(caster))
            return SPELL_FAILED_BAD_TARGETS;
        Unit* target = GetExplTargetUnit();
        if (!target)
            return SPELL_FAILED_BAD_TARGETS;
        return target->HealthAbovePct(35) ? SPELL_FAILED_TARGET_AURASTATE : SPELL_CAST_OK;
    }
    void Grant()
    {
        GrantOrExtendFlames(GetCaster());
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whfin1a_stake::Check);
        AfterCast += SpellCastFn(spell_reborn_whfin1a_stake::Grant);
    }
};

class aura_reborn_whfin1a_flames : public AuraScript
{
    PrepareAuraScript(aura_reborn_whfin1a_flames);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({FlamesDamage}); }
    bool CheckProc(ProcEventInfo& event)
    {
        Unit* owner = GetUnitOwner();
        DamageInfo const* damage = event.GetDamageInfo();
        return IsHunter(owner) && owner->IsAlive() && event.GetActor() == owner && damage && damage->GetDamage() &&
            damage->GetVictim() && damage->GetVictim() != owner &&
            (event.GetTypeMask() & (PROC_FLAG_DONE_MELEE_AUTO_ATTACK | PROC_FLAG_DONE_RANGED_AUTO_ATTACK));
    }
    void Proc(AuraEffect const* effect, ProcEventInfo& event)
    {
        PreventDefaultAction();
        if (!CheckProc(event))
            return;
        int32 amount = CalculatePct(int32(event.GetDamageInfo()->GetDamage()), effect->GetAmount());
        if (amount > 0)
            GetUnitOwner()->CastCustomSpell(FlamesDamage, SPELLVALUE_BASE_POINT0, amount,
                event.GetDamageInfo()->GetVictim(), TRIGGERED_FULL_MASK, nullptr, effect);
    }
    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_reborn_whfin1a_flames::CheckProc);
        OnEffectProc += AuraEffectProcFn(aura_reborn_whfin1a_flames::Proc, EFFECT_0, SPELL_AURA_DUMMY);
    }
};

class aura_reborn_whfin1a_quickwatch : public AuraScript
{
    PrepareAuraScript(aura_reborn_whfin1a_quickwatch);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({QuickReady}); }
    bool CheckProc(ProcEventInfo& event)
    {
        Unit* owner = GetUnitOwner();
        SpellInfo const* info = event.GetSpellInfo();
        // Ability critical strikes only: auto attacks carry no witch hunter spell family.
        return IsHunter(owner) && owner->IsAlive() && event.GetActor() == owner && info &&
            info->SpellFamilyName == 21 && info->Id != FlamesDamage &&
            (event.GetHitMask() & PROC_HIT_CRITICAL);
    }
    void Proc(AuraEffect const*, ProcEventInfo& event)
    {
        PreventDefaultAction();
        if (CheckProc(event))
            GetUnitOwner()->CastSpell(GetUnitOwner(), QuickReady, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_reborn_whfin1a_quickwatch::CheckProc);
        OnEffectProc += AuraEffectProcFn(aura_reborn_whfin1a_quickwatch::Proc, EFFECT_0, SPELL_AURA_DUMMY);
    }
};

// WHSKILL2A: Fiery Judgement grants Flames of Sin or extends it by 3 seconds, once per cast.
class spell_reborn_whsk2a_judgement : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk2a_judgement);
    bool Validate(SpellInfo const* info) override
    {
        return Contract(info, TierLevel(JudgementTiers, info->Id)) && ValidateSpellInfo({FlamesBuff});
    }
    void Grant()
    {
        if (IsHunter(GetCaster()))
            GrantOrExtendFlames(GetCaster());
    }
    void Register() override
    {
        AfterCast += SpellCastFn(spell_reborn_whsk2a_judgement::Grant);
    }
};

// WHSKILL3A: Purifier's Edge strikes with the off hand only when one is held, and feeds Flames of Sin.
class spell_reborn_whsk3a_purifier : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk3a_purifier);
    bool Validate(SpellInfo const* info) override
    {
        return Contract(info, TierLevel(EdgeTiers, info->Id)) && ValidateSpellInfo({FlamesBuff, 9005118, 9005119});
    }
    void OffHand(SpellEffIndex effIndex)
    {
        if (!GetCaster()->haveOffhandWeapon())
            PreventHitDefaultEffect(effIndex);
    }
    void Grant()
    {
        if (IsHunter(GetCaster()))
            GrantOrExtendFlames(GetCaster());
    }
    void Register() override
    {
        OnEffectLaunchTarget += SpellEffectFn(spell_reborn_whsk3a_purifier::OffHand, EFFECT_1,
            SPELL_EFFECT_TRIGGER_SPELL_WITH_VALUE);
        AfterCast += SpellCastFn(spell_reborn_whsk3a_purifier::Grant);
    }
};

// WHSKILL3A: the greater edicts bless players only, not pets or guardians.
class spell_reborn_whsk3a_greater_edict : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk3a_greater_edict);
    void PlayersOnly(std::list<WorldObject*>& targets)
    {
        targets.remove_if([](WorldObject* target) { return !target || !target->IsPlayer(); });
    }
    void Register() override
    {
        OnObjectAreaTargetSelect += SpellObjectAreaTargetSelectFn(spell_reborn_whsk3a_greater_edict::PlayersOnly,
            EFFECT_ALL, TARGET_UNIT_CASTER_AREA_RAID);
    }
};

class spell_reborn_whfin1a_quickdraw : public SpellScript
{
    PrepareSpellScript(spell_reborn_whfin1a_quickdraw);
    bool Validate(SpellInfo const* info) override
    {
        return Contract(info, TierLevel(QuickTiers, info->Id)) && ValidateSpellInfo({QuickReady, QuickWatcher});
    }
    SpellCastResult Check()
    {
        Unit* caster = GetCaster();
        if (!IsHunter(caster))
            return SPELL_FAILED_BAD_TARGETS;
        return caster->HasAura(QuickReady) ? SPELL_CAST_OK : SPELL_FAILED_CASTER_AURASTATE;
    }
    void Consume()
    {
        GetCaster()->RemoveAurasDueToSpell(QuickReady);
    }
    void Energize()
    {
        // 10-25 rage (stored in tenths), once per cast that actually lands.
        if (Player* player = GetCaster()->ToPlayer())
            player->ModifyPower(POWER_RAGE, irand(100, 250));
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whfin1a_quickdraw::Check);
        // Consume before the hit is resolved so this cast's own critical can grant a new window.
        OnCast += SpellCastFn(spell_reborn_whfin1a_quickdraw::Consume);
        AfterHit += SpellHitFn(spell_reborn_whfin1a_quickdraw::Energize);
    }
};
}

void AddRebornWitchHunterFinisherScripts()
{
    new RebornWitchHunterFinisher();
    RegisterSpellScript(spell_reborn_whfin1a_stake);
    RegisterSpellScript(aura_reborn_whfin1a_flames);
    RegisterSpellScript(aura_reborn_whfin1a_quickwatch);
    RegisterSpellScript(spell_reborn_whfin1a_quickdraw);
    RegisterSpellScript(spell_reborn_whsk2a_judgement);
    RegisterSpellScript(spell_reborn_whsk3a_purifier);
    RegisterSpellScript(spell_reborn_whsk3a_greater_edict);
}
