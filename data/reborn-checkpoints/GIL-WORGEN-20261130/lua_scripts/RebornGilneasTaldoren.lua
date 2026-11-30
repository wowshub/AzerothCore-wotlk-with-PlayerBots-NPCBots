-- GIL7A：吉尔尼斯第七批任务的脚本。改动后重启 worldserver。
--  24677 侧击被遗忘者：向休厄尔勋爵借马，直接送到马场前哨的罗娜身边。

local MAP = 12654
local HEWELL, FLANK = 38764, 24677
local LIVERY = { -1362.11, 1209.90, 35.80, 3.142 }

-- 接过任务(进行中、可交)或已经交过的角色都可以借马，方便来回。
local function MayRide(player)
    return player:GetQuestStatus(FLANK) ~= 0 or player:GetQuestRewardStatus(FLANK)
end

RegisterCreatureGossipEvent(HEWELL, 1, function(_, player, hewell)
    player:GossipClearMenu()
    if not MayRide(player) then
        player:SendAreaTriggerMessage("休厄尔勋爵：国王还没吩咐我给你备马。")
        player:GossipComplete()
        return
    end
    player:GossipMenuAddItem(0, "借一匹马，去马场前哨", 0, 1)
    player:GossipSendMenu(1, hewell)
end)

RegisterCreatureGossipEvent(HEWELL, 2, function(_, player, _, _, choice)
    player:GossipComplete()
    if choice == 1 and MayRide(player) then
        player:SendAreaTriggerMessage("你策马穿过山路，来到了马场前哨。")
        player:Teleport(MAP, LIVERY[1], LIVERY[2], LIVERY[3], LIVERY[4])
    end
end)
