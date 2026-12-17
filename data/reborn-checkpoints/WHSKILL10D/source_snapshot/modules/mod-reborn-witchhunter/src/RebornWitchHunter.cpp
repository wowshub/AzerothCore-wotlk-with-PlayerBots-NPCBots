// WHBASE1A: isolated player-class foundation; no NPCBot enum or AI changes.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellMgr.h"

namespace
{
class RebornWitchHunterFoundation final : public PlayerScript
{
public:
    RebornWitchHunterFoundation() : PlayerScript("RebornWitchHunterFoundation",
        {PLAYERHOOK_ON_PLAYER_IS_CLASS, PLAYERHOOK_ON_PLAYER_HAS_ACTIVE_POWER_TYPE, PLAYERHOOK_ON_LOGIN}) { }

    void OnPlayerLogin(Player* player) override
    {
        if (!player || player->getClass() != CLASS_WITCH_HUNTER)
            return;

        // Foundation-only grants. No paid ranks or future talent nodes here.
        // Keep PlayerStart.CustomSpells unchanged for all other classes.
        auto ensureSpell = [player](uint32 spell)
        {
            if (!player->HasSpell(spell) && sSpellMgr->GetSpellInfo(spell))
                player->learnSpell(spell);
        };
        for (uint32 spell : {6603u, 75u, 81u, 1180u, 264u, 266u, 9077u, 9078u})
            ensureSpell(spell);
        // WHSTART1A: rank1 parents only; the energize helper is never learned.
        ensureSpell(9005000);
        ensureSpell(9005001);
        auto ensureLanguage = [player, &ensureSpell](uint16 skill, uint32 spell)
        {
            if (!player->HasSkill(skill))
                player->SetSkill(skill, 0, 300, 300);
            ensureSpell(spell);
        };
        auto ensureRacial = [player](uint32 skill)
        {
            if (!player->HasSkill(skill))
                player->LearnDefaultSkill(skill, 0);
        };
        switch (player->getRace())
        {
            case RACE_HUMAN:
                ensureRacial(754);
                ensureLanguage(98, 668);
                break;
            case RACE_NIGHTELF:
                ensureRacial(126);
                ensureLanguage(98, 668);
                ensureLanguage(113, 671);
                break;
            case RACE_UNDEAD_PLAYER:
                ensureRacial(220);
                ensureLanguage(109, 669);
                ensureLanguage(673, 17737);
                break;
            default:
                break; // Do not guess native languages for an unapproved race.
        }
    }

    Optional<bool> OnPlayerIsClass(Player const* player, Classes requested, ClassContext context) override
    {
        // Match upstream's Hunter fallback only in the stat-formula context.
        // Spell, quest, talent, weapon and pet identity stay class 15.
        if (!player || player->getClass() != CLASS_WITCH_HUNTER || context != CLASS_CONTEXT_STATS)
            return std::nullopt;
        return requested == CLASS_HUNTER;
    }

    bool OnPlayerHasActivePowerType(Player const* player, Powers power) override
    {
        // Primary Mana remains the ChrClasses setting. Expose the secondary
        // Rage pool to the existing energize/max-power/save/reset paths.
        // This grants neither Rage nor a spell, and does not change powerType.
        return player && player->getClass() == CLASS_WITCH_HUNTER && power == POWER_RAGE;
    }
};
}

void AddRebornWitchHunterScripts()
{
    new RebornWitchHunterFoundation();
}
