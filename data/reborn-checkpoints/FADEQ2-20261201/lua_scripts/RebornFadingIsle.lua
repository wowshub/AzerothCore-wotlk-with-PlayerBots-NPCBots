-- FADEQ2A (Claude): Fading Island escorts. Server only.
-- "Get Him Out": the worker walks to the forward camp, fights beside the player, and beasts come one at a time.
local Q_ESCORT, INCOMPLETE = 927017, 3
local WORKER, THUG, CREDIT = 9270022, 9270111, 9270121
local PATH = { { 1355.64, -3251.93, 208.76 }, { 1359.89, -3254.18, 208.65 }, { 1364.89, -3253.99, 208.66 }, { 1369.77, -3252.97, 208.67 }, { 1373.52, -3253.57, 208.61 }, { 1374.60, -3258.45, 208.53 }, { 1378.56, -3260.62, 208.45 }, { 1381.12, -3264.22, 208.54 }, { 1378.51, -3266.75, 208.50 }, { 1374.49, -3269.42, 209.37 }, { 1369.83, -3271.16, 210.72 }, { 1368.20, -3275.56, 212.09 }, { 1368.69, -3280.29, 213.45 }, { 1370.61, -3284.90, 214.83 }, { 1372.31, -3289.60, 215.37 }, { 1374.00, -3294.31, 215.62 }, { 1369.93, -3296.12, 215.63 }, { 1365.14, -3297.57, 215.63 }, { 1361.61, -3300.62, 217.00 } }
local AMBUSH = { [7] = { 1385.56, -3260.62, 208.69 }, [13] = { 1375.69, -3280.29, 213.16 } }
local TIMED = 3
local FIGHTER, FRIEND, UNTOUCHABLE = 250, 35, 768          -- 250: friendly to players, fought by monsters
local FIREBALL = 133                                       -- rank one

local escort                                               -- the one escort running at a time

local function Dist(a, x, y, z)
    local dx, dy, dz = a:GetX() - x, a:GetY() - y, a:GetZ() - z
    return math.sqrt(dx * dx + dy * dy + dz * dz)
end

local function Arm(npc)
    npc:SetUnitFlags(0)
    npc:SetFaction(FIGHTER)
    npc:SetMaxHealth(700)
    npc:SetHealth(700)
end

local function Disarm(npc)
    npc:SetFaction(FRIEND)
    npc:SetUnitFlags(UNTOUCHABLE)
    npc:SetHealth(npc:GetMaxHealth())
end

local function Help(npc, foe, now)
    npc:SetHomePosition(npc:GetX(), npc:GetY(), npc:GetZ(), npc:GetO())
    if not npc:GetVictim() then
        npc:AttackStart(foe)
    end
    if now then
        npc:CastSpell(foe, FIREBALL, true)
    end
    foe:AddThreat(npc, 60)
end

local function EndEscort(npc, won)
    if not escort then
        return
    end
    for _, guid in ipairs(escort.foes) do
        local c = npc:GetMap():GetWorldObject(guid)
        if c then
            c:DespawnOrUnsummon(1000)
        end
    end
    escort = nil
    npc:RemoveEvents()
    Disarm(npc)
    if won then
        npc:RegisterEvent(function(_, _, _, c)
            c:DespawnOrUnsummon(0)
            c:Respawn()
        end, 60000, 1)
    else
        npc:DespawnOrUnsummon(2000)
    end
end

local function Tick(_, _, _, npc)
    if not escort then
        return
    end
    escort.t = escort.t + 1
    npc:SetHomePosition(npc:GetX(), npc:GetY(), npc:GetZ(), npc:GetO())
    local player = GetPlayerByGUID(escort.player)
    if not player or Dist(player, npc:GetX(), npc:GetY(), npc:GetZ()) > 70 or escort.t > 240 then
        EndEscort(npc, false)
        return
    end
    local strike = escort.t % 3 == 0
    for _, guid in ipairs(escort.foes) do
        local c = npc:GetMap():GetWorldObject(guid)
        if c and not c:IsDead() then
            Help(npc, c, strike)
            return
        end
    end
    if player:IsInCombat() or npc:IsInCombat() then
        local foe = npc:GetVictim() or npc:GetNearestCreature(20, THUG, 0, 1)
        if foe and foe:IsInCombat() then
            Help(npc, foe, strike)
        end
        return
    end
    if npc:GetHealth() < npc:GetMaxHealth() then
        npc:SetHealth(npc:GetMaxHealth())
    end
    local aim = PATH[escort.step]
    if Dist(npc, aim[1], aim[2], aim[3]) <= 2.5 then
        local off = AMBUSH[escort.step]
        if off and not escort.sprung[escort.step] then
            escort.sprung[escort.step] = true
            npc:SendUnitSay("追来了！我顶住他，你快打！", 0)
            local c = npc:SpawnCreature(THUG, off[1], off[2], off[3], 0, TIMED, 120000)
            if c then
                local health = math.max(1, math.floor(c:GetMaxHealth() * 0.6))
                c:SetMaxHealth(health)
                c:SetHealth(health)
                escort.foes[#escort.foes + 1] = c:GetGUID()
                c:AttackStart(npc)
                c:AddThreat(npc, 200)
                npc:AttackStart(c)
                return
            end
        end
        if escort.step >= #PATH then
            npc:SendUnitSay("出了公司地盘，安全了。你先回去跟老锅说一声，我随后就到。", 0)
            if player:GetQuestStatus(Q_ESCORT) == INCOMPLETE and player:GetReqKillOrCastCurrentCount(Q_ESCORT, CREDIT) < 1 then
                player:KilledMonsterCredit(CREDIT)
            end
            EndEscort(npc, true)
            return
        end
        escort.step = escort.step + 1
        aim = PATH[escort.step]
    end
    local still = escort.at and Dist(npc, escort.at[1], escort.at[2], escort.at[3]) < 0.3
    escort.stalled = still and (escort.stalled or 0) + 1 or 0
    escort.at = { npc:GetX(), npc:GetY(), npc:GetZ() }
    if escort.moving ~= escort.step or escort.stalled >= 3 then
        escort.moving, escort.stalled = escort.step, 0
        npc:MoveTo(escort.step, aim[1], aim[2], aim[3], true)
    end
end

local function CanStart(player)
    return player:GetQuestStatus(Q_ESCORT) == INCOMPLETE and player:GetReqKillOrCastCurrentCount(Q_ESCORT, CREDIT) < 1 and not escort
end

local function Start(player, npc)
    if escort then
        return
    end
    escort = { t = 0, step = 1, foes = {}, sprung = {}, player = player:GetGUID() }
    Arm(npc)
    npc:SendUnitSay("走！跟紧点，打起来我们一起上。", 0)
    npc:SetWalk(false)
    npc:RegisterEvent(Tick, 1000, 0)
end

RegisterCreatureGossipEvent(WORKER, 1, function(_, player, npc)
    player:GossipClearMenu()
    player:GossipAddQuests(npc)
    if CanStart(player) then
        player:GossipMenuAddItem(9, "走吧，我护送你回前哨。", 0, 1)
    end
    player:GossipSendMenu(1, npc)
end)

RegisterCreatureGossipEvent(WORKER, 2, function(_, player, npc)
    player:GossipComplete()
    if CanStart(player) then
        Start(player, npc)
    end
end)

-- the quest was just taken from him: start straight away
RegisterCreatureEvent(WORKER, 31, function(_, player, npc, quest)
    if quest:GetId() == Q_ESCORT and CanStart(player) then
        Start(player, npc)
    end
end)

-- if he falls, the escort ends and can be taken again once he is back
RegisterCreatureEvent(WORKER, 4, function(_, npc)
    if escort then
        EndEscort(npc, false)
    end
end)
