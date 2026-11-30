-- GILCROW1A：吉尔尼斯(地图 12654)的乌鸦。平时收翅蹲在地上，玩家走近就受惊飞走，几分钟后回到原处。
-- 配套 world SQL：蹲地动作(creature_addon)和允许离地飞行(creature_template_movement)。改动后重启 worldserver。

local MAP, CROW = 12654, 50260
local SCARE = 10            -- 玩家走到水平多少码内起飞
local SCARE_Z = 8           -- 高度差超过这个值不算靠近
local FLOCK = 8             -- 这个范围内的同伴一起起飞
local DISTANCE, CLIMB = 28, 18
local SPEED = 1.8           -- 相对默认速度的倍数
local GONE_MS = 3000        -- 起飞多久后消失
local FORGET = 30           -- 秒。超过后同一编号允许再次起飞
local EVENT_ON_MOVE_IN_LOS = 27
local MOVE_RUN, MOVE_FLIGHT = 1, 6
local TURNS = { 0, 0.8, -0.8, 1.6, -1.6, 2.4, -2.4, math.pi }

local atan2 = math.atan2 or math.atan
local flying = {}

local function Busy(crow)
    local since = flying[crow:GetGUIDLow()]
    return since ~= nil and os.time() - since < FORGET
end

-- 优先背向玩家飞；那个方向被墙挡住就换方向，全挡住则直接向上。
local function Way(crow, away)
    local x, y, z = crow:GetX(), crow:GetY(), crow:GetZ()
    for _, turn in ipairs(TURNS) do
        local a = away + turn
        local tx, ty, tz = x + math.cos(a) * DISTANCE, y + math.sin(a) * DISTANCE, z + CLIMB
        if crow:IsWithinLoS(tx, ty, tz) then
            return tx, ty, tz
        end
    end
    return x, y, z + CLIMB
end

local function TakeOff(crow, fromX, fromY)
    if Busy(crow) or not crow:IsAlive() then
        return
    end
    flying[crow:GetGUIDLow()] = os.time()
    local away = atan2(crow:GetY() - fromY, crow:GetX() - fromX) + (math.random() - 0.5) * 0.9
    local tx, ty, tz = Way(crow, away)
    crow:EmoteState(0)
    crow:SetStandState(0)
    crow:SetDisableGravity(true)
    crow:SetSpeed(MOVE_RUN, SPEED, true)
    crow:SetSpeed(MOVE_FLIGHT, SPEED, true)
    crow:MoveTo(1, tx, ty, tz, false)
    crow:DespawnOrUnsummon(GONE_MS)
end

local function OnSight(_, crow, unit)
    if crow:GetMapId() ~= MAP or Busy(crow) or not crow:IsAlive() then
        return
    end
    local player = unit:ToPlayer()
    if not player or not player:IsAlive() then
        return
    end
    local px, py = player:GetX(), player:GetY()
    local dx, dy = crow:GetX() - px, crow:GetY() - py
    if dx * dx + dy * dy > SCARE * SCARE or math.abs(crow:GetZ() - player:GetZ()) > SCARE_Z then
        return
    end
    for _, other in pairs(crow:GetCreaturesInRange(FLOCK, CROW)) do
        if other:GetGUIDLow() ~= crow:GetGUIDLow() and not Busy(other) then
            other:RegisterEvent(function(_, _, _, late)
                TakeOff(late, px, py)
            end, math.random(80, 600), 1)
        end
    end
    TakeOff(crow, px, py)
end

RegisterCreatureEvent(CROW, EVENT_ON_MOVE_IN_LOS, OnSight)
