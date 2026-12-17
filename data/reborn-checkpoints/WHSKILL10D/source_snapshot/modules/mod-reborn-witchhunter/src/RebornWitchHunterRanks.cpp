// WHALL4A: retain24 acquisition steps and append Repulse ranks3-5.
#include "ScriptMgr.h"
#include "Player.h"
#include "SpellMgr.h"
#include "SpellInfo.h"
#include "Log.h"
#include "RebornWitchHunterRankData.h"
namespace
{
void GrantRanks(Player* player)
{
    if (!player || player->getClass() != CLASS_WITCH_HUNTER)
        return;
    for (auto const& tier : WHALL3A::Tiers)
    {
        if (player->GetLevel() < tier.minimum || player->HasSpell(tier.next))
            continue;
        SpellInfo const* first = sSpellMgr->GetSpellInfo(tier.first);
        SpellInfo const* previous = sSpellMgr->GetSpellInfo(tier.previous);
        SpellInfo const* next = sSpellMgr->GetSpellInfo(tier.next);
        // Validate every prefix, not just the final edge. A later tier must not
        // re-teach an invalid intermediate rank skipped earlier in this loop.
        bool prefixValid = true;
        SpellInfo const* cursor = first;
        for (uint8 rank = 1; rank <= tier.rank; ++rank)
        {
            if (!cursor || sSpellMgr->GetSpellInfo(cursor->Id) != cursor || cursor->GetRank() != rank ||
                cursor->GetFirstRankSpell()->Id != tier.first ||
                cursor->SpellLevel > player->GetLevel())
            {
                prefixValid = false;
                break;
            }
            bool expected = rank == 1 && cursor->Id == tier.first;
            if (rank > 1)
                for (auto const& step : WHALL3A::Tiers)
                    if (step.first == tier.first && step.rank == rank)
                        expected = cursor->Id == step.next && cursor->SpellLevel == step.minimum;
            if (!expected)
            {
                prefixValid = false;
                break;
            }
            cursor = cursor->GetNextRankSpell();
        }
        if (!prefixValid || !first || !previous || !next || first->GetRank() != 1 ||
            next->SpellLevel != tier.minimum || previous->GetRank() != tier.rank - 1 ||
            next->GetRank() != tier.rank || next->GetFirstRankSpell()->Id != tier.first ||
            previous->GetFirstRankSpell()->Id != tier.first ||
            !previous->GetNextRankSpell() || previous->GetNextRankSpell()->Id != tier.next)
        {
            LOG_ERROR("module", "WHALL3A: incomplete rank contract {} -> {}; grant skipped", tier.previous, tier.next);
            continue;
        }
        // HasSpell includes inactive learned ranks: do not reactivate them on later login.
        // Native Mana ranks remain selectable even though Darkslayer costs8% base Mana.
        if (!player->HasSpell(tier.first))
            player->learnSpell(tier.first);
        if (!player->HasSpell(tier.previous))
            player->learnSpell(tier.previous);
        player->learnSpell(tier.next);
    }
}
class RebornWitchHunterRanks final : public PlayerScript
{
public:
    RebornWitchHunterRanks() : PlayerScript("RebornWitchHunterRanks", {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }
    void OnPlayerLogin(Player* player) override { GrantRanks(player); }
    void OnPlayerLevelChanged(Player* player, uint8) override { GrantRanks(player); }
};
}
void AddRebornWitchHunterRanksScripts()
{
    new RebornWitchHunterRanks();
}
