// WHCOM1A: Inquisition completion - Burrow Bolt, the four Brands, the two class Traps.
// Behaviour reference: jealous-sound/azerothcore-wotlk-coa 65e2fb1 (AscensionWitchHunterDefenses/Completion/Summons/
// Coefficients). Spell rows are the official ones (ids unchanged) except Brand of the Unworthy, which lives at the local
// id 9005420 because the official id 501380 is an unrelated row in this realm's Spell.dbc.
#include "ScriptMgr.h"
#include "RebornWitchHunterTrainerOnly.h"
#include "CreatureScript.h"
#include "ScriptedCreature.h"
#include "CellImpl.h"
#include "GridNotifiers.h"
#include "GridNotifiersImpl.h"
#include "Player.h"
#include "SpellScript.h"
#include "SpellAuraEffects.h"
#include "SpellAuras.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "Log.h"
#include <algorithm>
#include <list>
#include <vector>

namespace
{
constexpr uint32 BurrowBolt = 802269, BrandProfane = 562390, BrandCondemned = 562573, BrandDamned = 807682,
    BrandDamnedLast = 807710, BrandUnworthy = 9005420, BrandDamnedHit = 807683, TrapInquisitor = 681445,
    TrapScourge = 681455, TrapSilence = 681447, TrapDamage = 681457, NpcTrapInquisitor = 506251, NpcTrapScourge = 506253;

bool IsHunter(Unit const* unit)
{
    return unit && unit->IsPlayer() && unit->getClass() == CLASS_WITCH_HUNTER;
}

bool IsDamned(uint32 id)
{
    return id == BrandDamned || (id >= 807705 && id <= BrandDamnedLast);
}

// A target carries one main Brand per caster at a time.
bool MainBrand(uint32 id)
{
    return id == BrandUnworthy || id == BrandProfane || id == BrandCondemned || IsDamned(id);
}

int32 AttackPower(Unit* caster, float factor)
{
    return int32(std::max(0.0f, caster->GetTotalAttackPowerValue(BASE_ATTACK)) * factor);
}

int32 SpellPower(Unit* caster, uint32 schoolMask, float factor)
{
    return int32(std::max(0, caster->SpellBaseDamageBonusDone(SpellSchoolMask(schoolMask))) * factor);
}

// ---- level grants (upstream AscensionCustomClassData: class 15 levels 8/16/32/34, Damned ranks by AscensionSpellProgression)
struct Tier { uint32 id, level; };
constexpr Tier Grants[] = {
    {BrandProfane, 8}, {BrandDamned, 16}, {807705, 24}, {BrandCondemned, 32}, {807706, 32}, {TrapScourge, 34},
    {807707, 40}, {807708, 46}, {807709, 52}, {BrandDamnedLast, 58},
};

void GrantAll(Player* player)
{
    if (!IsHunter(player))
        return;
    for (Tier const& tier : Grants)
    {
        if (player->GetLevel() < tier.level || player->HasSpell(tier.id))
            continue;
        if (WHTRAIN1A::BuyFromTrainer(player, tier.id))
            continue;
        if (!sSpellMgr->GetSpellInfo(tier.id))
        {
            LOG_ERROR("module", "WHCOM1A: spell {} missing from Spell.dbc; later ranks skipped", tier.id);
            return;
        }
        player->learnSpell(tier.id);
    }
}

class RebornWitchHunterCompletion final : public PlayerScript
{
public:
    RebornWitchHunterCompletion() : PlayerScript("RebornWitchHunterCompletion", {PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED}) { }
    void OnPlayerLogin(Player* player) override { GrantAll(player); }
    void OnPlayerLevelChanged(Player* player, uint8 /*oldLevel*/) override { GrantAll(player); }
};

// ---- Burrow Bolt: bolt damage is 5 + 25% attack power; the pull is the periodic helper 802270 (pure data).
class spell_reborn_whcom1a_burrow : public SpellScript
{
    PrepareSpellScript(spell_reborn_whcom1a_burrow);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({BurrowBolt, 802270}); }
    void Damage(SpellEffIndex /*effIndex*/)
    {
        if (Unit* caster = GetCaster())
            SetHitDamage(GetHitDamage() + AttackPower(caster, 0.25f));
    }
    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_reborn_whcom1a_burrow::Damage, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
    }
};

// ---- Brands: only one main Brand per caster on a target; the newest cast replaces the older one.
class spell_reborn_whcom1a_brand : public SpellScript
{
    PrepareSpellScript(spell_reborn_whcom1a_brand);
    void Exclusive()
    {
        Unit* caster = GetCaster();
        Unit* target = GetHitUnit();
        if (!caster || !target)
            return;
        uint32 self = GetSpellInfo()->Id;
        std::vector<uint32> remove;
        for (auto const& [key, application] : target->GetAppliedAuras())
        {
            Aura* aura = application->GetBase();
            if (aura->GetId() != self && aura->GetCasterGUID() == caster->GetGUID() && MainBrand(aura->GetId()))
                remove.push_back(aura->GetId());
        }
        for (uint32 spell : remove)
            target->RemoveAurasDueToSpell(spell, caster->GetGUID());
    }
    void Register() override
    {
        AfterHit += SpellHitFn(spell_reborn_whcom1a_brand::Exclusive);
    }
};

// Brand of the Unworthy: players are held at most 8 seconds. Damage ends it (AuraInterruptFlags in the spell row).
class aura_reborn_whcom1a_unworthy : public AuraScript
{
    PrepareAuraScript(aura_reborn_whcom1a_unworthy);
    void Cap(AuraEffect const* /*effect*/, AuraEffectHandleModes /*mode*/)
    {
        if (GetTarget() && GetTarget()->IsPlayer() && GetAura()->GetDuration() > 8000)
        {
            GetAura()->SetMaxDuration(8000);
            GetAura()->SetDuration(8000);
        }
    }
    void Register() override
    {
        AfterEffectApply += AuraEffectApplyFn(aura_reborn_whcom1a_unworthy::Cap, EFFECT_0, SPELL_AURA_MOD_CONFUSE, AURA_EFFECT_HANDLE_REAL);
    }
};

// Brand of the Damned: every 500 ms check the branded target; below 10% health the brand is consumed and 807683 hits.
class aura_reborn_whcom1a_damned : public AuraScript
{
    PrepareAuraScript(aura_reborn_whcom1a_damned);
    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({BrandDamnedHit, 807773}); }
    void Tick(AuraEffect const* effect)
    {
        PreventDefaultAction();
        Unit* target = GetTarget();
        Unit* caster = GetCaster();
        if (!target || !caster || !target->IsAlive() || !target->HealthBelowPct(10))
            return;
        int32 base = effect->GetAmount();
        Remove();
        caster->CastCustomSpell(BrandDamnedHit, SPELLVALUE_BASE_POINT0, base, target, TRIGGERED_FULL_MASK);
    }
    void Register() override
    {
        OnEffectPeriodic += AuraEffectPeriodicFn(aura_reborn_whcom1a_damned::Tick, EFFECT_0, SPELL_AURA_PERIODIC_TRIGGER_SPELL_WITH_VALUE);
    }
};

// The burst: base points from the aura + 100% attack power + 100% Holy/Shadow spell power (upstream coefficient row).
class spell_reborn_whcom1a_damned_hit : public SpellScript
{
    PrepareSpellScript(spell_reborn_whcom1a_damned_hit);
    void Damage(SpellEffIndex /*effIndex*/)
    {
        if (Unit* caster = GetCaster())
            SetHitDamage(GetHitDamage() + AttackPower(caster, 1.0f) + SpellPower(caster, 34, 1.0f));
    }
    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_reborn_whcom1a_damned_hit::Damage, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
    }
};

// ---- Traps: the cast summons a trigger creature that waits for the first enemy, then casts the real effect and leaves.
class spell_reborn_whcom1a_scourge_damage : public SpellScript
{
    PrepareSpellScript(spell_reborn_whcom1a_scourge_damage);
    void Damage(SpellEffIndex /*effIndex*/)
    {
        // The trap creature casts it; attack and spell power are the owner's (original caster).
        Unit* caster = GetOriginalCaster() ? GetOriginalCaster() : GetCaster();
        if (caster)
            SetHitDamage(GetHitDamage() + AttackPower(caster, 1.0f) + SpellPower(caster, 2, 2.0f));
    }
    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_reborn_whcom1a_scourge_damage::Damage, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
    }
};

struct npc_reborn_whcom1a_trap : public ScriptedAI
{
    npc_reborn_whcom1a_trap(Creature* creature) : ScriptedAI(creature) { }

    void IsSummonedBy(WorldObject* summoner) override
    {
        Unit* owner = summoner ? summoner->ToUnit() : nullptr;
        if (!owner || !owner->IsPlayer())
        {
            me->DespawnOrUnsummon();
            return;
        }
        ownerGuid = owner->GetGUID();
        me->SetOwnerGUID(ownerGuid);
        me->SetFaction(owner->GetFaction());
        me->SetLevel(owner->GetLevel());
        me->SetControlledByPlayer(true);
        me->SetUnitFlag(UNIT_FLAG_PLAYER_CONTROLLED);
        me->SetReactState(REACT_PASSIVE);
        me->SetUnitFlag(UNIT_FLAG_NON_ATTACKABLE | UNIT_FLAG_NOT_SELECTABLE);
        me->SetImmuneToAll(true);
        me->GetMotionMaster()->Clear();
        me->GetMotionMaster()->MoveIdle();
        timer = 1000;
    }

    void AttackStart(Unit* /*who*/) override { }
    void MoveInLineOfSight(Unit* /*who*/) override { }

    static std::list<Unit*> Nearby(WorldObject* center, float radius)
    {
        std::list<Unit*> units;
        Acore::AnyUnitInObjectRangeCheck check(center, radius);
        Acore::UnitListSearcher<Acore::AnyUnitInObjectRangeCheck> search(center, units, check);
        Cell::VisitObjects(center, search, radius);
        units.remove_if([](Unit* unit) { return !unit || !unit->IsAlive(); });
        return units;
    }

    void UpdateAI(uint32 diff) override
    {
        if (!ownerGuid)
            return;
        if (timer > diff)
        {
            timer -= diff;
            return;
        }
        timer = 250;
        Player* owner = ObjectAccessor::GetPlayer(*me, ownerGuid);
        if (!owner || !owner->IsAlive() || !owner->IsInMap(me))
        {
            me->DespawnOrUnsummon();
            return;
        }
        bool scourge = me->GetEntry() == NpcTrapScourge;
        for (Unit* enemy : Nearby(me, 3.0f))
        {
            if (!owner->IsValidAttackTarget(enemy))
                continue;
            // The Scourge Trap only springs for Undead (32) and Demons (4).
            if (scourge && !(enemy->GetCreatureTypeMask() & 36))
                continue;
            // The effect spells pick every enemy within 5 yards of their caster: the trap itself casts, the owner is the original caster.
            me->CastSpell(me, scourge ? TrapDamage : TrapSilence, TRIGGERED_FULL_MASK, nullptr, nullptr, owner->GetGUID());
            me->DespawnOrUnsummon();
            return;
        }
    }

private:
    ObjectGuid ownerGuid;
    uint32 timer = 1000;
};
}

void AddRebornWitchHunterCompletionScripts()
{
    new RebornWitchHunterCompletion();
    RegisterSpellScript(spell_reborn_whcom1a_burrow);
    RegisterSpellScript(spell_reborn_whcom1a_brand);
    RegisterSpellScript(aura_reborn_whcom1a_unworthy);
    RegisterSpellScript(aura_reborn_whcom1a_damned);
    RegisterSpellScript(spell_reborn_whcom1a_damned_hit);
    RegisterSpellScript(spell_reborn_whcom1a_scourge_damage);
    RegisterCreatureAI(npc_reborn_whcom1a_trap);
}
