-- GIL4A：吉尔尼斯第四批任务的几处脚本。改动后重启 worldserver。
--  1. 14293《营救克雷南·阿朗纳斯》：和克雷南对话即营救成功。
--  2. 14218《血与灰烬》：火炮是数据库里的载具，不需要脚本(GILCANNON1A)。
--  3. 14375《人性的最后机会》：接下任务后被狼人扑倒，醒来时在暮湾镇国王面前。

local MAP = 12654
local KRENNAN, RESCUE = 35753, 14293
local CROWLEY, BITTEN = 35566, 14375
local INCOMPLETE = 3
local WAKE = { -1822.97, 2291.76, 42.39, 0.405 }                   -- 暮湾镇国王面前的落点


RegisterCreatureGossipEvent(KRENNAN, 1, function(_, player, creature)
    player:GossipComplete()
    if player:GetQuestStatus(RESCUE) == INCOMPLETE then
        player:KilledMonsterCredit(KRENNAN)
        player:SendAreaTriggerMessage("你把克雷南·阿朗纳斯救了下来！去向高弗雷勋爵复命。")
    end
end)

RegisterCreatureEvent(CROWLEY, 31, function(_, player, _, quest)
    if quest:GetId() ~= BITTEN then
        return
    end
    player:SendAreaTriggerMessage("一只狼人扑倒了你……你眼前一黑。")
    player:RegisterEvent(function(_, _, _, late)
        late:Teleport(MAP, WAKE[1], WAKE[2], WAKE[3], WAKE[4])
        late:SendAreaTriggerMessage("不知过了多久，你在暮湾镇醒来。国王就在你面前。")
    end, 3000, 1)
end)
