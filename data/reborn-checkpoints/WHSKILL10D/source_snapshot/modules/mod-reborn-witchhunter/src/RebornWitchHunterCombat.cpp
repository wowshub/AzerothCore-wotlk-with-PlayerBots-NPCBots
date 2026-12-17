// WHCOMBAT1A: bounded prototype acquisition. Native aura lifecycle; no retained Unit pointers.
#include "ScriptMgr.h"
#include "Player.h"
#include "Spell.h"
#include "SpellScript.h"
#include "SpellAuraEffects.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
#include <algorithm>
#include <cmath>
#include <limits>

namespace
{
constexpr uint32 DarkTonic = 9005023, Witchbane = 9005024, WitchbaneHit = 9005025, Tormentor = 9005026;
struct CombatAbility { uint32 spell; uint8 minimum; };
constexpr CombatAbility Abilities[] = {{DarkTonic, 4}, {Witchbane, 11}, {Tormentor, 17}};

Player* CombatPlayer(Unit* unit)
{
    Player* player = unit ? unit->ToPlayer() : nullptr;
    return player && player->getClass() == CLASS_WITCH_HUNTER ? player : nullptr;
}

void GrantCombatAbilities(Player* player)
{
    if (!CombatPlayer(player))
        return;
    for (CombatAbility const& a : Abilities)
    {
        if (player->GetLevel() < a.minimum || player->HasSpell(a.spell))
            continue;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(a.spell);
        if (!info || info->SpellLevel != a.minimum ||
            (info->IsRanked() && (info->GetRank() != 1 || info->GetFirstRankSpell()->Id != a.spell)))
        {
            LOG_ERROR("module", "WHCOMBAT1A: spell contract {} mismatch; grant skipped", a.spell);
            continue;
        }
        player->learnSpell(a.spell);
    }
}

SpellCastResult CombatCaster(Unit* caster, uint32 id)
{
    Player* player = CombatPlayer(caster);
    if (!player)
        return SPELL_FAILED_BAD_TARGETS;
    if (id != DarkTonic && id != Witchbane && id != WitchbaneHit && id != Tormentor)
        return SPELL_FAILED_BAD_TARGETS;
    uint8 minimum = id == DarkTonic ? 4 : (id == Witchbane || id == WitchbaneHit ? 11 : 17);
    return player->GetLevel() >= minimum ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
}

int32 RangedAmount(Unit* caster, int32 base, float coefficient)
{
    Player* player = CombatPlayer(caster);
    if (!player)
        return base;
    float value = float(base) + coefficient * std::max(0.0f, player->GetTotalAttackPowerValue(RANGED_ATTACK));
    return int32(std::clamp(double(value), 0.0, double(std::numeric_limits<int32>::max())));
}

class RebornWitchHunterCombat : public PlayerScript
{
public:
    RebornWitchHunterCombat() : PlayerScript("RebornWitchHunterCombat", {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }
    void OnPlayerLogin(Player* player) override { GrantCombatAbilities(player); }
    void OnPlayerLevelChanged(Player* player, uint8) override { GrantCombatAbilities(player); }
};

class spell_reborn_whcombat1a_dark_tonic : public SpellScript
{
    PrepareSpellScript(spell_reborn_whcombat1a_dark_tonic);
    bool scaled = false;
    bool Validate(SpellInfo const* info) override
    {
        return info && info->Id == DarkTonic && info->Effects[EFFECT_0].Effect == SPELL_EFFECT_HEAL &&
            !info->Effects[EFFECT_0].BonusMultiplier && !sSpellMgr->GetSpellBonusData(DarkTonic) &&
            info->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_INCREASE_HEALTH_PERCENT);
    }
    SpellCastResult Check() { return CombatCaster(GetCaster(), DarkTonic); }
    void Heal(SpellEffIndex)
    {
        if (scaled || CombatCaster(GetCaster(), DarkTonic) != SPELL_CAST_OK)
            return;
        scaled = true;
        double bonus = 6.0 * GetCaster()->GetStat(STAT_STAMINA);
        if (!std::isfinite(bonus) || bonus < 0 || bonus > std::numeric_limits<int32>::max())
            return;
        int64 base = int64(GetSpellValue()->EffectBasePoints[EFFECT_0]) + int32(bonus);
        int64 maximum = int64(std::numeric_limits<int32>::max()) - GetSpellInfo()->Effects[EFFECT_0].DieSides;
        base = std::clamp<int64>(base, 0, maximum);
        GetSpell()->SetSpellValue(SPELLVALUE_BASE_POINT0, int32(base + 1));
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whcombat1a_dark_tonic::Check);
        OnEffectLaunch += SpellEffectFn(spell_reborn_whcombat1a_dark_tonic::Heal, EFFECT_0, SPELL_EFFECT_HEAL);
    }
};

class spell_reborn_whcombat1a_cast : public SpellScript
{
    PrepareSpellScript(spell_reborn_whcombat1a_cast);
    bool periodicScaled = false;
    bool Validate(SpellInfo const* info) override
    {
        return info && (info->Id == Witchbane || info->Id == Tormentor) &&
            ValidateSpellInfo({Witchbane, WitchbaneHit, Tormentor}) &&
            (info->Id != Witchbane || info->Effects[EFFECT_0].TriggerSpell == WitchbaneHit);
    }
    SpellCastResult Check() { return CombatCaster(GetCaster(), GetSpellInfo()->Id); }
    void PeriodicBase(SpellEffIndex)
    {
        if (periodicScaled || CombatCaster(GetCaster(), GetSpellInfo()->Id) != SPELL_CAST_OK)
            return;
        periodicScaled = true;
        // Local AuraScript CalcAmount runs AFTER SpellDamageBonusDone.
        // Inject once before native aura snapshots, flat/pct modifiers and stack calculation.
        int32 raw = GetSpellValue()->EffectBasePoints[EFFECT_0];
        raw = RangedAmount(GetCaster(), raw, GetSpellInfo()->Id == Witchbane ? 0.15f : 0.295f);
        int32 maximum = std::numeric_limits<int32>::max() - GetSpellInfo()->Effects[EFFECT_0].DieSides;
        GetSpell()->SetSpellValue(SPELLVALUE_BASE_POINT0, std::clamp(raw, 0, maximum) + 1);
    }
    void Direct(SpellEffIndex)
    {
        Player* player = CombatPlayer(GetCaster());
        if (!player || GetSpellInfo()->Id != Tormentor || CombatCaster(player, Tormentor) != SPELL_CAST_OK)
            return;
        float sp = float(std::max<int32>({0, player->SpellBaseDamageBonusDone(SPELL_SCHOOL_MASK_HOLY),
            player->SpellBaseDamageBonusDone(SPELL_SCHOOL_MASK_SHADOW)}));
        float value = float(GetEffectValue()) + 0.175f * sp;
        SetEffectValue(int32(std::clamp(double(value), 0.0, double(std::numeric_limits<int32>::max()))));
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whcombat1a_cast::Check);
        OnEffectLaunch += SpellEffectFn(spell_reborn_whcombat1a_cast::PeriodicBase, EFFECT_0, SPELL_EFFECT_APPLY_AURA);
        // The damage effect belongs only to Tormentor; Witchbane is a channel aura.
        if (m_scriptSpellId == Tormentor)
            OnEffectLaunchTarget += SpellEffectFn(spell_reborn_whcombat1a_cast::Direct, EFFECT_2, SPELL_EFFECT_SCHOOL_DAMAGE);
    }
};

class spell_reborn_whcombat1a_witchbane_hit : public SpellScript
{
    PrepareSpellScript(spell_reborn_whcombat1a_witchbane_hit);
    bool Validate(SpellInfo const* info) override
    {
        return info && info->Id == WitchbaneHit && info->Effects[EFFECT_0].Effect == SPELL_EFFECT_SCHOOL_DAMAGE && ValidateSpellInfo({Witchbane});
    }
    SpellCastResult Check()
    {
        SpellInfo const* parent = GetSpell()->GetTriggeredByAuraSpellInfo();
        if (!parent || parent->Id != Witchbane)
            return SPELL_FAILED_BAD_TARGETS;
        return CombatCaster(GetCaster(), WitchbaneHit);
    }
    void Register() override { OnCheckCast += SpellCheckCastFn(spell_reborn_whcombat1a_witchbane_hit::Check); }
};
}
void AddRebornWitchHunterCombatScripts()
{
    new RebornWitchHunterCombat();
    RegisterSpellScript(spell_reborn_whcombat1a_dark_tonic);
    RegisterSpellScript(spell_reborn_whcombat1a_cast);
    RegisterSpellScript(spell_reborn_whcombat1a_witchbane_hit);
}
