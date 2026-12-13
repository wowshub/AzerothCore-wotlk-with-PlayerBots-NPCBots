// WHSTART2A: rank1 Shadowblast only. No pet buff, mana refund or talent trigger.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellMgr.h"
#include "SpellScript.h"
#include "SpellInfo.h"

namespace
{
constexpr uint32 Shadowblast = 9005003;

void GrantShadowblast(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || player->GetLevel() < 2)
        return;
    if (!player->HasSpell(Shadowblast) && sSpellMgr->GetSpellInfo(Shadowblast))
        player->learnSpell(Shadowblast);
}

class RebornWitchHunterShadowblastProgression final : public PlayerScript
{
public:
    RebornWitchHunterShadowblastProgression() : PlayerScript("RebornWitchHunterShadowblastProgression",
        {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }

    void OnPlayerLogin(Player* player) override
    {
        GrantShadowblast(player);
    }
    void OnPlayerLevelChanged(Player* player, uint8 /*oldLevel*/) override
    {
        GrantShadowblast(player);
    }
};

class spell_reborn_whstart2a_shadowblast final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whstart2a_shadowblast);
    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({Shadowblast});
    }
    SpellCastResult Check()
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (!player || player->getClass() != CLASS_WITCH_HUNTER)
            return SPELL_FAILED_BAD_TARGETS;
        return player->GetLevel() >= GetSpellInfo()->SpellLevel ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
    }
    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_whstart2a_shadowblast::Check);
        // Effects31/121, normalized ranged damage and the 40Rage cost stay native.
        // Never add a second damage hit or a rage/mana refund hook here.
    }
};
}

void AddRebornWitchHunterShadowblastScripts()
{
    new RebornWitchHunterShadowblastProgression();
    RegisterSpellScript(spell_reborn_whstart2a_shadowblast);
}
