// WHSTOIC1A: native dodge/parry amounts, bounded temporary qualification ownership.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellAuraEffects.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
namespace
{
constexpr uint32 Stoicism = 9005045;
bool DefenseContract(SpellInfo const* info)
{
    return info && info->Id == Stoicism && info->SpellFamilyName == 21 && info->SpellLevel == 20 &&
        info->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_DODGE_PERCENT) &&
        info->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_PARRY_PERCENT);
}
SpellCastResult DefenseCheck(Unit* unit, SpellInfo const* info)
{
    Player* player = unit ? unit->ToPlayer() : nullptr;
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || !DefenseContract(info))
        return SPELL_FAILED_BAD_TARGETS;
    return player->GetLevel() >= 20 ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
}
void GrantDefense(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || player->GetLevel() < 20 || player->HasSpell(Stoicism))
        return;
    if (!DefenseContract(sSpellMgr->GetSpellInfo(Stoicism)))
    {
        LOG_ERROR("module", "WHSTOIC1A: Stoicism contract missing; grant skipped");
        return;
    }
    player->learnSpell(Stoicism);
}
struct ParryLease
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
class RebornWitchHunterDefense : public PlayerScript
{
public:
    RebornWitchHunterDefense() : PlayerScript("RebornWitchHunterDefense", {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }
    void OnPlayerLogin(Player* player) override { GrantDefense(player); }
    void OnPlayerLevelChanged(Player* player, uint8) override { GrantDefense(player); }
};
class spell_reborn_whstoic1a : public SpellScript
{
    PrepareSpellScript(spell_reborn_whstoic1a);
    bool Validate(SpellInfo const* info) override { return DefenseContract(info); }
    SpellCastResult Check() { return DefenseCheck(GetCaster(), GetSpellInfo()); }
    void Register() override { OnCheckCast += SpellCheckCastFn(spell_reborn_whstoic1a::Check); }
};
class aura_reborn_whstoic1a : public AuraScript
{
    PrepareAuraScript(aura_reborn_whstoic1a);
    ParryLease lease;
    bool Validate(SpellInfo const* info) override { return DefenseContract(info); }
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
        OnEffectApply += AuraEffectApplyFn(aura_reborn_whstoic1a::Before, EFFECT_1, SPELL_AURA_MOD_PARRY_PERCENT, AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK);
        AfterEffectRemove += AuraEffectRemoveFn(aura_reborn_whstoic1a::After, EFFECT_1, SPELL_AURA_MOD_PARRY_PERCENT, AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK);
    }
};
}
void AddRebornWitchHunterDefenseScripts()
{
    new RebornWitchHunterDefense();
    RegisterSpellAndAuraScriptPairWithArgs(spell_reborn_whstoic1a, aura_reborn_whstoic1a, "spell_reborn_whstoic1a");
}
