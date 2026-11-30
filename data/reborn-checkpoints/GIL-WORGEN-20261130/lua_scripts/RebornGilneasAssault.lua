-- GIL8B (Claude): the assault on Gilneas City. Talk to Prince Liam at the west bridge: the city gate opens and he
-- leads the militia through Merchant Square and the Military District to the Cathedral square. Server only.
local MAP = 12654
local QUEST = 24904
local LIAM, SOLDIER, ENEMY, ABOMINATION, GOREROT, GATE = 38218, 9196512, 9196511, 38420, 38331, 195578
local FOES = { ENEMY, ABOMINATION, GOREROT }
local INCOMPLETE = 3
local MANUAL, GONE_WHEN_IDLE = 8, 4            -- temporary summon kinds
local SOLDIERS = 10
local ROUTE = {
    { -1408.70, 1260.00, 36.60 },
    { -1417.45, 1273.36, 37.20 },
    { -1417.79, 1287.80, 36.60 },
    { -1414.68, 1302.15, 36.90 },
    { -1420.93, 1313.59, 35.90 },
    { -1426.00, 1325.00, 35.10 },
    { -1424.63, 1343.51, 35.70 },
    { -1433.50, 1358.00, 35.90 },
    { -1442.91, 1368.50, 35.80 },
    { -1456.51, 1372.24, 36.20 },
    { -1466.76, 1381.59, 36.80 },
    { -1480.44, 1384.59, 36.50 },
    { -1480.00, 1398.00, 36.10 },
    { -1494.14, 1391.71, 36.20 },
    { -1500.68, 1378.97, 36.00 },
    { -1503.34, 1363.37, 36.30 },
    { -1514.11, 1357.50, 37.10 },
    { -1525.99, 1354.77, 36.20 },
    { -1540.90, 1354.37, 36.10 },
    { -1548.05, 1342.13, 35.80 },
    { -1560.15, 1335.13, 35.90 },
    { -1569.00, 1326.97, 36.20 },
    { -1574.98, 1316.73, 35.60 },
    { -1588.51, 1314.36, 28.20 },
    { -1602.56, 1315.12, 20.60 },
    { -1614.58, 1321.12, 20.70 },
    { -1628.37, 1320.49, 19.60 },
    { -1633.06, 1334.99, 19.50 },
    { -1647.84, 1335.21, 17.80 },
    { -1662.50, 1334.80, 15.80 },
    { -1677.26, 1336.03, 15.80 },
    { -1689.94, 1330.94, 16.90 },
    { -1702.53, 1339.54, 19.50 },
    { -1711.06, 1347.75, 20.10 },
    { -1715.44, 1362.27, 20.10 },
    { -1722.71, 1374.74, 20.10 },
    { -1725.42, 1388.45, 21.60 },
    { -1718.82, 1398.08, 22.50 },
    { -1717.18, 1413.93, 22.20 },
    { -1704.20, 1417.50, 22.00 },
    { -1717.21, 1413.58, 22.20 },
    { -1718.89, 1397.37, 22.50 },
    { -1730.97, 1391.35, 21.20 },
    { -1745.59, 1391.36, 20.10 },
    { -1758.11, 1398.51, 20.00 },
    { -1761.12, 1412.54, 20.10 },
    { -1766.59, 1425.16, 20.20 },
    { -1764.43, 1441.30, 21.00 },
    { -1762.37, 1457.21, 21.30 },
    { -1760.79, 1471.34, 23.10 },
    { -1760.13, 1486.46, 25.80 },
    { -1759.09, 1500.57, 27.30 },
    { -1762.34, 1515.83, 26.80 },
    { -1777.98, 1516.20, 23.40 },
    { -1787.89, 1523.39, 20.90 },
    { -1781.01, 1537.34, 20.80 },
    { -1766.22, 1539.96, 19.50 },
    { -1749.92, 1539.94, 19.60 },
    { -1733.63, 1539.84, 19.70 },
    { -1717.34, 1539.73, 19.70 },
    { -1701.08, 1539.19, 18.80 },
    { -1686.62, 1545.14, 17.30 },
    { -1678.40, 1558.21, 19.90 },
    { -1679.36, 1569.25, 20.90 },
    { -1678.65, 1582.29, 21.30 },
    { -1677.01, 1595.99, 22.20 },
    { -1678.10, 1611.80, 21.70 }
}
local BOSS_AT = 40
local HOME = { ROUTE[1][1], ROUTE[1][2], ROUTE[1][3], 1.800 }
-- checkpoint -> defenders waiting a little further on
local WAVES = { [8] = 4, [14] = 4, [20] = 5, [26] = 4, [32] = 5, [45] = 4, [52] = 5, [58] = 4, [62] = 5 }

local march          -- the one assault that can run at a time

local function Dist(a, p)
    local dx, dy, dz = a:GetX() - p[1], a:GetY() - p[2], a:GetZ() - p[3]
    return math.sqrt(dx * dx + dy * dy + dz * dz)
end

local function Object(who, guid)
    return guid and who:GetMap():GetWorldObject(guid)
end

local function NearestFoe(who, range)
    local best, bestDist
    for _, entry in ipairs(FOES) do
        local c = who:GetNearestCreature(range, entry, 0, 1)
        if c then
            local d = who:GetDistance(c)
            if not best or d < bestDist then
                best, bestDist = c, d
            end
        end
    end
    return best
end

local function Finish(liam, reset)
    if not march then
        return
    end
    for _, list in ipairs({ march.allies, march.foes }) do
        for _, guid in ipairs(list) do
            local c = Object(liam, guid)
            if c then
                c:DespawnOrUnsummon(1000)
            end
        end
    end
    local gate = Object(liam, march.gate)
    if gate then
        gate:SetGoState(1)
    end
    march = nil
    if reset then
        liam:RemoveEvents()
        liam:SetHomePosition(HOME[1], HOME[2], HOME[3], HOME[4])
        liam:DespawnOrUnsummon(500)                 -- he comes back at his post
    end
end

local function SpawnWave(liam, at, count)
    local p = ROUTE[math.min(#ROUTE, at + 2)]
    for k = 1, count do
        local a = k * 6.283 / count
        local c = liam:SpawnCreature(ENEMY, p[1] + 3 * math.cos(a), p[2] + 3 * math.sin(a), p[3] + 0.3, a + 3.14, GONE_WHEN_IDLE, 180000)
        if c then
            march.foes[#march.foes + 1] = c:GetGUID()
        end
    end
end

local function Tick(_, _, _, liam)
    if not march then
        return
    end
    march.t = march.t + 1
    if march.arrived then
        march.arrived = march.arrived + 1
        if march.arrived >= 150 then
            Finish(liam, true)
        end
        return
    end
    local players = liam:GetPlayersInRange(150)
    march.alone = (#players == 0) and march.alone + 1 or 0
    if march.alone >= 90 then
        Finish(liam, true)
        return
    end
    local units = { liam }
    for _, guid in ipairs(march.allies) do
        local c = Object(liam, guid)
        if c and not c:IsDead() then
            units[#units + 1] = c
        end
    end
    -- fight whatever stands in the way
    local foe = NearestFoe(liam, 28)
    local busy = false
    for _, u in ipairs(units) do
        if u:IsInCombat() then
            busy = true
        end
    end
    if (foe or busy) and march.fighting < 60 then
        march.fighting = march.fighting + 1
        for _, u in ipairs(units) do
            if not u:GetVictim() then
                local t = NearestFoe(u, 35)
                if t then
                    u:AttackStart(t)
                end
            end
        end
        return
    end
    if not foe and not busy then
        march.fighting = 0
    end
    -- wait for the player
    local near = false
    for _, p in ipairs(players) do
        if liam:GetDistance(p) <= 45 then
            near = true
        end
    end
    if not near then
        if march.t % 12 == 0 then
            liam:SendUnitYell("跟上！别掉队！ Keep up! Stay with me!", 0)
        end
        return
    end
    local p = ROUTE[march.i]
    local stepped = false
    if Dist(liam, p) < 4 then
        march.i = march.i + 1
        march.fighting = 0
        stepped = true
        if march.i > #ROUTE then
            march.arrived = 0
            liam:SendUnitYell("大教堂广场到了！为了吉尔尼斯！ FOR GILNEAS!!!", 0)
            return
        end
        if WAVES[march.i] then
            SpawnWave(liam, march.i, WAVES[march.i])
        end
        if march.i == BOSS_AT then
            liam:SendUnitYell("那个缝合怪堵住了路！一起上！ Abominations block the way! Take it down!", 0)
        end
        p = ROUTE[march.i]
    end
    liam:SetHomePosition(liam:GetX(), liam:GetY(), liam:GetZ(), liam:GetO())
    if stepped or march.t % 3 == 0 then
        liam:SetWalk(false)
        liam:MoveTo(march.i, p[1], p[2], p[3], true)
    end
    local back = ROUTE[math.max(1, march.i - 1)]
    for k = 2, #units do
        local u = units[k]
        u:SetHomePosition(u:GetX(), u:GetY(), u:GetZ(), u:GetO())
        if stepped or march.t % 3 == 0 then
            local a = k * 6.283 / (#units - 1)
            local r = 2.5 + (k % 3) * 1.2
            u:SetWalk(false)
            u:MoveTo(1000 + march.i, back[1] + r * math.cos(a), back[2] + r * math.sin(a), back[3], true)
        end
    end
end

local function Start(player, liam)
    march = { i = 2, t = 0, fighting = 0, alone = 0, allies = {}, foes = {} }
    local gate = liam:GetNearestGameObject(150, GATE)
    if gate then
        gate:SetGoState(0)
        march.gate = gate:GetGUID()
    end
    for k = 1, SOLDIERS do
        local a = k * 6.283 / SOLDIERS
        local r = (k % 2 == 0) and 6 or 3.5
        local c = liam:SpawnCreature(SOLDIER, liam:GetX() + r * math.cos(a), liam:GetY() + r * math.sin(a), liam:GetZ() + 0.5, 1.8, MANUAL, 0)
        if c then
            march.allies[#march.allies + 1] = c:GetGUID()
        end
    end
    liam:SendUnitYell("被遗忘者以为我们软弱可欺……他们错了！开城门！为了吉尔尼斯！ We will NEVER SURRENDER! FOR GILNEAS!", 0)
    liam:RegisterEvent(Tick, 1000, 0)
    player:SendAreaTriggerMessage("城门打开了！跟着利亚姆王子进攻。")
end

RegisterCreatureGossipEvent(LIAM, 1, function(_, player, liam)
    player:GossipClearMenu()
    if player:GetQuestStatus(QUEST) == INCOMPLETE and not march then
        player:GossipMenuAddItem(9, "王子殿下，打开城门，进攻！", 0, 1)
    end
    player:GossipSendMenu(1, liam)
end)
RegisterCreatureGossipEvent(LIAM, 2, function(_, player, liam, _, choice)
    player:GossipComplete()
    if choice == 1 and player:GetQuestStatus(QUEST) == INCOMPLETE and not march and liam:GetMapId() == MAP then
        Start(player, liam)
    end
end)

-- the prince falls: send everyone home, he returns at his post
RegisterCreatureEvent(LIAM, 4, function(_, liam)
    Finish(liam, false)
end)

-- the militia may strike the last blow: everyone close with the quest still gets the credit
RegisterCreatureEvent(GOREROT, 4, function(_, boss)
    for _, p in ipairs(boss:GetPlayersInRange(80)) do
        if p:GetQuestStatus(QUEST) == INCOMPLETE and p:GetReqKillOrCastCurrentCount(QUEST, GOREROT) < 1 then
            p:KilledMonsterCredit(GOREROT)
        end
    end
end)
