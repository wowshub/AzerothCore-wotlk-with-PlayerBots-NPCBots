// WHUTIL1A: three bounded rank1 abilities; no inventory or talent-state mutation.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
#include <algorithm>

namespace
{
struct UtilityAbility { uint32 spell; uint8 minimum; };
constexpr UtilityAbility Abilities[] = {{9005020, 6}, {9005021, 4}, {9005022, 6}};

void GrantUtilityAbilities(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER)
        return;
    for (UtilityAbility const& ability : Abilities)
    {
        if (player->GetLevel() < ability.minimum || player->HasSpell(ability.spell))
            continue;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(ability.spell);
        if (!info || info->SpellLevel != ability.minimum ||
            (info->IsRanked() && (info->GetRank() != 1 || info->GetFirstRankSpell()->Id != ability.spell)))
        {
            LOG_ERROR("module", "WHUTIL1A: missing/mismatched spell contract {}, grant skipped", ability.spell);
            continue;
        }
        player->learnSpell(ability.spell);
    }
}

SpellCastResult CheckUtilityCaster(Unit* caster, SpellInfo const* info)
{
    Player* player = caster ? caster->ToPlayer() : nullptr;
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || !info)
        return SPELL_FAILED_BAD_TARGETS;
    return player->GetLevel() >= info->SpellLevel ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
}

class RebornWitchHunterUtility final : public PlayerScript
{
public:
    RebornWitchHunterUtility() : PlayerScript("RebornWitchHunterUtility",
        {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }
    void OnPlayerLogin(Player* player) override { GrantUtilityAbilities(player); }
    void OnPlayerLevelChanged(Player* player, uint8 /*oldLevel*/) override { GrantUtilityAbilities(player); }
};

class spell_reborn_whutil1a_tonic final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whutil1a_tonic);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({9005020}); }
    SpellCastResult Check() { return CheckUtilityCaster(GetCaster(), GetSpellInfo()); }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whutil1a_tonic::Check);
        // Native Aura72 reduces all schools' Mana and Rage costs by40% for10s.
        // Keep the source cooldown120s; do not simulate resource gains or free spells.
    }
};

class spell_reborn_whutil1a_edict final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whutil1a_edict);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({9005021}); }
    SpellCastResult Check() { return CheckUtilityCaster(GetCaster(), GetSpellInfo()); }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whutil1a_edict::Check);
        // Native friendly target, Aura29 Agility3 and duration30min. No passive auto-buff.
    }
};

class spell_reborn_whutil1a_bola final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whutil1a_bola);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({9005022}); }
    SpellCastResult Check() { return CheckUtilityCaster(GetCaster(), GetSpellInfo()); }
    void Amount(SpellEffIndex)
    {
        Unit* caster = GetCaster();
        if (CheckUtilityCaster(caster, GetSpellInfo()) != SPELL_CAST_OK)
            return;
        // Latest community WitchCoefficients: effect1 += .30 * BASE_ATTACK AP (not ranged AP).
        // The native effect's .4/level growth is already inside GetEffectValue().
        float ap = std::max(0.0f, caster->GetTotalAttackPowerValue(BASE_ATTACK));
        SetEffectValue(int32(float(GetEffectValue()) + 0.30f * ap));
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whutil1a_bola::Check);
        OnEffectLaunchTarget += SpellEffectFn(spell_reborn_whutil1a_bola::Amount, EFFECT_1, SPELL_EFFECT_SCHOOL_DAMAGE);
        // Aura33 slow remains on the real enemy; source zero-value Aura271 is retained unchanged.
    }
};
}
void AddRebornWitchHunterUtilityScripts()
{
    new RebornWitchHunterUtility();
    RegisterSpellScript(spell_reborn_whutil1a_tonic);
    RegisterSpellScript(spell_reborn_whutil1a_edict);
    RegisterSpellScript(spell_reborn_whutil1a_bola);
}
