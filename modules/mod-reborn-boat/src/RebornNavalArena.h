/*
 * NAVAL7A/7B: the sea arena. 1v1, 2v2 and 5v5 queues (alone or as a party; computer ships take the empty places,
 * on either side), 1v1 invitations, and the match.
 * Included by RebornBoat.cpp at file scope, after RebornNavalExpedition.h; no includes of its own.
 *
 * Every match has its own phase on the arena map, so any number of them run side by side without seeing each other.
 * Everything that moves players happens in the world update, while no map is being updated; the map threads only
 * ask "who may shoot whom" and report a boat that is beaten.
 */

namespace
{
    constexpr float ARENA_START = 100.0f;       // each side starts this far from the middle: 200 yards apart

    enum class ArenaState { Arriving, Countdown, Fighting, Over };

    // A player in a match. `out`: beaten (afloat at 1 hit point) or gone; such a boat neither shoots nor is shot at.
    struct ArenaSide
    {
        ObjectGuid player;
        std::string name;
        uint32 team = 0;
        WorldLocation home;
        bool hadBoat = false;
        float hull = 100.0f;                    // hull percent of the boat left at home
        bool ready = false;
        bool out = false;
        bool gone = false;                      // left the arena or deserted: counts as a loss
        bool told = false;                      // the others have heard that this boat is out
        uint32 arrived = 0;
        uint32 absent = 0;
        uint32 outside = 0;
    };

    // A computer ship filling a place.
    struct ArenaShipSlot
    {
        ObjectGuid guid;
        uint32 team = 0;
        uint32 place = 0;
    };

    struct ArenaMatch
    {
        ArenaState state = ArenaState::Arriving;
        uint32 phase = 0;
        uint32 bracket = 1;                     // places per team
        std::vector<ArenaSide> sides;
        std::vector<ArenaShipSlot> ships;
        bool ranked = false;
        uint32 age = 0;                         // seconds in the current state
        bool decided = false;                   // a team has nothing left: no more damage
    };

    struct ArenaReturn
    {
        ObjectGuid player;
        uint32 mapId = 0;
        float hull = 100.0f;
        uint32 tries = 0;
        uint32 arrived = 0;
    };

    // One entry in the queue: a player alone, or a party that stays together.
    struct ArenaTicket
    {
        uint32 bracket = 1;
        std::vector<ObjectGuid> players;
        uint32 waited = 0;
    };

    // Recursive: moving a player or launching a boat runs hooks that ask about matches again.
    std::recursive_mutex sArenaLock;
    std::vector<std::unique_ptr<ArenaMatch>> sMatches;
    std::vector<ArenaTicket> sArenaQueue;
    std::unordered_map<ObjectGuid, std::pair<ObjectGuid, time_t>> sInvites; // invited -> inviter, until
    std::vector<ArenaReturn> sReturns;

    bool ArenaReady()
    {
        return NavalEnabled() && NavalOption("ArenaEnable", 1) && sMapStore.LookupEntry(ARENA_MAP);
    }

    // Caller holds sArenaLock.
    ArenaMatch* MatchOf(ObjectGuid guid, ArenaSide** found = nullptr)
    {
        if (!guid.IsEmpty())
            for (auto const& match : sMatches)
                for (ArenaSide& side : match->sides)
                    if (side.player == guid)
                    {
                        if (found)
                            *found = &side;
                        return match.get();
                    }
        return nullptr;
    }

    bool ArenaBusy(ObjectGuid guid)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        return MatchOf(guid) != nullptr;
    }

    // Through the map, not a player: ships must be found after everybody who summoned them has left.
    Creature* ArenaCreature(ObjectGuid guid)
    {
        Map* map = sMapMgr->FindBaseNonInstanceMap(ARENA_MAP);
        return map && !guid.IsEmpty() ? map->GetCreature(guid) : nullptr;
    }

    // Is anything of this team still fighting? Caller holds sArenaLock.
    bool ArenaTeamAfloat(ArenaMatch const& match, uint32 team)
    {
        for (ArenaSide const& side : match.sides)
            if (side.team == team && !side.out)
                return true;
        for (ArenaShipSlot const& slot : match.ships)
            if (slot.team == team)
                if (Creature* ship = ArenaCreature(slot.guid))
                    if (ship->IsAlive())
                        return true;
        return false;
    }

    // The team of a player boat or computer ship still in this fight, -1 otherwise. Caller holds sArenaLock.
    int32 ArenaTeamOf(ArenaMatch const& match, Unit* unit)
    {
        Creature* creature = unit ? unit->ToCreature() : nullptr;
        if (!creature || !creature->IsAlive())
            return -1;
        for (ArenaShipSlot const& slot : match.ships)
            if (slot.guid == creature->GetGUID())
                return int32(slot.team);
        if (Player* captain = Captain(creature))
            for (ArenaSide const& side : match.sides)
                if (side.player == captain->GetGUID())
                    return side.out ? -1 : int32(side.team);
        return -1;
    }

    // May the one hurt the other? Each match has its own phase.
    bool ArenaShipIsFoe(Unit* around, Creature* other)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        for (auto const& match : sMatches)
        {
            if (match->phase != around->GetPhaseMask() || match->state != ArenaState::Fighting || match->decided)
                continue;
            int32 const mine = ArenaTeamOf(*match, around);
            int32 const theirs = ArenaTeamOf(*match, other);
            return mine >= 0 && theirs >= 0 && mine != theirs;
        }
        return false;
    }

    bool ArenaFoes(Player* a, Player* b)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        ArenaSide* mine = nullptr;
        ArenaSide* theirs = nullptr;
        ArenaMatch* match = MatchOf(a->GetGUID(), &mine);
        return match && match->state == ArenaState::Fighting && !match->decided && MatchOf(b->GetGUID(), &theirs) == match
            && mine->team != theirs->team && !mine->out && !theirs->out;
    }

    // The nearest enemy a computer ship can go after.
    Creature* ArenaPrey(Creature* hunter)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        Creature* best = nullptr;
        for (auto const& match : sMatches)
        {
            if (match->phase != hunter->GetPhaseMask() || match->state != ArenaState::Fighting || match->decided)
                continue;
            int32 const mine = ArenaTeamOf(*match, hunter);
            if (mine < 0)
                break;
            auto consider = [&](Creature* other)
            {
                int32 const theirs = ArenaTeamOf(*match, other);
                if (theirs >= 0 && theirs != mine && (!best || hunter->GetExactDist2d(other) < hunter->GetExactDist2d(best)))
                    best = other;
            };
            for (ArenaShipSlot const& slot : match->ships)
                if (Creature* ship = ArenaCreature(slot.guid))
                    consider(ship);
            for (ArenaSide const& side : match->sides)
                if (Player* player = ObjectAccessor::FindPlayer(side.player))
                    if (player->IsInWorld() && player->GetMapId() == ARENA_MAP)
                        if (Creature* boat = FindBoat(player))
                            consider(boat);
        }
        return best;
    }

    // A player boat on the arena map takes a hit: nothing before the start, after the end or once beaten, and the
    // last blow leaves it afloat with 1 hit point, out of the fight.
    void ArenaHit(Creature* boat, ObjectGuid owner, uint32& damage)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        ArenaSide* side = nullptr;
        ArenaMatch* match = MatchOf(owner, &side);
        if (!match)
            return;                             // somebody exploring the map with a GM boat
        if (match->state != ArenaState::Fighting || match->decided || side->out)
            damage = 0;
        else if (damage >= boat->GetHealth())
        {
            damage = boat->GetHealth() ? boat->GetHealth() - 1 : 0;
            side->out = true;
            if (!ArenaTeamAfloat(*match, side->team))
                match->decided = true;
        }
    }

    void ArenaTell(Player* player, std::string const& text)
    {
        ChatHandler handler(player->GetSession());
        handler.SendSysMessage(text);
        handler.SendNotification(std::string_view(text));
    }

    // AQ 1 <seconds waited> <seconds before computer ships step in> <bracket> / AQ 0. The window counts on.
    void ArenaQueueState(Player* player, bool queued, uint32 waited = 0, uint32 bracket = 1)
    {
        SendShop(player, queued ? Acore::StringFormat("AQ\t1\t{}\t{}\t{}", waited, NavalOption("ArenaAiWaitSeconds", 20), bracket)
            : std::string("AQ\t0"));
    }

    // Why this player cannot be taken to the arena now, or nullptr.
    char const* ArenaRefusal(Player* player)
    {
        if (!player->IsAlive())
            return "死亡状态不能进入竞技海域。";
        if (player->IsInCombat())
            return "战斗中不能进入竞技海域。";
        if (player->IsInFlight() || player->IsBeingTeleported() || player->GetTransport())
            return "飞行、传送或乘坐交通工具时不能进入竞技海域。";
        if (player->GetMap()->Instanceable())
            return "在副本和战场里不能进入竞技海域。";
        if (player->duel)
            return "决斗中不能进入竞技海域。";
        if (player->GetVehicle() && !HullAI(player->GetVehicleBase()))
            return "请先离开现在的载具。";
        if (player->GetMapId() == ARENA_MAP)
            return "你已经在竞技海域里了。";
        if (RecallLockLeft(player))
            return "刚被敌方玩家击中，暂时不能离开。";
        return nullptr;
    }

    std::vector<ArenaTicket>::iterator TicketOf(ObjectGuid guid)
    {
        return std::find_if(sArenaQueue.begin(), sArenaQueue.end(), [guid](ArenaTicket const& ticket)
        {
            return std::find(ticket.players.begin(), ticket.players.end(), guid) != ticket.players.end();
        });
    }

    // Takes the whole entry holding this player out of the queue and tells its members.
    bool DropFromQueue(ObjectGuid guid, char const* why = nullptr)
    {
        auto itr = TicketOf(guid);
        if (itr == sArenaQueue.end())
            return false;
        std::vector<ObjectGuid> const members = itr->players;
        sArenaQueue.erase(itr);
        for (ObjectGuid const& member : members)
            if (Player* player = ObjectAccessor::FindPlayer(member))
            {
                ArenaQueueState(player, false);
                if (why)
                    ArenaTell(player, why);
            }
        return true;
    }

    void ArenaJoin(Player* player, uint32 bracket)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        if (bracket != 2 && bracket != 5)
            bracket = 1;
        if (!ArenaReady())
        {
            ArenaTell(player, "海战竞技场没有开放（服务端缺少地图 12901 或已在配置里关闭）。");
            return;
        }
        if (MatchOf(player->GetGUID()))
            return;
        auto const already = TicketOf(player->GetGUID());
        if (already != sArenaQueue.end())
        {
            ArenaQueueState(player, true, already->waited, already->bracket);
            ArenaTell(player, Acore::StringFormat("你已经在 {}v{} 队列里了。", already->bracket, already->bracket));
            return;
        }

        // The real players of a party queue together; playerbots do not sail and are left out.
        std::vector<Player*> party;
        if (Group* group = player->GetGroup())
            for (GroupReference* ref = group->GetFirstMember(); ref; ref = ref->next())
                if (Player* member = ref->GetSource())
                    if (!member->GetSession()->IsBot())
                        party.push_back(member);
        if (party.size() <= 1)
            party = { player };
        else if (player->GetGroup()->GetLeaderGUID() != player->GetGUID())
        {
            ArenaTell(player, "组队排队请让队长来点。");
            return;
        }
        if (party.size() > bracket)
        {
            ArenaTell(player, Acore::StringFormat("队伍里有 {} 名玩家，排不了 {}v{}。", party.size(), bracket, bracket));
            return;
        }
        for (Player* member : party)
        {
            char const* why = ArenaRefusal(member);
            if (!why && (MatchOf(member->GetGUID()) || TicketOf(member->GetGUID()) != sArenaQueue.end()))
                why = "已经在队列或比赛中。";
            if (why)
            {
                ArenaTell(player, Acore::StringFormat("{}：{}", member->GetName(), why));
                return;
            }
        }

        ArenaTicket ticket;
        ticket.bracket = bracket;
        for (Player* member : party)
        {
            ticket.players.push_back(member->GetGUID());
            ArenaQueueState(member, true, 0, bracket);
            ArenaTell(member, Acore::StringFormat("已加入海战 {}v{} 队列。{} 秒内人数不够时由电脑战船补位。", bracket, bracket,
                NavalOption("ArenaAiWaitSeconds", 20)));
        }
        sArenaQueue.push_back(std::move(ticket));
    }

    void ArenaLeave(Player* player)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        bool const was = DropFromQueue(player->GetGUID(), "已退出海战队列。");
        ArenaQueueState(player, false);
        if (!was && player->GetMapId() == ARENA_MAP && !MatchOf(player->GetGUID()) && !player->IsInCombat())
        {
            // Stranded on the arena without a match: back to the hearthstone's home.
            RemoveBoat(player);
            player->SetPhaseMask(uint32(PHASEMASK_NORMAL), true);
            player->TeleportTo(player->m_homebindMapId, player->m_homebindX, player->m_homebindY, player->m_homebindZ,
                player->GetOrientation());
        }
    }

    void ArenaInvite(Player* player)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        Unit* selected = player->GetSelectedUnit();
        Creature* boat = selected ? selected->ToCreature() : nullptr;
        Player* target = boat && HullAI(boat) ? Captain(boat) : (selected ? selected->ToPlayer() : nullptr);
        if (!ArenaReady())
            ArenaTell(player, "海战竞技场没有开放。");
        else if (!target || target == player)
            ArenaTell(player, "先点选一位玩家（或他的船）。");
        else if (target->GetSession()->IsBot())
            ArenaTell(player, "机器人不会接受邀请。想和电脑打，直接排 1v1 队列。");
        else if (MatchOf(player->GetGUID()) || MatchOf(target->GetGUID()))
            ArenaTell(player, "有一方正在比赛中。");
        else if (char const* why = ArenaRefusal(player))
            ArenaTell(player, why);
        else
        {
            sInvites[target->GetGUID()] = { player->GetGUID(), GameTime::GetGameTime().count() + 30 };
            SendShop(target, Acore::StringFormat("AINV\t{}", player->GetName()));
            ArenaTell(target, Acore::StringFormat("{} 邀请你到竞技海域比一场（30 秒内有效）。输入 .boat arena accept 接受。",
                player->GetName()));
            ArenaTell(player, Acore::StringFormat("已邀请 {}。", target->GetName()));
        }
    }

    uint32 FreeArenaPhase()
    {
        // Low phases belong to quest content and its scripts; matches start well above them.
        for (uint32 bit = 8; bit < 31; ++bit)
        {
            uint32 const phase = 1u << bit;
            if (std::none_of(sMatches.begin(), sMatches.end(), [phase](auto const& m) { return m->phase == phase; }))
                return phase;
        }
        return 0;
    }

    // Where a team's n-th place starts: two lines facing each other, 200 yards apart.
    void ArenaSpot(uint32 bracket, uint32 team, uint32 place, float& x, float& y, float& facing)
    {
        x = team ? -ARENA_START : ARENA_START;
        y = (float(place) - (bracket - 1) / 2.0f) * 35.0f;
        facing = team ? 0.0f : float(M_PI);
    }

    void ArenaDepart(ArenaMatch& match, Player* player, uint32 team, uint32 place)
    {
        ArenaSide side;
        side.player = player->GetGUID();
        side.name = player->GetName();
        side.team = team;
        side.home = player->GetWorldLocation();
        if (Creature* boat = FindBoat(player))
        {
            side.hadBoat = true;
            side.hull = boat->GetHealthPct();
            RemoveBoat(player);
        }
        match.sides.push_back(side);
        float x, y, facing;
        ArenaSpot(match.bracket, team, place, x, y, facing);
        player->TeleportTo(ARENA_MAP, x, y, 0.5f, facing);
    }

    // Empty places in either team are filled by computer ships.
    bool ArenaStart(uint32 bracket, std::vector<Player*> const (&teams)[2], bool ranked)
    {
        uint32 const phase = FreeArenaPhase();
        if (!phase || teams[0].empty())
            return false;
        for (auto const& team : teams)
            for (Player* player : team)
                DropFromQueue(player->GetGUID());

        sMatches.push_back(std::make_unique<ArenaMatch>());
        ArenaMatch& match = *sMatches.back();
        match.phase = phase;
        match.bracket = bracket;
        match.ranked = ranked;
        for (uint32 team = 0; team < 2; ++team)
            for (uint32 place = uint32(teams[team].size()); place < bracket; ++place)
                match.ships.push_back({ ObjectGuid::Empty, team, place });
        for (uint32 team = 0; team < 2; ++team)
        {
            std::string against;
            for (Player* enemy : teams[1 - team])
                against += (against.empty() ? "" : "、") + enemy->GetName();
            if (teams[1 - team].size() < bracket)
                against += Acore::StringFormat("{}电脑战船 x{}", against.empty() ? "" : "、", bracket - teams[1 - team].size());
            for (uint32 place = 0; place < teams[team].size(); ++place)
            {
                ArenaTell(teams[team][place], Acore::StringFormat("{}v{}，对手：{}。正在前往竞技海域。", bracket, bracket, against));
                ArenaDepart(match, teams[team][place], team, place);
            }
        }
        return true;
    }

    void ArenaAccept(Player* player, bool yes)
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);
        auto itr = sInvites.find(player->GetGUID());
        if (itr == sInvites.end() || itr->second.second < GameTime::GetGameTime().count())
        {
            ArenaTell(player, "没有等待中的邀请。");
            return;
        }
        Player* inviter = ObjectAccessor::FindPlayer(itr->second.first);
        sInvites.erase(itr);
        if (!yes)
        {
            if (inviter)
                ArenaTell(inviter, Acore::StringFormat("{} 拒绝了邀请。", player->GetName()));
            return;
        }
        if (!inviter || MatchOf(inviter->GetGUID()) || MatchOf(player->GetGUID()))
        {
            ArenaTell(player, "对方已经不在了或正在比赛中。");
            return;
        }
        for (Player* side : { player, inviter })
            if (char const* why = ArenaRefusal(side))
            {
                ArenaTell(side, why);
                ArenaTell(side == player ? inviter : player, Acore::StringFormat("{} 现在不能进场。", side->GetName()));
                return;
            }
        std::vector<Player*> const teams[2] = { { inviter }, { player } };
        ArenaStart(1, teams, false);
    }

    void ArenaSendHome(ArenaSide& side)
    {
        Player* player = ObjectAccessor::FindPlayer(side.player);
        if (!player || !player->IsInWorld())
            return;
        uint32 const phase = player->GetPhaseByAuras();
        player->SetPhaseMask(phase ? phase : uint32(PHASEMASK_NORMAL), true);
        if (side.gone && player->GetMapId() != ARENA_MAP)
            return;                             // left on their own: stay where they went
        RemoveBoat(player);
        if (!player->IsAlive())
            player->ResurrectPlayer(1.0f);
        player->TeleportTo(side.home);
        if (side.hadBoat)
            sReturns.push_back({ side.player, side.home.GetMapId(), side.hull, 20, 0 });
    }

    // The players of a match who are still taking part.
    std::vector<Player*> ArenaPlayers(ArenaMatch const& match)
    {
        std::vector<Player*> players;
        for (ArenaSide const& side : match.sides)
            if (!side.gone)
                if (Player* player = ObjectAccessor::FindPlayer(side.player))
                    players.push_back(player);
        return players;
    }

    // Where everything is and in which phase, for the server log.
    void ArenaTrace(ArenaMatch const& match, char const* when)
    {
        for (ArenaSide const& side : match.sides)
        {
            Player* player = ObjectAccessor::FindPlayer(side.player);
            Creature* boat = player && player->IsInWorld() ? FindBoat(player) : nullptr;
            LOG_INFO("module", "reborn arena {}: phase {} team {} player {} (phase {}) boat phase {} at {:.0f} {:.0f}, hull {:.0f}%{}",
                when, match.phase, side.team, side.name, player ? player->GetPhaseMask() : 0, boat ? boat->GetPhaseMask() : 0,
                boat ? boat->GetPositionX() : 0.0f, boat ? boat->GetPositionY() : 0.0f, boat ? boat->GetHealthPct() : 0.0f,
                side.out ? " out" : "");
        }
        for (ArenaShipSlot const& slot : match.ships)
        {
            Creature* ship = ArenaCreature(slot.guid);
            LOG_INFO("module", "reborn arena {}: phase {} team {} ship {} (phase {}) at {:.0f} {:.0f}, hull {:.0f}%",
                when, match.phase, slot.team, ship ? "present" : "missing", ship ? ship->GetPhaseMask() : 0,
                ship ? ship->GetPositionX() : 0.0f, ship ? ship->GetPositionY() : 0.0f, ship ? ship->GetHealthPct() : 0.0f);
        }
    }

    // Arena water is open: boats and ships are shown from much further away than the usual hundred yards.
    void ArenaShowFar(Creature* craft)
    {
        craft->SetVisibilityDistanceOverride(VisibilityDistanceType::Gigantic);
    }

    // The computer ships come out with the countdown and lie still until the start. A ship wears its team's colours when the other team's players
    // are of the other faction (or there are none); otherwise it stays pirate red for everybody.
    bool ArenaLaunchShips(ArenaMatch& match)
    {
        std::vector<Player*> const players = ArenaPlayers(match);
        if (players.empty())
            return match.ships.empty();
        Player* summoner = players.front();
        Creature* waterline = FindBoat(summoner);
        float const z = waterline ? waterline->GetPositionZ() : 0.0f;
        uint32 const health = NavalUnitHealth(ARENA_LEVEL) * NavalBySize("Hull", 1, 8, 11, 15)
            * NavalOption("ArenaAiHpPct", 100) / 100;
        for (ArenaShipSlot& slot : match.ships)
        {
            float x, y, facing;
            ArenaSpot(match.bracket, slot.team, slot.place, x, y, facing);
            TempSummon* ship = summoner->SummonCreature(NAVAL_PIRATE, x, y, z, facing, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 900000);
            if (!ship)
                return false;
            ship->SetPhaseMask(match.phase, true);      // a GM summoner would put it in the normal phase
            ship->SetHomePosition(x, y, z, facing);
            ship->setActive(true);                       // it sails on when no player is near
            ArenaShowFar(ship);
            ship->SetRegeneratingHealth(false);
            ship->SetLevel(ARENA_LEVEL, false);
            ship->SetCreateHealth(health);
            ship->SetMaxHealth(health);
            ship->SetHealth(health);
            Player* ally = nullptr;
            bool mixed = false;                 // the other team has players of this team's faction
            for (Player* mine : players)
                for (ArenaSide const& side : match.sides)
                    if (side.player == mine->GetGUID() && side.team == slot.team)
                        ally = mine;
            for (Player* other : players)
                for (ArenaSide const& side : match.sides)
                    if (ally && side.player == other->GetGUID() && side.team != slot.team && other->GetTeamId(true) == ally->GetTeamId(true))
                        mixed = true;
            if (ally && !mixed)
                ship->SetFaction(ally->GetFaction());
            ShipScales()[ship->GetGUID()] = { 100, NavalOption("ArenaAiPowerPct", 100) };
            slot.guid = ship->GetGUID();
        }
        return true;
    }

    void ArenaDespawnShips(ArenaMatch const& match)
    {
        for (ArenaShipSlot const& slot : match.ships)
        {
            ShipScales().erase(slot.guid);
            if (Creature* ship = ArenaCreature(slot.guid))
                ship->DespawnOrUnsummon(4s);
        }
    }

    // winner: team 0 or 1, -1 draw.
    void ArenaEnd(ArenaMatch& match, int32 winner, std::string const& how)
    {
        ArenaTrace(match, "end");
        match.decided = true;
        match.state = ArenaState::Over;
        match.age = 0;
        ArenaDespawnShips(match);

        std::vector<ArenaEntrant> entrants;
        for (ArenaSide const& side : match.sides)
        {
            Player* player = side.gone ? nullptr : ObjectAccessor::FindPlayer(side.player);
            entrants.push_back({ side.player, player, side.team, side.gone });
            if (player)
                ArenaTell(player, (winner < 0 ? std::string("平局！")
                    : uint32(winner) == side.team ? std::string("你方获胜！") : std::string("你方落败。")) + how);
        }
        if (match.ranked)
        {
            ArenaRecordResult(match.bracket, entrants, winner);
            for (ArenaEntrant const& entrant : entrants)
                NavalHonors(entrant.player);
        }
        else
            for (ArenaEntrant const& entrant : entrants)
                if (entrant.player)
                    ChatHandler(entrant.player->GetSession()).SendSysMessage("邀请赛不计积分，也没有荣誉点数。");
    }

    // No fight happened (somebody vanished before the start): everyone goes back, nothing is recorded.
    void ArenaCancel(ArenaMatch& match, char const* why)
    {
        for (Player* player : ArenaPlayers(match))
            ArenaTell(player, why);
        ArenaDespawnShips(match);
        match.state = ArenaState::Over;
        match.age = 100;                        // send home at once
        match.decided = true;
    }

    void ArenaArrive(ArenaMatch& match)
    {
        bool all = true;
        for (ArenaSide& side : match.sides)
        {
            if (side.ready)
                continue;
            all = false;
            Player* player = ObjectAccessor::FindPlayer(side.player);
            if (!player || !player->IsInWorld() || player->IsBeingTeleported() || player->GetMapId() != ARENA_MAP)
                continue;
            if (!side.arrived++)
            {
                player->SetPhaseMask(match.phase, true);
                continue;                       // a moment for the client before the boat appears
            }
            if (side.arrived < 3)
                continue;
            Hull const* hull = ChosenHull(player);
            if (!hull || !hull->entry)
            {
                auto first = std::find_if(sCatalog.begin(), sCatalog.end(), [](Hull const& h) { return h.entry != 0; });
                hull = first == sCatalog.end() ? nullptr : &*first;
            }
            CarriedHealth().erase(side.player);
            side.ready = hull && SummonBoat(player, *hull, true);
        }

        if (all)
        {
            for (Player* player : ArenaPlayers(match))
            {
                if (player->GetPhaseMask() != match.phase)
                {
                    LOG_INFO("module", "reborn arena: {} was in phase {}, put back to {}", player->GetName(),
                        player->GetPhaseMask(), match.phase);
                    player->SetPhaseMask(match.phase, true);
                }
                if (Creature* boat = FindBoat(player))
                {
                    boat->SetPhaseMask(match.phase, true);
                    ArenaShowFar(boat);
                }
            }
            if (!ArenaLaunchShips(match))
            {
                ArenaCancel(match, "电脑战船没能下水（请确认海战的 world SQL 已执行），比赛取消。");
                return;
            }
            ArenaTrace(match, "countdown");
            match.state = ArenaState::Countdown;
            match.age = 0;
            for (Player* player : ArenaPlayers(match))
            {
                ArenaTell(player, Acore::StringFormat("{} 秒后开战！血量、伤害和速度双方一样。", NavalOption("ArenaCountdown", 10)));
                SendShop(player, Acore::StringFormat("AC\t{}", NavalOption("ArenaCountdown", 10)));
            }
        }
        else if (++match.age > 30)
            ArenaCancel(match, "有一方没能进场，比赛取消。");
    }

    void ArenaFightStarts(ArenaMatch& match)
    {
        ArenaTrace(match, "start");
        match.state = ArenaState::Fighting;
        match.age = 0;
        for (Player* player : ArenaPlayers(match))
            ArenaTell(player, "开战！");
    }

    // Hull percent left in a team (per place), for a match that runs out of time.
    float ArenaHullLeft(ArenaMatch const& match, uint32 team)
    {
        float sum = 0.0f;
        for (ArenaSide const& side : match.sides)
            if (side.team == team && !side.out)
                if (Player* player = ObjectAccessor::FindPlayer(side.player))
                    if (Creature* boat = FindBoat(player))
                        sum += boat->GetHealthPct();
        for (ArenaShipSlot const& slot : match.ships)
            if (slot.team == team)
                if (Creature* ship = ArenaCreature(slot.guid))
                    if (ship->IsAlive())
                        sum += ship->GetHealthPct();
        return sum / std::max<uint32>(1, match.bracket);
    }

    void ArenaNews(ArenaMatch const& match, std::string const& text)
    {
        for (Player* player : ArenaPlayers(match))
            ArenaTell(player, text);
    }

    void ArenaFight(ArenaMatch& match)
    {
        if (!(++match.age % 10))
            ArenaTrace(match, "fight");
        float const radius = float(NavalOption("ArenaRadius", 450));
        for (ArenaSide& side : match.sides)
        {
            Player* player = ObjectAccessor::FindPlayer(side.player);
            bool const here = player && player->IsInWorld() && player->GetMapId() == ARENA_MAP;
            if (!here && !side.gone)
            {
                side.gone = side.out = side.told = true;
                ArenaNews(match, side.name + " 离开了比赛。");
            }
            if (side.out)
            {
                if (!side.told)
                {
                    side.told = true;
                    ArenaNews(match, side.name + " 的船失去战斗力。");
                    if (here)
                        ArenaTell(player, "你出局了：船停在原地观战，等队友打完。");
                }
                continue;
            }
            Creature* boat = FindBoat(player);
            if (!boat || Captain(boat) != player)
            {
                if (++side.absent > 3)
                {
                    side.out = side.told = true;
                    ArenaNews(match, side.name + " 弃船了。");
                }
                continue;
            }
            side.absent = 0;
            if (boat->GetExactDist2d(0.0f, 0.0f) <= radius)
            {
                side.outside = 0;
                continue;
            }
            if (!side.outside++)
                ArenaTell(player, "你快逃出赛场了！10 秒内驶回中央，否则出局。");
            else if (side.outside > 10)
            {
                side.out = side.told = true;
                ArenaNews(match, side.name + " 逃出了赛场。");
            }
        }

        if (match.age > 2)
        {
            bool const first = ArenaTeamAfloat(match, 0);
            bool const second = ArenaTeamAfloat(match, 1);
            if (!first || !second)
            {
                ArenaEnd(match, first == second ? -1 : first ? 0 : 1, "");
                return;
            }
        }

        uint32 const limit = NavalOption("ArenaSeconds", 300);
        if (match.age + 30 == limit)
            ArenaNews(match, "还剩 30 秒，时间到按船体剩余血量判胜负。");
        if (match.age >= limit)
        {
            float const left = ArenaHullLeft(match, 0);
            float const right = ArenaHullLeft(match, 1);
            ArenaEnd(match, std::fabs(left - right) < 1.0f ? -1 : left > right ? 0 : 1, "时间到。");
        }
    }

    // Something else on the server may move a player to another phase; in a match that hides every other craft.
    void ArenaHoldPhase(ArenaMatch const& match)
    {
        for (Player* player : ArenaPlayers(match))
        {
            if (!player->IsInWorld() || player->GetMapId() != ARENA_MAP || player->GetPhaseMask() == match.phase)
                continue;
            LOG_INFO("module", "reborn arena: {} was moved to phase {}, put back to {}", player->GetName(),
                player->GetPhaseMask(), match.phase);
            player->SetPhaseMask(match.phase, true);
            if (Creature* boat = FindBoat(player))
                boat->SetPhaseMask(match.phase, true);
        }
    }

    // The minimap and sea chart of a match: every other craft still fighting, kind 3 = own team, 0 an enemy computer
    // ship, 1 an enemy player. A beaten player keeps seeing it while watching.
    void ArenaRadar(Creature* boat, Player* captain)
    {
        std::vector<std::pair<float, std::string>> found;
        {
            std::lock_guard<std::recursive_mutex> guard(sArenaLock);
            ArenaSide* mine = nullptr;
            ArenaMatch* match = MatchOf(captain->GetGUID(), &mine);
            if (match && (match->state == ArenaState::Countdown || match->state == ArenaState::Fighting))
            {
                auto add = [&](Creature* craft, uint32 team, bool human)
                {
                    if (!craft || craft == boat || !craft->IsAlive())
                        return;
                    uint32 const kind = team == mine->team ? 3 : human ? 1 : 0;
                    found.emplace_back(boat->GetExactDist2d(craft), Acore::StringFormat("{}:{}:{}:{}",
                        int32(craft->GetPositionX() - boat->GetPositionX()), int32(craft->GetPositionY() - boat->GetPositionY()),
                        kind, uint32(craft->GetGUID().GetCounter())));
                };
                for (ArenaShipSlot const& slot : match->ships)
                    add(ArenaCreature(slot.guid), slot.team, false);
                for (ArenaSide const& side : match->sides)
                    if (!side.out)
                        if (Player* player = ObjectAccessor::FindPlayer(side.player))
                            if (player->IsInWorld() && player->GetMapId() == ARENA_MAP)
                                add(FindBoat(player), side.team, true);
            }
        }
        std::sort(found.begin(), found.end());
        std::string list;
        for (size_t i = 0; i < found.size() && i < 14; ++i)
            list += (i ? ";" : "") + found[i].second;
        SendShop(captain, Acore::StringFormat("FOES\t{}:{}\t", int32(boat->GetPositionX()), int32(boat->GetPositionY())) + list);
    }

    // One second of everything.
    void ArenaSecond()
    {
        std::lock_guard<std::recursive_mutex> guard(sArenaLock);

        // The queue. Whoever vanished takes their entry with them.
        for (std::size_t i = 0; i < sArenaQueue.size();)
        {
            ObjectGuid missing;
            for (ObjectGuid const& member : sArenaQueue[i].players)
                if (!ObjectAccessor::FindPlayer(member))
                    missing = member;
            if (!missing.IsEmpty())
            {
                DropFromQueue(missing, "有队友离线，已退出海战队列。");
                continue;
            }
            ++sArenaQueue[i].waited;
            ++i;
        }
        // Fill two teams in queue order; start when both are full, or with computer ships once somebody has waited
        // long enough.
        for (uint32 bracket : { 1u, 2u, 5u })
        {
            std::vector<ArenaTicket> const snapshot = sArenaQueue;      // starting a match changes the queue
            std::vector<Player*> teams[2];
            uint32 longest = 0;
            for (ArenaTicket const& ticket : snapshot)
            {
                if (ticket.bracket != bracket)
                    continue;
                std::vector<Player*> members;
                for (ObjectGuid const& guid : ticket.players)
                    if (Player* player = ObjectAccessor::FindPlayer(guid))
                        if (!ArenaRefusal(player))
                            members.push_back(player);
                if (members.size() != ticket.players.size())
                    continue;                   // somebody is busy: the entry keeps waiting
                uint32 side = teams[0].size() <= teams[1].size() ? 0 : 1;
                if (teams[side].size() + members.size() > bracket)
                    side = 1 - side;
                if (teams[side].size() + members.size() > bracket)
                    continue;
                teams[side].insert(teams[side].end(), members.begin(), members.end());
                longest = std::max(longest, ticket.waited);
                if (teams[0].size() == bracket && teams[1].size() == bracket)
                {
                    ArenaStart(bracket, teams, true);
                    teams[0].clear();
                    teams[1].clear();
                    longest = 0;
                }
            }
            if (teams[0].empty())
                teams[0].swap(teams[1]);
            if (!teams[0].empty() && longest >= NavalOption("ArenaAiWaitSeconds", 20))
                ArenaStart(bracket, teams, true);
        }

        for (auto const& match : sMatches)
        {
            if (match->state == ArenaState::Countdown || match->state == ArenaState::Fighting)
                ArenaHoldPhase(*match);
            switch (match->state)
            {
                case ArenaState::Arriving:
                    ArenaArrive(*match);
                    break;
                case ArenaState::Countdown:
                {
                    bool gone = false;
                    for (ArenaSide const& side : match->sides)
                        if (!ObjectAccessor::FindPlayer(side.player))
                            gone = true;
                    if (gone)
                    {
                        ArenaCancel(*match, "对手在开战前离开了，比赛取消。");
                        break;
                    }
                    uint32 const total = NavalOption("ArenaCountdown", 10);
                    ++match->age;
                    if (match->age >= total)
                        ArenaFightStarts(*match);
                    else if (total - match->age <= 5)
                        for (Player* player : ArenaPlayers(*match))
                            ChatHandler(player->GetSession()).SendNotification("{}", total - match->age);
                    break;
                }
                case ArenaState::Fighting:
                    ArenaFight(*match);
                    break;
                case ArenaState::Over:
                    ++match->age;
                    break;
            }
        }

        for (auto itr = sMatches.begin(); itr != sMatches.end();)
        {
            if ((*itr)->state == ArenaState::Over && (*itr)->age >= 5)
            {
                // The match leaves the list first: from here on these players are ordinary again.
                std::unique_ptr<ArenaMatch> done = std::move(*itr);
                itr = sMatches.erase(itr);
                for (ArenaSide& side : done->sides)
                    ArenaSendHome(side);
            }
            else
                ++itr;
        }

        // Put the boat back for those who were sailing when they left.
        for (auto itr = sReturns.begin(); itr != sReturns.end();)
        {
            Player* player = ObjectAccessor::FindPlayer(itr->player);
            bool done = !player || !itr->tries--;
            if (!done && player->IsInWorld() && !player->IsBeingTeleported() && player->GetMapId() == itr->mapId && ++itr->arrived >= 3)
            {
                done = true;
                Hull const* hull = ChosenHull(player);
                if (hull && !player->GetVehicle())
                {
                    CarriedHealth()[itr->player] = itr->hull;
                    SummonBoat(player, *hull, true);
                }
            }
            itr = done ? sReturns.erase(itr) : itr + 1;
        }
    }

    // Logged out in the middle of a match (or a server restart): the arena is not a place to wake up in.
    void ArenaLogin(Player* player)
    {
        if (player->GetMapId() == ARENA_MAP && !player->IsGameMaster())
            player->TeleportTo(player->m_homebindMapId, player->m_homebindX, player->m_homebindY, player->m_homebindZ,
                player->GetOrientation());
    }

    class reborn_naval_arena_world : public WorldScript
    {
    public:
        reborn_naval_arena_world() : WorldScript("reborn_naval_arena_world", { WORLDHOOK_ON_UPDATE }) { }

        void OnUpdate(uint32 diff) override
        {
            _timer += diff;
            if (_timer < 1000)
                return;
            _timer = 0;
            ArenaSecond();
        }

    private:
        uint32 _timer = 0;
    };
}

inline void AddSC_reborn_arena()
{
    new reborn_naval_arena_world();
}
