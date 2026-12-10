/*
 * NAVAL6B: war records, bounty, repeat protection, the relaunch guard and no escaping by putting the boat away.
 * Included by RebornBoat.cpp inside its anonymous namespace, right after RebornNaval.h; no includes of its own.
 */

struct WarRecord
{
    uint32 sunk = 0;        // player boats this captain sank
    uint32 lost = 0;        // times sunk by another player
    uint32 streak = 0;      // sunk in a row without being sunk
    uint32 best = 0;
    uint32 duelWon = 0;
    uint32 duelLost = 0;
};

// NAVAL7A: the 1v1 arena rating, apart from the open sea record. Guarded by sWarLock as well.
struct ArenaRecord
{
    uint32 rating = 1500;
    uint32 wins = 0;
    uint32 losses = 0;
    uint32 day = 0;         // the day `matches` counts
    uint32 matches = 0;     // ranked matches that day
    uint32 winDay = 0;      // day of the last win: the first one each day pays double
};
// NAVAL7B: rating, wins and losses are kept per bracket; the day, its match count and the first win are shared by
// all brackets and live in the 1v1 record.
std::unordered_map<ObjectGuid::LowType, ArenaRecord> sArena;          // 1v1
std::unordered_map<uint64, ArenaRecord> sArenaTeam;                    // (bracket << 32 | guid), 2v2 and 5v5
std::unordered_map<std::string, std::pair<uint32, uint32>> sArenaPairs; // the same two line-ups -> day, matches

// A player of a finished match. deserted: left before the end, counts as a loss.
struct ArenaEntrant
{
    ObjectGuid guid;
    Player* player;
    uint32 team;
    bool deserted;
};

// Caller holds sWarLock.
ArenaRecord& ArenaSlot(uint32 bracket, ObjectGuid::LowType guid)
{
    return bracket == 1 ? sArena[guid] : sArenaTeam[(uint64(bracket) << 32) | guid];
}

// Duels happen on any water, so more than one map thread can get here.
std::mutex sWarLock;
std::unordered_map<ObjectGuid::LowType, WarRecord> sWar;
std::unordered_map<uint64, time_t> sWarCounted;     // winner and victim -> last time that pair counted
std::unordered_set<ObjectGuid> sGuardNext;          // sunk by a player: the next launch is protected

// The module makes its own table: querying a missing one would stop the server.
void LoadWarRecords()
{
    CharacterDatabase.DirectExecute("CREATE TABLE IF NOT EXISTS `reborn_boat_war` ("
        "`guid` INT UNSIGNED NOT NULL, `sunk` INT UNSIGNED NOT NULL DEFAULT 0, `lost` INT UNSIGNED NOT NULL DEFAULT 0, "
        "`streak` INT UNSIGNED NOT NULL DEFAULT 0, `best` INT UNSIGNED NOT NULL DEFAULT 0, "
        "`duel_won` INT UNSIGNED NOT NULL DEFAULT 0, `duel_lost` INT UNSIGNED NOT NULL DEFAULT 0, "
        "PRIMARY KEY (`guid`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");

    CharacterDatabase.DirectExecute("CREATE TABLE IF NOT EXISTS `reborn_boat_arena` ("
        "`guid` INT UNSIGNED NOT NULL, `rating` INT UNSIGNED NOT NULL DEFAULT 1500, `wins` INT UNSIGNED NOT NULL DEFAULT 0, "
        "`losses` INT UNSIGNED NOT NULL DEFAULT 0, `day` INT UNSIGNED NOT NULL DEFAULT 0, "
        "`matches` INT UNSIGNED NOT NULL DEFAULT 0, `win_day` INT UNSIGNED NOT NULL DEFAULT 0, "
        "PRIMARY KEY (`guid`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");

    CharacterDatabase.DirectExecute("CREATE TABLE IF NOT EXISTS `reborn_boat_arena_team` ("
        "`guid` INT UNSIGNED NOT NULL, `bracket` TINYINT UNSIGNED NOT NULL, `rating` INT UNSIGNED NOT NULL DEFAULT 1500, "
        "`wins` INT UNSIGNED NOT NULL DEFAULT 0, `losses` INT UNSIGNED NOT NULL DEFAULT 0, "
        "PRIMARY KEY (`guid`, `bracket`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");

    std::lock_guard<std::mutex> guard(sWarLock);
    sArenaTeam.clear();
    if (QueryResult result = CharacterDatabase.Query("SELECT guid, bracket, rating, wins, losses FROM reborn_boat_arena_team"))
        do
        {
            Field* f = result->Fetch();
            sArenaTeam[(uint64(f[1].Get<uint8>()) << 32) | f[0].Get<uint32>()] = { f[2].Get<uint32>(), f[3].Get<uint32>(),
                f[4].Get<uint32>() };
        } while (result->NextRow());
    sArena.clear();
    if (QueryResult result = CharacterDatabase.Query("SELECT guid, rating, wins, losses, day, matches, win_day FROM reborn_boat_arena"))
        do
        {
            Field* f = result->Fetch();
            sArena[f[0].Get<uint32>()] = { f[1].Get<uint32>(), f[2].Get<uint32>(), f[3].Get<uint32>(), f[4].Get<uint32>(),
                f[5].Get<uint32>(), f[6].Get<uint32>() };
        } while (result->NextRow());
    sWar.clear();
    if (QueryResult result = CharacterDatabase.Query("SELECT guid, sunk, lost, streak, best, duel_won, duel_lost FROM reborn_boat_war"))
        do
        {
            Field* f = result->Fetch();
            sWar[f[0].Get<uint32>()] = { f[1].Get<uint32>(), f[2].Get<uint32>(), f[3].Get<uint32>(), f[4].Get<uint32>(),
                f[5].Get<uint32>(), f[6].Get<uint32>() };
        } while (result->NextRow());
}

// Caller holds sWarLock.
void SaveWar(ObjectGuid::LowType guid)
{
    WarRecord const& r = sWar[guid];
    CharacterDatabase.DirectExecute("REPLACE INTO reborn_boat_war (guid, sunk, lost, streak, best, duel_won, duel_lost) "
        "VALUES ({}, {}, {}, {}, {}, {}, {})", guid, r.sunk, r.lost, r.streak, r.best, r.duelWon, r.duelLost);
}

// Just back on the water after a player sank it: other players' guns pass it by until it fires or the time runs out.
bool Guarded(Creature* boat)
{
    NavalHullAI* ai = HullAI(boat);
    return ai && ai->naval.guardUntil > GameTime::GetGameTime().count();
}

void StartGuard(Player* player, Creature* boat)
{
    NavalHullAI* ai = HullAI(boat);
    uint32 const seconds = NavalOption("GuardSeconds", 30);
    {
        std::lock_guard<std::mutex> guard(sWarLock);
        if (!sGuardNext.erase(player->GetGUID()) || !ai || !seconds)
            return;
    }
    ai->naval.guardUntil = GameTime::GetGameTime().count() + seconds;
    ChatHandler(player->GetSession()).PSendSysMessage("刚被击沉过：{} 秒内敌方玩家的炮打不到你，你一开炮保护就失效。", seconds);
}

// Seconds a captain still has to wait before putting a boat away that another player has just hit.
uint32 RecallLockLeft(Player* player)
{
    Creature* boat = FindBoat(player);
    NavalHullAI* ai = boat && boat->IsAlive() ? HullAI(boat) : nullptr;
    if (!ai || !ai->naval.foeHit)
        return 0;
    time_t const free = ai->naval.foeHit + NavalOption("RecallLockSeconds", 15);
    time_t const now = GameTime::GetGameTime().count();
    return free > now ? uint32(free - now) : 0;
}

bool RecallRefused(Player* player)
{
    uint32 const left = RecallLockLeft(player);
    if (left)
        ChatHandler(player->GetSession()).PSendSysMessage("刚被敌方玩家击中，{} 秒内不能收船。", left);
    return left != 0;
}

void SeaNews(Map* map, std::string const& news)
{
    for (MapReference const& ref : map->GetPlayers())
        if (Player* anyone = ref.GetSource())
            ChatHandler(anyone->GetSession()).SendSysMessage(news);
}

// A pirate or a boss sank it: only the run of victories ends.
void WarStreakOver(ObjectGuid owner)
{
    std::lock_guard<std::mutex> guard(sWarLock);
    auto itr = sWar.find(owner.GetCounter());
    if (itr == sWar.end() || !itr->second.streak)
        return;
    itr->second.streak = 0;
    SaveWar(itr->first);
}

// sailor's boat was sunk by sunkBy sailing winnerBoat.
void WarSinking(Creature* boat, Player* sailor, Player* sunkBy, Creature* winnerBoat)
{
    ObjectGuid::LowType const loser = sailor->GetGUID().GetCounter();
    ObjectGuid::LowType const winner = sunkBy->GetGUID().GetCounter();
    std::lock_guard<std::mutex> guard(sWarLock);
    sGuardNext.insert(sailor->GetGUID());

    uint32 const run = sWar[loser].streak;
    sWar[loser].streak = 0;

    // Why this sinking earns the winner nothing, if it does not.
    char const* why = nullptr;
    NavalHullAI* theirs = HullAI(boat);
    NavalHullAI* mine = HullAI(winnerBoat);
    time_t const now = GameTime::GetGameTime().count();
    uint64 const pair = (uint64(winner) << 32) | loser;
    auto last = sWarCounted.find(pair);
    if (sailor->GetSession()->IsBot() && !NavalOption("CountBots", 0))
        why = "机器人的船不计战绩。";
    else
    {
        ++sWar[loser].lost;
        if (uint32(sailor->GetLevel()) + NavalOption("FairLevelGap", 10) < sunkBy->GetLevel())
            why = "对手等级比你低太多，本次不计战绩。";
        else if (mine && theirs && mine->naval.size > theirs->naval.size + 1)
            why = "对手的船比你小两档，本次不计战绩。";
        else if (last != sWarCounted.end() && now - last->second < time_t(NavalOption("RepeatSeconds", 3600)))
            why = "同一对手短时间内重复击沉，本次不计战绩。";
    }
    SaveWar(loser);
    if (why)
    {
        ChatHandler(sunkBy->GetSession()).SendSysMessage(why);
        return;
    }

    sWarCounted[pair] = now;
    WarRecord& record = sWar[winner];
    ++record.sunk;
    record.best = std::max(record.best, ++record.streak);
    SaveWar(winner);

    uint32 const need = std::max<uint32>(1, NavalOption("BountyStreak", 3));
    uint32 const each = std::min<uint32>(NavalOption("BountyGold", 20), 10000);
    uint32 const most = std::min<uint32>(NavalOption("BountyMaxGold", 200), 10000);
    if (!each)
        return;
    if (run >= need)
    {
        uint32 const gold = std::min(run * each, most);
        sunkBy->ModifyMoney(int32(gold * GOLD));
        SeaNews(boat->GetMap(), Acore::StringFormat("【悬赏】{} 终结了 {} 的 {} 连胜，领走 {} 金！",
            sunkBy->GetName(), sailor->GetName(), run, gold));
    }
    if (record.streak >= need)
        SeaNews(boat->GetMap(), Acore::StringFormat("【悬赏】{} 已连续击沉 {} 艘船，击沉 TA 可得 {} 金！",
            sunkBy->GetName(), record.streak, std::min(record.streak * each, most)));
}

// A boat duel decided between two captains with their boats out.
void WarDuel(Player* winner, Player* loser)
{
    std::lock_guard<std::mutex> guard(sWarLock);
    ++sWar[winner->GetGUID().GetCounter()].duelWon;
    ++sWar[loser->GetGUID().GetCounter()].duelLost;
    SaveWar(winner->GetGUID().GetCounter());
    SaveWar(loser->GetGUID().GetCounter());
}

// The three boards: 0 sinkings, 1 best run, 2 duels. Only captains with something to show on that board are listed.
using WarRow = std::pair<ObjectGuid::LowType, WarRecord>;
std::vector<WarRow> Ranked(uint32 board)
{
    std::vector<WarRow> rows;
    {
        std::lock_guard<std::mutex> guard(sWarLock);
        for (auto const& [guid, r] : sWar)
            if (board == 0 ? r.sunk : board == 1 ? r.best : r.duelWon + r.duelLost)
                rows.emplace_back(guid, r);
    }
    // Deleted characters are left out, so the places have no holes.
    rows.erase(std::remove_if(rows.begin(), rows.end(), [](WarRow const& row)
    {
        return !sCharacterCache->GetCharacterCacheByGuid(ObjectGuid::Create<HighGuid::Player>(row.first));
    }), rows.end());
    std::sort(rows.begin(), rows.end(), [board](WarRow const& a, WarRow const& b)
    {
        WarRecord const& x = a.second;
        WarRecord const& y = b.second;
        // Higher is better everywhere: fewer losses is written as the other side's losses.
        auto const left = board == 0 ? std::make_tuple(x.sunk, y.lost, x.best)
            : board == 1 ? std::make_tuple(x.best, x.sunk, y.lost) : std::make_tuple(x.duelWon, y.duelLost, x.sunk);
        auto const right = board == 0 ? std::make_tuple(y.sunk, x.lost, y.best)
            : board == 1 ? std::make_tuple(y.best, y.sunk, x.lost) : std::make_tuple(y.duelWon, x.duelLost, y.sunk);
        return left != right ? left > right : a.first < b.first;
    });
    return rows;
}

WarRecord MyWar(ObjectGuid::LowType guid)
{
    std::lock_guard<std::mutex> guard(sWarLock);
    auto itr = sWar.find(guid);
    return itr == sWar.end() ? WarRecord() : itr->second;
}

// All sinkings of each side: first Alliance, second Horde.
std::pair<uint32, uint32> FactionSinkings()
{
    std::pair<uint32, uint32> sides{ 0, 0 };
    for (WarRow const& row : Ranked(0))
        if (CharacterCacheEntry const* who = sCharacterCache->GetCharacterCacheByGuid(ObjectGuid::Create<HighGuid::Player>(row.first)))
            (Player::TeamIdForRace(who->Race) == TEAM_ALLIANCE ? sides.first : sides.second) += row.second.sunk;
    return sides;
}

using ArenaRow = std::pair<ObjectGuid::LowType, ArenaRecord>;
std::vector<ArenaRow> ArenaRanked(uint32 bracket)
{
    std::vector<ArenaRow> rows;
    {
        std::lock_guard<std::mutex> guard(sWarLock);
        if (bracket == 1)
        {
            for (auto const& [guid, r] : sArena)
                if (r.wins + r.losses)
                    rows.emplace_back(guid, r);
        }
        else
            for (auto const& [key, r] : sArenaTeam)
                if (uint32(key >> 32) == bracket && r.wins + r.losses)
                    rows.emplace_back(ObjectGuid::LowType(key & 0xFFFFFFFF), r);
    }
    rows.erase(std::remove_if(rows.begin(), rows.end(), [](ArenaRow const& row)
    {
        return !sCharacterCache->GetCharacterCacheByGuid(ObjectGuid::Create<HighGuid::Player>(row.first));
    }), rows.end());
    std::sort(rows.begin(), rows.end(), [](ArenaRow const& a, ArenaRow const& b)
    {
        auto const left = std::make_tuple(a.second.rating, a.second.wins, b.second.losses);
        auto const right = std::make_tuple(b.second.rating, b.second.wins, a.second.losses);
        return left != right ? left > right : a.first < b.first;
    });
    return rows;
}

ArenaRecord MyArena(uint32 bracket, ObjectGuid::LowType guid)
{
    std::lock_guard<std::mutex> guard(sWarLock);
    if (bracket == 1)
    {
        auto itr = sArena.find(guid);
        return itr == sArena.end() ? ArenaRecord() : itr->second;
    }
    auto itr = sArenaTeam.find((uint64(bracket) << 32) | guid);
    return itr == sArenaTeam.end() ? ArenaRecord() : itr->second;
}

// Caller holds sWarLock.
void SaveArena(uint32 bracket, ObjectGuid::LowType guid)
{
    ArenaRecord const& day = sArena[guid];
    CharacterDatabase.DirectExecute("REPLACE INTO reborn_boat_arena (guid, rating, wins, losses, day, matches, win_day) "
        "VALUES ({}, {}, {}, {}, {}, {}, {})", guid, day.rating, day.wins, day.losses, day.day, day.matches, day.winDay);
    if (bracket == 1)
        return;
    ArenaRecord const& r = ArenaSlot(bracket, guid);
    CharacterDatabase.DirectExecute("REPLACE INTO reborn_boat_arena_team (guid, bracket, rating, wins, losses) "
        "VALUES ({}, {}, {}, {}, {})", guid, bracket, r.rating, r.wins, r.losses);
}

/*
 * A ranked match is over. winner: team 0 or 1, -1 draw. A player facing no players at all played "against the
 * computer": a small fixed step with a ceiling and less honor. Otherwise the rating moves by the average rating of
 * the players on each side. player is nullptr for those who left: the record counts, honor is not paid.
 */
void ArenaRecordResult(uint32 bracket, std::vector<ArenaEntrant> const& entrants, int32 winner)
{
    std::lock_guard<std::mutex> guard(sWarLock);
    uint32 const today = uint32(GameTime::GetGameTime().count() / DAY);
    double sum[2] = { 0.0, 0.0 };
    uint32 count[2] = { 0, 0 };
    std::vector<ObjectGuid::LowType> lineUp[2];
    for (ArenaEntrant const& e : entrants)
    {
        sum[e.team] += ArenaSlot(bracket, e.guid.GetCounter()).rating;
        ++count[e.team];
        lineUp[e.team].push_back(e.guid.GetCounter());
    }

    // The same two line-ups handing each other wins: past a few matches a day nothing more is counted.
    if (count[0] && count[1])
    {
        std::string sides[2];
        for (uint32 team = 0; team < 2; ++team)
        {
            std::sort(lineUp[team].begin(), lineUp[team].end());
            for (ObjectGuid::LowType guid : lineUp[team])
                sides[team] += std::to_string(guid) + ",";
        }
        if (sides[1] < sides[0])
            std::swap(sides[0], sides[1]);
        auto& [day, matches] = sArenaPairs[std::to_string(bracket) + ":" + sides[0] + "|" + sides[1]];
        if (day != today)
        {
            day = today;
            matches = 0;
        }
        if (++matches > NavalOption("ArenaPairLimit", 3))
        {
            for (ArenaEntrant const& e : entrants)
                if (e.player)
                    ChatHandler(e.player->GetSession()).SendSysMessage("今天和这批对手打得太多了，本场不计积分和荣誉。");
            return;
        }
    }

    for (ArenaEntrant const& e : entrants)
    {
        ObjectGuid::LowType const guid = e.guid.GetCounter();
        ArenaRecord& daily = sArena[guid];
        if (daily.day != today)
        {
            daily.day = today;
            daily.matches = 0;
        }
        ++daily.matches;
        ArenaRecord& r = ArenaSlot(bracket, guid);
        bool const computer = !count[1 - e.team];
        bool const won = !e.deserted && winner == int32(e.team);
        uint32 const old = r.rating;
        if (winner >= 0 || e.deserted)
        {
            won ? ++r.wins : ++r.losses;
            if (computer)
            {
                // The computer can carry a rating only so far: past the cap it takes real opponents.
                uint32 const step = NavalOption("ArenaAiRating", 5);
                uint32 const cap = NavalOption("ArenaAiRatingCap", 1600);
                if (won && r.rating < cap)
                    r.rating = std::min(cap, r.rating + step);
                else if (!won)
                    r.rating -= std::min(r.rating, step);
            }
            else
            {
                double const mine = sum[e.team] / count[e.team];
                double const theirs = sum[1 - e.team] / count[1 - e.team];
                double const expected = 1.0 / (1.0 + std::pow(10.0, (theirs - mine) / 400.0));
                int32 const step = int32(std::lround(NavalOption("ArenaRatingK", 32) * ((won ? 1.0 : 0.0) - expected)));
                r.rating = uint32(std::max<int32>(0, int32(r.rating) + step));
            }
        }

        bool const big = bracket == 5;
        uint32 honor = std::min<uint32>(won ? NavalOption(big ? "ArenaHonorWin5" : "ArenaHonorWin", big ? 300 : 200)
            : NavalOption(big ? "ArenaHonorLoss5" : "ArenaHonorLoss", big ? 120 : 80), 10000);
        if (computer)
            honor = honor * NavalOption("ArenaAiHonorPct", 30) / 100;
        bool const firstWin = won && daily.winDay != today;
        if (firstWin)
        {
            daily.winDay = today;
            honor *= 2;
        }
        if (daily.matches > NavalOption("ArenaDailyFull", 10))
            honor /= 2;
        SaveArena(bracket, guid);
        if (e.player)
        {
            e.player->ModifyHonorPoints(int32(honor));
            ChatHandler(e.player->GetSession()).PSendSysMessage("{}v{} 积分 {} → {}，获得荣誉点数 {}{}。", bracket, bracket,
                old, r.rating, honor, firstWin ? "（今日首胜翻倍）" : "");
        }
    }
}

void TellRank(ChatHandler* handler, Player* player)
{
    std::vector<WarRow> const rows = Ranked(0);
    if (rows.empty())
        handler->SendSysMessage("还没有任何击沉战绩。");
    else
        handler->SendSysMessage("【海战排行】名次  船长  击沉/被沉  最高连胜  决斗胜/负");
    for (std::size_t i = 0; i < rows.size() && i < 10; ++i)
    {
        WarRecord const& r = rows[i].second;
        CharacterCacheEntry const* who = sCharacterCache->GetCharacterCacheByGuid(ObjectGuid::Create<HighGuid::Player>(rows[i].first));
        if (who)
            handler->PSendSysMessage("{}. [{}] {}  {}/{}  连胜{}  决斗 {}/{}", i + 1,
                Player::TeamIdForRace(who->Race) == TEAM_ALLIANCE ? "联盟" : "部落", who->Name, r.sunk, r.lost, r.best,
                r.duelWon, r.duelLost);
    }

    WarRecord const mine = MyWar(player->GetGUID().GetCounter());
    handler->PSendSysMessage("你：击沉 {}，被沉 {}，当前连胜 {}，最高 {}，决斗 {} 胜 {} 负。", mine.sunk, mine.lost,
        mine.streak, mine.best, mine.duelWon, mine.duelLost);
}
