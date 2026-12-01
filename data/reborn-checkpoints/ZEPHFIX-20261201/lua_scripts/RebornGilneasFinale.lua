-- GIL8A (Claude): the last Gilneas quests. Battle for Gilneas City scene, the hunt for Sylvanas, the bat /
-- glaive thrower / hippogryph helpers and the ship to Rut'theran Village. Server only.
local MAP = 12654
local BATTLE, HUNT, BOMB, SIEGE, ENDGAME, SAIL = 24904, 24902, 24920, 24681, 26706, 14434
local GOREROT, BATTLE_CREDIT, SYLVANAS, WARHOWL = 38331, 38854, 38469, 38533
local KRENNAN, NIGHTWIND = 38553, 36616
local BAT, THROWER, HIPPOGRYPH = 9196501, 9196502, 9196503
local INCOMPLETE, COMPLETE = 3, 1
local SLOW_FALL = 130
local FIELD = {-1718.17, 1405.45, 22.15, 0.709}      -- next to Gorerot
local SQUARE = {-1678.10, 1611.80, 21.60, 5.500}    -- where Sylvanas waits in the cathedral square
local OVERLOOK = {-1606.30, 1510.00, 30.00, 0.810}
local KING = {-1640.56, 1647.88, 22.75, 3.665}        -- return point after the bat
local HARBOR = {-1293.28, 2129.40, 6.55, 3.142}    -- return point after the hippogryph
local DOCK = {1, 8704.53, 944.68, 13.52, 3.0}
-- quest -> vehicle, return point
local RIDES = { [BOMB] = {BAT, KING}, [SIEGE] = {THROWER, nil}, [ENDGAME] = {HIPPOGRYPH, HARBOR} }

local scene = {}    -- player guid -> true while a scene is running
local riding = {}   -- player guid -> {quest, vehicle entry, seconds since the objectives were done}

local function Doing(player, quest)
    return player:GetQuestStatus(quest) == INCOMPLETE
end

local function Say(player, text)
    player:SendAreaTriggerMessage(text)
    player:SendBroadcastMessage(text)
end

local function Near(player, spot, range)
    local dx, dy, dz = player:GetX() - spot[1], player:GetY() - spot[2], player:GetZ() - spot[3]
    return dx * dx + dy * dy <= range * range and math.abs(dz) < 12
end

-- lines: {seconds, actor index or 0 for a screen message, text}
local function Play(player, actors, lines, credit, quest)
    local guid = player:GetGUIDLow()
    scene[guid] = true
    local spawned = {}
    local last = 0
    for i, a in ipairs(actors) do
        local c = player:SpawnCreature(a[1], a[2], a[3], a[4], a[5], 3, 40000)
        spawned[i] = c and c:GetGUID()
    end
    for _, line in ipairs(lines) do
        last = math.max(last, line[1])
    end
    local step = 0
    player:RegisterEvent(function(_, _, _, who)
        step = step + 1
        for _, line in ipairs(lines) do
            if line[1] == step then
                local actor = line[2] > 0 and spawned[line[2]] and who:GetMap():GetWorldObject(spawned[line[2]])
                if actor then
                    actor:SendUnitYell(line[3], 0)
                else
                    Say(who, line[3])
                end
            end
        end
        if step >= last then
            scene[guid] = nil
            if Doing(who, quest) then
                who:KilledMonsterCredit(credit)
            end
        end
    end, 1000, last)
end

local function BattleScene(player)
    local s = SQUARE
    Play(player, { {SYLVANAS, s[1], s[2], s[3], s[4]} }, {
        {1, 1, "够了！ Enough!"},
        {4, 1, "让我看看，没了那个顽固的国王，吉尔尼斯还能硬撑多久！ Let's see how brave Gilneas gets on without its stubborn leader!"},
        {7, 0, "希尔瓦娜斯向格雷迈恩国王放出毒箭，利亚姆王子冲上前替父亲挡下了这一箭！"},
        {10, 1, "可惜了。这支箭上的毒，本不该浪费在你的小崽子身上。我们后会有期。 Such a waste. We'll meet again."},
        {13, 0, "利亚姆王子：“我们做到了……我们夺回了自己的城市……” 王子倒下了。"},
    }, BATTLE_CREDIT, BATTLE)
end

local function HuntScene(player)
    local s = OVERLOOK
    Play(player, { {SYLVANAS, s[1], s[2], s[3], s[4]}, {WARHOWL, s[1] + 3, s[2] + 2, s[3], s[4] + 3.14} }, {
        {1, 0, "托比亚斯压低声音：“嘘……她就在那儿。”"},
        {3, 2, "看来吉尔尼斯快要脱离你的掌控了，希尔瓦娜斯。加尔鲁什担心这场入侵得他亲自来打。"},
        {7, 1, "告诉加尔鲁什，一切尽在掌握。"},
        {10, 2, "你倒是很有把握，陛下。我郑重希望你没打算动用瘟疫——加尔鲁什明令禁止。"},
        {14, 2, "那我就回去向首领复命了。告辞，女士。"},
        {17, 0, "希尔瓦娜斯打算动用瘟疫！快回去告诉罗娜。"},
    }, SYLVANAS, HUNT)
end

local function Ride(player, guid)
    local state = riding[guid]
    if player:IsOnVehicle() then
        if not state then
            for quest, info in pairs(RIDES) do
                if player:GetQuestStatus(quest) ~= 0 then
                    local v = player:GetNearestCreature(8, info[1])
                    if v then
                        state = { quest = quest, entry = info[1], done = 0 }
                        riding[guid] = state
                        break
                    end
                end
            end
        end
        if not state then
            return
        end
        if state.entry ~= THROWER and not player:HasAura(SLOW_FALL) then
            player:AddAura(SLOW_FALL, player)     -- leaving the mount in the air must not kill
        end
        local info = RIDES[state.quest]
        if info[2] and player:GetQuestStatus(state.quest) == COMPLETE then
            state.done = state.done + 1
            if state.done == 1 then
                Say(player, "目标完成，5秒后送你回去。")
            elseif state.done >= 5 then
                local v = player:GetNearestCreature(8, state.entry)
                local p = info[2]
                riding[guid] = nil
                player:Teleport(MAP, p[1], p[2], p[3], p[4])
                if v then
                    v:DespawnOrUnsummon(1000)
                end
            end
        end
    elseif state then
        riding[guid] = nil
        local v = player:GetNearestCreature(40, state.entry)
        if v then
            v:DespawnOrUnsummon(5000)     -- it comes back at its post
        end
    end
end

local function Update()
    for _, player in ipairs(GetPlayersInWorld()) do
        if player:GetMapId() == MAP and not player:IsGM() then
            local guid = player:GetGUIDLow()
            Ride(player, guid)
            if not scene[guid] and player:IsAlive() then
                if Doing(player, BATTLE) and Near(player, SQUARE, 22)
                    and player:GetReqKillOrCastCurrentCount(BATTLE, GOREROT) >= 1 then
                    BattleScene(player)
                elseif Doing(player, HUNT) and Near(player, OVERLOOK, 16) then
                    HuntScene(player)
                end
            end
        end
    end
end
CreateLuaEvent(Update, 1000, 0)

RegisterCreatureGossipEvent(KRENNAN, 1, function(_, player, npc)
    player:GossipClearMenu()
    if Doing(player, BATTLE) then
        player:GossipMenuAddItem(9, "带我进入军事区的战场。", 0, 1)
        if player:GetReqKillOrCastCurrentCount(BATTLE, GOREROT) >= 1 then
            player:GossipMenuAddItem(9, "腐血怪倒下了，带我去大教堂广场。", 0, 2)
        end
    end
    player:GossipSendMenu(1, npc)
end)
RegisterCreatureGossipEvent(KRENNAN, 2, function(_, player, _, _, choice)
    player:GossipComplete()
    if not Doing(player, BATTLE) then
        return
    end
    if choice == 1 then
        player:Teleport(MAP, FIELD[1], FIELD[2], FIELD[3], FIELD[4])
    elseif choice == 2 and player:GetReqKillOrCastCurrentCount(BATTLE, GOREROT) >= 1 then
        player:Teleport(MAP, SQUARE[1] + 9, SQUARE[2] - 9, SQUARE[3], 2.3)
    end
end)

local function Aboard(player)
    return player:GetQuestStatus(SAIL) ~= 0 or player:GetQuestRewardStatus(SAIL)
end

RegisterCreatureGossipEvent(NIGHTWIND, 1, function(_, player, npc)
    player:GossipClearMenu()
    if npc:IsQuestGiver() then
        player:GossipAddQuests(npc)
    end
    if Aboard(player) then
        if npc:GetMapId() == MAP then
            player:GossipMenuAddItem(2, "现在登船，前往鲁瑟兰村。", 0, 1)
            player:GossipMenuAddItem(0, "我再待一会儿。", 0, 2)
        end
    end
    player:GossipSendMenu(1, npc)
end)
RegisterCreatureGossipEvent(NIGHTWIND, 2, function(_, player, npc, _, choice)
    player:GossipComplete()
    if choice == 2 then
        npc:SendUnitSay("不急。想走的时候再来找我。", 0)
    end
    if choice == 1 and Aboard(player) then
        player:Teleport(DOCK[1], DOCK[2], DOCK[3], DOCK[4], DOCK[5])
    end
end)
