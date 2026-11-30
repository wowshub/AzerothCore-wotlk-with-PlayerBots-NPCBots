-- GIL2A：吉尔尼斯(地图 12654)第一批的场景切换和敲门效果。
-- 零售规则(phase_area)：接下任务 14091《事有蹊跷》之前是开场场景，接下(或交过)之后是狼人入侵场景。
-- 位面：1=一直可见  2=开场  4=入侵。GM 模式不处理(GM 本来能看到全部)。

local MAP = 12654
local SWITCH_QUEST = 14091
local BEFORE, AFTER = 1 + 2, 1 + 4
local DOOR, EVACUATE_QUEST = 195327, 14098
local CITIZEN, WORGEN = 34851, 34884
local STATUS_COMPLETE, STATUS_INCOMPLETE = 1, 3

local managed = {}

local function WantedPhase(player)
    if player:GetQuestRewardStatus(SWITCH_QUEST) then
        return AFTER
    end
    local status = player:GetQuestStatus(SWITCH_QUEST)
    if status == STATUS_COMPLETE or status == STATUS_INCOMPLETE then
        return AFTER
    end
    return BEFORE
end

-- 机器人队友没有吉尔尼斯任务记录：跟随队长看到的场景，否则看不见狼人、帮不上忙。
local FIRST_QUEST = 14078
local function PhaseFor(player)
    local want = WantedPhase(player)
    if want == BEFORE and player:GetQuestStatus(FIRST_QUEST) == 0 and not player:GetQuestRewardStatus(FIRST_QUEST) then
        local group = player:GetGroup()
        local leader = group and GetPlayerByGUID(group:GetLeaderGUID())
        if leader and leader:GetGUIDLow() ~= player:GetGUIDLow() and leader:GetMapId() == MAP then
            return WantedPhase(leader)
        end
    end
    return want
end

local function Update()
    for _, player in ipairs(GetPlayersInWorld()) do
        local id = player:GetGUIDLow()
        if player:GetMapId() == MAP then
            if not player:IsGM() then
                local want = PhaseFor(player)
                if player:GetPhaseMask() ~= want then
                    player:SetPhaseMask(want, true)
                end
                managed[id] = true
            end
        elseif managed[id] then
            managed[id] = nil
            if not player:IsGM() then
                player:SetPhaseMask(1, true)
            end
        end
    end
end

CreateLuaEvent(Update, 1000, 0)

-- 敲门：开门的住户跑出来撤离。只做演出，任务计数由物体本身完成(这里什么都不返回)。
local LINES = {
    "好的，好的，我们这就走！ We're leaving, we're leaving!",
    "天哪，外面出什么事了？ What is happening out there?",
    "孩子们，快，跟上！ Hurry, children, follow me!",
}

local function OnDoor(event, door, player)
    if not player or player:GetMapId() ~= MAP or player:GetQuestStatus(EVACUATE_QUEST) ~= STATUS_INCOMPLETE then
        return
    end
    local x, y, z = player:GetLocation()
    local dx, dy, dz = door:GetLocation()
    local citizen = player:SpawnCreature(CITIZEN, (x + dx) / 2, (y + dy) / 2, z, math.atan2(y - dy, x - dx), 3, 8000)
    if citizen then
        citizen:SendUnitSay(LINES[math.random(#LINES)], 0)
        citizen:MoveTo(1, x + (x - dx) * 4, y + (y - dy) * 4, z)
    end
end

-- 物体事件在世界载入完成后注册(启动时脚本可能早于物体模板载入)
local registered = false
local function Register()
    if registered then
        return
    end
    registered = pcall(RegisterGameObjectEvent, DOOR, 14, OnDoor)
end
RegisterServerEvent(14, Register) -- WORLD_EVENT_ON_STARTUP
Register() -- .reload ale 时直接注册

print(">>Script: RebornGilneas loading...OK")
