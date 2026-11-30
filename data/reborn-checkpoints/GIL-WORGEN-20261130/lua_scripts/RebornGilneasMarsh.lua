-- GIL6A：吉尔尼斯第六批任务的脚本。改动后重启 worldserver。
--  14416 带回高山马：点击马，它跟着走，到罗娜身边计数。
--  24438 大迁徙：点击庄园下方的驿站马车，传送到沼泽边的翻车地点。

local MAP = 12654
local INCOMPLETE = 3
local HORSE, HORSE_CREDIT, HORSE_QUEST, LORNA = 51589, 36560, 14416, 36457
local LORNA_REACH, FOLLOW_LIMIT, FOLLOW_SECONDS = 20, 90, 240
local CARRIAGE, EXODUS = 44928, 24438
local CRASH = { -2216.06, 1809.64, 12.30, 3.142 }

local function Needs(player, quest)
    return player and player:GetQuestStatus(quest) == INCOMPLETE
end

local led = {}                              -- 马的编号 -> 正在赶它的人

local function Release(horse, delay)
    led[horse:GetGUIDLow()] = nil
    horse:RemoveEvents()
    horse:DespawnOrUnsummon(delay)
end

RegisterCreatureGossipEvent(HORSE, 1, function(_, player, horse)
    player:GossipComplete()
    local id = horse:GetGUIDLow()
    if not Needs(player, HORSE_QUEST) or led[id] then
        return
    end
    local owner, seconds = player:GetGUID(), 0
    led[id] = owner
    horse:MoveFollow(player, 2.5, 3.14)
    player:SendAreaTriggerMessage("马跟上来了。把它带到果园的罗娜身边。")
    horse:RegisterEvent(function(_, _, _, who)
        seconds = seconds + 1
        local rider = GetPlayerByGUID(owner)
        if not Needs(rider, HORSE_QUEST) or seconds > FOLLOW_SECONDS or rider:GetMapId() ~= MAP or who:GetDistance(rider) > FOLLOW_LIMIT then
            Release(who, 0)
            return
        end
        if who:GetNearestCreature(LORNA_REACH, LORNA) then
            rider:KilledMonsterCredit(HORSE_CREDIT)
            rider:SendAreaTriggerMessage("一匹高山马安全带回来了。")
            Release(who, 3000)
        end
    end, 1000, 0)
end)

RegisterCreatureGossipEvent(CARRIAGE, 1, function(_, player, carriage)
    player:GossipClearMenu()
    if not Needs(player, EXODUS) then
        player:SendAreaTriggerMessage("车队还没准备出发。")
        player:GossipComplete()
        return
    end
    player:GossipMenuAddItem(0, "登上马车(撤离)", 0, 1)
    player:GossipSendMenu(1, carriage)
end)

RegisterCreatureGossipEvent(CARRIAGE, 2, function(_, player, _, _, choice)
    player:GossipComplete()
    if choice == 1 and Needs(player, EXODUS) then
        player:KilledMonsterCredit(CARRIAGE)
        player:SendAreaTriggerMessage("马车疾驰向东……忽然一声巨响，食人魔把车掀翻了。")
        player:Teleport(MAP, CRASH[1], CRASH[2], CRASH[3], CRASH[4])
    end
end)
