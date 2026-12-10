/*
 * NAVAL1A, part 2: the boat's weapons and skills, enemy fire and the AI pirate ship.
 * Included by RebornBoat.cpp before the boat AI, at file scope.
 */

namespace
{
    bool ArenaFoes(Player* a, Player* b);       // RebornNavalArena.h
    bool ArenaShipIsFoe(Unit* around, Creature* other);
    Creature* ArenaPrey(Creature* hunter);
    void ArenaRadar(Creature* boat, Player* captain);

    // The captain at the helm of this boat, if any.
    Player* Captain(Creature* boat)
    {
        Vehicle* kit = boat->GetVehicleKit();
        Unit* helm = kit ? kit->GetPassenger(0) : nullptr;
        return helm ? helm->ToPlayer() : nullptr;
    }

    // NAVAL8A: a boat duel is the stock mounted duel (spell 62875) between the two captains; these find the other side.
    Player* DuelOpponent(Player* player)
    {
        return player && player->duel && player->duel->State == DUEL_STATE_IN_PROGRESS ? player->duel->Opponent : nullptr;
    }

    // The boat the duel opponent of this boat's captain is sailing, if a duel is running.
    Creature* DuelBoat(Creature* boat)
    {
        Player* foe = DuelOpponent(Captain(boat));
        return foe ? FindBoat(foe) : nullptr;
    }

    // NAVAL6A: open sea war between the factions. -1 = follow RebornBoat.Naval.Pvp, 0 / 1 = set by a GM with ".boat pvp".
    int sPvpOverride = -1;

    bool NavalPvpOn()
    {
        return sPvpOverride >= 0 ? sPvpOverride != 0 : NavalOption("Pvp", 0) != 0;
    }

    // The war zone is a circle on the trial sea. +X is north, +Y is west.
    float NavalZoneX() { return sConfigMgr->GetOption<float>("RebornBoat.Naval.PvpZoneX", -550.0f, false); }
    float NavalZoneY() { return sConfigMgr->GetOption<float>("RebornBoat.Naval.PvpZoneY", 250.0f, false); }
    float NavalZoneRadius() { return float(NavalOption("PvpZoneRadius", 350)); }

    bool InWarZone(WorldObject const* object)
    {
        return object->GetMapId() == SEA_MAP && object->GetExactDist2d(NavalZoneX(), NavalZoneY()) <= NavalZoneRadius();
    }

    // May this boat's guns hurt that player boat? Duel opponents always; otherwise only the war between the factions.
    bool BoatsAreFoes(Creature* mine, Creature* theirs)
    {
        if (!mine || !theirs || mine == theirs)
            return false;
        Player* a = Captain(mine);
        Player* b = Captain(theirs);
        if (!a || !b || a == b)
            return false;
        if (mine->GetMapId() == ARENA_MAP)
            return ArenaFoes(a, b);     // a match, whatever the factions
        if (DuelOpponent(a) == b)
            return true;
        if (DuelOpponent(a) || DuelOpponent(b))
            return false;       // a duel is left alone by everybody else
        return !Guarded(theirs) && NavalPvpOn() && a->GetTeamId() != b->GetTeamId() && !a->IsInSameRaidWith(b)
            && InWarZone(mine) && InWarZone(theirs);
    }

    // Player boats this boat may shoot at. Walks the map's own player list, so it stays on the map's thread.
    std::vector<Creature*> PlayerFoes(Creature* boat, float range)
    {
        std::vector<Creature*> found;
        if (!boat || !IsNavalSea(boat->GetMapId()))
            return found;
        for (MapReference const& ref : boat->GetMap()->GetPlayers())
        {
            Player* other = ref.GetSource();
            Unit* base = other ? other->GetVehicleBase() : nullptr;
            Creature* theirs = base ? base->ToCreature() : nullptr;
            if (theirs && theirs->IsAlive() && HullAI(theirs) && boat->InSamePhase(theirs) && boat->GetExactDist2d(theirs) <= range && BoatsAreFoes(boat, theirs))
                found.push_back(theirs);
        }
        return found;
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
        if (!creature || !IsNavalSea(creature->GetMapId()))
            return false;
        if (IsNavalShip(creature->GetEntry()))
            return true;
        return std::find(std::begin(NAVAL_BOSSES), std::end(NAVAL_BOSSES), creature->GetEntry()) != std::end(NAVAL_BOSSES);
    }

    // Every enemy ship (raider, gunboat, flagship) within range of the unit.
    std::list<Creature*> NavalShips(Unit* around, float range)
    {
        std::list<Creature*> ships;
        for (uint32 entry : NAVAL_SHIPS)
        {
            std::list<Creature*> some;
            around->GetCreatureListWithEntryInGrid(some, entry, range);
            ships.splice(ships.end(), some);
        }
        // NAVAL7B: in a match only the other team's ships are enemies.
        if (around->GetMapId() == ARENA_MAP)
            ships.remove_if([around](Creature* ship) { return !ArenaShipIsFoe(around, ship); });
        return ships;
    }

    // How far from its middle a player's shell still hurts a unit: small for most, the long hull for the flagship.
    float NavalShipReach(Unit const* unit)
    {
        if (unit->GetEntry() == NAVAL_FLAGSHIP)
            return float(NavalOption("FlagshipReach", 24));
        return std::min(unit->GetCombatReach(), 3.0f);
    }

    // Radius of an enemy's shell burst, before the target's hull bonus.
    uint32 EnemyBlast(uint32 entry)
    {
        switch (entry)
        {
            case 391:     return NavalOption("BlastMurkEye", 10);
            case 5343:    return NavalOption("BlastSharlai", 12);
            case 9190043: return NavalOption("BlastCaptain", 15);
            case NAVAL_GUNBOAT:  return NavalOption("BlastGunboat", 10);
            case NAVAL_FLAGSHIP: return NavalOption("BlastFlagship", 15);
            default:      return NavalOption("BlastPirate", 12);
        }
    }

    // How far above the water surface the red rings are placed (RebornBoat.Naval.RingLift, in tenths of a yard, default 3).
    // Rings sitting too close to the water plane are hidden by the water on this client; .boat ringtest shows five heights.
    inline float NavalRingLift()
    {
        return NavalOption("RingLift", 3) / 10.0f;
    }

    // Shells aimed where the boat will be: a red ring as wide as the danger, a shell flying to it, then the hit.
    // Sailing out of the ring before the shell lands avoids it.
    void NavalVolley(Creature* shooter, NavalHullAI* target, Creature* boat, uint32 power, float shiftX = 0.0f, float shiftY = 0.0f,
        bool announce = true)
    {
        // Bigger boats turn slower and offer more hull, so they are warned earlier.
        uint32 const warning = std::max<uint32>(1000, NavalBySize("WarningMs", target->naval.size, 1900, 2300, 2900));
        float const seconds = warning / 1000.0f;
        float const x = boat->GetPositionX() + target->naval.speedX * seconds + shiftX;
        float const y = boat->GetPositionY() + target->naval.speedY * seconds + shiftY;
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

        shooter->SummonGameObject(NAVAL_DANGER_FIRST + ring, x, y, z + NavalRingLift(), 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, (delay + 999) / 1000);
        shooter->m_Events.AddEventAtOffset([shooter, x, y, z]()
        {
            if (shooter->IsAlive() && shooter->IsInWorld())
                shooter->CastSpell(x, y, z, SPELL_NAVAL_GUN, true);   // only the picture: see spell_reborn_naval_gun
        }, Milliseconds(delay - flight));
        if (Player* captain = announce ? Captain(boat) : nullptr)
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
        uint32 const level = boat->GetMapId() == ARENA_MAP ? ARENA_LEVEL
            : std::min<uint32>(std::max<uint32>(shooter->GetLevel(), mine), mine + NavalOption("LevelGapCap", 10));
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
            if (struck && struck->naval.dodge && roll_chance_i(int32(struck->naval.dodge)))
            {
                if (Player* captain = Captain(hit))
                    ChatHandler(captain->GetSession()).SendNotification("闪避！炮弹偏了！");
                return;
            }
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
        {
            if (selected->IsAlive() && IsNavalEnemy(selected) && boat->GetExactDist2d(selected) <= range
                && (boat->GetMapId() != ARENA_MAP || ArenaShipIsFoe(boat, selected->ToCreature())))
                return selected->ToCreature();
            // NAVAL6A: a selected enemy captain (or the boat) shows that boat
            Unit* base = selected->ToPlayer() ? selected->GetVehicleBase() : selected;
            for (Creature* theirs : PlayerFoes(boat, range))
                if (theirs == base)
                    return theirs;
        }
        for (uint32 entry : NAVAL_BOSSES)
            if (Creature* boss = boat->FindNearestCreature(entry, range, true))
                if (boss->IsInCombat())
                    return boss;
        Creature* nearest = nullptr;
        for (Creature* ship : PlayerFoes(boat, range))   // NAVAL6A: player boats come first
            if (!nearest || boat->GetExactDist2d(ship) < boat->GetExactDist2d(nearest))
                nearest = ship;
        if (nearest)
            return nearest;
        for (Creature* ship : NavalShips(boat, range))
            if (ship->IsAlive() && (!nearest || boat->GetExactDist2d(ship) < boat->GetExactDist2d(nearest)))
                nearest = ship;
        return nearest;
    }

    void NavalFoes(Creature* boat, Player* captain);

    // SEA gear boostSeconds repairSeconds enemyPercent enemyLevel cannonRange gunRange minRange distance enemyName
    // (percent -1: no enemy)
    void NavalReport(NavalState const& naval, Creature* boat, Player* captain)
    {
        Creature* foe = NavalFoe(boat, captain);
        NavalFoes(boat, captain);
        std::string name = foe ? foe->GetNameForLocaleIdx(captain->GetSession()->GetSessionDbLocaleIndex()) : "";
        if (foe && HullAI(foe))     // NAVAL6A: a player boat is shown by its captain's name
            if (Player* enemy = Captain(foe))
                name = enemy->GetName();
        SendShop(captain, Acore::StringFormat("SEA\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}", naval.gear,
            (naval.boostMs + 999) / 1000, naval.repairTicks, foe ? int32(std::ceil(foe->GetHealthPct())) : -1,
            foe ? uint32(foe->GetLevel()) : 0u, uint32(NavalRange(naval, false)), uint32(NavalRange(naval, true)),
            uint32(NavalMinRange(naval, false)), foe ? uint32(boat->GetExactDist2d(foe)) : 0u, name));
    }

    // FOES bx:by TAB dx:dy:kind:id;...  every enemy ship within sight, relative to the boat (world axes), nearest first, for the minimap.
    void NavalFoes(Creature* boat, Player* captain)
    {
        if (boat->GetMapId() == ARENA_MAP)
        {
            ArenaRadar(boat, captain);
            return;
        }
        std::vector<std::pair<float, std::string>> found;
        for (Creature* ship : NavalShips(boat, float(NavalOption("FoeRange", 700))))
        {
            if (!ship->IsAlive())
                continue;
            uint32 const kind = ship->GetEntry() == NAVAL_FLAGSHIP ? 2 : ship->GetEntry() == NAVAL_GUNBOAT ? 1 : 0;
            found.emplace_back(boat->GetExactDist2d(ship), Acore::StringFormat("{}:{}:{}:{}",
                int32(ship->GetPositionX() - boat->GetPositionX()), int32(ship->GetPositionY() - boat->GetPositionY()), kind,
                uint32(ship->GetGUID().GetCounter())));
        }
        for (Creature* ship : PlayerFoes(boat, float(NavalOption("FoeRange", 700))))   // NAVAL6A
            found.emplace_back(boat->GetExactDist2d(ship), Acore::StringFormat("{}:{}:{}:{}",
                int32(ship->GetPositionX() - boat->GetPositionX()), int32(ship->GetPositionY() - boat->GetPositionY()), 1,
                uint32(ship->GetGUID().GetCounter())));
        std::sort(found.begin(), found.end());
        std::string list;
        for (size_t i = 0; i < found.size() && i < 14; ++i)
            list += (i ? ";" : "") + found[i].second;
        SendShop(captain, Acore::StringFormat("FOES\t{}:{}\t", int32(boat->GetPositionX()), int32(boat->GetPositionY())) + list);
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
        // NAVAL8A: the stock duel flag is only 50 yards wide; keep it between the two boats so the guns (up to 95) can be used.
        if (captain && captain->duel && captain->duel->Initiator == captain)
            if (Creature* foe = DuelBoat(boat))
                if (GameObject* flag = captain->GetMap()->GetGameObject(captain->GetGuidValue(PLAYER_DUEL_ARBITER)))
                    flag->GetMap()->GameObjectRelocation(flag, (boat->GetPositionX() + foe->GetPositionX()) / 2,
                        (boat->GetPositionY() + foe->GetPositionY()) / 2, flag->GetPositionZ(), flag->GetOrientation());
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
        else if (naval.calm >= 15 && !boat->IsInCombat() && boat->GetMapId() != ARENA_MAP)
            heal = boat->GetMaxHealth() / 50;
        if (heal && boat->GetHealth() < boat->GetMaxHealth())
            boat->ModifyHealth(int32(heal));

        NavalSpeed(boat, naval);

        if (!captain || !captain->IsAlive())
            return;

        // NAVAL6A: tell the captain when the boat crosses the war zone's edge; inside it the PvP flag stays up.
        bool const inWar = NavalPvpOn() && InWarZone(boat);
        if (inWar != naval.inWar)
        {
            naval.inWar = inWar;
            ChatHandler(captain->GetSession()).SendNotification(inWar ? "进入战区！敌对阵营的船可以向你开炮" : "离开战区，敌方玩家打不到你了");
        }
        if (inWar && !captain->duel)
            captain->UpdatePvP(true);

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
                    > blast + NavalShipReach(unit));
        });

        // NAVAL6A: only the duel opponent and war-zone enemies may be hit among player boats and their captains,
        // whatever the stock hostility says; those that may are targets even when it says they are friends.
        Creature* mine = GetCaster()->ToCreature();
        targets.remove_if([&](WorldObject* object)
        {
            Unit* unit = object->ToUnit();
            if (!unit)
                return false;
            Unit* base = unit->ToPlayer() ? unit->GetVehicleBase() : unit;
            Creature* theirs = base ? base->ToCreature() : nullptr;
            if (theirs && mine->GetMapId() == ARENA_MAP && IsNavalShip(theirs->GetEntry()))
                return !ArenaShipIsFoe(mine, theirs);
            return theirs && HullAI(theirs) && (unit->ToPlayer() || !BoatsAreFoes(mine, theirs));
        });
        for (Creature* foe : PlayerFoes(mine, 200.0f))
            if (caster->GetExactDist2d(foe) >= blind
                && foe->GetExactDist2d(fell->GetPositionX(), fell->GetPositionY()) <= blast + NavalShipReach(foe)
                && std::find(targets.begin(), targets.end(), foe) == targets.end())
                targets.push_back(foe);
        // NAVAL7B: an enemy computer ship may wear friendly colours, so the stock selection misses it.
        if (mine->GetMapId() == ARENA_MAP)
            for (Creature* ship : NavalShips(mine, 200.0f))
                if (ship->IsAlive() && caster->GetExactDist2d(ship) >= blind
                    && ship->GetExactDist2d(fell->GetPositionX(), fell->GetPositionY()) <= blast + NavalShipReach(ship)
                    && std::find(targets.begin(), targets.end(), ship) == targets.end())
                    targets.push_back(ship);
    }

    void Damage(SpellEffIndex /*effIndex*/)
    {
        NavalHullAI* ai = HullAI(GetCaster());
        if (!ai || !ai->naval.armed)
            return;

        uint32 const pct = (GetSpellInfo()->Id == SPELL_NAVAL_GUN_HIT ? NavalOption("GunPct", 10) : NavalOption("CannonPct", 60))
            * NavalBySize("Damage", ai->naval.size, 100, 135, 210) / 100;
        int32 value = int32(NavalUnitHealth(GetCaster()->GetLevel()) * pct / 100.0f * UpgradeFactor(ai->naval.cannon));
        // NAVAL6A: against a player boat the shell is measured by that hull, so levels do not decide the fight.
        Unit* hit = GetHitUnit();
        Creature* struck = hit ? hit->ToCreature() : nullptr;
        Player* victim = struck && HullAI(struck) ? Captain(struck) : nullptr;
        if (victim)
            value = int32(NavalUnitHealth(struck->GetMapId() == ARENA_MAP ? ARENA_LEVEL : victim->GetLevel()) * pct / 100.0f * UpgradeFactor(ai->naval.cannon)
                * NavalOption("PvpDamagePct", 100) / 100.0f);
        // NAVAL8A: a boat that is dueling the shooter is not sunk: it stops at 1 hp and the duel ends.
        Player* loser = nullptr;
        if (victim && DuelBoat(GetCaster()->ToCreature()) == hit)
        {
            loser = victim;
            int32 const room = int32(hit->GetHealth() / std::max(0.1f, (100 - std::min<uint32>(HullAI(struck)->naval.armor, 90)) / 100.0f)) - 1;
            if (value >= room)
            {
                value = std::max(room, 0);
                if (loser)
                    loser->m_Events.AddEventAtOffset([loser]() { loser->DuelComplete(DUEL_WON); }, 100ms);
            }
        }
        SetEffectValue(value);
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
            std::list<Creature*> ships = NavalShips(boat, range + 40.0f);   // beyond range: falls short
            for (Creature* theirs : PlayerFoes(boat, range + 40.0f))        // NAVAL6A: duel and war enemies
                ships.push_back(theirs);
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
        boat->SummonGameObject(NAVAL_RING_FIRST + best, dest.GetPositionX(), dest.GetPositionY(), height + NavalRingLift(),
            0.0f, 0.0f, 0.0f, 0.0f, 0.0f, uint32(flight) + 2);
    }

    // A pirate that sees a shell coming its way sometimes puts on a burst of speed.
    static void Warn(Creature* boat, WorldLocation const& dest)
    {
        for (Creature* ship : NavalShips(boat, 140.0f))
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
        if (Guarded(boat))                                  // NAVAL6B: firing gives up the relaunch guard
        {
            ai->naval.guardUntil = 0;
            if (Player* captain = Captain(boat))
                ChatHandler(captain->GetSession()).SendNotification("你开炮了，下水保护解除");
        }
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
// A hull as a fat line (a capsule): the ships bump against each other with this, not with their full model, whose
// sails and rigging stand well out from the water line.
struct Capsule
{
    float ax, ay, bx, by, r;
};

inline Capsule CapsuleOf(float x, float y, float orientation, float length, float width)
{
    float const r = std::max(1.5f, width * NavalOption("BumpWidthPct", 50) / 100.0f);
    float const half = std::max(0.0f, length * 0.5f - r);
    return { x - std::cos(orientation) * half, y - std::sin(orientation) * half,
        x + std::cos(orientation) * half, y + std::sin(orientation) * half, r };
}

// Distance between the two centre lines and the closest point on each (the crossing point when they cross).
inline float CapsuleGap(Capsule const& p, Capsule const& q, float& px, float& py, float& qx, float& qy)
{
    float const rx = p.bx - p.ax, ry = p.by - p.ay, sx = q.bx - q.ax, sy = q.by - q.ay;
    float const d = rx * sy - ry * sx;
    if (std::fabs(d) > 1e-5f)
    {
        float const t = ((q.ax - p.ax) * sy - (q.ay - p.ay) * sx) / d;
        float const u = ((q.ax - p.ax) * ry - (q.ay - p.ay) * rx) / d;
        if (t >= 0.0f && t <= 1.0f && u >= 0.0f && u <= 1.0f)
        {
            px = qx = p.ax + t * rx;
            py = qy = p.ay + t * ry;
            return 0.0f;
        }
    }

    auto onSegment = [](float x, float y, float ax, float ay, float bx, float by, float& cx, float& cy)
    {
        float const vx = bx - ax, vy = by - ay;
        float const len2 = vx * vx + vy * vy;
        float const k = len2 > 1e-6f ? std::min(1.0f, std::max(0.0f, ((x - ax) * vx + (y - ay) * vy) / len2)) : 0.0f;
        cx = ax + k * vx;
        cy = ay + k * vy;
        return std::hypot(x - cx, y - cy);
    };

    float best = 1e9f;
    for (int i = 0; i < 4; ++i)
    {
        float cx, cy;
        float const x = i == 0 ? p.ax : i == 1 ? p.bx : i == 2 ? q.ax : q.bx;
        float const y = i == 0 ? p.ay : i == 1 ? p.by : i == 2 ? q.ay : q.by;
        float const gap = i < 2 ? onSegment(x, y, q.ax, q.ay, q.bx, q.by, cx, cy) : onSegment(x, y, p.ax, p.ay, p.bx, p.by, cx, cy);
        if (gap < best)
        {
            best = gap;
            if (i < 2)
            {
                px = x; py = y; qx = cx; qy = cy;
            }
            else
            {
                qx = x; qy = y; px = cx; py = cy;
            }
        }
    }
    return best;
}

// The catalog boat whose size an enemy ship has.
inline uint32 HullSourceOf(uint32 entry)
{
    return entry == NAVAL_FLAGSHIP ? 9190068 : entry == NAVAL_GUNBOAT ? 9190064 : 9190005;
}

// Expedition difficulty and group size scale single ships: health percent, damage percent (by creature guid).
inline std::unordered_map<ObjectGuid, std::pair<uint32, uint32>>& ShipScales()
{
    static std::unordered_map<ObjectGuid, std::pair<uint32, uint32>> scales;
    return scales;
}

inline std::pair<uint32, uint32> ShipScaleOf(ObjectGuid guid)
{
    auto it = ShipScales().find(guid);
    return it == ShipScales().end() ? std::make_pair(100u, 100u) : it->second;
}

// What each kind of enemy ship does. All numbers can be changed in worldserver.conf.
struct ShipProfile
{
    float orbit;            // distance it keeps from its prey, plus the prey's own reach
    float range;            // how far it sees and shoots
    uint32 shotSeconds;     // seconds between volleys
    uint32 power;           // percent of one hull-point unit per shell
    uint32 health;          // hit points, in units of an ordinary creature's health at the captain's level
    bool salvo;             // three shells at once, spread along the prey's course
    bool dodges;            // sometimes bursts to full speed when a shell lands near
};

inline ShipProfile ProfileOf(uint32 entry)
{
    if (entry == NAVAL_FLAGSHIP)
        return { float(NavalOption("FlagshipOrbit", 70)), float(NavalOption("FlagshipRange", 120)),
            NavalOption("FlagshipShotSeconds", 6), NavalOption("FlagshipShotPower", 85), NavalOption("FlagshipHealth", 20), true, false };
    if (entry == NAVAL_GUNBOAT)
        return { float(NavalOption("GunboatOrbit", 30)), float(NavalOption("GunboatRange", 70)),
            NavalOption("GunboatShotSeconds", 3), NavalOption("GunboatShotPower", 60), NavalOption("GunboatHealth", 4), false, true };
    return { 40.0f, float(NavalOption("PirateRange", 90)), NavalOption("PirateShotSeconds", 4), NavalOption("PirateShotPower", 90),
        NavalOption("PirateHealth", 10), false, true };
}

struct npc_reborn_pirate_shipAI : public NullCreatureAI
{
    explicit npc_reborn_pirate_shipAI(Creature* creature) : NullCreatureAI(creature) { }

    void Reset() override
    {
        _target.Clear();
        _shot = 0;
        _dash = 0;
        _summoned = false;
        ClearMines();
        _ramState = 0;
        _mineTold = false;
        _ramNext = _mineNext = 0;
        Pace(1.0f);
        me->SetWaterWalking(true);
        me->SetDisableGravity(true);
        // The ship model carries no reach of its own; without this, shells must land on its very middle.
        bool const big = me->GetEntry() == NAVAL_FLAGSHIP;
        me->SetFloatValue(UNIT_FIELD_COMBATREACH, big ? 20.0f : 10.0f);
        me->SetFloatValue(UNIT_FIELD_BOUNDINGRADIUS, big ? 12.0f : 6.0f);
    }

    // True while the ship is winding up or running its ram charge: nobody else may steer it.
    bool RamBusy() const { return _ramState != 0; }

    void JustDied(Unit* killer) override
    {
        ShipScales().erase(me->GetGUID());
        ClearMines();
        if (Player* player = killer ? killer->GetCharmerOrOwnerPlayerOrPlayerItself() : nullptr)
            ChatHandler(player->GetSession()).SendSysMessage(me->GetEntry() == NAVAL_FLAGSHIP ? "黑帆旗舰被击沉了！" : "敌方海盗船被击沉了！");
        me->DespawnOrUnsummon(8s);
    }

    void UpdateAI(uint32 diff) override
    {
        if (_bump > diff)
            _bump -= diff;
        else
        {
            _bump = 250;
            Bump();
            Tricks();
        }

        if (_timer > diff)
        {
            _timer -= diff;
            return;
        }
        _timer = 1000;
        if (!me->IsAlive() || !NavalEnabled() || _ramState || me->HasUnitState(UNIT_STATE_STUNNED))
            return;

        ShipProfile const profile = ProfileOf(me->GetEntry());
        if (me->GetMapId() == ARENA_MAP)
        {
            ArenaDuty(profile);
            return;
        }
        float const range = profile.range;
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
            // A new fight: measure the ship against the captain and start whole. Changing targets in a fight does not heal.
            uint8 const level = captain->GetLevel();
            uint32 const health = NavalUnitHealth(level) * profile.health * ShipScaleOf(me->GetGUID()).first / 100;
            me->SetLevel(level, false);
            me->SetCreateHealth(health);
            me->SetMaxHealth(health);
            me->SetHealth(health);
            _shot = 2;
            ChatHandler(captain->GetSession()).SendNotification(me->GetEntry() == NAVAL_FLAGSHIP ? "黑帆旗舰出现了！" : "发现敌方海盗船！");
        }

        // The flagship calls two gunboats when it is half sunk.
        if (me->GetEntry() == NAVAL_FLAGSHIP && !_summoned && me->GetHealthPct() < float(NavalOption("FlagshipCallPct", 50)))
        {
            _summoned = true;
            for (int i = 0; i < 2; ++i)
            {
                float const angle = me->GetOrientation() + (i ? float(M_PI) / 2.0f : -float(M_PI) / 2.0f);
                me->SummonCreature(NAVAL_GUNBOAT, me->GetPositionX() + std::cos(angle) * 30.0f, me->GetPositionY() + std::sin(angle) * 30.0f,
                    me->GetPositionZ(), me->GetOrientation(), TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 600000);
            }
            ChatHandler(captain->GetSession()).SendNotification("旗舰放出了两艘炮艇！");
        }

        if (_dash && !--_dash)
            Pace(1.0f);
        Sail(boat, profile.orbit, _dash ? 0.8f : 0.35f);

        if (_shot)
            --_shot;
        else if (me->GetExactDist2d(boat) <= profile.range)
        {
            _shot = std::max<uint32>(2, profile.shotSeconds);
            if (profile.salvo)
                Salvo(ai, boat, profile.power * ShipScaleOf(me->GetGUID()).second / 100);
            else
                NavalVolley(me, ai, boat, profile.power * ShipScaleOf(me->GetGUID()).second / 100);
        }
    }

    void DoAction(int32 action) override
    {
        if (action != NAVAL_ACTION_DODGE || !ProfileOf(me->GetEntry()).dodges || _dash || _dodgeWait > GameTime::GetGameTime().count()
            || _target.IsEmpty())
            return;
        Creature* boat = ObjectAccessor::GetCreatureOrPetOrVehicle(*me, _target);
        if (!boat)
            return;

        _dodgeWait = GameTime::GetGameTime().count() + 6;
        _dash = 2;
        Pace(float(NavalOption("PirateDodgeSpeedPct", 250)) / 100.0f);
        Sail(boat, ProfileOf(me->GetEntry()).orbit, 0.8f);
        if (Player* captain = Captain(boat))
            ChatHandler(captain->GetSession()).SendNotification("敌舰加速规避！");
    }

private:
    // NAVAL7B: in a match the ship goes for the nearest enemy, a player's boat or another computer ship. Its health
    // was set when it was launched.
    void ArenaDuty(ShipProfile const& profile)
    {
        Creature* prey = _target.IsEmpty() ? nullptr : ObjectAccessor::GetCreatureOrPetOrVehicle(*me, _target);
        if (!prey || !ArenaShipIsFoe(me, prey) || me->GetExactDist2d(prey) > 150.0f)
            prey = ArenaPrey(me);
        if (!prey)
        {
            _target.Clear();
            return;
        }
        if (_target.IsEmpty())
            _shot = 2;
        _target = prey->GetGUID();
        if (_dash && !--_dash)
            Pace(1.0f);
        Sail(prey, profile.orbit, _dash ? 0.8f : 0.35f);

        if (_shot)
            --_shot;
        else if (me->GetExactDist2d(prey) <= profile.range)
        {
            _shot = std::max<uint32>(2, profile.shotSeconds);
            uint32 const power = profile.power * ShipScaleOf(me->GetGUID()).second / 100;
            if (NavalHullAI* ai = HullAI(prey))
                NavalVolley(me, ai, prey, power);
            else
                ShipShell(prey, power);
        }
    }

    // One computer ship shelling another: no red ring or warning, and two shells in three find their mark.
    void ShipShell(Creature* prey, uint32 power)
    {
        float const x = prey->GetPositionX();
        float const y = prey->GetPositionY();
        float const z = prey->GetPositionZ();
        uint32 const flight = uint32(me->GetExactDist2d(x, y) / 50.0f * 1000.0f);
        uint32 const delay = std::max<uint32>(1500, flight + 100);
        uint32 const weight = std::max<uint32>(1, NavalUnitHealth(ARENA_LEVEL) * power / 100);
        bool const lands = roll_chance_i(int32(NavalOption("ArenaAiAimPct", 66)));
        Creature* shooter = me;
        ObjectGuid const guid = prey->GetGUID();
        shooter->m_Events.AddEventAtOffset([shooter, x, y, z]()
        {
            if (shooter->IsAlive() && shooter->IsInWorld())
                shooter->CastSpell(x, y, z, SPELL_NAVAL_GUN, true);
        }, Milliseconds(delay - flight));
        shooter->m_Events.AddEventAtOffset([shooter, guid, x, y, z, weight, lands]()
        {
            if (!shooter->IsAlive() || !shooter->IsInWorld())
                return;
            shooter->CastSpell(x, y, z, NAVAL_SPLASH, true);
            Creature* hit = ObjectAccessor::GetCreatureOrPetOrVehicle(*shooter, guid);
            if (lands && hit && hit->IsAlive() && ArenaShipIsFoe(shooter, hit))
                Unit::DealDamage(shooter, hit, weight, nullptr, SPELL_DIRECT_DAMAGE, SPELL_SCHOOL_MASK_FIRE);
        }, Milliseconds(delay));
    }

    void ClearMines()
    {
        for (Mine const& mine : _mines)
            if (GameObject* ring = ObjectAccessor::GetGameObject(*me, mine.ring))
                ring->DespawnOrUnsummon();
        _mines.clear();
    }

    // Boats of players at the helm within range.
    std::vector<Creature*> BoatsNear(float x, float y, float range)
    {
        std::vector<Creature*> found;
        for (auto const& pair : me->GetMap()->GetPlayers())
        {
            Player* player = pair.GetSource();
            Creature* boat = player ? FindBoat(player) : nullptr;
            NavalHullAI* ai = HullAI(boat);
            if (!ai || !ai->naval.armed || !boat->IsAlive() || !me->InSamePhase(boat) || Captain(boat) != player
                || player->IsGameMaster())
                continue;
            if (boat->GetExactDist2d(x, y) <= range)
                found.push_back(boat);
        }
        return found;
    }

    // Hit a boat: the same damage rules as a shell (level gap cap, hull armor).
    void Strike(Creature* boat, uint32 power)
    {
        power = power * ShipScaleOf(me->GetGUID()).second / 100;
        Player* sailor = Captain(boat);
        uint32 const mine = sailor ? sailor->GetLevel() : boat->GetLevel();
        uint32 const level = std::min<uint32>(std::max<uint32>(me->GetLevel(), mine), mine + NavalOption("LevelGapCap", 10));
        uint32 const weight = std::max<uint32>(1, NavalUnitHealth(uint8(std::min<uint32>(level, 80))) * power / 100);
        NavalHullAI const* struck = HullAI(boat);
        uint32 const shown = weight * (100 - std::min<uint32>(struck ? struck->naval.armor : 0, 90)) / 100;
        if (SpellInfo const* splash = sSpellMgr->GetSpellInfo(NAVAL_SPLASH))
            me->SendSpellNonMeleeDamageLog(boat, splash, std::max<uint32>(1, shown), SPELL_SCHOOL_MASK_FIRE, 0, 0, false, 0);
        Unit::DealDamage(me, boat, weight, nullptr, SPELL_DIRECT_DAMAGE, SPELL_SCHOOL_MASK_FIRE);
    }

    // Every 250 ms: the flagship's own tricks (mines laid behind it, and the ram charge).
    void Tricks()
    {
        if (me->GetEntry() != NAVAL_FLAGSHIP || !me->IsAlive() || !NavalEnabled())
            return;
        uint32 const now = uint32(GameTime::GetGameTimeMS().count());
        auto due = [now](uint32 at) { return int32(now - at) >= 0; };

        // Mines: blow up under a boat, or go out after a while.
        for (auto it = _mines.begin(); it != _mines.end();)
        {
            bool gone = due(it->until);
            if (!gone)
                for (Creature* boat : BoatsNear(it->x, it->y, float(NavalOption("MineRadius", 9))))
                {
                    me->CastSpell(it->x, it->y, it->z, NAVAL_SPLASH, true);
                    Strike(boat, NavalOption("MinePower", 45));
                    if (Player* captain = Captain(boat))
                        ChatHandler(captain->GetSession()).SendNotification("触雷了！");
                    gone = true;
                    break;
                }
            if (gone)
            {
                if (GameObject* ring = ObjectAccessor::GetGameObject(*me, it->ring))
                    ring->DespawnOrUnsummon();
                it = _mines.erase(it);
            }
            else
                ++it;
        }

        Creature* prey = _target.IsEmpty() ? nullptr : ObjectAccessor::GetCreatureOrPetOrVehicle(*me, _target);
        Player* captain = prey ? Captain(prey) : nullptr;
        if (!prey || !captain || !prey->IsAlive())
        {
            if (_ramState)
            {
                _ramState = 0;
                Pace(1.0f);
            }
            return;
        }

        // Lay a mine astern now and then.
        if (!_ramState && due(_mineNext) && _mines.size() < NavalOption("MineMax", 4))
        {
            _mineNext = now + NavalOption("MineSeconds", 16) * 1000;
            float const back = me->GetOrientation() + float(M_PI);
            float const x = me->GetPositionX() + std::cos(back) * 20.0f;
            float const y = me->GetPositionY() + std::sin(back) * 20.0f;
            float const z = me->GetPositionZ();
            uint32 const life = NavalOption("MineSeconds", 16) * NavalOption("MineMax", 4);
            GameObject* ring = me->SummonGameObject(NAVAL_DANGER_FIRST, x, y, z + NavalRingLift(), 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, life);
            _mines.push_back({ x, y, z, now + life * 1000, ring ? ring->GetGUID() : ObjectGuid::Empty });
            if (!_mineTold)
            {
                _mineTold = true;
                ChatHandler(captain->GetSession()).SendNotification("旗舰在身后布下了水雷（红圈），绕开！");
            }
        }

        // Ram charge: lock the spot, wind up, then run through it.
        if (_ramState == 0)
        {
            float const dist = me->GetExactDist2d(prey);
            if (due(_ramNext) && dist >= 30.0f && dist <= float(NavalOption("RamRange", 140)))
            {
                _ramNext = now + NavalOption("RamSeconds", 22) * 1000;
                uint32 const windup = NavalOption("RamWindupMs", 2200);
                float const tx = prey->GetPositionX();
                float const ty = prey->GetPositionY();
                float const lead = me->GetAngle(tx, ty);
                _ramState = 1;
                _ramUntil = now + windup;
                _rammed.clear();
                me->StopMoving();
                me->GetMotionMaster()->Clear();
                me->SetFacingTo(lead);
                me->SummonGameObject(NAVAL_DANGER_FIRST + 3, tx, ty, me->GetPositionZ() + NavalRingLift(), 0.0f, 0.0f, 0.0f, 0.0f, 0.0f,
                    (windup + 3500) / 1000);
                ChatHandler(captain->GetSession()).SendNotification("旗舰锁定了你的船，正在蓄力撞角冲锋！横向驶离红圈！");
                float const relative = Position::NormalizeOrientation(prey->GetAngle(me) - prey->GetOrientation());
                (void)relative;
                SendShop(captain, Acore::StringFormat("WARN\t{}\t{}", windup, 1 + uint32(Position::NormalizeOrientation(
                    prey->GetAngle(tx, ty) - prey->GetOrientation()) / (float(M_PI) / 2.0f) + 0.5f) % 4));
                _ramX = tx;
                _ramY = ty;
            }
        }
        else if (_ramState == 1 && due(_ramUntil))
        {
            float const lead = me->GetAngle(_ramX, _ramY);
            float const length = me->GetExactDist2d(_ramX, _ramY) + float(NavalOption("RamOvershoot", 40));
            float const factor = float(NavalOption("RamSpeedPct", 350)) / 100.0f;
            Pace(factor);
            me->GetMotionMaster()->MovePoint(3, me->GetPositionX() + std::cos(lead) * length, me->GetPositionY() + std::sin(lead) * length,
                me->GetHomePosition().GetPositionZ(), FORCED_MOVEMENT_NONE, 0.f, 0.f, false);
            float const speed = std::max(1.0f, me->GetCreatureTemplate()->speed_run * 7.0f * factor);
            _ramState = 2;
            _ramUntil = now + uint32(length / speed * 1000.0f) + 300;
        }
        else if (_ramState == 2)
        {
            for (Creature* boat : BoatsNear(me->GetPositionX(), me->GetPositionY(), float(NavalOption("RamHitRadius", 14))))
                if (_rammed.insert(boat->GetGUID()).second)
                {
                    Strike(boat, NavalOption("RamPower", 150));
                    if (NavalOption("BumpKnock", 0)) boat->KnockbackFrom(me->GetPositionX(), me->GetPositionY(), 24.0f, 0.0f);
                    if (Player* hit = Captain(boat))
                        ChatHandler(hit->GetSession()).SendNotification("被旗舰撞角撞中了！");
                }
            if (due(_ramUntil))
            {
                _ramState = 0;
                Pace(1.0f);
                _rammed.clear();
            }
        }
    }

    // The player's ram: a moving boat that runs into this ship hurts it and stuns it for a moment (once per few seconds).
    void RamStrike(Creature* boat, NavalHullAI* ai, Player* player, uint32 now)
    {
        float const speed = std::sqrt(ai->naval.speedX * ai->naval.speedX + ai->naval.speedY * ai->naval.speedY);
        uint32& hitAt = _rammedAt[boat->GetGUID()];
        if (speed < float(NavalOption("RamMinSpeed", 4)) || now - hitAt < NavalOption("RamCooldownMs", 3000))
            return;
        hitAt = now;

        Hull const* hull = FindHull(boat->GetEntry());
        if (!hull)
            return;
        NavalUpgrade upgrade;
        upgrade.ram = ai->naval.ram;
        NavalStats const stats = StatsOf(*hull, upgrade, me->GetMapId() == ARENA_MAP ? ARENA_LEVEL : player->GetLevel());
        uint32 stun = stats.stunMs;
        if (me->GetEntry() == NAVAL_FLAGSHIP)
            stun /= 2;                                   // the big ship shrugs it off
        if (SpellInfo const* splash = sSpellMgr->GetSpellInfo(NAVAL_SPLASH))
            boat->SendSpellNonMeleeDamageLog(me, splash, std::max<uint32>(1, stats.ramDamage), SPELL_SCHOOL_MASK_NORMAL, 0, 0, false, 0);
        Unit::DealDamage(boat, me, stats.ramDamage, nullptr, SPELL_DIRECT_DAMAGE, SPELL_SCHOOL_MASK_NORMAL);
        if (me->IsAlive())
        {
            me->StopMoving();
            me->SetControlled(true, UNIT_STATE_STUNNED);
            me->m_Events.AddEventAtOffset([ship = me]()
            {
                if (ship->IsAlive())
                    ship->SetControlled(false, UNIT_STATE_STUNNED);
            }, Milliseconds(stun));
        }
        ChatHandler(player->GetSession()).SendNotification("撞角命中！造成 {} 伤害，敌船眩晕 {:.1f} 秒", stats.ramDamage, stun / 1000.0f);
    }

    // The enemy ship is not allowed to sit inside the player's hull either: it is moved out along the line from the
    // player's contact point to its own, so it can no longer sail straight through a big boat (NAVAL5C).
    void PushOut(float myX, float myY, float theirX, float theirY, float overlap)
    {
        if (!NavalOption("EnemySolid", 1))
            return;
        float dx = myX - theirX, dy = myY - theirY;
        float length = std::hypot(dx, dy);
        if (length < 0.01f)
        {
            dx = std::cos(me->GetOrientation() + float(M_PI));
            dy = std::sin(me->GetOrientation() + float(M_PI));
            length = 1.0f;
        }
        float const shift = std::min(12.0f, overlap + 0.5f);
        me->NearTeleportTo(me->GetPositionX() + dx / length * shift, me->GetPositionY() + dy / length * shift,
            me->GetPositionZ(), me->GetOrientation());
    }

    // Ships are not solid in this game, so the hull is made solid by hand: a boat that runs into this ship is thrown
    // back out, away from the hull.
    void Bump()
    {
        if (!me->IsAlive() || !NavalEnabled() || !NavalOption("Bump", 1))
            return;
        Hull const* mine = FindHull(HullSourceOf(me->GetEntry()));
        if (!mine)
            return;

        Capsule const own = CapsuleOf(me->GetPositionX(), me->GetPositionY(), me->GetOrientation(), mine->length, mine->width);
        uint32 const now = uint32(GameTime::GetGameTimeMS().count());
        for (auto const& pair : me->GetMap()->GetPlayers())
        {
            Player* player = pair.GetSource();
            Creature* boat = player ? FindBoat(player) : nullptr;
            NavalHullAI* ai = HullAI(boat);
            if (!ai || !ai->naval.armed || !boat->IsAlive() || !me->InSamePhase(boat) || Captain(boat) != player
                || me->GetExactDist2d(boat) > 220.0f || (me->GetMapId() == ARENA_MAP && !ArenaShipIsFoe(boat, me)))
                continue;
            Hull const* other = FindHull(boat->GetEntry());
            if (!other)
                continue;

            Capsule const theirs = CapsuleOf(boat->GetPositionX(), boat->GetPositionY(), boat->GetOrientation(), other->length, other->width);
            float px, py, qx, qy;
            float const gap = CapsuleGap(own, theirs, px, py, qx, qy);
            float const touch = own.r + theirs.r;
            if (gap >= touch)
                continue;

            uint32& last = _bumped[boat->GetGUID()];
            if (now - last < 600)
                continue;
            last = now;
            if (NavalOption("BumpKnock", 0)) boat->KnockbackFrom(px, py, std::min(18.0f, float(NavalOption("BumpSpeed", 8)) + (touch - gap) * 0.8f), 0.0f);
            RamStrike(boat, ai, player, now);
            PushOut(px, py, qx, qy, touch - gap);
            if (now - _bumpTold > 3000)
            {
                _bumpTold = now;
                ChatHandler(player->GetSession()).SendNotification("撞上敌船了！");
            }
        }
    }

    // Three shells at once: one where the boat will be and one either side of it along its course (or across the
    // line of fire when it lies still). Slowing or speeding up a little is not enough to get clear.
    void Salvo(NavalHullAI* ai, Creature* boat, uint32 power)
    {
        float vx = ai->naval.speedX;
        float vy = ai->naval.speedY;
        float const speed = std::sqrt(vx * vx + vy * vy);
        if (speed > 1.0f)
        {
            vx /= speed;
            vy /= speed;
        }
        else
        {
            float const bearing = me->GetAngle(boat);
            vx = -std::sin(bearing);
            vy = std::cos(bearing);
        }
        float const gap = float(NavalOption("SalvoGap", 24));
        NavalVolley(me, ai, boat, power);
        NavalVolley(me, ai, boat, power, vx * gap, vy * gap, false);
        NavalVolley(me, ai, boat, power, -vx * gap, -vy * gap, false);
        if (Player* captain = Captain(boat))
            ChatHandler(captain->GetSession()).SendNotification("旗舰齐射！三发炮弹！");
    }

    // Sail to a point on a circle around the prey, a little further round than the ship is now.
    void Sail(Creature* boat, float distance, float step)
    {
        // never aim at a point inside the player's hull: keep at least half of both hulls plus a margin away
        float orbit = distance + boat->GetCombatReach();
        if (Hull const* mine = FindHull(HullSourceOf(me->GetEntry())))
            if (Hull const* other = FindHull(boat->GetEntry()))
                orbit = std::max(orbit, (mine->length + other->length) * 0.35f + 4.0f);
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
            if (!ai || !ai->naval.armed || !boat->IsAlive() || !me->InSamePhase(boat) || Captain(boat) != player
                || player->IsGameMaster())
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
        _summoned = false;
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
    bool _summoned = false;
    uint32 _bump = 250;
    // Flagship tricks: ram charge and floating mines.
    struct Mine { float x, y, z; uint32 until; ObjectGuid ring; };
    std::vector<Mine> _mines;
    uint32 _ramState = 0;           // 0 idle, 1 winding up, 2 charging
    uint32 _ramUntil = 0;
    uint32 _ramNext = 0;
    float _ramX = 0.0f;
    float _ramY = 0.0f;
    uint32 _mineNext = 0;
    bool _mineTold = false;
    std::unordered_set<ObjectGuid> _rammed;
    uint32 _bumpTold = 0;
    std::unordered_map<ObjectGuid, uint32> _bumped;
    std::unordered_map<ObjectGuid, uint32> _rammedAt;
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
