// WHUTILITY2A: native bounded buff contracts; no manual stat storage or retained Unit pointers.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
namespace
{
struct SupportAbility { uint32 id; uint8 level; };
constexpr SupportAbility Supports[] = {{9005043,12},{9005044,24}};

bool SupportContract(SpellInfo const* info)
{
    if (!info || info->SpellFamilyName != 21)
        return false;
    if (info->Id == 9005043)
        return info->SpellLevel == 12 && info->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_REPUTATION_GAIN);
    return info->Id == 9005044 && info->SpellLevel == 24 &&
        info->Effects[EFFECT_0].Effect == SPELL_EFFECT_DISPEL && info->Effects[EFFECT_0].MiscValue == DISPEL_ENRAGE;

}

void GrantSupports(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER)
        return;
    for (auto const& boon : Supports)
    {
        if (player->GetLevel() < boon.level || player->HasSpell(boon.id))
            continue;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(boon.id);
        if (!SupportContract(info) || info->SpellLevel != boon.level)
        {
            LOG_ERROR("module", "WHUTILITY2A: missing/mismatched boon {}, grant skipped", boon.id);
            continue;
        }
        player->learnSpell(boon.id);
    }
}

SpellCastResult CheckSupport(Unit* unit, SpellInfo const* info)
{
    Player* player = unit ? unit->ToPlayer() : nullptr;
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || !SupportContract(info))
        return SPELL_FAILED_BAD_TARGETS;
    return player->GetLevel() >= info->SpellLevel ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
}

class RebornWitchHunterSupport final : public PlayerScript
{
public:
    RebornWitchHunterSupport() : PlayerScript("RebornWitchHunterSupport", {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }
    void OnPlayerLogin(Player* player) override { GrantSupports(player); }
    void OnPlayerLevelChanged(Player* player, uint8) override { GrantSupports(player); }
};
class spell_reborn_whutility2a final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whutility2a);
    bool Validate(SpellInfo const* info) override { return SupportContract(info); }
    SpellCastResult Check() { return CheckSupport(GetCaster(), GetSpellInfo()); }
    void Register() override { OnCheckCast += SpellCheckCastFn(spell_reborn_whutility2a::Check); }
};
}
void AddRebornWitchHunterSupportScripts()
{
    new RebornWitchHunterSupport();
    RegisterSpellScript(spell_reborn_whutility2a);
}
