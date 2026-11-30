-- ZEPHQ2 (Claude): Zephras Isle, Shen'dar to Valanaar. Server only.
-- Welcome to Shen'dar Village (talk credits), The High Order (sit and listen), Among the Faithful (eavesdrop),
-- Standing Our Ground (the last stand at the orchard).
local MAP = 12991
local INCOMPLETE = 3
local WELCOME, LISTEN, FAITHFUL, STAND = 93461, 92596, 92528, 92693
local RATHIRIL, CORIELLA, LORTHUNA, AANDERS, EAVES = 251903, 254089, 252076, 252077, 9251013
local AAMELIA, FERAUU, GOON = 252800, 252863, 252802
local INN = { 2949.70, 1512.48, 782.26 }          -- where the High Priestess holds her talk
local COME = { 1943.52, 1633.44, 649.47 }        -- the bandits arrive from here
local MEET = { 1935.52, 1633.44, 649.72 }        -- and come up to here
local TIMED = 3                  -- temporary summon: gone after the time given

local listening = {}             -- player guid -> a talk is running
local stand                      -- the one last stand running at a time

local function Dist(a, x, y, z)
    local dx, dy, dz = a:GetX() - x, a:GetY() - y, a:GetZ() - z
    return math.sqrt(dx * dx + dy * dy + dz * dz)
end

-- a scene: timed lines spoken by creatures near the player, then one function at the end
local function Scene(player, lines, gap, finish)
    local guid = player:GetGUIDLow()
    if listening[guid] then
        return
    end
    listening[guid] = true
    local full = player:GetGUID()
    for k, line in ipairs(lines) do
        CreateLuaEvent(function()
            local p = GetPlayerByGUID(full)
            if not p then
                listening[guid] = nil
                return
            end
            local who = p:GetNearestCreature(40, line[1], 0, 1)
            if who then
                who:SendUnitSay(line[2], 0)
            end
        end, 500 + (k - 1) * gap, 1)
    end
    CreateLuaEvent(function()
        listening[guid] = nil
        local p = GetPlayerByGUID(full)
        if p then
            finish(p)
        end
    end, 500 + #lines * gap, 1)
end

local TALK = {
    { LORTHUNA, "安德斯，瞭望塔那边准备得怎么样了？" },
    { AANDERS, "风之石已经运上塔顶，女祭司。只等您一声令下，我们就能引动锚点水晶塔。" },
    { LORTHUNA, "很好。先拿下西部瞭望塔，再让申达尔村臣服。谁敢阻拦风领主，就让风暴撕碎他。" },
    { AANDERS, "高地人还蒙在鼓里。为了奥拉基尔！" },
}

local HELLO = {
    [RATHIRIL] = "阿翁达让你来的？欢迎。高阶会的大门为你敞开。",
    [CORIELLA] = "欢迎来到申达尔！要住店、要补给，尽管开口。",
}

local function Watch()
    for _, player in ipairs(GetPlayersInWorld()) do
        if player:GetMapId() == MAP and player:IsAlive() then
            if player:GetQuestStatus(WELCOME) == INCOMPLETE then
                for npc, line in pairs(HELLO) do
                    local c = player:GetReqKillOrCastCurrentCount(WELCOME, npc) < 1 and player:GetNearestCreature(6, npc, 0, 1)
                    if c then
                        c:SendUnitSay(line, 0)
                        player:KilledMonsterCredit(npc)
                    end
                end
            end
            if player:GetQuestStatus(FAITHFUL) == INCOMPLETE and Dist(player, INN[1], INN[2], INN[3]) <= 14 and math.abs(player:GetZ() - INN[3]) <= 7 then
                if not listening[player:GetGUIDLow()] then
                    player:SendAreaTriggerMessage("你屏住呼吸，听他们说话……")
                    Scene(player, TALK, 4000, function(p)
                        if p:GetQuestStatus(FAITHFUL) == INCOMPLETE and Dist(p, INN[1], INN[2], INN[3]) <= 30 then
                            p:KilledMonsterCredit(EAVES)
                            p:SendAreaTriggerMessage("你听清了密教的计划，快回去告诉阿翁达！")
                        end
                    end)
                end
            end
        end
    end
end
CreateLuaEvent(Watch, 1000, 0)

-- The High Order: sit down and listen to Rathiril
local LESSON = {
    { RATHIRIL, "坐吧。你身上的奥术光环很强，哪怕你从未学过一句咒语。" },
    { RATHIRIL, "泽风岛的魔网正在涌出地表。高阶会研究它，是为了让族人能靠自己站稳脚跟。" },
    { RATHIRIL, "我们敬重风之元素，但它们已经离开了。身为上层精灵的后裔，我们不能只会等待。" },
    { RATHIRIL, "记住这番话。需要的时候，高阶会就在这里。" },
}
RegisterCreatureGossipEvent(RATHIRIL, 1, function(_, player, npc)
    player:GossipClearMenu()
    player:GossipAddQuests(npc)
    if player:GetQuestStatus(LISTEN) == INCOMPLETE then
        player:GossipMenuAddItem(0, "<坐下来，静静倾听>", 0, 1)
    end
    player:GossipSendMenu(1, npc)
end)
RegisterCreatureGossipEvent(RATHIRIL, 2, function(_, player, npc, _, choice)
    player:GossipComplete()
    if choice == 1 and player:GetQuestStatus(LISTEN) == INCOMPLETE then
        player:SetStandState(1)
        Scene(player, LESSON, 4000, function(p)
            p:SetStandState(0)
            if p:GetQuestStatus(LISTEN) == INCOMPLETE then
                p:KilledMonsterCredit(RATHIRIL)
            end
        end)
    end
end)

-- Standing Our Ground: Aamelia walks out, Ferauu and three goons arrive
local function Object(who, guid)
    return guid and who:GetMap():GetWorldObject(guid)
end

local function EndStand(aamelia, won)
    if not stand then
        return
    end
    for _, guid in ipairs(stand.foes) do
        local c = Object(aamelia, guid)
        if c and (not won or not c:IsDead()) then
            c:DespawnOrUnsummon(1000)
        end
    end
    local home = stand.home
    stand = nil
    aamelia:RemoveEvents()
    aamelia:SetHomePosition(home[1], home[2], home[3], home[4])
    aamelia:MoveTo(9, home[1], home[2], home[3], true)
end

local function StandTick(_, _, _, aamelia)
    if not stand then
        return
    end
    stand.t = stand.t + 1
    if stand.t == 3 then
        for k, offset in ipairs({ { 0, 0 }, { 2.5, 1.5 }, { -2.5, 1.5 }, { 0, -2.5 } }) do
            local entry = (k == 1) and FERAUU or GOON
            local c = aamelia:SpawnCreature(entry, COME[1] + offset[1], COME[2] + offset[2], COME[3] + 0.3, aamelia:GetAngle(MEET[1], MEET[2]) + 3.14, TIMED, 180000)
            if c then
                stand.foes[#stand.foes + 1] = c:GetGUID()
                if k == 1 then
                    c:SendUnitYell("小果农们！费劳来收账了！ Little apple farmers! Ferauu is here to collect what is owed!", 0)
                end
                c:SetHomePosition(MEET[1] + offset[1], MEET[2] + offset[2], MEET[3], c:GetO())
                c:MoveTo(k, MEET[1] + offset[1], MEET[2] + offset[2], MEET[3], true)
            end
        end
    elseif stand.t == 8 then
        local hero = GetPlayerByGUID(stand.player)
        aamelia:SendUnitYell("这是我们的果园！滚出去！", 0)
        for k, guid in ipairs(stand.foes) do
            local c = Object(aamelia, guid)
            if c and not c:IsDead() then
                c:AttackStart((k == 2 or not hero) and aamelia or hero)
            end
        end
        local boss = Object(aamelia, stand.foes[1])
        if boss and not aamelia:GetVictim() then
            aamelia:AttackStart(boss)
        end
    end
    local players = aamelia:GetPlayersInRange(90)
    stand.alone = (#players == 0) and stand.alone + 1 or 0
    if stand.alone >= 20 or stand.t >= 170 then
        EndStand(aamelia, false)
    end
end

RegisterCreatureGossipEvent(AAMELIA, 1, function(_, player, npc)
    player:GossipClearMenu()
    player:GossipAddQuests(npc)
    if player:GetQuestStatus(STAND) == INCOMPLETE and not stand then
        player:GossipMenuAddItem(9, "我准备好了，出去会会他们。", 0, 1)
    end
    player:GossipSendMenu(1, npc)
end)
RegisterCreatureGossipEvent(AAMELIA, 2, function(_, player, npc, _, choice)
    player:GossipComplete()
    if choice == 1 and player:GetQuestStatus(STAND) == INCOMPLETE and not stand and npc:GetMapId() == MAP then
        stand = { t = 0, alone = 0, foes = {}, player = player:GetGUID(), home = { npc:GetX(), npc:GetY(), npc:GetZ(), npc:GetO() } }
        npc:SendUnitSay("时候到了，陌生人。不管结果如何，做个了断吧。 It's time, stranger. One way or another, let's finish this.", 0)
        npc:SetHomePosition(MEET[1], MEET[2], MEET[3], npc:GetO())
        npc:SetWalk(false)
        local x, y = npc:GetX() + (MEET[1] - npc:GetX()) * 0.5, npc:GetY() + (MEET[2] - npc:GetY()) * 0.5
        npc:MoveTo(1, x, y, npc:GetZ(), true)
        npc:RegisterEvent(StandTick, 1000, 0)
    end
end)

-- the boss falls (whoever lands the blow): everyone close with the quest gets the credit
RegisterCreatureEvent(FERAUU, 4, function(_, boss)
    for _, p in ipairs(boss:GetPlayersInRange(80)) do
        if p:GetQuestStatus(STAND) == INCOMPLETE and p:GetReqKillOrCastCurrentCount(STAND, FERAUU) < 1 then
            p:KilledMonsterCredit(FERAUU)
        end
    end
    local aamelia = boss:GetNearestCreature(90, AAMELIA, 0, 1)
    if aamelia and stand then
        aamelia:SendUnitYell("我们赢了！", 0)
        EndStand(aamelia, true)
    end
end)
-- Aamelia falls: call it off, she returns when she respawns
RegisterCreatureEvent(AAMELIA, 4, function(_, aamelia)
    if stand then
        for _, guid in ipairs(stand.foes) do
            local c = Object(aamelia, guid)
            if c then
                c:DespawnOrUnsummon(1000)
            end
        end
        stand = nil
    end
end)

-- Blood Tithe: Alvarion tells what happened
RegisterCreatureEvent(252448, 31, function(_, player, npc, quest)
    if quest:GetId() == 92679 then
        npc:SendUnitSay("强盗头子费劳盯上了我们的果园……我伤成这样，只能来城里求援。求你去帮帮阿米莉亚。", 0)
    end
end)
