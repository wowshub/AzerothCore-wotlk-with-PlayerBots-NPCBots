/*
 * NAVAL1A, part 2: the boat's weapons and skills, enemy fire and the AI pirate ship.
 * Included by RebornBoat.cpp before the boat AI, at file scope.
 */

namespace
{
    // The captain at the helm of this boat, if any.
    Player* Captain(Creature* boat)
    {
        Vehicle* kit = boat->GetVehicleKit();
        Unit* helm = kit ? kit->GetPassenger(0) : nullptr;
        return helm ? helm->ToPlayer() : nullptr;
    }

    // Server cooldown and the swirl on the captain's button.
    void NavalCooldown(Creature* boat, uint32 spellId, uint32 ms)
    {
        boat->AddSpellCooldown(spellId, 0, ms);
        if (Player* captain = Captain(boat))
        {
            WorldPacket data;
            boat->BuildCooldownPacket(data, SPELL_COOLDOWN_FLAG_NONE, spellId, ms);
            captain->SendDirectMessage(&data);
        }
    }

    bool IsNavalEnemy(Unit const* unit)
    {
        Creature const* creature = unit ? unit->ToCreature() : nullptr;
        if (!creature || creature->GetMapId() != SEA_MAP)
            return false;
        if (creature->GetEntry() == NAVAL_PIRATE)
            return true;
        return std::find(std::begin(NAVAL_BOSSES), std::end(NAVAL_BOSSES), creature->GetEntry()) != std::end(NAVAL_BOSSES);
    }

    // Radius of an enemy's shell burst, before the target's hull bonus.
    uint32 EnemyBlast(uint32 entry)
    {
        switch (entry)
        {
            case 391:     return NavalOption("BlastMurkEye", 10);
            case 5343:    return NavalOption("BlastSharlai", 12);
            case 9190043: return NavalOption("BlastCaptain", 15);
            default:      return NavalOption("BlastPirate", 12);
        }
    }

    // Shells aimed where the boat will be: a red ring as wide as the danger, a shell flying to it, then the hit.
    // Sailing out of the ring before the shell lands avoids it.
    void NavalVolley(Creature* shooter, NavalHullAI* target, Creature* boat, uint32 power)
    {
        // Bigger boats turn slower and offer more hull, so they are warned earlier.
        uint32 const warning = std::max<uint32>(1000, NavalBySize("WarningMs", target->naval.size, 1900, 2300, 2900));
        float const seconds = warning / 1000.0f;
        float const x = boat->GetPositionX() + target->naval.speedX * seconds;
        float const y = boat->GetPositionY() + target->naval.speedY * seconds;
        float z = boat->GetPositionZ();
        LiquidData const liquid = boat->GetMap()->GetLiquidData(boat->GetPhaseMask(), x, y, z, boat->GetCollisionHeight(), {});
        if (liquid.Status != LIQUID_MAP_NO_WATER && liquid.Level > INVALID_HEIGHT)
            z = std::max(z, liquid.Level);

        // How big the burst is depends on who fires, like the captain's own guns; a long hull adds a little
        // because it is easier to clip. The ring drawn is exactly what is hurt.
        uint32 const wanted = EnemyBlast(shooter->GetEntry()) + NavalBySize("HullBonus", target->naval.size, 0, 2, 6);
        static uint32 const RADII[8] = { 10, 12, 14, 15, 16, 17, 18, 21 };   // as gameobject 9190086-9190093
        uint32 ring = 0;
        while (ring < 7 && RADII[ring] < wanted)
            ++ring;
        float const radius = float(RADII[ring]);

        // The shell takes this long to fly there; it is fired late enough to arrive when the warning runs out.
        uint32 const flight = uint32(shooter->GetExactDist2d(x, y) / 50.0f * 1000.0f);
        uint32 const delay = std::max(warning, flight + 100);

        shooter->SummonGameObject(NAVAL_DANGER_FIRST + ring, x, y, z + 0.3f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, (delay + 999) / 1000);
        shooter->m_Events.AddEventAtOffset([shooter, x, y, z]()
        {
            if (shooter->IsAlive() && shooter->IsInWorld())
                shooter->CastSpell(x, y, z, SPELL_NAVAL_GUN, true);   // only the picture: see spell_reborn_naval_gun
        }, Milliseconds(delay - flight));
        if (Player* captain = Captain(boat))
        {
            ChatHandler(captain->GetSession()).SendNotification("敌方开炮！驶离红圈！");
            // Side of the boat the shells fall on: 0 right here, 1 ahead, 2 left, 3 astern, 4 right.
            uint32 side = 0;
            if (boat->GetExactDist2d(x, y) > 4.0f)
            {
                float const relative = Position::NormalizeOrientation(boat->GetAngle(x, y) - boat->GetOrientation());
                side = 1 + uint32(relative / (float(M_PI) / 2.0f) + 0.5f) % 4;
            }
            SendShop(captain, Acore::StringFormat("WARN	{}	{}", delay, side));
        }

        ObjectGuid const boatGuid = boat->GetGUID();
        // A shooter far above the captain still counts as only a few levels above.
        Player const* sailor = Captain(boat);
        // One below the captain still shoots at the captain's level, so a low boss is not harmless.
        uint32 const mine = sailor ? sailor->GetLevel() : boat->GetLevel();
        uint32 const level = std::min<uint32>(std::max<uint32>(shooter->GetLevel(), mine),
            mine + NavalOption("LevelGapCap", 10));
        uint32 const weight = std::max<uint32>(1, NavalUnitHealth(uint8(std::min<uint32>(level, 80))) * power / 100);

        shooter->m_Events.AddEventAtOffset([shooter, boatGuid, x, y, z, radius, weight]()
        {
            if (!shooter->IsAlive() || !shooter->IsInWorld())
                return;

            shooter->CastSpell(x, y, z, NAVAL_SPLASH, true);      // the explosion; its own damage is zeroed

            Creature* hit = ObjectAccessor::GetCreatureOrPetOrVehicle(*shooter, boatGuid);
            if (!hit || !hit->IsAlive())
                return;

            if (hit->GetExactDist2d(x, y) > radius)
                return;

            NavalHullAI const* struck = HullAI(hit);
            uint32 const shown = weight * (100 - std::min<uint32>(struck ? struck->naval.armor : 0, 90)) / 100;
            if (SpellInfo const* splash = sSpellMgr->GetSpellInfo(NAVAL_SPLASH))
                shooter->SendSpellNonMeleeDamageLog(hit, splash, std::max<uint32>(1, shown), SPELL_SCHOOL_MASK_FIRE, 0, 0, false, 0);
            Unit::DealDamage(shooter, hit, weight, nullptr, SPELL_DIRECT_DAMAGE, SPELL_SCHOOL_MASK_FIRE);   // armor: DamageTaken
        }, Milliseconds(delay));
    }

    // The enemy the HUD should show: the captain's selection, else a fighting boss, else the nearest pirate.
    Creature* NavalFoe(Creature* boat, Player* captain)
    {
        float const range = float(NavalOption("BossRange", 120)) + 30.0f;
        if (Unit* selected = captain->GetSelectedUnit())
            if (selected->IsAlive() && IsNavalEnemy(selected) && boat->GetExactDist2d(selected) <= range)
                return selected->ToCreature();
        for (uint32 entry : NAVAL_BOSSES)
            if (Creature* boss = boat->FindNearestCreature(entry, range, true))
                if (boss->IsInCombat())
                    return boss;
        return boat->FindNearestCreature(NAVAL_PIRATE, range, true);
    }

    // SEA gear boostSeconds repairSeconds enemyPercent enemyLevel cannonRange gunRange minRange distance enemyName
    // (percent -1: no enemy)
    void NavalReport(NavalState const& naval, Creature* boat, Player* captain)
    {
        Creature* foe = NavalFoe(boat, captain);
        std::string name = foe ? foe->GetNameForLocaleIdx(captain->GetSession()->GetSessionDbLocaleIndex()) : "";
        SendShop(captain, Acore::StringFormat("SEA\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}", naval.gear,
            (naval.boostMs + 999) / 1000, naval.repairTicks, foe ? int32(std::ceil(foe->GetHealthPct())) : -1,
            foe ? uint32(foe->GetLevel()) : 0u, uint32(NavalRange(naval, false)), uint32(NavalRange(naval, true)),
            uint32(NavalMinRange(naval, false)), foe ? uint32(boat->GetExactDist2d(foe)) : 0u, name));
    }

    // Is the creature busy with one of our boats (or somebody aboard one)?
    bool FightsABoat(Creature const* boss)
    {
        Unit* victim = boss->GetVictim();
        return victim && (HullAI(victim) || HullAI(victim->GetVehicleBase()));
    }

    // Looks again every two seconds and lets the boss move once the sea fight is over.
    void ReleaseLater(Creature* boss)
    {
        boss->m_Events.AddEventAtOffset([boss]()
        {
            if (boss->IsAlive() && boss->IsInCombat() && FightsABoat(boss))
                ReleaseLater(boss);
            else
                boss->SetControlled(false, UNIT_STATE_ROOT);
        }, 2000ms);
    }

    // A boss on the shore cannot follow a boat: chasing takes it past its leash, or leaves its target out of
    // reach, and either way it gives up and heals to full. So it stands its ground and answers with shells.
    void HoldGround(Creature* boss)
    {
        if (boss->HasUnitState(UNIT_STATE_ROOT) || !boss->IsInCombat() || !FightsABoat(boss))
            return;
        boss->StopMoving();
        boss->SetControlled(true, UNIT_STATE_ROOT);
        ReleaseLater(boss);
    }

    // Once a second for an armed boat: ammunition, repairs, gears, and the island bosses shooting back.
    void NavalTick(NavalHullAI* ai, Creature* boat)
    {
        NavalState& naval = ai->naval;
        naval.speedX = boat->GetPositionX() - naval.lastX;
        naval.speedY = boat->GetPositionY() - naval.lastY;
        naval.lastX = boat->GetPositionX();
        naval.lastY = boat->GetPositionY();
        if (std::fabs(naval.speedX) > 60.0f || std::fabs(naval.speedY) > 60.0f)    // teleported, not sailed
            naval.speedX = naval.speedY = 0.0f;

        Player* captain = Captain(boat);
        int32 ammo = int32(boat->GetPower(POWER_ENERGY));
        if (naval.gear == 2 && (std::fabs(naval.speedX) + std::fabs(naval.speedY)) > 1.0f)
        {
            ammo -= int32(NavalOption("FullDrain", 8));
            if (ammo <= 0)
            {
                naval.gear = 1;
                if (captain)
                    ChatHandler(captain->GetSession()).SendNotification("动力不足，降为巡航。");
            }
        }
        else
            ammo += int32(NavalOption("AmmoPerSecond", 12));
        boat->SetPower(POWER_ENERGY, uint32(std::min<int32>(NAVAL_AMMO, std::max<int32>(0, ammo))));

        ++naval.calm;
        uint32 heal = 0;
        if (naval.repairTicks)
        {
            --naval.repairTicks;
            heal = boat->GetMaxHealth() * NavalOption("RepairPct", 5) / 100;
            if (naval.gear == 0)
                heal += heal / 4;
        }
        else if (naval.calm >= 15 && !boat->IsInCombat())
            heal = boat->GetMaxHealth() / 50;
        if (heal && boat->GetHealth() < boat->GetMaxHealth())
            boat->ModifyHealth(int32(heal));

        NavalSpeed(boat, naval);

        if (!captain || !captain->IsAlive())
            return;

        NavalReport(naval, boat, captain);

        for (uint32 entry : NAVAL_BOSSES)
        {
            Creature* boss = boat->FindNearestCreature(entry, float(NavalOption("BossRange", 120)), true);
            if (!boss)
                continue;

            // Thicker than on foot, measured against the captain's level; a respawn undoes it. Done as soon as
            // the boat is in range, before the first shell can land.
            uint32 const wanted = NavalUnitHealth(captain->GetLevel()) * NavalOption("BossHealth", 14);
            if (boss->GetMaxHealth() < wanted)
            {
                float const pct = boss->GetHealthPct();
                boss->SetMaxHealth(wanted);
                boss->SetHealth(std::max<uint32>(1, uint32(wanted * pct / 100.0f)));
            }

            if (!boss->IsInCombat())
                continue;

            HoldGround(boss);

            uint32& wait = naval.bossTimers[boss->GetGUID()];
            if (wait)
            {
                --wait;
                continue;
            }
            wait = std::max<uint32>(2, NavalOption("BossShotSeconds", 4));
            boss->SetFacingToObject(boat);
            NavalVolley(boss, ai, boat, NavalOption("BossShotPower", 150));
        }
    }
}

// Slot 1 and 2: damage follows the captain's level and the cannon upgrade. A shell only hurts what is
// close to where it falls, so a ship that has sailed on is missed.
class spell_reborn_naval_gun : public SpellScript
{
    PrepareSpellScript(spell_reborn_naval_gun);

    void Narrow(std::list<WorldObject*>& targets)
    {
        // An enemy's shell is only a picture; NavalVolley does its damage.
        if (IsNavalEnemy(GetCaster()))
        {
            targets.clear();
            return;
        }

        NavalHullAI* ai = HullAI(GetCaster());
        WorldLocation const* fell = GetExplTargetDest();
        if (!ai || !ai->naval.armed || !fell)
            return;

        bool const gun = GetSpellInfo()->Id == SPELL_NAVAL_GUN_HIT;
        float const blast = float(gun ? NavalBySize("GunBlast", ai->naval.size, 8, 8, 9)
            : NavalBySize("CannonBlast", ai->naval.size, 11, 12, 15));
        float const blind = NavalMinRange(ai->naval, gun);
        Unit const* caster = GetCaster();
        targets.remove_if([&](WorldObject* object)
        {
            Unit* unit = object->ToUnit();
            return unit && (caster->GetExactDist2d(unit) < blind
                || unit->GetExactDist2d(fell->GetPositionX(), fell->GetPositionY())
                    > blast + std::min(unit->GetCombatReach(), 3.0f));
        });
    }

    void Damage(SpellEffIndex /*effIndex*/)
    {
        NavalHullAI* ai = HullAI(GetCaster());
        if (!ai || !ai->naval.armed)
            return;

        uint32 const pct = (GetSpellInfo()->Id == SPELL_NAVAL_GUN_HIT ? NavalOption("GunPct", 10) : NavalOption("CannonPct", 60))
            * NavalBySize("Damage", ai->naval.size, 100, 135, 210) / 100;
        SetEffectValue(int32(NavalUnitHealth(GetCaster()->GetLevel()) * pct / 100.0f * UpgradeFactor(ai->naval.cannon)));
    }

    void Register() override
    {
        OnObjectAreaTargetSelect += SpellObjectAreaTargetSelectFn(spell_reborn_naval_gun::Narrow, EFFECT_0, TARGET_UNIT_DEST_AREA_ENEMY);
        OnEffectHitTarget += SpellEffectFn(spell_reborn_naval_gun::Damage, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
    }
};

// Slot 1 and 2: the captain clicks a spot and the shell flies there; it never follows anything.
// The mouse circle goes through water to the sea floor, far behind what was clicked, and the server cannot
// know the camera. So on open water the captain's direction is kept and only the distance is taken from an
// enemy ship lying that way. Aim wide, or let the ship sail on, and the shell misses.
class spell_reborn_naval_aim_cannon : public SpellScript
{
    PrepareSpellScript(spell_reborn_naval_aim_cannon);

    void Aim()
    {
        NavalHullAI* ai = HullAI(GetCaster());
        WorldLocation const* clicked = GetExplTargetDest();
        if (!ai || !ai->naval.armed || !clicked)
            return;

        Creature* boat = GetCaster()->ToCreature();
        WorldLocation dest = *clicked;
        bool const gun = GetSpellInfo()->Id == SPELL_NAVAL_GUN;
        float const range = NavalRange(ai->naval, gun);
        float const blind = NavalMinRange(ai->naval, gun);
        float level = 0.0f;
        LiquidData const liquid = boat->GetMap()->GetLiquidData(boat->GetPhaseMask(), dest.GetPositionX(),
            dest.GetPositionY(), boat->GetPositionZ(), boat->GetCollisionHeight(), {});
        if (liquid.Status != LIQUID_MAP_NO_WATER && liquid.Level > INVALID_HEIGHT)
            level = liquid.Level;
        else
            level = boat->GetPositionZ();

        bool known = dest.GetPositionZ() >= level - 1.5f;      // land: the clicked spot is what was meant
        if (!known)
        {
            float const wanted = boat->GetAngle(dest.GetPositionX(), dest.GetPositionY());
            std::list<Creature*> ships;
            boat->GetCreatureListWithEntryInGrid(ships, NAVAL_PIRATE, range + 40.0f);   // beyond range: falls short
            Creature* best = nullptr;
            float bestOff = float(NavalOption("AimAssistDegrees", 14)) * float(M_PI) / 180.0f;
            for (Creature* ship : ships)
            {
                if (!ship->IsAlive())
                    continue;
                float off = std::fabs(boat->GetAngle(ship) - wanted);
                if (off > float(M_PI))
                    off = 2.0f * float(M_PI) - off;
                if (off < bestOff)
                {
                    best = ship;
                    bestOff = off;
                }
            }
            if (best)
            {
                known = true;
                float const reach = boat->GetExactDist2d(best);
                dest.Relocate(boat->GetPositionX() + std::cos(wanted) * reach,
                    boat->GetPositionY() + std::sin(wanted) * reach, level);
            }
            else
                dest.Relocate(dest.GetPositionX(), dest.GetPositionY(), level);
        }

        float const distance = boat->GetExactDist2d(dest.GetPositionX(), dest.GetPositionY());
        float const allowed = std::min(range, std::max(distance, blind));
        // Say why the shell will not reach. Not for a bare click on water: that distance is the sea floor's.
        if (known && allowed != distance)
            if (Player* captain = Captain(boat))
            {
                if (distance > range)
                    ChatHandler(captain->GetSession()).SendNotification("超出射程！目标 {} 码，最远 {} 码，炮弹够不着",
                        uint32(distance), uint32(range));
                else
                    ChatHandler(captain->GetSession()).SendNotification("目标太近：大炮 {} 码内打不到，改用轻炮",
                        uint32(blind));
            }
        if (allowed != distance)
        {
            float const angle = boat->GetAngle(dest.GetPositionX(), dest.GetPositionY());
            dest.Relocate(boat->GetPositionX() + std::cos(angle) * allowed, boat->GetPositionY() + std::sin(angle) * allowed,
                std::max(dest.GetPositionZ(), level));
        }
        SetExplTargetDest(dest);
        Ring(boat, ai->naval, dest, gun, std::max(dest.GetPositionZ(), level));
        Warn(boat, dest);
    }

    // A glowing circle where the shell will fall, as wide as what it hurts. It lasts as long as the flight.
    static void Ring(Creature* boat, NavalState const& naval, WorldLocation const& dest, bool gun, float height)
    {
        if (!NavalOption("ImpactRing", 1))
            return;

        uint32 const blast = gun ? NavalBySize("GunBlast", naval.size, 8, 8, 9)
            : NavalBySize("CannonBlast", naval.size, 11, 12, 15);
        // One ready-sized object per radius; take the closest.
        static uint32 const RADII[5] = { 8, 9, 11, 12, 15 };
        uint32 best = 0;
        for (uint32 i = 1; i < 5; ++i)
            if (std::abs(int32(RADII[i]) - int32(blast)) < std::abs(int32(RADII[best]) - int32(blast)))
                best = i;

        float const flight = boat->GetExactDist2d(dest.GetPositionX(), dest.GetPositionY()) / (gun ? 50.0f : 75.0f);
        boat->SummonGameObject(NAVAL_RING_FIRST + best, dest.GetPositionX(), dest.GetPositionY(), height + 0.3f,
            0.0f, 0.0f, 0.0f, 0.0f, 0.0f, uint32(flight) + 2);
    }

    // A pirate that sees a shell coming its way sometimes puts on a burst of speed.
    static void Warn(Creature* boat, WorldLocation const& dest)
    {
        std::list<Creature*> ships;
        boat->GetCreatureListWithEntryInGrid(ships, NAVAL_PIRATE, 140.0f);
        for (Creature* ship : ships)
            if (ship->IsAlive() && ship->GetExactDist2d(dest.GetPositionX(), dest.GetPositionY()) <= 20.0f
                && roll_chance_i(int32(NavalOption("PirateDodgePct", 35))))
                ship->AI()->DoAction(NAVAL_ACTION_DODGE);
    }

    SpellCastResult Check()
    {
        NavalHullAI* ai = HullAI(GetCaster());
        if (ai && ai->naval.armed && GetSpellInfo()->Id == SPELL_NAVAL_GUN
            && GetCaster()->GetPower(POWER_ENERGY) < NAVAL_GUN_AMMO)
            return SPELL_FAILED_NO_POWER;
        return SPELL_CAST_OK;
    }

    void Reload()
    {
        NavalHullAI* ai = HullAI(GetCaster());
        if (!ai || !ai->naval.armed)
            return;

        Creature* boat = GetCaster()->ToCreature();
        bool const gun = GetSpellInfo()->Id == SPELL_NAVAL_GUN;
        if (gun)
            boat->ModifyPower(POWER_ENERGY, -int32(NAVAL_GUN_AMMO));
        NavalCooldown(boat, GetSpellInfo()->Id,
            gun ? NavalOption("GunCooldownMs", 500) : NavalBySize("CannonCooldownMs", ai->naval.size, 1200, 1500, 2200));
    }

    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_reborn_naval_aim_cannon::Check);
        BeforeCast += SpellCastFn(spell_reborn_naval_aim_cannon::Aim);
        AfterCast += SpellCastFn(spell_reborn_naval_aim_cannon::Reload);
    }
};

// The stock shell also starts a fire that hurts whatever stands in it; a boat's shell does not.
class spell_reborn_naval_shell : public SpellScript
{
    PrepareSpellScript(spell_reborn_naval_shell);

    void NoFire(SpellEffIndex effIndex)
    {
        if (HullAI(GetCaster()) || IsNavalEnemy(GetCaster()))
            PreventHitDefaultEffect(effIndex);
    }

    void Register() override
    {
        OnEffectLaunch += SpellEffectFn(spell_reborn_naval_shell::NoFire, EFFECT_2, SPELL_EFFECT_TRIGGER_SPELL);
    }
};

// The explosion of an enemy shell is only a picture; NavalVolley does the damage.
class spell_reborn_naval_splash : public SpellScript
{
    PrepareSpellScript(spell_reborn_naval_splash);

    void Silence()
    {
        if (IsNavalEnemy(GetCaster()))
            SetHitDamage(0);
    }

    void Register() override
    {
        OnHit += SpellHitFn(spell_reborn_naval_splash::Silence);
    }
};

// Slots 4 to 6. The stock spells are only buttons and the boat does the work. Repair and gear lose their
// auras; the boost keeps its aura, emptied, as the countdown icon at the top right of the screen.
class spell_reborn_naval_button : public SpellScript
{
    PrepareSpellScript(spell_reborn_naval_button);

    void NoAura()
    {
        if (HullAI(GetCaster()) && GetSpellInfo()->Id != SPELL_NAVAL_BOOST)
            PreventHitAura();
    }

    void Press()
    {
        NavalHullAI* ai = HullAI(GetCaster());
        if (!ai || !ai->naval.armed)
            return;

        Creature* boat = GetCaster()->ToCreature();
        Player* captain = Captain(boat);
        uint32 const id = GetSpellInfo()->Id;
        if (id == SPELL_NAVAL_BOOST)
        {
            ai->naval.boostMs = NavalOption("BoostSeconds", 6) * 1000;
            if (Aura* aura = boat->GetAura(id))
            {
                for (uint8 i = 0; i < MAX_SPELL_EFFECTS; ++i)
                    if (AuraEffect* effect = aura->GetEffect(i))
                        effect->ChangeAmount(0);
                aura->SetMaxDuration(int32(ai->naval.boostMs));
                aura->SetDuration(int32(ai->naval.boostMs));
            }
            NavalCooldown(boat, id, NavalOption("BoostCooldown", 20) * 1000);
            if (captain)
                ChatHandler(captain->GetSession()).SendNotification("冲刺！");
        }
        else if (id == SPELL_NAVAL_REPAIR)
        {
            ai->naval.repairTicks = NavalOption("RepairSeconds", 6);
            NavalCooldown(boat, id, NavalOption("RepairCooldown", 30) * 1000);
            if (captain)
                ChatHandler(captain->GetSession()).SendNotification("开始抢修船体。");
        }
        else
        {
            ai->naval.gear = (ai->naval.gear + 1) % 3;
            NavalCooldown(boat, id, 1000);
        }
        NavalSpeed(boat, ai->naval);
        if (captain)
            NavalReport(ai->naval, boat, captain);

        // The numbers show whether the new speed was applied.
        if (captain && id != SPELL_NAVAL_REPAIR)
        {
            static char const* const GEARS[3] = { "慢速", "巡航", "全速（消耗弹药）" };
            ChatHandler(captain->GetSession()).PSendSysMessage("航速：{}{}，水面 {:.1f} / 游泳 {:.1f} 码每秒。",
                GEARS[ai->naval.gear], ai->naval.boostMs ? " + 冲刺" : "",
                boat->GetSpeed(MOVE_RUN), boat->GetSpeed(MOVE_SWIM));
        }
    }

    void Register() override
    {
        OnHit += SpellHitFn(spell_reborn_naval_button::NoAura);
        AfterCast += SpellCastFn(spell_reborn_naval_button::Press);
    }
};

// The practice opponent: it closes in, circles at gun range and fires warned volleys.
struct npc_reborn_pirate_shipAI : public NullCreatureAI
{
    explicit npc_reborn_pirate_shipAI(Creature* creature) : NullCreatureAI(creature) { }

    void Reset() override
    {
        _target.Clear();
        _shot = 0;
        _dash = 0;
        Pace(1.0f);
        me->SetWaterWalking(true);
        me->SetDisableGravity(true);
        // The ship model carries no reach of its own; without this, shells must land on its very middle.
        me->SetFloatValue(UNIT_FIELD_COMBATREACH, 10.0f);
        me->SetFloatValue(UNIT_FIELD_BOUNDINGRADIUS, 6.0f);
    }

    void JustDied(Unit* killer) override
    {
        if (Player* player = killer ? killer->GetCharmerOrOwnerPlayerOrPlayerItself() : nullptr)
            ChatHandler(player->GetSession()).SendSysMessage("敌方海盗船被击沉了！");
        me->DespawnOrUnsummon(8s);
    }

    void UpdateAI(uint32 diff) override
    {
        if (_timer > diff)
        {
            _timer -= diff;
            return;
        }
        _timer = 1000;
        if (!me->IsAlive() || !NavalEnabled())
            return;

        float const range = float(NavalOption("PirateRange", 90));
        Creature* boat = _target.IsEmpty() ? nullptr : ObjectAccessor::GetCreatureOrPetOrVehicle(*me, _target);
        if (boat && (!boat->IsAlive() || !HullAI(boat) || !Captain(boat) || me->GetExactDist2d(boat) > range * 1.6f
            || me->GetHomePosition().GetExactDist2d(boat) > 350.0f))
            boat = nullptr;
        if (!boat)
            boat = FindPrey(range);

        if (!boat)
        {
            if (!_target.IsEmpty())
                Retreat();
            return;
        }

        NavalHullAI* ai = HullAI(boat);
        Player* captain = Captain(boat);
        bool const fresh = _target.IsEmpty();
        _target = boat->GetGUID();
        if (fresh)
        {
            // A new fight: measure the pirate against the captain and start whole. Changing targets in a fight does not heal.
            uint32 const health = NavalUnitHealth(captain->GetLevel()) * NavalOption("PirateHealth", 10);
            me->SetLevel(captain->GetLevel(), false);
            me->SetCreateHealth(health);
            me->SetMaxHealth(health);
            me->SetHealth(health);
            _shot = 2;
            ChatHandler(captain->GetSession()).SendNotification("发现敌方海盗船！");
        }

        if (_dash && !--_dash)
            Pace(1.0f);
        Sail(boat, _dash ? 0.8f : 0.35f);

        if (_shot)
            --_shot;
        else if (me->GetExactDist2d(boat) <= range)
        {
            _shot = std::max<uint32>(2, NavalOption("PirateShotSeconds", 4));
            NavalVolley(me, ai, boat, NavalOption("PirateShotPower", 90));
        }
    }

    void DoAction(int32 action) override
    {
        if (action != NAVAL_ACTION_DODGE || _dash || _dodgeWait > GameTime::GetGameTime().count() || _target.IsEmpty())
            return;
        Creature* boat = ObjectAccessor::GetCreatureOrPetOrVehicle(*me, _target);
        if (!boat)
            return;

        _dodgeWait = GameTime::GetGameTime().count() + 6;
        _dash = 2;
        Pace(float(NavalOption("PirateDodgeSpeedPct", 250)) / 100.0f);
        Sail(boat, 0.8f);
        if (Player* captain = Captain(boat))
            ChatHandler(captain->GetSession()).SendNotification("敌舰加速规避！");
    }

private:
    // Sail to a point on a circle around the prey, a little further round than the ship is now.
    void Sail(Creature* boat, float step)
    {
        float const orbit = 40.0f + boat->GetCombatReach();
        float const angle = boat->GetAngle(me) + step;
        me->GetMotionMaster()->MovePoint(1, boat->GetPositionX() + std::cos(angle) * orbit,
            boat->GetPositionY() + std::sin(angle) * orbit, me->GetHomePosition().GetPositionZ(),
            FORCED_MOVEMENT_NONE, 0.f, 0.f, false);
    }

    void Pace(float factor)
    {
        for (UnitMoveType type : { MOVE_RUN, MOVE_SWIM })
            me->SetSpeed(type, me->GetCreatureTemplate()->speed_run * factor, true);
    }

    Creature* FindPrey(float range)
    {
        Creature* best = nullptr;
        for (auto const& pair : me->GetMap()->GetPlayers())
        {
            Player* player = pair.GetSource();
            Creature* boat = player ? FindBoat(player) : nullptr;
            NavalHullAI* ai = HullAI(boat);
            if (!ai || !ai->naval.armed || !boat->IsAlive() || Captain(boat) != player || player->IsGameMaster())
                continue;
            float const distance = me->GetExactDist2d(boat);
            if (distance <= range && (!best || distance < me->GetExactDist2d(best)))
                best = boat;
        }
        return best;
    }

    void Retreat()
    {
        _target.Clear();
        _dash = 0;
        Pace(1.0f);
        me->CombatStop(true);
        me->SetHealth(me->GetMaxHealth());
        Position const home = me->GetHomePosition();
        me->GetMotionMaster()->MovePoint(2, home.GetPositionX(), home.GetPositionY(), home.GetPositionZ(),
            FORCED_MOVEMENT_NONE, 0.f, 0.f, false);
    }

    ObjectGuid _target;
    uint32 _timer = 1000;
    uint32 _shot = 0;
    uint32 _dash = 0;
    int64 _dodgeWait = 0;
};

class npc_reborn_pirate_ship : public CreatureScript
{
public:
    npc_reborn_pirate_ship() : CreatureScript("npc_reborn_pirate_ship") { }

    CreatureAI* GetAI(Creature* creature) const override
    {
        return new npc_reborn_pirate_shipAI(creature);
    }
};

inline void AddSC_reborn_naval()
{
    new npc_reborn_pirate_ship();
    RegisterSpellScript(spell_reborn_naval_gun);
    RegisterSpellScript(spell_reborn_naval_aim_cannon);
    RegisterSpellScript(spell_reborn_naval_shell);
    RegisterSpellScript(spell_reborn_naval_splash);
    RegisterSpellScript(spell_reborn_naval_button);
}
