// WHBOON2A: native bounded buff contracts; no manual stat storage or retained Unit pointers.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
namespace
{
struct BoonAbility { uint32 id; uint8 level; };
constexpr BoonAbility Boons[] = {{9005030,20},{9005031,30},{9005032,44}};

bool BoonContract(SpellInfo const* info)
{
    if (!info || info->SpellFamilyName != 21)
        return false;
    switch (info->Id)
    {
        case 9005030:
            return info->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_DAMAGE_DONE) &&
                info->Effects[EFFECT_0].MiscValue == 126 &&
                info->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_HEALING_DONE);
        case 9005031:
            return info->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_RESISTANCE) &&
                info->Effects[EFFECT_0].MiscValue == 1 && info->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_STAT);
        case 9005032:
        case 9005062:
        case 9005063:
            return info->Effects[EFFECT_0].Effect == SPELL_EFFECT_APPLY_AREA_AURA_RAID &&
                info->Effects[EFFECT_0].IsAura(SPELL_AURA_MOD_RESISTANCE_EXCLUSIVE) &&
                info->Effects[EFFECT_0].MiscValue == SPELL_SCHOOL_MASK_SHADOW &&
                info->Effects[EFFECT_1].IsAura(SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE) &&
                info->Effects[EFFECT_1].MiscValue == STAT_STAMINA;
        default:
            return false;
    }
}

void GrantBoons(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER)
        return;
    for (auto const& boon : Boons)
    {
        if (player->GetLevel() < boon.level || player->HasSpell(boon.id))
            continue;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(boon.id);
        if (!BoonContract(info) || info->SpellLevel != boon.level)
        {
            LOG_ERROR("module", "WHBOON2A: missing/mismatched boon {}, grant skipped", boon.id);
            continue;
        }
        player->learnSpell(boon.id);
    }
}

SpellCastResult CheckBoon(Unit* unit, SpellInfo const* info)
{
    Player* player = unit ? unit->ToPlayer() : nullptr;
    if (!player || player->getClass() != CLASS_WITCH_HUNTER || !BoonContract(info))
        return SPELL_FAILED_BAD_TARGETS;
    return player->GetLevel() >= info->SpellLevel ? SPELL_CAST_OK : SPELL_FAILED_LOWLEVEL;
}

class RebornWitchHunterBoon final : public PlayerScript
{
public:
    RebornWitchHunterBoon() : PlayerScript("RebornWitchHunterBoon", {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }
    void OnPlayerLogin(Player* player) override { GrantBoons(player); }
    void OnPlayerLevelChanged(Player* player, uint8) override { GrantBoons(player); }
};
class spell_reborn_whboon1a final : public SpellScript
{
    PrepareSpellScript(spell_reborn_whboon1a);
    bool Validate(SpellInfo const* info) override { return BoonContract(info); }
    SpellCastResult Check() { return CheckBoon(GetCaster(), GetSpellInfo()); }
    void Register() override { OnCheckCast += SpellCheckCastFn(spell_reborn_whboon1a::Check); }
};
}
void AddRebornWitchHunterBoonScripts()
{
    new RebornWitchHunterBoon();
    RegisterSpellScript(spell_reborn_whboon1a);
}
