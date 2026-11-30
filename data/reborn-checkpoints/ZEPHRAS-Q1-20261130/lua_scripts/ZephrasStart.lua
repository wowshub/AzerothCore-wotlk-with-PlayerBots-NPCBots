-- ZEPHQ1 (Claude): two Thendal Grove quests that need more than a kill: Falling With Style (jump off the watchtower)
-- and The Anchors of Zephras (look through Halaan Hawk-Eye's gift). Server only.
local MAP = 12991
local JUMP, JUMP_CREDIT = 92474, 9251011
local VIEW, VIEW_CREDIT, HALAAN = 94414, 9251012, 257554
local TOP = { 4064.96, 1803.86, 1021.21 }       -- the watchtower platform
local INCOMPLETE = 3
local SLOW_FALL = 130
local primed = {}             -- player guid -> stood on top of the tower

local function Flat(player, spot)
    local dx, dy = player:GetX() - spot[1], player:GetY() - spot[2]
    return math.sqrt(dx * dx + dy * dy)
end

local function Update()
    for _, player in ipairs(GetPlayersInWorld()) do
        if player:GetMapId() == MAP and player:GetQuestStatus(JUMP) == INCOMPLETE and player:IsAlive() then
            local guid = player:GetGUIDLow()
            if Flat(player, TOP) <= 25 and player:GetZ() >= TOP[3] - 6 then
                if not primed[guid] then
                    primed[guid] = true
                    player:SendAreaTriggerMessage("从塔顶跳下去吧，风会托住你。")
                end
                if not player:HasAura(SLOW_FALL) then
                    player:AddAura(SLOW_FALL, player)
                end
            elseif primed[guid] and player:GetZ() <= TOP[3] - 25 and Flat(player, TOP) <= 120 then
                primed[guid] = nil
                player:KilledMonsterCredit(JUMP_CREDIT)
                player:SendAreaTriggerMessage("优雅地着陆了！")
            end
        end
    end
end
CreateLuaEvent(Update, 500, 0)

RegisterCreatureGossipEvent(HALAAN, 1, function(_, player, npc)
    player:GossipClearMenu()
    player:GossipAddQuests(npc)
    if player:GetQuestStatus(VIEW) == INCOMPLETE then
        player:GossipMenuAddItem(0, "让我看看远处的锚点水晶塔。", 0, 1)
    end
    player:GossipSendMenu(1, npc)
end)
RegisterCreatureGossipEvent(HALAAN, 2, function(_, player, npc, _, choice)
    player:GossipComplete()
    if choice == 1 and player:GetQuestStatus(VIEW) == INCOMPLETE then
        npc:SendUnitSay("看那边——云海尽头那座发光的水晶塔。它和另外几座一起，把泽风岛锚定在天上。", 0)
        player:SendAreaTriggerMessage("你借着哈兰的鹰眼，看清了远处的锚点水晶塔。")
        player:KilledMonsterCredit(VIEW_CREDIT)
    end
end)
