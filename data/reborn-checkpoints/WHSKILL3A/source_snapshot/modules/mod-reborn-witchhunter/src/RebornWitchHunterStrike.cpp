// WHSTRIKE1A: native chain/cone damage; no retained target pointers or manual timers.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
namespace
{
constexpr uint32 Smite = 9005033, Repulse = 9005034, Smite2 = 9005035, Repulse2 = 9005036;
// WHALL4A: bounded source-backed Repulse ranks; zero means this is not a Repulse.
uint8 RepulseLevel(uint32 id)
{
    switch (id)
    {
        case Repulse: return 31;
        case Repulse2: return 38;
        case 9005064: return 44;
        case 9005065: return 50;
        case 9005066: return 56;
        default: return 0;
    }
}
struct StrikeAbility { uint32 id; uint8 level; };
constexpr StrikeAbility Strikes[] = {{Smite,17},{Repulse,31}};
bool StrikeContract(SpellInfo const* info)
{
    if (!info || info->SpellFamilyName != 21)
        return false;
    if ((info->Id == Smite || info->Id == Smite2))
        return info->SpellLevel == (info->Id == Smite ? 17u : 22u) && info->DmgClass == SPELL_DAMAGE_CLASS_MELEE &&
            info->Effects[EFFECT_0].Effect == SPELL_EFFECT_NORMALIZED_WEAPON_DMG &&
            info->Effects[EFFECT_0].ChainTarget == 6 && info->EquippedItemClass == ITEM_CLASS_WEAPON &&
            info->EquippedItemSubClassMask == 41105 && info->GetSchoolMask() == SPELL_SCHOOL_MASK_HOLY;
    return RepulseLevel(info->Id) != 0 && info->SpellLevel == RepulseLevel(info->Id) &&
        info->Effects[EFFECT_0].Effect == SPELL_EFFECT_SCHOOL_DAMAGE &&
        info->Effects[EFFECT_0].TargetA.GetTarget() == TARGET_UNIT_CONE_ENEMY_24 &&
        info->Effects[EFFECT_1].Effect == SPELL_EFFECT_DUMMY && info->GetSchoolMask() == SPELL_SCHOOL_MASK_SHADOW;
}
void GrantStrikes(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER)
        return;
    for (auto const& ability : Strikes)
    {
        if (player->GetLevel() < ability.level || player->HasSpell(ability.id))
            continue;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(ability.id);
        if (!StrikeContract(info))
        {
            LOG_ERROR("module", "WHSTRIKE1A: missing/mismatched strike {}, grant skipped", ability.id);
            continue;
        }
        player->learnSpell(ability.id);
    }
}
SpellCastResult CheckStrike(Unit* unit, SpellInfo const* info)
{
    Player* player = unit ? unit->ToPlayer() : nullptr;
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || !StrikeContract(info))
        return SPELL_FAILED_BAD_TARGETS;
    return player->GetLevel() >= info->SpellLevel ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
}
void RepulseHit(Player* player, Unit* target, int32 resolvedDamage)
{
    // AfterHit exposes this core's post-mitigation/absorb damageInfo.damage.
    // Noctis leech's exact DealDamage return-value observer is deliberately not emulated here.
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || player->GetLevel() < 31 ||
        !target || target == player || !target->IsAlive() || resolvedDamage <= 0)
        return;
    target->KnockbackFrom(player->GetPositionX(), player->GetPositionY(), 10.0f, 5.0f);
}
class RebornWitchHunterStrike final : public PlayerScript
{
public:
    RebornWitchHunterStrike() : PlayerScript("RebornWitchHunterStrike", {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }
    void OnPlayerLogin(Player* player) override { GrantStrikes(player); }
    void OnPlayerLevelChanged(Player* player, uint8) override { GrantStrikes(player); }
};
class spell_reborn_whstrike1a final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whstrike1a);
    bool Validate(SpellInfo const* info) override { return StrikeContract(info); }
    SpellCastResult Check() { return CheckStrike(GetCaster(), GetSpellInfo()); }
    void Hit()
    {
        if (RepulseLevel(GetSpellInfo()->Id) != 0)
            RepulseHit(GetCaster() ? GetCaster()->ToPlayer() : nullptr, GetHitUnit(), GetHitDamage());
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whstrike1a::Check);
        AfterHit += SpellHitFn(spell_reborn_whstrike1a::Hit);
    }
};
}
void AddRebornWitchHunterStrikeScripts()
{
    new RebornWitchHunterStrike();
    RegisterSpellScript(spell_reborn_whstrike1a);
}
