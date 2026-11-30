-- GILFORMS1A：初代狼人(种族 124)的剧情外观和“双形态”。改动后重启 worldserver。
--  开场在吉尔尼斯时是人类外貌；被咬后(任务 14222 / 14375)变成狼人；
--  交任务 14313《重归人类》后学会“双形态”(法术 68996)，脱战时在两种外貌间切换；进入战斗自动变回狼人。
--  只影响种族 124。人类外貌是一套固定装束，不显示身上的装备。

local RACE = 124
local MAP = 12654
local SPELL = 68996                         -- 双形态
local BITTEN_QUEST, BITTEN_NEXT = 14222, 14375
local LEARN_QUEST = 14313
local OPENING_LEVEL = 15                    -- 开场人类外貌只用于刚出生的角色
local HUMAN = { [0] = 712007, [1] = 4618 }  -- 男 / 女 的人类外貌

local EVENT_LOGIN, EVENT_CAST, EVENT_ENTER_COMBAT = 3, 5, 33

local chosen = {}                           -- 角色编号 -> 是否选择人类外貌
local told = {}                             -- 角色编号 -> 已提示过被咬

local function Chosen(player)
    local id = player:GetGUIDLow()
    if chosen[id] == nil then
        local row = CharDBQuery("SELECT `human` FROM `reborn_worgen_forms` WHERE `guid` = " .. id)
        chosen[id] = row ~= nil and row:GetUInt32(0) == 1
    end
    return chosen[id]
end

local function Choose(player, human)
    local id = player:GetGUIDLow()
    chosen[id] = human
    CharDBExecute("REPLACE INTO `reborn_worgen_forms` (`guid`, `human`) VALUES (" .. id .. ", " .. (human and 1 or 0) .. ")")
end

local function Bitten(player)
    return player:GetQuestRewardStatus(BITTEN_QUEST) or player:GetQuestRewardStatus(BITTEN_NEXT)
        or player:GetQuestStatus(BITTEN_NEXT) ~= 0 or player:GetQuestRewardStatus(LEARN_QUEST)
end

local function WantsHuman(player)
    if player:HasSpell(SPELL) then
        return Chosen(player)
    end
    if Bitten(player) then
        return false
    end
    return player:GetMapId() == MAP and player:GetLevel() <= OPENING_LEVEL
end

-- 只在“本来外貌”和“人类外貌”之间切换；变形、变羊等其他外观不去动。
local function Apply(player)
    local human = HUMAN[player:GetGender()]
    if not human then
        return
    end
    local shown = player:GetDisplayId()
    if WantsHuman(player) then
        if shown == player:GetNativeDisplayId() then
            player:SetDisplayId(human)
        end
    elseif shown == human then
        player:DeMorph()
    end
end

local function Tick()
    for _, player in ipairs(GetPlayersInWorld()) do
        if player:GetRace() == RACE then
            if player:GetQuestRewardStatus(LEARN_QUEST) and not player:HasSpell(SPELL) then
                player:LearnSpell(SPELL)
                player:SendAreaTriggerMessage("你学会了“双形态”。脱离战斗时使用它，可以在人类与狼人之间切换。")
                player:SendBroadcastMessage("你学会了“双形态”(法术书“综合”页)。脱离战斗时使用它，可以在人类与狼人之间切换。")
            end
            local id = player:GetGUIDLow()
            if not player:HasSpell(SPELL) and player:GetMapId() == MAP and player:GetDisplayId() == HUMAN[player:GetGender()] and Bitten(player) and not told[id] then
                told[id] = true
                player:SendAreaTriggerMessage("伤口发烫，你的身体变成了狼人……")
                player:SendBroadcastMessage("伤口发烫，你的身体变成了狼人……")
            end
            Apply(player)
        end
    end
end

RegisterPlayerEvent(EVENT_LOGIN, function(_, player)
    chosen[player:GetGUIDLow()] = nil
end)

RegisterPlayerEvent(EVENT_CAST, function(_, player, spell)
    if player:GetRace() ~= RACE or spell:GetEntry() ~= SPELL then
        return
    end
    Choose(player, not Chosen(player))
    Apply(player)
end)

RegisterPlayerEvent(EVENT_ENTER_COMBAT, function(_, player)
    if player:GetRace() == RACE and player:HasSpell(SPELL) and Chosen(player) then
        Choose(player, false)
        Apply(player)
    end
end)

CreateLuaEvent(Tick, 1000, 0)
