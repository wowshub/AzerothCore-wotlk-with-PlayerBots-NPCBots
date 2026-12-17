// WHFIN1A: Stake, Flames of Sin and Quickdraw.
// Behaviour reference: jealous-sound/azerothcore-wotlk-coa 609b3416 (AscensionWitchHunterFlames/Events/Abilities),
// values from the CoA 2026-09-30 client Spell.dbc. Re-implemented for the private 9005000 id block.
#include "ScriptMgr.h"
#include "CreatureScript.h"
#include "ScriptedCreature.h"
#include "CellImpl.h"
#include "GridNotifiers.h"
#include "GridNotifiersImpl.h"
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
// WHSKILL4A
constexpr uint32 TorchSpell = 9005136, HeartWound = 9005149;
constexpr Tier TorchTiers[] = {{9005136,29}};
constexpr Tier DamnationTiers[] = {{9005137,17},{9005138,24},{9005139,34},{9005140,44},{9005141,54}};
constexpr Tier HeartTiers[] = {{9005142,15},{9005143,22},{9005144,30},{9005145,38},{9005146,46},{9005147,54},{9005148,60}};
constexpr Tier HuntTiers[] = {{9005150,6}};
constexpr uint32 DamnationPerRage[] = {2,3,6,9,15};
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
    GrantTiers(player, TorchTiers, "Torchlight");
    GrantTiers(player, DamnationTiers, "Damnation");
    GrantTiers(player, HeartTiers, "Heartseeking Bolt");
    GrantTiers(player, HuntTiers, "Hunt");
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

void GrantOrExtendFlames(Unit* caster, int32 extension = FlamesExtension)
{
    if (!caster || !caster->IsAlive() || !sSpellMgr->GetSpellInfo(FlamesBuff))
        return;
    if (Aura* aura = caster->GetAura(FlamesBuff, caster->GetGUID()))
    {
        int32 duration = std::max(0, aura->GetDuration()) + extension;
        if (duration > aura->GetMaxDuration())
            aura->SetMaxDuration(duration);
        aura->SetDuration(duration);
    }
    else
        caster->CastCustomSpell(FlamesBuff, SPELLVALUE_AURA_DURATION, extension, caster, TRIGGERED_FULL_MASK);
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
        // WHSKILL8A: Heartstopper lifts the health limit for one Stake.
        return target->HealthAbovePct(35) && !caster->HasAura(9005233) ? SPELL_FAILED_TARGET_AURASTATE : SPELL_CAST_OK;
    }
    void Grant()
    {
        GrantOrExtendFlames(GetCaster());
        GetCaster()->RemoveAurasDueToSpell(9005233);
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

// WHSKILL4A: the burning mark turns the hunter's next hits on that target into Flames of Sin.
class aura_reborn_whsk4a_torch : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk4a_torch);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({FlamesBuff}); }
    bool CheckProc(ProcEventInfo& event)
    {
        Unit* caster = GetCaster();
        DamageInfo const* damage = event.GetDamageInfo();
        SpellInfo const* info = event.GetSpellInfo();
        return IsHunter(caster) && event.GetActor() == caster && damage && damage->GetDamage() &&
            (!info || (info->Id != TorchSpell && info->Id != FlamesDamage));
    }
    void Proc(AuraEffect const* /*effect*/, ProcEventInfo& /*event*/)
    {
        PreventDefaultAction();
        GrantOrExtendFlames(GetCaster(), 2000);
    }
    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_reborn_whsk4a_torch::CheckProc);
        OnEffectProc += AuraEffectProcFn(aura_reborn_whsk4a_torch::Proc, EFFECT_0, SPELL_AURA_DUMMY);
    }
};

// WHSKILL4A: Damnation spends the rage left after its cost and turns it into damage.
class spell_reborn_whsk4a_damnation : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk4a_damnation);
    bool Validate(SpellInfo const* info) override
    {
        return Contract(info, TierLevel(DamnationTiers, info->Id));
    }
    void Spend()
    {
        Unit* caster = GetCaster();
        _rage = caster->GetPower(POWER_RAGE) / 10;
        caster->SetPower(POWER_RAGE, 0);
    }
    void Damage()
    {
        if (GetHitDamage() <= 0)
            return;
        uint32 rank = 0;
        for (size_t i = 0; i < std::size(DamnationTiers); ++i)
            if (DamnationTiers[i].id == GetSpellInfo()->Id)
                rank = i;
        SetHitDamage(GetHitDamage() + int32(_rage * DamnationPerRage[rank]));
    }
    void Register() override
    {
        AfterCast += SpellCastFn(spell_reborn_whsk4a_damnation::Spend);
        OnHit += SpellHitFn(spell_reborn_whsk4a_damnation::Damage);
    }
    uint32 _rage = 0;
};

// WHSKILL4A: Heartseeking Bolt wounds healing and pays rage for the damage it dealt.
class spell_reborn_whsk4a_heartseeking : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk4a_heartseeking);
    bool Validate(SpellInfo const* info) override
    {
        return Contract(info, TierLevel(HeartTiers, info->Id)) && ValidateSpellInfo({HeartWound});
    }
    void Land()
    {
        Unit* caster = GetCaster();
        Unit* target = GetHitUnit();
        if (!IsHunter(caster) || !target || GetHitDamage() <= 0)
            return;
        // upstream rage factor: weapon speed * 3.5
        caster->RewardRage(GetHitDamage(), uint32(caster->GetAttackTime(RANGED_ATTACK) / 1000.0f * 3.5f), true);
        if (target->IsAlive())
            caster->CastSpell(target, HeartWound, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        AfterHit += SpellHitFn(spell_reborn_whsk4a_heartseeking::Land);
    }
};

// WHSKILL5A: Darkslayer's Lantern, Dusk Blade, Noctis Blade, Chains of Darkness.
// Behaviour reference: Conquest-of-AzerothCore/azerothcore-wotlk-coa 69338f73 (AscensionWitchHunterAbilities,
// Coefficients, Completion); values from the CoA 2026-09-30 client Spell.dbc.
inline int32 WitchAttackPower(Unit* caster, float factor)
{
    return int32(std::max(0.0f, caster->GetTotalAttackPowerValue(BASE_ATTACK)) * factor);
}
inline int32 WitchShadowPower(Unit* caster, float factor)
{
    return int32(std::max(0, caster->SpellBaseDamageBonusDone(SPELL_SCHOOL_MASK_SHADOW)) * factor);
}

// WHSKILL6A: March of the Black King feeds 5 Rage on every tick (upstream 69338f73 casts its own energize).
class aura_reborn_whsk6a_march : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk6a_march);
    void Tick(AuraEffect const* /*effect*/)
    {
        if (Unit* caster = GetCaster())
            if (caster->IsAlive())
                caster->ModifyPower(POWER_RAGE, 50);
    }
    void Register() override
    {
        OnEffectPeriodic += AuraEffectPeriodicFn(aura_reborn_whsk6a_march::Tick, EFFECT_0,
            SPELL_AURA_PERIODIC_TRIGGER_SPELL_WITH_VALUE);
    }
};

// WHSKILL7A: Witchblight scales with attack and Shadow spell power and heals 20% once per cast.
class spell_reborn_whsk7a_witchblight : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk7a_witchblight);
    bool Validate(SpellInfo const* /*info*/) override { return ValidateSpellInfo({9005205}); }
    void Damage(SpellEffIndex /*effIndex*/)
    {
        SetHitDamage(GetHitDamage() + WitchAttackPower(GetCaster(), 0.2f) + WitchShadowPower(GetCaster(), 0.5f));
    }
    void Heal()
    {
        GetCaster()->CastSpell(GetCaster(), 9005205, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_reborn_whsk7a_witchblight::Damage, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
        AfterCast += SpellCastFn(spell_reborn_whsk7a_witchblight::Heal);
    }
};

// WHSKILL8A: Noctis Protection shield scales with Stamina and attack power.
class aura_reborn_whsk8a_shield : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk8a_shield);
    void Amount(AuraEffect const* /*effect*/, int32& amount, bool& /*recalculate*/)
    {
        if (Unit* caster = GetCaster())
            amount += int32(caster->GetStat(STAT_STAMINA) * 2.0f) + WitchAttackPower(caster, 0.1f);
    }
    void Register() override
    {
        DoEffectCalcAmount += AuraEffectCalcAmountFn(aura_reborn_whsk8a_shield::Amount, EFFECT_0, SPELL_AURA_SCHOOL_ABSORB);
    }
};

// WHSKILL9A: Black Knight actives and the talents that ride on the hunter's own attacks.
constexpr uint32 W9_BULWARK = 9005280;
constexpr uint32 W9_WIDE = 9005265;
constexpr uint32 W9_NIGHTKING = 9005266;
constexpr uint32 W9_DESTROYER = 9005267;
constexpr uint32 W9_UNDYING = 9005269;
constexpr uint32 W9_BLADE = 9005272;
constexpr uint32 W9_INTERRO = 9005282;
constexpr uint32 W9_JUGGER = 9005279;
constexpr uint32 W9_STORM = 9005277;
constexpr uint32 W9_WICKED = 9005264;
constexpr uint32 W9_SINNED = 9005284;
constexpr uint32 W9_SEAL = 9005255;
constexpr uint32 W9_DOTDESTROY = 9005268;
constexpr uint32 W9_DOTINTERRO = 9005283;
constexpr uint32 W9_UNDYBUFF = 9005270;
constexpr uint32 W9_BLADEBUFF = 9005273;
constexpr uint32 W9_STORMHIT = 9005278;
constexpr uint32 W9_OATH = 9005257;
constexpr uint32 W9_SEALHEAL = 9005258;
constexpr uint32 W9_DISPEL = 9005261;
constexpr uint32 W9_CHEATBUFF = 9005276;
constexpr uint32 W9_BRAND = 9005248, W9_SMASH = 9005107, W9_DAWN = 9005000, W9_NOCTIS = 9005169, W9_DESECRATE = 9005206,
    W9_SMITE = 9005178, W9_GRASP = 9005242, W9_POMMEL = 9005106, W9_HEAL = 9005177;
constexpr uint32 W9_NOCTIS_RANKS[] = {9005169, 9005170, 9005171, 9005172, 9005173};

bool TwoHanded(Unit* unit)
{
    Player* player = unit ? unit->ToPlayer() : nullptr;
    Item* weapon = player ? player->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_MAINHAND) : nullptr;
    return weapon && weapon->GetTemplate()->InventoryType == INVTYPE_2HWEAPON;
}

// WHSKILL10A: remaining upstream behaviour (jealous-sound/azerothcore-wotlk-coa 69338f73) for batches 4 and 5.
constexpr uint32 W10_BRANDTALENT = 9005247, W10_ORDER1 = 9005249, W10_ORDER2 = 9005250, W10_PURITYTALENT = 9005236,
    W10_PURITY = 9005237, W10_WICKEDNESS = 9005285, W10_HUNTRAGE = 9005286, W10_PURITYFLAME = 9005287,
    W10_WICKEDFLAME = 9005288, W10_TORCHTALENT = 9005230, W10_TORCHHASTE = 9005231, W10_TORCH = 9005136,
    W10_HUNTTALENT = 9005239, W10_HATRED = 9005254, W10_BRIGHT = 9005235;

// Upstream CarryDamage: whatever is left of the previous application is added to the new one.
void CarryWitchDot(Unit* caster, Unit* target, uint32 id, uint64 amount)
{
    SpellInfo const* info = sSpellMgr->GetSpellInfo(id);
    if (!info || !info->Effects[EFFECT_0].Amplitude || !target->IsAlive())
        return;
    uint32 ticks = std::max<int32>(1, info->GetMaxDuration() / int32(info->Effects[EFFECT_0].Amplitude));
    if (AuraEffect* previous = target->GetAuraEffect(id, EFFECT_0, caster->GetGUID()))
        amount += uint64(std::max(0, previous->GetAmount())) *
            std::max(0, int32(previous->GetTotalTicks()) - int32(previous->GetTickNumber()));
    if (int32 tick = int32(amount / ticks))
        caster->CastCustomSpell(id, SPELLVALUE_BASE_POINT0, tick, target,
            TriggerCastFlags(TRIGGERED_FULL_MASK | TRIGGERED_NO_PERIODIC_RESET));
}

void WitchBrand(Unit* caster, Unit* target)
{
    if (caster && target && target->IsAlive())
        caster->CastSpell(target, W9_BRAND, TriggerCastFlags(TRIGGERED_FULL_MASK | TRIGGERED_NO_PERIODIC_RESET));
}

struct WitchBladeHealth : public DataMap::Base
{
    uint32 value[3] = {0, 0, 0};
    uint32 next = 0;
};

class aura_reborn_whsk10a_brand : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk10a_brand);
    void Proc(AuraEffect const* /*effect*/, ProcEventInfo& event)
    {
        PreventDefaultAction();
        WitchBrand(GetTarget(), event.GetActionTarget());
    }
    void Register() override
    {
        OnEffectProc += AuraEffectProcFn(aura_reborn_whsk10a_brand::Proc, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};

class aura_reborn_whsk10a_purity : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk10a_purity);
    void Proc(AuraEffect const* /*effect*/, ProcEventInfo& event)
    {
        PreventDefaultAction();
        Unit* target = event.GetActionTarget();
        DamageInfo* damage = event.GetDamageInfo();
        if (target && target->IsAlive() && damage)
            GetTarget()->CastSpell(target, damage->GetAttackType() == OFF_ATTACK ? W10_WICKEDNESS : W10_PURITY,
                TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        OnEffectProc += AuraEffectProcFn(aura_reborn_whsk10a_purity::Proc, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};

// Purity and Wickedness raise the hunter's damage by school, not by spell mask.
class reborn_whsk10a_marks : public UnitScript
{
public:
    reborn_whsk10a_marks() : UnitScript("reborn_whsk10a_marks") { }
    static float Share(Unit* target, Unit* attacker, uint32 schools)
    {
        if (!target || !attacker || !IsHunter(attacker))
            return 0.0f;
        float share = 0.0f;
        for (uint32 id : {W10_PURITY, W10_WICKEDNESS})
            if (AuraEffect const* mark = target->GetAuraEffect(id, EFFECT_0, attacker->GetGUID()))
                if (uint32(mark->GetMiscValue()) & schools)
                    share += mark->GetAmount() / 100.0f;
        return share;
    }
    void ModifyMeleeDamage(Unit* target, Unit* attacker, uint32& damage) override
    {
        damage += uint32(damage * Share(target, attacker, SPELL_SCHOOL_MASK_NORMAL));
    }
    void ModifySpellDamageTaken(Unit* target, Unit* attacker, int32& damage, SpellInfo const* info) override
    {
        if (info && damage > 0)
            damage += int32(damage * Share(target, attacker, info->GetSchoolMask()));
    }
    void ModifyPeriodicDamageAurasTick(Unit* target, Unit* attacker, uint32& damage, SpellInfo const* info) override
    {
        if (info)
            damage += uint32(damage * Share(target, attacker, info->GetSchoolMask()));
    }
};

// Torch the Wicked: a new stack does not refresh the buff (upstream TorchStacks).
class aura_reborn_whsk10a_torchstacks : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk10a_torchstacks);
    void Proc(AuraEffect const* /*effect*/, ProcEventInfo& /*event*/)
    {
        PreventDefaultAction();
        Unit* caster = GetTarget();
        if (Aura* buff = caster->GetAura(W10_TORCHHASTE))
        {
            if (buff->GetStackAmount() < buff->GetSpellInfo()->StackAmount)
                buff->SetStackAmount(buff->GetStackAmount() + 1);
        }
        else
            caster->CastSpell(caster, W10_TORCHHASTE, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        OnEffectProc += AuraEffectProcFn(aura_reborn_whsk10a_torchstacks::Proc, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};

class aura_reborn_whsk10a_riposte : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk10a_riposte);
    void Proc(AuraEffect const* /*effect*/, ProcEventInfo& /*event*/)
    {
        PreventDefaultAction();
        Unit* owner = GetTarget();
        if (int32 heal = int32((owner->GetMaxHealth() - owner->GetHealth()) / 20))
            owner->CastCustomSpell(W9_HEAL, SPELLVALUE_BASE_POINT0, heal, owner, TRIGGERED_FULL_MASK);
        owner->ModifyPower(POWER_RAGE, int32((owner->GetMaxPower(POWER_RAGE) - owner->GetPower(POWER_RAGE)) / 20));
    }
    void Register() override
    {
        OnEffectProc += AuraEffectProcFn(aura_reborn_whsk10a_riposte::Proc, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};

// Hatred & Vitriol: a critical Stake refunds half of what it cost.
class aura_reborn_whsk10a_hatred : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk10a_hatred);
    void Proc(AuraEffect const* /*effect*/, ProcEventInfo& event)
    {
        PreventDefaultAction();
        Spell const* spell = event.GetProcSpell();
        SpellInfo const* info = event.GetSpellInfo();
        if (spell && info && spell->GetPowerCost() > 0)
            GetTarget()->ModifyPower(Powers(info->PowerType), spell->GetPowerCost() / 2);
    }
    void Register() override
    {
        OnEffectProc += AuraEffectProcFn(aura_reborn_whsk10a_hatred::Proc, EFFECT_2, SPELL_AURA_DUMMY);
    }
};

class spell_reborn_whsk10a_grasp : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk10a_grasp);
    void Scale(SpellEffIndex /*effIndex*/)
    {
        SetEffectValue(GetEffectValue() + WitchAttackPower(GetCaster(), 0.1f) + WitchShadowPower(GetCaster(), 0.15f));
    }
    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_reborn_whsk10a_grasp::Scale, EFFECT_0, SPELL_EFFECT_HEALTH_LEECH);
    }
};

// Torchlight detonates Purity / Wickedness.
class spell_reborn_whsk10a_torch : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk10a_torch);
    void Hit()
    {
        Unit* caster = GetCaster();
        Unit* target = GetHitUnit();
        if (!target || !IsHunter(caster) || GetHitDamage() <= 0 || !caster->HasAura(W10_PURITYTALENT))
            return;
        if (!target->HasAura(W10_PURITY, caster->GetGUID()) && !target->HasAura(W10_WICKEDNESS, caster->GetGUID()))
            return;
        uint32 child = roll_chance_i(50) ? W10_PURITYFLAME : W10_WICKEDFLAME;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(child);
        if (!info)
            return;
        int32 value = info->Effects[EFFECT_0].CalcValue() + WitchShadowPower(caster, 0.25f) +
            WitchAttackPower(caster, 0.45f);
        caster->CastCustomSpell(child, SPELLVALUE_BASE_POINT0, value, target, TRIGGERED_FULL_MASK);
        target->RemoveAurasDueToSpell(W10_PURITY, caster->GetGUID());
        target->RemoveAurasDueToSpell(W10_WICKEDNESS, caster->GetGUID());
    }
    void Register() override
    {
        OnHit += SpellHitFn(spell_reborn_whsk10a_torch::Hit);
    }
};

// Pyro Tonic resets Torchlight (Torch the Wicked); Hunt returns Rage (The Hunt Continues).
class spell_reborn_whsk10a_pyro : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk10a_pyro);
    void Reset()
    {
        if (Player* player = GetCaster()->ToPlayer())
            if (player->HasAura(W10_TORCHTALENT))
                player->RemoveSpellCooldown(W10_TORCH, true);
    }
    void Register() override
    {
        AfterCast += SpellCastFn(spell_reborn_whsk10a_pyro::Reset);
    }
};

class spell_reborn_whsk10a_hunt : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk10a_hunt);
    void Rage()
    {
        if (GetCaster()->HasAura(W10_HUNTTALENT))
            GetCaster()->CastSpell(GetCaster(), W10_HUNTRAGE, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        AfterCast += SpellCastFn(spell_reborn_whsk10a_hunt::Rage);
    }
};

// Lightbringer: the discount has a 25% chance to survive Purifier's Edge.
class spell_reborn_whsk10a_bright : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk10a_bright);
    bool _had = false;
    void Look() { _had = GetCaster()->HasAura(W10_BRIGHT); }
    void Spend()
    {
        if (_had && !roll_chance_i(25))
            GetCaster()->RemoveAurasDueToSpell(W10_BRIGHT);
    }
    void Register() override
    {
        BeforeCast += SpellCastFn(spell_reborn_whsk10a_bright::Look);
        AfterCast += SpellCastFn(spell_reborn_whsk10a_bright::Spend);
    }
};

class spell_reborn_whsk9a_abilities : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk9a_abilities);
    bool Is(uint32 first) { return sSpellMgr->GetFirstSpellInChain(GetSpellInfo()->Id) == first; }
    void Before()
    {
        Unit* caster = GetCaster();
        Unit* target = GetHitUnit();
        if (!target || GetHitDamage() <= 0 || !IsHunter(caster))
            return;
        float mod = 1.0f;
        bool branded = target->HasAura(W9_BRAND, caster->GetGUID());
        if (Is(W9_DAWN) && caster->HasAura(W9_BULWARK))
            if (Aura* smash = target->GetAura(W9_SMASH, caster->GetGUID()))
                mod += 0.1f * smash->GetStackAmount();
        if (branded && (Is(W9_NOCTIS) || Is(W9_GRASP)) && caster->HasAura(W9_WIDE))
            mod += 0.2f;
        if (branded && Is(W9_NOCTIS) && caster->HasAura(W9_NIGHTKING))
        {
            mod *= 1.5f;
            target->RemoveAurasDueToSpell(W9_BRAND, caster->GetGUID());
        }
        if (mod != 1.0f)
            SetHitDamage(int32(GetHitDamage() * mod));
    }
    void After()
    {
        Unit* caster = GetCaster();
        Unit* target = GetHitUnit();
        if (!target || !IsHunter(caster))
            return;
        if (Is(W9_DESECRATE) && caster->HasAura(W9_JUGGER) && target->HasAura(W9_BRAND, caster->GetGUID()))
            caster->CastCustomSpell(W9_HEAL, SPELLVALUE_BASE_POINT0, int32(caster->CountPctFromMaxHealth(1)), caster,
                TRIGGERED_FULL_MASK);
        if (GetHitDamage() <= 0)
            return;
        // Shadow Order: Witchblight applies Shadow Brand.
        if (Is(9005199) && (caster->HasAura(W10_ORDER1) || caster->HasAura(W10_ORDER2)))
            WitchBrand(caster, target);
        if (Is(W9_POMMEL) && caster->HasAura(W9_STORM) && TwoHanded(caster) && roll_chance_i(20))
            caster->CastSpell(caster, W9_STORMHIT, TRIGGERED_FULL_MASK);
        if (!Is(W9_DAWN))
            return;
        uint32 damage = uint32(GetHitDamage());
        if (SpellInfo const* dot = caster->HasAura(W9_DESTROYER) ? sSpellMgr->GetSpellInfo(W9_DOTDESTROY) : nullptr)
        {
            WitchBrand(caster, target);
            if (dot->Effects[EFFECT_0].Amplitude)
                CarryWitchDot(caster, target, W9_DOTDESTROY, uint64(damage) * 20 / 100 *
                    std::max<int32>(1, dot->GetMaxDuration() / int32(dot->Effects[EFFECT_0].Amplitude)));
        }
        if (caster->HasAura(W9_INTERRO))
            CarryWitchDot(caster, target, W9_DOTINTERRO, damage);
        if (caster->HasAura(W9_UNDYING) && !caster->HealthAbovePct(75))
            caster->CastSpell(caster, W9_UNDYBUFF, TRIGGERED_FULL_MASK);
        if (caster->HasAura(W9_BLADE))
        {
            WitchBladeHealth* health = caster->CustomData.GetDefault<WitchBladeHealth>("RebornWHBlade");
            if (!caster->HasAura(W9_BLADEBUFF))
                *health = WitchBladeHealth();
            health->value[health->next++ % 3] = damage * 15 / 100;
            caster->CastCustomSpell(W9_BLADEBUFF, SPELLVALUE_BASE_POINT0,
                int32(health->value[0] + health->value[1] + health->value[2]), caster, TRIGGERED_FULL_MASK);
        }
    }
    void Done()
    {
        Unit* caster = GetCaster();
        if (!IsHunter(caster))
            return;
        if (Is(W9_NOCTIS))
            caster->RemoveAurasDueToSpell(W9_UNDYBUFF);
        if (Is(W9_DESECRATE))
        {
            if (caster->HasAura(W9_WICKED) && roll_chance_i(15))
                for (uint32 id : W9_NOCTIS_RANKS)
                    caster->ToPlayer()->RemoveSpellCooldown(id, true);
            if (caster->HasAura(W9_JUGGER))
                caster->CastCustomSpell(W9_HEAL, SPELLVALUE_BASE_POINT0, 10 + WitchAttackPower(caster, 0.1f) +
                    WitchShadowPower(caster, 0.2f), caster, TRIGGERED_FULL_MASK);
            if (!GetSpell()->IsTriggered() && caster->HasAura(W9_STORM) && TwoHanded(caster))
                caster->CastSpell(caster, W9_STORMHIT, TRIGGERED_FULL_MASK);
            if (caster->HasAura(W9_SEAL))
            {
                caster->CastSpell(caster, W9_SEALHEAL, TRIGGERED_FULL_MASK);
                caster->RemoveAurasDueToSpell(W9_SEAL);
            }
        }
        if (Is(W9_SMITE) && !GetSpell()->IsTriggered() && caster->HasAura(W9_SINNED))
        {
            Unit* target = GetExplTargetUnit();
            if (target && target->IsAlive() && roll_chance_i(caster->HasAura(FlamesBuff) ? 35 : 25))
                caster->CastSpell(target, GetSpellInfo()->Id, TRIGGERED_FULL_MASK);
        }
    }
    void Register() override
    {
        OnHit += SpellHitFn(spell_reborn_whsk9a_abilities::Before);
        AfterHit += SpellHitFn(spell_reborn_whsk9a_abilities::After);
        AfterCast += SpellCastFn(spell_reborn_whsk9a_abilities::Done);
    }
};

class spell_reborn_whsk9a_storm : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk9a_storm);
    uint32 _dealt = 0;
    void Damage(SpellEffIndex /*effIndex*/)
    {
        SetHitDamage(GetHitDamage() + WitchShadowPower(GetCaster(), 0.24f) + WitchAttackPower(GetCaster(), 0.08f));
    }
    void Count()
    {
        if (GetHitDamage() > 0)
            _dealt += GetHitDamage();
    }
    void Heal()
    {
        if (uint32 heal = std::min<uint32>(_dealt, GetCaster()->CountPctFromMaxHealth(25)))
            GetCaster()->CastCustomSpell(W9_HEAL, SPELLVALUE_BASE_POINT0, int32(heal), GetCaster(), TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_reborn_whsk9a_storm::Damage, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
        AfterHit += SpellHitFn(spell_reborn_whsk9a_storm::Count);
        AfterCast += SpellCastFn(spell_reborn_whsk9a_storm::Heal);
    }
};

class spell_reborn_whsk9a_seal : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk9a_seal);
    void Oath() { GetCaster()->CastSpell(GetCaster(), W9_OATH, TRIGGERED_FULL_MASK); }
    void Register() override
    {
        AfterCast += SpellCastFn(spell_reborn_whsk9a_seal::Oath);
    }
};

class aura_reborn_whsk9a_seal_dot : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk9a_seal_dot);
    void Amount(AuraEffect const* /*effect*/, int32& amount, bool& /*recalculate*/)
    {
        if (Unit* caster = GetCaster())
            amount += WitchShadowPower(caster, 0.192f) + WitchAttackPower(caster, 0.146f);
    }
    void Register() override
    {
        DoEffectCalcAmount += AuraEffectCalcAmountFn(aura_reborn_whsk9a_seal_dot::Amount, EFFECT_0, SPELL_AURA_PERIODIC_DAMAGE);
    }
};

// Gaze: only the caster's copy carries the absorb and the health watch.
class aura_reborn_whsk9a_gaze : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk9a_gaze);
    void Amount(AuraEffect const* /*effect*/, int32& amount, bool& /*recalculate*/)
    {
        if (Unit* caster = GetCaster())
            amount += int32(caster->GetStat(STAT_STAMINA) * 7.0f) + WitchAttackPower(caster, 0.41f);
    }
    void Watch(AuraEffect const* /*effect*/)
    {
        if (GetTarget() == GetCaster() && GetTarget()->HealthBelowPct(20))
            Remove();
    }
    void Register() override
    {
        DoEffectCalcAmount += AuraEffectCalcAmountFn(aura_reborn_whsk9a_gaze::Amount, EFFECT_2, SPELL_AURA_SCHOOL_ABSORB);
        OnEffectPeriodic += AuraEffectPeriodicFn(aura_reborn_whsk9a_gaze::Watch, EFFECT_1, SPELL_AURA_PERIODIC_DUMMY);
    }
};

class aura_reborn_whsk9a_power : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk9a_power);
    void Amount(AuraEffect const* /*effect*/, int32& amount, bool& /*recalculate*/)
    {
        if (Unit* owner = GetUnitOwner())
            amount = int32(owner->GetStat(STAT_AGILITY));
    }
    void Refresh(AuraEffect const* /*effect*/)
    {
        if (AuraEffect* stamina = GetAura()->GetEffect(EFFECT_0))
            stamina->RecalculateAmount();
    }
    void Register() override
    {
        DoEffectCalcAmount += AuraEffectCalcAmountFn(aura_reborn_whsk9a_power::Amount, EFFECT_0, SPELL_AURA_MOD_STAT);
        OnEffectPeriodic += AuraEffectPeriodicFn(aura_reborn_whsk9a_power::Refresh, EFFECT_1, SPELL_AURA_PERIODIC_DUMMY);
    }
};

class aura_reborn_whsk9a_cheat : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk9a_cheat);
    void Amount(AuraEffect const* /*effect*/, int32& amount, bool& /*recalculate*/) { amount = -1; }
    void Absorb(AuraEffect* /*effect*/, DamageInfo& damage, uint32& absorb)
    {
        Player* player = GetTarget()->ToPlayer();
        if (!player || damage.GetDamage() < player->GetHealth() || player->HasSpellCooldown(GetId()))
        {
            absorb = 0;
            return;
        }
        player->AddSpellCooldown(GetId(), 0, 120000);
        absorb = damage.GetDamage();
        player->CastSpell(player, W9_CHEATBUFF, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        DoEffectCalcAmount += AuraEffectCalcAmountFn(aura_reborn_whsk9a_cheat::Amount, EFFECT_0, SPELL_AURA_SCHOOL_ABSORB);
        OnEffectAbsorb += AuraEffectAbsorbFn(aura_reborn_whsk9a_cheat::Absorb, EFFECT_0);
    }
};

class aura_reborn_whsk9a_dawnknight : public AuraScript
{
    PrepareAuraScript(aura_reborn_whsk9a_dawnknight);
    bool Check(ProcEventInfo& event)
    {
        if (event.GetActor() == GetTarget())
            return event.GetDamageInfo() && event.GetDamageInfo()->GetDamage();
        return event.GetHitMask() & (PROC_HIT_DODGE | PROC_HIT_PARRY);
    }
    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_reborn_whsk9a_dawnknight::Check);
    }
};

struct npc_reborn_whsk9a_idol : public ScriptedAI
{
    npc_reborn_whsk9a_idol(Creature* creature) : ScriptedAI(creature) { }
    void Reset() override { me->SetReactState(REACT_PASSIVE); }
    void AttackStart(Unit* /*who*/) override { }
    void UpdateAI(uint32 diff) override
    {
        // The idol is a placed totem: drop the guardian follow order and keep it rooted.
        if (!me->HasUnitState(UNIT_STATE_ROOT))
        {
            me->GetMotionMaster()->Clear(false);
            me->GetMotionMaster()->MoveIdle();
            me->StopMoving();
            me->SetControlled(true, UNIT_STATE_ROOT);
        }
        if (_timer > diff)
        {
            _timer -= diff;
            return;
        }
        _timer = 2500;
        // Upstream pulse: strip charm, fear and sleep from the owner's party around the idol.
        SpellInfo const* pulse = sSpellMgr->GetSpellInfo(W9_DISPEL);
        Unit* owner = me->GetOwner();
        if (!pulse || !owner)
            return;
        std::list<Unit*> allies;
        Acore::AnyFriendlyUnitInObjectRangeCheck check(me, me, pulse->Effects[EFFECT_0].CalcRadius(owner));
        Acore::UnitListSearcher<Acore::AnyFriendlyUnitInObjectRangeCheck> search(me, allies, check);
        Cell::VisitObjects(me, search, pulse->Effects[EFFECT_0].CalcRadius(owner));
        for (Unit* ally : allies)
            if (ally == owner || owner->IsInPartyWith(ally))
                ally->RemoveAurasWithMechanic((1 << MECHANIC_CHARM) | (1 << MECHANIC_FEAR) | (1 << MECHANIC_SLEEP),
                    AURA_REMOVE_BY_ENEMY_SPELL);
    }
    uint32 _timer = 500;
};

class spell_reborn_whsk5a_lantern : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk5a_lantern);
    bool Validate(SpellInfo const* /*info*/) override
    {
        return ValidateSpellInfo({32747, FlamesBuff});
    }
    void Damage(SpellEffIndex /*effIndex*/)
    {
        SetHitDamage(GetHitDamage() + WitchAttackPower(GetCaster(), 0.15f));
    }
    void Interrupt()
    {
        Unit* target = GetHitUnit();
        if (target && target->IsAlive() && !target->IsControlledByPlayer())
            GetCaster()->CastSpell(target, 32747, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_reborn_whsk5a_lantern::Damage, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
        AfterHit += SpellHitFn(spell_reborn_whsk5a_lantern::Interrupt);
    }
};

// Dusk Blade and Noctis Blade heal for part of what really came off the target's health.
class spell_reborn_whsk5a_blade : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk5a_blade);
    bool Validate(SpellInfo const* /*info*/) override
    {
        return ValidateSpellInfo({9005176, 9005177, 9005168});
    }
    bool IsNoctis()
    {
        uint32 id = GetSpellInfo()->Id;
        return id >= 9005169 && id <= 9005173;
    }
    void OffHand(SpellEffIndex effIndex)
    {
        if (!IsNoctis() && GetSpellInfo()->Id != 9005168 && !GetCaster()->haveOffhandWeapon())
            PreventHitDefaultEffect(effIndex);
    }
    void Before()
    {
        Unit* target = GetHitUnit();
        if (!target || GetHitDamage() <= 0)
            return;
        Unit* caster = GetCaster();
        int32 bonus = IsNoctis()
            ? (caster->IsPlayer() ? int32(caster->GetUInt32Value(PLAYER_FIELD_COMBAT_RATING_1 + CR_PARRY)) : 0)
            : WitchShadowPower(caster, 0.15f);
        SetHitDamage(GetHitDamage() + bonus);
        _health = target->GetHealth();
    }
    void Heal()
    {
        Unit* target = GetHitUnit();
        Unit* caster = GetCaster();
        if (!target || !_health || target->GetHealth() >= _health)
            return;
        int32 heal = int32((_health - target->GetHealth()) * (IsNoctis() ? 1.0f : 0.25f));
        _health = 0;
        if (heal > 0)
            caster->CastCustomSpell(IsNoctis() ? 9005177 : 9005176, SPELLVALUE_BASE_POINT0, heal, caster,
                TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        if (m_scriptSpellId >= 9005161 && m_scriptSpellId <= 9005167)
            OnEffectLaunchTarget += SpellEffectFn(spell_reborn_whsk5a_blade::OffHand, EFFECT_1,
                SPELL_EFFECT_TRIGGER_SPELL_WITH_VALUE);
        OnHit += SpellHitFn(spell_reborn_whsk5a_blade::Before);
        AfterHit += SpellHitFn(spell_reborn_whsk5a_blade::Heal);
    }
    uint32 _health = 0;
};

class spell_reborn_whsk5a_grip : public SpellScript
{
    PrepareSpellScript(spell_reborn_whsk5a_grip);
    void Damage(SpellEffIndex /*effIndex*/)
    {
        SetHitDamage(GetHitDamage() + WitchAttackPower(GetCaster(), 0.15f) + WitchShadowPower(GetCaster(), 0.55f));
    }
    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_reborn_whsk5a_grip::Damage, EFFECT_1, SPELL_EFFECT_SCHOOL_DAMAGE);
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
    RegisterSpellScript(aura_reborn_whsk4a_torch);
    RegisterSpellScript(spell_reborn_whsk4a_damnation);
    RegisterSpellScript(spell_reborn_whsk4a_heartseeking);
    RegisterSpellScript(spell_reborn_whsk5a_lantern);
    RegisterSpellScript(spell_reborn_whsk5a_blade);
    RegisterSpellScript(spell_reborn_whsk5a_grip);
    RegisterSpellScript(aura_reborn_whsk6a_march);
    RegisterSpellScript(spell_reborn_whsk7a_witchblight);
    RegisterSpellScript(aura_reborn_whsk8a_shield);
    RegisterSpellScript(spell_reborn_whsk9a_abilities);
    RegisterSpellScript(spell_reborn_whsk9a_storm);
    RegisterSpellScript(spell_reborn_whsk9a_seal);
    RegisterSpellScript(aura_reborn_whsk9a_seal_dot);
    RegisterSpellScript(aura_reborn_whsk9a_gaze);
    RegisterSpellScript(aura_reborn_whsk9a_power);
    RegisterSpellScript(aura_reborn_whsk9a_cheat);
    RegisterSpellScript(aura_reborn_whsk9a_dawnknight);
    RegisterCreatureAI(npc_reborn_whsk9a_idol);
    RegisterSpellScript(aura_reborn_whsk10a_brand);
    RegisterSpellScript(aura_reborn_whsk10a_purity);
    RegisterSpellScript(aura_reborn_whsk10a_torchstacks);
    RegisterSpellScript(aura_reborn_whsk10a_riposte);
    RegisterSpellScript(aura_reborn_whsk10a_hatred);
    RegisterSpellScript(spell_reborn_whsk10a_grasp);
    RegisterSpellScript(spell_reborn_whsk10a_torch);
    RegisterSpellScript(spell_reborn_whsk10a_pyro);
    RegisterSpellScript(spell_reborn_whsk10a_hunt);
    RegisterSpellScript(spell_reborn_whsk10a_bright);
    new reborn_whsk10a_marks();
}
