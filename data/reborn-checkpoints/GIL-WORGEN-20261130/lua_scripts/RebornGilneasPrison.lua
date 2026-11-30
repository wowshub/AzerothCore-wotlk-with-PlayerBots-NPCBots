-- GIL3A：任务 14154《命悬一线》。站在监狱屋顶时狼人幼崽成波扑上来；守满 120 秒得到“坚守”计数。
-- 离开屋顶或死亡会重新计时。击杀 10 只是任务自带的另一个目标。改动后重启 worldserver。

local MAP, QUEST, RUNT, CREDIT = 12654, 14154, 35456, 9214154
local CX, CY, RADIUS, FLOOR = -1678, 1444, 40, 48   -- 屋顶中心、半径、最低高度
local HOLD, WAVE, ALIVE_CAP = 120, 10, 6
local INCOMPLETE = 3
local TIMED_OUT_OF_COMBAT = 4
-- 零售该任务阶段里狼人幼崽的四个位置
local SPOTS = {
    { -1683.86, 1450.26, 52.29, 4.831 },
    { -1676.80, 1447.48, 52.29, 4.074 },
    { -1673.24, 1435.41, 52.29, 2.687 },
    { -1672.97, 1443.37, 52.29, 3.824 },
}

local held = {}      -- 角色编号 -> 已坚守秒数
local finished = {}  -- 角色编号 -> 本次任务已发过坚守计数

local function OnRoof(player)
    if player:GetMapId() ~= MAP or not player:IsAlive() or player:GetZ() < FLOOR then
        return false
    end
    local dx, dy = player:GetX() - CX, player:GetY() - CY
    return dx * dx + dy * dy <= RADIUS * RADIUS
end

local function Wave(player)
    local alive = 0
    for _, runt in pairs(player:GetCreaturesInRange(RADIUS + 10, RUNT)) do
        if runt:IsAlive() then
            alive = alive + 1
        end
    end
    local first = math.random(#SPOTS)
    for i = 0, 1 do
        if alive + i >= ALIVE_CAP then
            return
        end
        local s = SPOTS[(first + i - 1) % #SPOTS + 1]
        local runt = player:SpawnCreature(RUNT, s[1], s[2], s[3], s[4], TIMED_OUT_OF_COMBAT, 20000)
        if runt then
            runt:AttackStart(player)
        end
    end
end

local function Tick()
    for _, player in ipairs(GetPlayersInWorld()) do
        local id = player:GetGUIDLow()
        if player:GetQuestStatus(QUEST) ~= INCOMPLETE then
            held[id], finished[id] = nil, nil
        elseif OnRoof(player) then
            local t = held[id]
            if not t then
                t = 0
                if not finished[id] then
                    player:SendAreaTriggerMessage("守住屋顶！坚持 " .. HOLD .. " 秒。")
                end
            end
            if t % WAVE == 0 then
                Wave(player)
            end
            t = t + 1
            held[id] = t
            if not finished[id] then
                if t >= HOLD then
                    finished[id] = true
                    player:KilledMonsterCredit(CREDIT)
                    player:SendAreaTriggerMessage("你守住了屋顶！")
                elseif t % 30 == 0 then
                    player:SendAreaTriggerMessage("还要坚持 " .. (HOLD - t) .. " 秒。")
                end
            end
        elseif held[id] then
            held[id] = nil
            if not finished[id] then
                player:SendAreaTriggerMessage("离开了屋顶，计时重新开始。")
            end
        end
    end
end

CreateLuaEvent(Tick, 1000, 0)
