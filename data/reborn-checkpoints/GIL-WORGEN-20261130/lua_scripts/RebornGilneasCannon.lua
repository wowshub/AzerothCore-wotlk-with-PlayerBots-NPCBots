-- GILCANNON1B：叛军火炮的落点补判。改动后重启 worldserver。
-- 炮弹本身会炸伤落点附近的狼人；本服地面模型偶尔会让爆炸判定落空。这里在炮弹落地后，
-- 把落点周围还活着的血牙猎手补掉，并记到开炮玩家的任务上(狂暴猎手同样记)。

local CANNON, SHOT = 9196400, 51421      -- 冬拥湖城防炮的开炮技能
local QUEST, STALKER = 14218, 35229
local TARGETS = { 35229, 35627 }       -- 血牙猎手和炮前的狂暴猎手，都记到本任务上
local RADIUS, HEIGHT = 14, 15           -- 落点水平半径、允许的高度差(码)
local SPEED, SETTLE = 10, 800           -- 按最慢的炮弹速度估算，保证在落地之后补判
local SEARCH = 200
local INCOMPLETE = 3
local ON_CAST = 2

local function Land(cannon, owner, x, y, z)
    local player = GetPlayerByGUID(owner)
    if not player or player:GetQuestStatus(QUEST) ~= INCOMPLETE then
        return
    end
    local hit = 0
    for _, entry in ipairs(TARGETS) do
        for _, worgen in pairs(cannon:GetCreaturesInRange(SEARCH, entry)) do
            if player:GetQuestStatus(QUEST) ~= INCOMPLETE then
                break
            end
            local dx, dy = worgen:GetX() - x, worgen:GetY() - y
            if worgen:IsAlive() and dx * dx + dy * dy <= RADIUS * RADIUS and math.abs(worgen:GetZ() - z) <= HEIGHT then
                player:Kill(worgen, false)
                player:KilledMonsterCredit(STALKER)
                hit = hit + 1
            end
        end
    end
    if hit > 0 then
        player:SendAreaTriggerMessage("炮弹落点又放倒了 " .. hit .. " 只狼人。")
    end
end

RegisterSpellEvent(SHOT, ON_CAST, function(_, caster, spell)
    if not caster or caster:GetEntry() ~= CANNON then
        return                              -- 冬拥湖的炮也用这个技能
    end
    local x, y, z = spell:GetTargetDest()
    if type(x) ~= "number" or type(y) ~= "number" or type(z) ~= "number" then
        return
    end
    local owner = caster:GetCharmerGUID()
    if not owner then
        return
    end
    local dx, dy = x - caster:GetX(), y - caster:GetY()
    local flight = math.floor(math.sqrt(dx * dx + dy * dy) / SPEED * 1000) + SETTLE
    caster:RegisterEvent(function(_, _, _, gun)
        Land(gun, owner, x, y, z)
    end, flight, 1)
end)
