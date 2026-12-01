-- ZEPHQ3A (Claude): Zephras Isle, the last Alliance main line. Server only.
-- A Grand Adventure, the Missing Scholar (escort), the turncoat's house, the crystal, Desperate Times, the spires
-- above the Shrine of Akir, and the skycutter to Stormwind.
-- V2: the people you walk with fight beside you; ambushes come one at a time and weaker.
-- V3: the walk follows the real ground (the old end point lay inside the hill).
local MAP = 12991
local INCOMPLETE = 3
local Q_ADVENTURE, Q_SEARCH, Q_TURNCOAT, Q_CRYSTAL, Q_DESPERATE, Q_CONFRONT, Q_PASSAGE = 92709, 92849, 92643, 94568, 92640, 93835, 94946
local ELAADRIN, AYESSA, VALENNIA, TALAANIS = 252475, 251968, 252383, 252476
local FILLION, SANCTUM, PEACEKEEPER, LORTHUNA, CAPTAIN, DENAARIS = 253284, 253590, 256635, 264712, 9251025, 259084
local HELP_E, HELP_A, SHRIEKLING, ASSASSIN = 253812, 253813, 256092, 254626
local LISTEN, ESCORT, FOUND, CONFRONT = 9251015, 9251016, 9251017, 9251018
local HOUSE_C, TRAITOR, CRYSTAL, REC_W, REC_H, REC_V = 9251019, 9251020, 9251021, 9251022, 9251023, 9251024
local PATH = { { 2372.00, 1329.00, 669.11 }, { 2360.00, 1325.50, 668.75 }, { 2349.00, 1323.50, 668.23 }, { 2338.00, 1322.00, 666.95 } }
local HOUSE = { 2776.56, 1113.87, 793.52 }
local SPIRE = { 3072.90, 290.70, 1204.60, 6.20 }
local DOCK = { 1997.30, 555.70, 658.90, 3.90 }
local STORMWIND = { -8833.40, 628.60, 94.65, 1.07 }
local TIMED = 3

local talking = {}               -- player guid -> a talk is running
local escort                     -- the one escort running at a time
local ambushed = {}              -- player guid -> the assassins sent so far

-- companions in a fight: faction 250 is friendly to players and fought by monsters
local FIGHTER, FRIEND, UNTOUCHABLE = 250, 35, 768
local FIREBALL, BOLT = 143, 529
local function Arm(npc, health)
    npc:SetUnitFlags(0)
    npc:SetFaction(FIGHTER)
    npc:SetMaxHealth(health)
    npc:SetHealth(health)
end
local function Disarm(npc)
    npc:SetFaction(FRIEND)
    npc:SetUnitFlags(UNTOUCHABLE)
    npc:SetHealth(npc:GetMaxHealth())
end
local function Weaken(c, part)
    local health = math.max(1, math.floor(c:GetMaxHealth() * part))
    c:SetMaxHealth(health)
    c:SetHealth(health)
end
-- the companion hits the foe and keeps it looking at himself
local function Help(npc, foe, spell, now)
    npc:SetHomePosition(npc:GetX(), npc:GetY(), npc:GetZ(), npc:GetO())      -- after the fight he stays here, not back at his spawn
    if not npc:GetVictim() then
        npc:AttackStart(foe)
    end
    if now then
        npc:CastSpell(foe, spell, true)
    end
    foe:AddThreat(npc, 60)
end

local function Dist(a, x, y, z)
    local dx, dy, dz = a:GetX() - x, a:GetY() - y, a:GetZ() - z
    return math.sqrt(dx * dx + dy * dy + dz * dz)
end

local function Need(player, quest, credit)
    return player:GetQuestStatus(quest) == INCOMPLETE and player:GetReqKillOrCastCurrentCount(quest, credit) < 1
end

-- timed lines spoken near the player, then one function at the end
local function Scene(player, lines, gap, finish)
    local guid = player:GetGUIDLow()
    if talking[guid] then
        return
    end
    talking[guid] = true
    local full = player:GetGUID()
    for k, line in ipairs(lines) do
        CreateLuaEvent(function()
            local p = GetPlayerByGUID(full)
            if not p then
                talking[guid] = nil
                return
            end
            local who = p:GetNearestCreature(40, line[1], 0, 1)
            if who then
                who:SendUnitSay(line[2], 0)
            end
        end, 500 + (k - 1) * gap, 1)
    end
    CreateLuaEvent(function()
        talking[guid] = nil
        local p = GetPlayerByGUID(full)
        if p then
            finish(p)
        end
    end, 500 + #lines * gap, 1)
end

local function Credit(quest, credit, radius, x, y, z)
    return function(p)
        if Need(p, quest, credit) and (not x or Dist(p, x, y, z) <= radius) then
            p:KilledMonsterCredit(credit)
        end
    end
end

-- gossip: quests plus the options the player's quests open
local function Menu(npc_entry, options, choose)
    RegisterCreatureGossipEvent(npc_entry, 1, function(_, player, npc)
        player:GossipClearMenu()
        player:GossipAddQuests(npc)
        for k, option in ipairs(options) do
            if option[2](player, npc) then
                player:GossipMenuAddItem(option[3] or 0, option[1], 0, k)
            end
        end
        player:GossipSendMenu(1, npc)
    end)
    RegisterCreatureGossipEvent(npc_entry, 2, function(_, player, npc, _, choice)
        player:GossipComplete()
        if options[choice] and options[choice][2](player, npc) then
            choose[choice](player, npc)
        end
    end)
end

-- a second choice for every journey: the client would take a lone travel option without asking
local function Stay(line)
    return function(_, npc)
        npc:SendUnitSay(line, 0)
    end
end

-- Elaadrin: A Grand Adventure (listen) and Desperate Times (bring the High Order in)
local ADVENTURE = {
    { ELAADRIN, "泽风岛的魔网正在涌出地表，这是先祖留给我们的钥匙。" },
    { ELAADRIN, "可只靠这座岛撑不了多久。艾泽拉斯有肯瑞托，有我们失落了几千年的学问。" },
    { ELAADRIN, "我们打算打通天空之墙的航道，去艾泽拉斯。你这样的年轻人，正是远征需要的人。" },
}
Menu(ELAADRIN, {
    { "<听至高法师讲述高阶会的计划>", function(p) return Need(p, Q_ADVENTURE, LISTEN) end },
    { "瓦伦妮亚要突袭阿基尔神殿，我们需要高阶会。", function(p) return Need(p, Q_DESPERATE, REC_H) end },
}, {
    function(p) Scene(p, ADVENTURE, 4000, Credit(Q_ADVENTURE, LISTEN)) end,
    function(p, npc)
        npc:SendUnitSay("直捣神殿？……好吧。高阶会出人。告诉瓦伦妮亚，我们到场。", 0)
        p:KilledMonsterCredit(REC_H)
    end,
})
Menu(AYESSA, {
    { "瓦伦妮亚要突袭阿基尔神殿，我们需要塑风者。", function(p) return Need(p, Q_DESPERATE, REC_W) end },
}, {
    function(p, npc)
        npc:SendUnitSay("和高阶会并肩？风向真是变了。为了泽风岛，塑风者会去。", 0)
        p:KilledMonsterCredit(REC_W)
    end,
})
Menu(VALENNIA, {
    { "两边都答应参战了。", function(p)
        return Need(p, Q_DESPERATE, REC_V) and p:GetReqKillOrCastCurrentCount(Q_DESPERATE, REC_W) >= 1 and p:GetReqKillOrCastCurrentCount(Q_DESPERATE, REC_H) >= 1
    end },
}, {
    function(p, npc)
        npc:SendUnitSay("好。有了他们，这一仗才打得起来。", 0)
        p:KilledMonsterCredit(REC_V)
    end,
})

-- The Cult's True Plans: the crystal speaks
local PLOT = {
    { TALAANIS, "<大长者把水晶放在掌心，里面传出一个女人的声音。>" },
    { TALAANIS, "（水晶里洛苏娜的声音）“结界一碎，风领主就能看见这座岛。”" },
    { TALAANIS, "（水晶里洛苏娜的声音）“拿下两座瞭望塔，把风之石送上塔顶。剩下的仪式，我在阿基尔神殿亲自完成。”" },
    { TALAANIS, "她要把整座泽风岛献给奥拉基尔……我们没有多少时间了。" },
}
Menu(TALAANIS, {
    { "<和大长者一起查看水晶>", function(p) return Need(p, Q_CRYSTAL, CRYSTAL) end },
}, {
    function(p) Scene(p, PLOT, 5000, Credit(Q_CRYSTAL, CRYSTAL)) end,
})

-- The Missing Scholar: walk Fillion out of the cave
local function Object(who, guid)
    return guid and who:GetMap():GetWorldObject(guid)
end

local function EndEscort(npc, won)
    if not escort then
        return
    end
    for _, guid in ipairs(escort.foes) do
        local c = Object(npc, guid)
        if c then
            c:DespawnOrUnsummon(1000)
        end
    end
    escort = nil
    npc:RemoveEvents()
    Disarm(npc)
    if won then
        -- stays where he arrived for a while so the quest can be handed in, then back to the cave
        npc:RegisterEvent(function(_, _, _, c)
            c:DespawnOrUnsummon(0)
            c:Respawn()
        end, 120000, 1)
    else
        npc:DespawnOrUnsummon(2000)
    end
end

local AMBUSH = { [2] = { 2364.00, 1321.50, 668.50 }, [3] = { 2345.00, 1319.50, 668.04 } }
local function EscortTick(_, _, _, npc)
    if not escort then
        return
    end
    escort.t = escort.t + 1
    npc:SetHomePosition(npc:GetX(), npc:GetY(), npc:GetZ(), npc:GetO())
    local player = GetPlayerByGUID(escort.player)
    if not player or Dist(player, npc:GetX(), npc:GetY(), npc:GetZ()) > 70 or escort.t > 180 then
        EndEscort(npc, false)
        return
    end
    local strike = escort.t % 3 == 0
    for _, guid in ipairs(escort.foes) do
        local c = Object(npc, guid)
        if c and not c:IsDead() then
            Help(npc, c, FIREBALL, strike)              -- he fights, and walks on when they are down
            return
        end
    end
    if player:IsInCombat() or npc:IsInCombat() then
        local foe = npc:GetVictim() or npc:GetNearestCreature(20, SHRIEKLING, 0, 1)
        if foe and foe:IsInCombat() then
            Help(npc, foe, FIREBALL, strike)
        end
        return
    end
    if npc:GetHealth() < npc:GetMaxHealth() then
        npc:SetHealth(npc:GetMaxHealth())
    end
    local aim = PATH[escort.step]
    if Dist(npc, aim[1], aim[2], aim[3]) <= 3 then
        local off = AMBUSH[escort.step]                  -- one at a time: at the second and the third stop
        if off and not escort.sprung[escort.step] then
            escort.sprung[escort.step] = true
            npc:SendUnitSay(escort.step == 2 and "上面！尖啸幼兽！" or "又来一只！我来缠住它！", 0)
            local c = npc:SpawnCreature(SHRIEKLING, off[1], off[2], off[3], 0, TIMED, 120000)
            if c then
                Weaken(c, 0.6)
                escort.foes[#escort.foes + 1] = c:GetGUID()
                c:AttackStart(npc)
                c:AddThreat(npc, 200)
                npc:AttackStart(c)
                return
            end
        end
        if escort.step >= #PATH then
            npc:SendUnitSay("到这儿就安全了。多谢你！", 0)
            if Need(player, Q_SEARCH, ESCORT) then
                player:KilledMonsterCredit(ESCORT)
            end
            EndEscort(npc, true)
            return
        end
        escort.step = escort.step + 1
        aim = PATH[escort.step]
    end
    -- send him on when the leg changes, and again if he has stood still for a few seconds (after a fight)
    local still = escort.at and Dist(npc, escort.at[1], escort.at[2], escort.at[3]) < 0.3
    escort.stalled = still and (escort.stalled or 0) + 1 or 0
    escort.at = { npc:GetX(), npc:GetY(), npc:GetZ() }
    if escort.moving ~= escort.step or escort.stalled >= 3 then
        escort.moving, escort.stalled = escort.step, 0
        npc:MoveTo(escort.step, aim[1], aim[2], aim[3], true)
    end
end

Menu(FILLION, {
    { "菲里昂？跟我走，我护送你出去。", function(p) return p:GetQuestStatus(Q_SEARCH) == INCOMPLETE and p:GetReqKillOrCastCurrentCount(Q_SEARCH, ESCORT) < 1 and not escort end, 9 },
}, {
    function(p, npc)
        if Need(p, Q_SEARCH, FOUND) then
            p:KilledMonsterCredit(FOUND)
        end
        escort = { t = 0, step = 1, foes = {}, sprung = {}, player = p:GetGUID() }
        Arm(npc, 1500)
        npc:SendUnitSay("太好了……我走得动。遇上野兽，我和你一起打。", 0)
        npc:SetWalk(false)
        npc:RegisterEvent(EscortTick, 1000, 0)
    end,
})

-- if the beasts still bring him down, the escort ends and can be taken again
RegisterCreatureEvent(FILLION, 4, function(_, npc)
    if escort then
        EndEscort(npc, false)
    end
end)

-- The Turncoat: the house, the assassins outside it, the body
local DOORS = { { 9, 3 }, { 8, -5 } }
local function Watch()
    for _, player in ipairs(GetPlayersInWorld()) do
        if player:GetMapId() == MAP and player:IsAlive() and player:GetQuestStatus(Q_TURNCOAT) == INCOMPLETE then
            local away = Dist(player, HOUSE[1], HOUSE[2], HOUSE[3])
            if away <= 30 then
                if player:GetReqKillOrCastCurrentCount(Q_TURNCOAT, HOUSE_C) < 1 then
                    player:KilledMonsterCredit(HOUSE_C)
                    player:SendAreaTriggerMessage("就是这间屋子。小心，有刺客！")
                    if not ambushed[player:GetGUIDLow()] then
                        ambushed[player:GetGUIDLow()] = { sent = 0 }
                    end
                end
                local gang = ambushed[player:GetGUIDLow()]
                if gang and gang.sent < #DOORS and not player:IsInCombat() then
                    local last = gang.last and player:GetMap():GetWorldObject(gang.last)
                    if not last or last:IsDead() then          -- the second one waits for the first to fall
                        gang.sent = gang.sent + 1
                        local off = DOORS[gang.sent]
                        local c = player:SpawnCreature(ASSASSIN, HOUSE[1] + off[1], HOUSE[2] + off[2], player:GetZ() + 0.5, 0, TIMED, 90000)
                        if c then
                            Weaken(c, 0.65)
                            gang.last = c:GetGUID()
                            c:AttackStart(player)
                        end
                    end
                end
                if away <= 5 and player:GetReqKillOrCastCurrentCount(Q_TURNCOAT, TRAITOR) < 1 and not player:IsInCombat() then
                    player:KilledMonsterCredit(TRAITOR)
                    player:SendAreaTriggerMessage("叛徒已经死了，身下压着什么东西。")
                end
            end
        end
    end
end
CreateLuaEvent(Watch, 1000, 0)

-- Confront Lorthuna: the portal up to the spires and back
local ARRIVE = {
    { HELP_E, "她就在前面！别让她把仪式做完！" },
    { HELP_A, "风在哭……快，趁现在！" },
}
-- a helper joins as soon as someone is fighting the high priestess
local function Companion(npc, spell)
    if not npc then
        return
    end
    Arm(npc, 2000)
    npc:RegisterEvent(function(_, _, _, c)
        local boss = c:GetNearestCreature(60, LORTHUNA, 0, 1)
        if boss and boss:IsInCombat() then
            Help(c, boss, spell, true)
        elseif c:GetHealth() < c:GetMaxHealth() then
            c:SetHealth(c:GetMaxHealth())
        end
    end, 2500, 0)
end
Menu(SANCTUM, {
    { "现在送我穿过传送门，去尖塔。", function(p) return p:GetQuestStatus(Q_CONFRONT) == INCOMPLETE end, 9 },
    { "等一下，我再准备准备。", function(p) return p:GetQuestStatus(Q_CONFRONT) == INCOMPLETE end },
}, {
    function(p)
        p:Teleport(MAP, SPIRE[1], SPIRE[2], SPIRE[3], SPIRE[4])
        local full = p:GetGUID()
        CreateLuaEvent(function()
            local who = GetPlayerByGUID(full)
            if not who or who:GetMapId() ~= MAP then
                return
            end
            if not who:GetNearestCreature(40, HELP_E) then
                Companion(who:SpawnCreature(HELP_E, SPIRE[1] + 3, SPIRE[2] + 3, SPIRE[3], SPIRE[4], TIMED, 600000), FIREBALL)
                Companion(who:SpawnCreature(HELP_A, SPIRE[1] + 3, SPIRE[2] - 3, SPIRE[3], SPIRE[4], TIMED, 600000), BOLT)
            end
            Scene(who, ARRIVE, 2500, function() end)
        end, 4000, 1)
    end,
    Stay("好。准备好了再来找我。"),
})
Menu(PEACEKEEPER, {
    { "送我回瓦拉纳尔。", function() return true end },
}, {
    function(p) p:Teleport(MAP, DOCK[1], DOCK[2], DOCK[3], DOCK[4]) end,
})

-- Lorthuna: lightning bolts and chain lightning; everyone close with the quest gets the kill
RegisterCreatureEvent(LORTHUNA, 1, function(_, boss)
    boss:SendUnitYell("风领主会撕碎你们！", 0)
    boss:RegisterEvent(function(_, _, _, c)
        local v = c:GetVictim()
        if v and not c:IsCasting() then
            c:CastSpell(v, 9532, false)
        end
    end, 6000, 0)
    boss:RegisterEvent(function(_, _, _, c)
        local v = c:GetVictim()
        if v then
            c:CastSpell(v, 8292, true)
        end
    end, 15000, 0)
end)
RegisterCreatureEvent(LORTHUNA, 2, function(_, boss) boss:RemoveEvents() end)
RegisterCreatureEvent(LORTHUNA, 4, function(_, boss)
    boss:RemoveEvents()
    boss:SendUnitYell("结界……已经碎了……你们……拦不住他……", 0)
    for _, p in ipairs(boss:GetPlayersInRange(90)) do
        if Need(p, Q_CONFRONT, CONFRONT) then
            p:KilledMonsterCredit(CONFRONT)
            p:SendAreaTriggerMessage("洛苏娜倒下了。找维和者回瓦拉纳尔，向至高法师复命。")
        end
    end
end)

-- The skycutter to Stormwind, and the way back
Menu(CAPTAIN, {
    { "现在登船，前往暴风城。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end, 2 },
    { "我再待一会儿。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end },
}, {
    function(p)
        p:SendAreaTriggerMessage("破天船起航了……")
        p:Teleport(0, STORMWIND[1], STORMWIND[2], STORMWIND[3], STORMWIND[4])
    end,
    Stay("不急。想走的时候再来找我。"),
})
Menu(DENAARIS, {
    { "现在送我回泽风岛。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end, 2 },
    { "我先在暴风城待一会儿。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end },
}, {
    function(p) p:Teleport(MAP, DOCK[1], DOCK[2], DOCK[3], DOCK[4]) end,
    Stay("好。想回去的时候再来找我。"),
})
