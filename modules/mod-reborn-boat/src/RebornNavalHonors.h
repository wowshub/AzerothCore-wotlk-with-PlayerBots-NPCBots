/*
 * NAVAL7C: achievements and titles of the sea. Included by RebornBoat.cpp after RebornNavalExpedition.h.
 *
 * Nothing is counted here: every check reads the records that are kept anyway, so it can run at any time and pays out
 * what was earned before. Achievements 64100-64114 (Achievement.dbc, category 16200), titles 600-605 (CharTitles.dbc),
 * the same files on the client and the server.
 */

namespace
{
    constexpr uint32 NAVAL_TITLES[][2] = { { 64106, 600 }, { 64107, 601 }, { 64102, 602 }, { 64109, 603 },
        { 64113, 604 }, { 64114, 605 } };

    void NavalHonors(Player* player)
    {
        if (!player || !player->IsInWorld() || player->GetSession()->IsBot() || !NavalOption("Honors", 1))
            return;

        ObjectGuid::LowType const guid = player->GetGUID().GetCounter();
        uint32 wins = 0, best = 0, wins2 = 0, wins5 = 0;
        for (uint32 bracket : { 1u, 2u, 5u })
        {
            ArenaRecord const r = MyArena(bracket, guid);
            wins += r.wins;
            if (r.wins)
                best = std::max(best, r.rating);
            if (bracket == 2)
                wins2 = r.wins;
            else if (bracket == 5)
                wins5 = r.wins;
        }
        WarRecord const war = MyWar(guid);
        uint32 const account = player->GetSession()->GetAccountId();

        std::vector<uint32> earned;
        auto check = [&](uint32 id, bool done)
        {
            if (done && !player->HasAchieved(id) && sAchievementStore.LookupEntry(id))
                earned.push_back(id);
        };
        check(64100, wins >= 1);
        check(64101, wins >= 25);
        check(64102, wins >= 100);
        check(64103, wins2 >= 1);
        check(64104, wins5 >= 1);
        check(64105, best >= 1550);
        check(64106, best >= 1600);
        check(64107, best >= 1800);
        check(64108, war.sunk >= 1);
        check(64109, war.sunk >= 50);
        check(64110, war.best >= 5);
        check(64111, war.duelWon >= 10);
        // Expedition clears are recorded per account.
        if (!player->HasAchieved(64112) || !player->HasAchieved(64113))
        {
            uint32 const hard = LoadExpeditionRecord(account, 2).clears;
            check(64112, hard || LoadExpeditionRecord(account, 0).clears || LoadExpeditionRecord(account, 1).clears);
            check(64113, hard > 0);
        }
        bool const lord = [&]()
        {
            for (uint32 id : { 64100u, 64103u, 64104u, 64106u, 64113u })
                if (!player->HasAchieved(id) && std::find(earned.begin(), earned.end(), id) == earned.end())
                    return false;
            return true;
        }();
        check(64114, lord);

        // The core hands out no achievements in GM mode and would say so for each one.
        if (player->IsGameMaster())
        {
            if (!earned.empty())
                ChatHandler(player->GetSession()).PSendSysMessage("有 {} 个海战成就可领：GM 模式下游戏不发成就，.gm off 后重新登录即可。",
                    earned.size());
            return;
        }
        for (uint32 id : earned)
            player->CompletedAchievement(sAchievementStore.LookupEntry(id));

        for (auto const& pair : NAVAL_TITLES)
            if (player->HasAchieved(pair[0]))
                if (CharTitlesEntry const* title = sCharTitlesStore.LookupEntry(pair[1]))
                    if (!player->HasTitle(title))
                        player->SetTitle(title);
    }
}
