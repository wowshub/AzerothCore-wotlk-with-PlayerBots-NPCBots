// WHSTART1A: bounded rank1 port. Native weapon damage, trigger64 and rage costs remain native.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellInfo.h"
#include <algorithm>

namespace
{
bool IsWitchHunter(Unit* caster)
{
    Player* player = caster ? caster->ToPlayer() : nullptr;
    return player && player->getClass() == CLASS_WITCH_HUNTER;
}

class spell_reborn_whstart1a_dawn_blade final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whstart1a_dawn_blade);
    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({9005000, 9005001, 9005002});
    }
    SpellCastResult Check()
    {
        if (!IsWitchHunter(GetCaster()))
            return SPELL_FAILED_BAD_TARGETS;
        return GetCaster()->GetLevel() >= GetSpellInfo()->SpellLevel ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
    }
    void Amount(SpellEffIndex)
    {
        Unit* caster = GetCaster();
        if (!IsWitchHunter(caster))
            return;
        // Community Completion/Coefficients at d2fb2c79: only extra school-damage effect.
        // SQL sets native direct/AP coefficients0 so this 15% contribution is not doubled.
        // Normalized weapon damage is a separate native effect and is left intact.
        float ap = std::max(0.0f, caster->GetTotalAttackPowerValue(BASE_ATTACK));
        float sp = float(std::max(0, caster->SpellBaseDamageBonusDone(SPELL_SCHOOL_MASK_FIRE)));
        SetEffectValue(int32(float(GetEffectValue()) + 0.15f * ap + 0.15f * sp));
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whstart1a_dawn_blade::Check);
        OnEffectLaunchTarget += SpellEffectFn(spell_reborn_whstart1a_dawn_blade::Amount, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
    }
};

class spell_reborn_whstart1a_darkslayer final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whstart1a_darkslayer);
    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({9005000, 9005001, 9005002});
    }
    SpellCastResult Check()
    {
        if (!IsWitchHunter(GetCaster()))
            return SPELL_FAILED_BAD_TARGETS;
        return GetCaster()->GetLevel() >= GetSpellInfo()->SpellLevel ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whstart1a_darkslayer::Check);
        // No extra cast/energize hook: native effect64 triggers9005002 exactly once.
    }
};
}

void AddRebornWitchHunterStartingScripts()
{
    RegisterSpellScript(spell_reborn_whstart1a_dawn_blade);
    RegisterSpellScript(spell_reborn_whstart1a_darkslayer);
}
