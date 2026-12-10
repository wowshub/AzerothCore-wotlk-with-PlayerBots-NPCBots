/*
 * NAVAL4A: the first sea expedition ("海域远征") in the endless sea.
 * Included by RebornBoat.cpp after RebornNavalCombat.h, at file scope.
 * The captain types .boat expedition aboard a boat: four waves of enemy ships come out of the mist,
 * the last wave is the Blacksail flagship. Everyone in the group aboard a boat shares the pay.
 */

namespace
{
    struct ExpeditionWave
    {
        uint32 raiders;
        uint32 gunboats;
        uint32 flagships;
    };

    constexpr ExpeditionWave EXPEDITION_WAVES[] =
    {
        { 2, 0, 0 },
        { 2, 1, 0 },
        { 1, 3, 0 },
        { 0, 0, 1 }
    };
    constexpr uint32 EXPEDITION_WAVE_COUNT = sizeof(EXPEDITION_WAVES) / sizeof(EXPEDITION_WAVES[0]);

    struct Expedition
    {
        ObjectGuid leader;
        std::vector<ObjectGuid> ships;
        uint32 wave = 0;        // waves already launched
        uint32 pause = 15;      // seconds until the next wave
        uint32 age = 0;         // seconds since the start
        uint32 empty = 0;       // seconds with nobody afloat
        uint32 members = 1;
        uint32 level = 1;       // difficulty: 0 easy, 1 normal, 2 hard
        uint32 launched = 0;    // ships sent in total
        uint32 sunk = 0;        // ships sunk so far
        uint32 waveAge = 0;     // seconds the current wave has been afloat
    };

    std::unordered_map<ObjectGuid, Expedition> sExpeditions;

    // NAVAL5B: clear records per account and difficulty (table reborn_naval_record).
    struct ExpeditionRecord
    {
        uint32 clears = 0;      // total clears of this difficulty
        uint32 best = 0;        // best time in seconds (0 = none)
        uint32 day = 0;         // day number of the last clear
        uint32 today = 0;       // clears on that day
    };

    inline uint32 ExpeditionToday() { return uint32(GameTime::GetGameTime().count() / 86400); }

    ExpeditionRecord LoadExpeditionRecord(uint32 account, uint32 level)
    {
        ExpeditionRecord rec;
        if (QueryResult result = CharacterDatabase.Query("SELECT clears, best_seconds, day, today FROM reborn_naval_record WHERE account = {} AND difficulty = {}", account, level))
        {
            Field* fields = result->Fetch();
            rec.clears = fields[0].Get<uint32>();
            rec.best = fields[1].Get<uint32>();
            rec.day = fields[2].Get<uint32>();
            rec.today = fields[3].Get<uint32>();
        }
        if (rec.day != ExpeditionToday())
            rec.today = 0;          // a new day: the daily counter starts again
        return rec;
    }

    // Hard needs one clear of Normal on the account (RebornBoat.Naval.ExpeditionUnlock = 0 turns that off).
    bool ExpeditionUnlocked(Player* player, uint32 level)
    {
        if (level < 2 || !NavalOption("ExpeditionUnlock", 1))
            return true;
        return LoadExpeditionRecord(player->GetSession()->GetAccountId(), 1).clears > 0;
    }

    // Percent of the gold by how many times the account already cleared this difficulty today (0 = first clear of the day).
    uint32 ExpeditionRepeatPct(uint32 today)
    {
        if (today == 0)
            return NavalOption("RewardDailyFirstPct", 200);
        if (today < 3)
            return NavalOption("RewardRepeatPct", 100);
        if (today < 6)
            return NavalOption("RewardRepeat3Pct", 50);
        return NavalOption("RewardRepeat6Pct", 25);
    }

    // Percent by difficulty: RebornBoat.Naval.Expedition<Hp|Damage|Gold><Easy|Normal|Hard>.
    uint32 ExpeditionPct(char const* what, uint32 level, uint32 easy, uint32 normal, uint32 hard)
    {
        static char const* const NAMES[] = { "Easy", "Normal", "Hard" };
        return NavalOption((std::string("Expedition") + what + NAMES[std::min<uint32>(level, 2)]).c_str(), level == 0 ? easy : level == 1 ? normal : hard);
    }

    // The leader and the group members who are aboard a boat on the sea map.
    std::vector<Player*> ExpeditionCrew(Player* leader)
    {
        std::vector<Player*> crew;
        if (!leader || leader->GetMapId() != SEA_MAP)
            return crew;
        auto afloat = [](Player* player)
        {
            return player && player->IsInWorld() && player->IsAlive() && player->GetMapId() == SEA_MAP
                && HullAI(player->GetVehicleBase());
        };
        if (afloat(leader))
            crew.push_back(leader);
        if (Group* group = leader->GetGroup())
            for (GroupReference* ref = group->GetFirstMember(); ref; ref = ref->next())
            {
                Player* member = ref->GetSource();
                if (member && member != leader && afloat(member) && member->GetDistance2d(leader) < 500.0f)
                    crew.push_back(member);
            }
        return crew;
    }

    void ExpeditionSay(std::vector<Player*> const& crew, std::string const& text)
    {
        for (Player* player : crew)
        {
            ChatHandler handler(player->GetSession());
            handler.SendNotification(std::string_view(text));
            handler.SendSysMessage(text.c_str());
        }
    }

    Creature* ExpeditionSpawn(Player* anchor, uint32 entry, uint32 members, uint32 level)
    {
        float const angle = rand_norm() * 2.0f * float(M_PI);
        float const dist = 110.0f + rand_norm() * 30.0f;
        float const x = anchor->GetPositionX() + std::cos(angle) * dist;
        float const y = anchor->GetPositionY() + std::sin(angle) * dist;
        float z = anchor->GetPositionZ();
        LiquidData const liquid = anchor->GetMap()->GetLiquidData(anchor->GetPhaseMask(), x, y, z, 2.0f, {});
        if (liquid.Status != LIQUID_MAP_NO_WATER && liquid.Level > INVALID_HEIGHT)
            z = liquid.Level;
        TempSummon* ship = anchor->SummonCreature(entry, x, y, z, angle + float(M_PI), TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 1500000);
        if (!ship)
            return nullptr;
        ship->SetHomePosition(x, y, z, angle + float(M_PI));
        // Health and damage: difficulty, and a bigger group meets a tougher flagship (the fight start reads these).
        uint32 hp = ExpeditionPct("Hp", level, 60, 100, 150);
        uint32 const dmg = ExpeditionPct("Damage", level, 60, 100, 130);
        if (entry == NAVAL_FLAGSHIP && members > 1)
            hp = hp * (100 + NavalOption("ExpeditionBossPerMember", 70) * (members - 1)) / 100;
        ShipScales()[ship->GetGUID()] = { hp, dmg };
        return ship;
    }

    void ExpeditionLaunch(Expedition& exp, Player* leader, std::vector<Player*> const& crew)
    {
        ExpeditionWave const& wave = EXPEDITION_WAVES[exp.wave];
        uint32 const extra = (exp.members - 1) * NavalOption("ExpeditionExtraPerMember", 1);
        uint32 const raiders = wave.raiders ? wave.raiders + extra : 0;
        uint32 const gunboats = wave.gunboats ? wave.gunboats + extra / 2 : 0;
        struct Kind { uint32 entry; uint32 count; Creature* sample; };
        std::vector<Kind> kinds;
        auto add = [&](uint32 entry, uint32 count)
        {
            Kind kind{ entry, 0, nullptr };
            for (uint32 i = 0; i < count; ++i)
                if (Creature* ship = ExpeditionSpawn(leader, entry, exp.members, exp.level))
                {
                    exp.ships.push_back(ship->GetGUID());
                    ++exp.launched;
                    ++kind.count;
                    kind.sample = ship;
                }
            if (kind.count)
                kinds.push_back(kind);
        };
        add(NAVAL_PIRATE, raiders);
        add(NAVAL_GUNBOAT, gunboats);
        add(NAVAL_FLAGSHIP, wave.flagships);
        ++exp.wave;
        exp.waveAge = 0;
        // The wave sheet for the panel: what comes, how hard it hits, how much it takes.
        uint32 const level = leader->GetLevel();
        for (Player* player : crew)
        {
            SendShop(player, Acore::StringFormat("EXPED\tWAVE\t{}\t{}\t{}", exp.wave, EXPEDITION_WAVE_COUNT, kinds.size()));
            for (Kind const& kind : kinds)
            {
                ShipProfile const profile = ProfileOf(kind.entry);
                uint32 const unit = NavalUnitHealth(uint8(std::min<uint32>(level, 80)));
                uint32 const hp = unit * profile.health * ExpeditionPct("Hp", exp.level, 60, 100, 150) / 100 * (kind.entry == NAVAL_FLAGSHIP ? (100 + NavalOption("ExpeditionBossPerMember", 70) * (exp.members - 1)) : 100) / 100;
                char const* note = kind.entry == NAVAL_FLAGSHIP ? "三连齐射，撞角冲锋，布水雷，半血召炮艇"
                    : kind.entry == NAVAL_GUNBOAT ? "快速灵活，会加速躲避" : "单发炮击，会加速躲避";
                SendShop(player, Acore::StringFormat("EXPED\tSHIP\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",
                    kind.entry, kind.count, kind.sample ? kind.sample->GetNameForLocaleIdx(player->GetSession()->GetSessionDbLocaleIndex()) : "?",
                    hp, unit * profile.power / 100 * ExpeditionPct("Damage", exp.level, 60, 100, 130) / 100, profile.salvo ? 3 : 1, profile.shotSeconds, uint32(profile.range), note));
            }
        }
        ExpeditionSay(crew, wave.flagships
            ? Acore::StringFormat("第 {} 波（最后一波）：黑帆旗舰出现了！", exp.wave)
            : Acore::StringFormat("第 {} 波（共 {} 波）：敌船来袭，共 {} 艘！", exp.wave, EXPEDITION_WAVE_COUNT, raiders + gunboats));
    }

    void NavalHonors(Player* player);          // RebornNavalHonors.h

    void ExpeditionClear(Expedition& exp, Player* any)
    {
        for (ObjectGuid const& guid : exp.ships)
            if (any)
                if (Creature* ship = ObjectAccessor::GetCreature(*any, guid))
                    if (ship->IsInWorld())
                    {
                        ShipScales().erase(ship->GetGUID());
                        ship->DespawnOrUnsummon(2s);
                    }
        exp.ships.clear();
    }

    void ExpeditionFinish(Expedition& exp, std::vector<Player*> const& crew, Player* leader, bool won, char const* reason)
    {
        if (won)
            exp.sunk = exp.launched;
        ExpeditionClear(exp, leader ? leader : (crew.empty() ? nullptr : crew[0]));
        if (!won)
        {
            ExpeditionSay(crew, Acore::StringFormat("远征失败：{}", reason));
            if (leader && std::find(crew.begin(), crew.end(), leader) == crew.end() && leader->IsInWorld())
            {
                ChatHandler(leader->GetSession()).SendSysMessage(Acore::StringFormat("远征失败：{}", reason));
                SendShop(leader, Acore::StringFormat("EXPED\tEND\t0\t{}\t{}\t{}\t0\t{}", exp.age, exp.launched, exp.sunk, reason));
            }
            for (Player* player : crew)
                SendShop(player, Acore::StringFormat("EXPED\tEND\t0\t{}\t{}\t{}\t0\t{}", exp.age, exp.launched, exp.sunk, reason));
            return;
        }
        uint32 const gold = std::min<uint32>(NavalOption("ExpeditionGold", 100) * ExpeditionPct("Gold", exp.level, 60, 100, 200) / 100, MAX_GOLD);
        char const* const names[] = { "简单", "普通", "困难" };
        uint32 const diff = std::min<uint32>(exp.level, 2);
        uint32 const today = ExpeditionToday();
        for (Player* player : crew)
        {
            ChatHandler handler(player->GetSession());
            uint32 const account = player->GetSession()->GetAccountId();
            ExpeditionRecord rec = LoadExpeditionRecord(account, diff);
            // first clear of this difficulty ever: a big one-off bonus; otherwise the daily scale (first of the day x2, then 100/50/25 %)
            bool const firstEver = rec.clears == 0;
            uint32 const pct = firstEver ? NavalOption("RewardFirstEverPct", 500) : ExpeditionRepeatPct(rec.today);
            uint32 const pay = std::min<uint32>(gold * pct / 100, MAX_GOLD);
            std::string tag = firstEver ? Acore::StringFormat("首次通关{}难度，金币 x{}", names[diff], pct / 100.0f)
                : Acore::StringFormat("今日第 {} 次通关{}，金币 {}%", rec.today + 1, names[diff], pct);
            if (!rec.best || exp.age < rec.best)
                tag += Acore::StringFormat("；新纪录 {} 分 {} 秒", exp.age / 60, exp.age % 60);
            uint32 const best = (!rec.best || exp.age < rec.best) ? exp.age : rec.best;
            CharacterDatabase.DirectExecute("INSERT INTO reborn_naval_record (account, difficulty, clears, best_seconds, day, today) VALUES ({}, {}, 1, {}, {}, 1) "
                "ON DUPLICATE KEY UPDATE clears = {}, best_seconds = {}, day = {}, today = {}",
                account, diff, best, today, rec.clears + 1, best, today, rec.today + 1);
            if (pay)
                player->ModifyMoney(int64(pay) * GOLD);
            handler.PSendSysMessage("远征成功！用时 {} 分 {} 秒，击沉 {} 艘敌船，奖励 {} 金币（{}）。",
                exp.age / 60, exp.age % 60, exp.launched, pay, tag);
            SendShop(player, Acore::StringFormat("EXPED\tEND\t1\t{}\t{}\t{}\t{}\t{}", exp.age, exp.launched, exp.sunk, pay, tag));
            NavalHonors(player);
        }
        ExpeditionSay(crew, "黑帆旗舰沉没，海域恢复了平静。");
    }

    // Runs once a second per expedition; false when it is over.
    bool ExpeditionTick(Expedition& exp)
    {
        Player* leader = ObjectAccessor::FindConnectedPlayer(exp.leader);
        std::vector<Player*> const crew = ExpeditionCrew(leader);
        ++exp.age;
        if (!leader || !leader->IsInWorld())
        {
            ExpeditionFinish(exp, crew, nullptr, false, "队长离开了。");
            return false;
        }
        if (crew.empty())
        {
            if (++exp.empty > NavalOption("ExpeditionGraceSeconds", 20))
            {
                ExpeditionFinish(exp, std::vector<Player*>{ leader }, leader, false, "所有船都沉没或离开了海域。");
                return false;
            }
        }
        else
            exp.empty = 0;
        if (exp.age > NavalOption("ExpeditionMinutes", 25) * 60)
        {
            ExpeditionFinish(exp, crew, leader, false, "超过了时限。");
            return false;
        }
        if (crew.empty())
            return true;

        uint32 alive = 0;
        for (ObjectGuid const& guid : exp.ships)
            if (Creature* ship = ObjectAccessor::GetCreature(*leader, guid))
                if (ship->IsAlive())
                    ++alive;
        exp.sunk = exp.launched - alive;
        // The ships hunt the crew: their own sight (70-90 yards) is shorter than the distance they come from, so
        // left alone they would sit where they appeared. Their home follows them, so they never turn back.
        if (alive)
            ++exp.waveAge;
        for (ObjectGuid const& guid : exp.ships)
        {
            Creature* ship = ObjectAccessor::GetCreature(*leader, guid);
            if (!ship || !ship->IsAlive())
                continue;
            if (npc_reborn_pirate_shipAI const* shipAI = dynamic_cast<npc_reborn_pirate_shipAI const*>(ship->AI()))
                if (shipAI->RamBusy())
                    continue;
            Unit* nearest = nullptr;
            for (Player* player : crew)
                if (Unit* boat = player->GetVehicleBase())
                    if (!nearest || ship->GetExactDist2d(boat) < ship->GetExactDist2d(nearest))
                        nearest = boat;
            if (!nearest)
                continue;
            ship->SetHomePosition(ship->GetPositionX(), ship->GetPositionY(), ship->GetPositionZ(), ship->GetOrientation());
            float const range = ProfileOf(ship->GetEntry()).range;
            float const dist = ship->GetExactDist2d(nearest);
            if (exp.waveAge > NavalOption("ExpeditionStuckSeconds", 90) && dist > range * 2.0f)
            {
                // Stuck far away (blocked by land, say): put it back at the edge of sight.
                float const angle = rand_norm() * 2.0f * float(M_PI);
                ship->NearTeleportTo(nearest->GetPositionX() + std::cos(angle) * range * 1.1f,
                    nearest->GetPositionY() + std::sin(angle) * range * 1.1f, nearest->GetPositionZ(), angle + float(M_PI));
            }
            else if (dist > range * 0.85f)
            {
                float const stop = range * 0.7f;
                float const dx = ship->GetPositionX() - nearest->GetPositionX();
                float const dy = ship->GetPositionY() - nearest->GetPositionY();
                ship->GetMotionMaster()->MovePoint(7, nearest->GetPositionX() + dx / dist * stop, nearest->GetPositionY() + dy / dist * stop,
                    ship->GetPositionZ(), FORCED_MOVEMENT_NONE, 0.f, 0.f, false);
            }
        }
        for (Player* player : crew)
            SendShop(player, Acore::StringFormat("EXPED\tPROG\t{}\t{}\t{}\t{}\t{}", exp.wave, EXPEDITION_WAVE_COUNT, alive,
                exp.age, exp.pause));

        if (exp.wave && !alive)
        {
            if (exp.wave >= EXPEDITION_WAVE_COUNT)
            {
                ExpeditionFinish(exp, crew, leader, true, "");
                return false;
            }
            if (exp.pause == 0)
            {
                exp.pause = 8;
                exp.ships.clear();
                ExpeditionSay(crew, Acore::StringFormat("第 {} 波击破！8 秒后下一波。", exp.wave));
            }
        }

        if (!alive && exp.pause)
            if (--exp.pause == 0)
                ExpeditionLaunch(exp, leader, crew);
        return true;
    }

    // Returns an error text, empty when the expedition started.
    std::string ExpeditionStart(Player* player, uint32 level)
    {
        if (!NavalEnabled())
            return "海战玩法已关闭。";
        if (player->GetMapId() != SEA_MAP)
            return "海域远征只能在无尽之海里出发。";
        Creature* boat = player->GetVehicleBase() ? player->GetVehicleBase()->ToCreature() : nullptr;
        if (!boat || !HullAI(boat) || Captain(boat) != player)
            return "请先驾驶你的船，由船长输入 .boat expedition。";
        if (Group* group = player->GetGroup())
            if (!group->IsLeader(player->GetGUID()))
                return "只有队长可以带队出征。";
        for (auto const& entry : sExpeditions)
            if (entry.first == player->GetGUID())
                return "远征已经开始了（.boat expedition stop 可放弃）。";
        for (Player* member : ExpeditionCrew(player))
            if (!ExpeditionUnlocked(member, level))
                return Acore::StringFormat("{} 还没有通关「普通」难度，不能出征「困难」。", member->GetName());

        Expedition exp;
        exp.leader = player->GetGUID();
        exp.level = level;
        exp.members = std::max<uint32>(1, uint32(ExpeditionCrew(player).size()));
        exp.pause = NavalOption("ExpeditionCountdown", 15);
        sExpeditions[player->GetGUID()] = exp;
        std::vector<Player*> const crew = ExpeditionCrew(player);
        for (Player* player : crew)
            SendShop(player, Acore::StringFormat("EXPED\tBEGIN\t{}\t{}\t{}\t{}", exp.pause, crew.size(), EXPEDITION_WAVE_COUNT, exp.level));
        ExpeditionSay(crew, Acore::StringFormat("海域远征（{}）开始！{} 艘船出征，共 {} 波，{} 秒后第一波到达。", level == 0 ? "简单" : level == 1 ? "普通" : "困难", crew.size(), EXPEDITION_WAVE_COUNT, exp.pause));
        return "";
    }

    std::string ExpeditionStop(Player* player)
    {
        auto it = sExpeditions.find(player->GetGUID());
        if (it == sExpeditions.end())
            return "你没有进行中的远征。";
        std::vector<Player*> const crew = ExpeditionCrew(player);
        ExpeditionFinish(it->second, crew, player, false, "队长放弃了。");
        sExpeditions.erase(it);
        return "";
    }

    class reborn_naval_expedition_world : public WorldScript
    {
    public:
        reborn_naval_expedition_world() : WorldScript("reborn_naval_expedition_world", { WORLDHOOK_ON_UPDATE }) { }

        void OnUpdate(uint32 diff) override
        {
            if (sExpeditions.empty())
                return;
            _timer += diff;
            if (_timer < 1000)
                return;
            _timer -= 1000;
            for (auto it = sExpeditions.begin(); it != sExpeditions.end();)
                it = ExpeditionTick(it->second) ? std::next(it) : sExpeditions.erase(it);
        }

    private:
        uint32 _timer = 0;
    };
}

inline void AddSC_reborn_expedition()
{
    new reborn_naval_expedition_world();
}
