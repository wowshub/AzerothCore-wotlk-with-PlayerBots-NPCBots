/*
 * mod-reborn-effects (EFX2A/EFX3A): plays the visual effect a player chose, one per kind.
 *   kind 1 death  : cast on the player when he dies
 *   kind 2 spawn  : cast on the player when he enters the world
 *   kind 3 hearth : cast instead of the Hearthstone spell (8690), so its own cast-time visuals show
 * Spell ids are the Sirus ids copied into Spell.dbc by EFX1A. The choice is characters.character_reborn_effect,
 * written by lua_scripts/RebornShop.lua (EFX3A: buying, owning and choosing happen there); it is read when the event happens.
 */

#include "DatabaseEnv.h"
#include "EventProcessor.h"
#include "Item.h"
#include "Player.h"
#include "ScriptMgr.h"
#include "Spell.h"
#include "SpellInfo.h"
#include "SpellMgr.h"

namespace
{
    constexpr uint32 HEARTH_SPELL = 8690;

    bool Allowed(uint32 kind, uint32 spell)
    {
        switch (kind)
        {
            case 1: return spell >= 379554 && spell <= 379558;
            case 2: return spell >= 379537 && spell <= 379553;
            case 3: return (spell >= 308911 && spell <= 308913) || spell == 199211 || spell == 75136 || spell == 308917 || spell == 308918 || (spell >= 308920 && spell <= 308924);
            default: return false;
        }
    }

    uint32 Chosen(Player const* player, uint32 kind)
    {
        QueryResult result = CharacterDatabase.Query("SELECT `spell` FROM `character_reborn_effect` WHERE `guid` = {} AND `kind` = {}",
            player->GetGUID().GetCounter(), kind);
        if (!result)
            return 0;
        uint32 const spell = (*result)[0].Get<uint32>();
        return Allowed(kind, spell) ? spell : 0;
    }
}

class reborn_effects_playerscript : public PlayerScript
{
public:
    reborn_effects_playerscript() : PlayerScript("reborn_effects_playerscript",
        { PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_PLAYER_JUST_DIED, PLAYERHOOK_CAN_CAST_ITEM_USE_SPELL }) { }

    void OnPlayerLogin(Player* player) override
    {
        uint32 const spell = Chosen(player, 2);
        if (!spell)
            return;

        // Let the client finish loading the world first; the event is dropped with the player.
        player->m_Events.AddEventAtOffset([player, spell]()
        {
            if (player->IsInWorld() && player->IsAlive())
                player->CastSpell(player, spell, true);
        }, 2500ms);
    }

    void OnPlayerJustDied(Player* player) override
    {
        if (uint32 const spell = Chosen(player, 1))
            player->CastSpell(player, spell, true);
    }

    bool OnPlayerCanCastItemUseSpell(Player* player, Item* item, SpellCastTargets const& targets, uint8 cast_count, uint32 glyphIndex) override
    {
        if (!item || item->GetTemplate()->Spells[0].SpellId != HEARTH_SPELL)
            return true;

        uint32 const variant = Chosen(player, 3);
        if (!variant)
            return true;

        SpellInfo const* info = sSpellMgr->GetSpellInfo(variant);
        if (!info)
            return true;

        if (player->HasSpellCooldown(variant) || player->HasSpellCooldown(HEARTH_SPELL))
        {
            Spell::SendCastResult(player, info, cast_count, SPELL_FAILED_NOT_READY);
            return false;
        }

        Spell* spell = new Spell(player, info, TRIGGERED_NONE);
        spell->m_CastItem = item;
        spell->m_cast_count = cast_count;
        spell->m_glyphIndex = glyphIndex;
        spell->InitExplicitTargets(targets);
        SpellCastResult const result = spell->CheckCast(true);
        if (result != SPELL_CAST_OK)
        {
            spell->SendCastResult(result);
            delete spell;
            return false;
        }

        spell->prepare(&targets);
        return false;
    }
};

void AddSC_mod_reborn_effects()
{
    new reborn_effects_playerscript();
}
