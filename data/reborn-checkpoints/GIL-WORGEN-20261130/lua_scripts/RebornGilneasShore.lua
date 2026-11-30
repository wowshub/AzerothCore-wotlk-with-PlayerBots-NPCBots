-- GIL5A：吉尔尼斯第五批任务(海岸、艾伦农场、薇儿小屋)的脚本。改动后重启 worldserver。
--  14348 火药桶炸憎恶；14368 找孩子；14382 投石车上敌船；14386 猎犬助战；14395 带回哨兵；14401 找猫。

local MAP = 12654
local INCOMPLETE = 3
local KEG, ABOM, KEG_QUEST, KEG_RANGE = 9196403, 36231, 14348, 45
local KIDS, KIDS_QUEST = { [36287] = "是妈妈让你来的吗？我们快跑！", [36288] = "我吓坏了……带我去找妈妈。", [36289] = "我才不怕呢！……好吧，有一点怕。" }, 14368
local CATAPULT, SEA_QUEST = 36283, 14382
local DECKS = { { "发射到安森船长的船上", -2105.70, 2676.50, 15.10, 1.240 }, { "发射到莫里斯船长的船上", -2214.80, 2566.50, 15.10, 1.020 } }
local THYALA, PACK_QUEST, MASTIFF, PACK_COOLDOWN = 36312, 14386, 36405, 60
local WATCHMAN, BREATH_QUEST, PRINCE = 36440, 14395, 36451
local PRINCE_REACH, FOLLOW_LIMIT, FOLLOW_SECONDS = 18, 90, 180
local CHANCE, LUCIUS, CAT_QUEST = 36459, 36461, 14401
local LUCIUS_AT = { -2107.53, 2333.53, 7.58, 5.898 }

local function Needs(player, quest)
    return player and player:GetQuestStatus(quest) == INCOMPLETE
end

-- 14348：点燃火药桶，炸死附近最近的一只憎恶(用玩家身份造成足量伤害，任务按正常击杀计数)。
RegisterGameObjectEvent(KEG, 14, function(_, keg, player)
    if not Needs(player, KEG_QUEST) then
        return
    end
    local target, best
    for _, abom in pairs(player:GetCreaturesInRange(KEG_RANGE, ABOM)) do
        local d = player:GetDistance(abom)
        if abom:IsAlive() and (not best or d < best) then
            target, best = abom, d
        end
    end
    if not target then
        player:SendAreaTriggerMessage("附近没有恐怖憎恶。到憎恶身边的火药桶那里去。")
        return
    end
    player:SendAreaTriggerMessage("轰隆！火药桶把恐怖憎恶炸上了天。")
    target:SetHealth(target:GetMaxHealth())
    player:DealDamage(target, target:GetMaxHealth(), false)
end)

-- 14368：和孩子对话即救出。
for entry, line in pairs(KIDS) do
    RegisterCreatureGossipEvent(entry, 1, function(_, player, child)
        player:GossipComplete()
        if Needs(player, KIDS_QUEST) then
            player:KilledMonsterCredit(entry)
            child:SendUnitSay(line, 0)
            child:MoveFollow(player, 2, 3.14)
            child:DespawnOrUnsummon(6000)
        end
    end)
end

-- 14382：投石车菜单。
RegisterCreatureGossipEvent(CATAPULT, 1, function(_, player, catapult)
    player:GossipClearMenu()
    if not Needs(player, SEA_QUEST) then
        player:SendAreaTriggerMessage("现在用不上投石车。")
        player:GossipComplete()
        return
    end
    for i, deck in ipairs(DECKS) do
        player:GossipMenuAddItem(0, deck[1], 0, i)
    end
    player:GossipSendMenu(1, catapult)
end)

RegisterCreatureGossipEvent(CATAPULT, 2, function(_, player, _, _, choice)
    player:GossipComplete()
    local deck = DECKS[choice]
    if deck and Needs(player, SEA_QUEST) then
        player:SendAreaTriggerMessage("呼——！你被抛向了敌船。船长在甲板下面。")
        player:Teleport(MAP, deck[2], deck[3], deck[4], deck[5])
    end
end)

-- 14386：开战时放出猎犬；西亚拉死亡时给附近做任务的人计数(防止被猎犬打掉太多血而不计数)。
local released = {}

RegisterCreatureEvent(THYALA, 1, function(_, ranger, target)
    local id, now = ranger:GetGUIDLow(), os.time()
    if released[id] and now - released[id] < PACK_COOLDOWN then
        return
    end
    local wanted = false
    for _, player in pairs(ranger:GetPlayersInRange(50)) do
        wanted = wanted or Needs(player, PACK_QUEST)
    end
    if not wanted then
        return
    end
    released[id] = now
    local x, y, z = ranger:GetX(), ranger:GetY(), ranger:GetZ()
    for i = 1, 4 do
        local angle = i * 1.5708
        local dog = ranger:SpawnCreature(MASTIFF, x + 6 * math.cos(angle), y + 6 * math.sin(angle), z + 0.3, angle + 3.1416, 4, 15000)
        if dog then
            dog:AttackStart(ranger)
        end
    end
    ranger:SendUnitYell("放狗？可笑！", 0)
end)

RegisterCreatureEvent(THYALA, 4, function(_, ranger)
    released[ranger:GetGUIDLow()] = nil
    for _, player in pairs(ranger:GetPlayersInRange(50)) do
        if Needs(player, PACK_QUEST) then
            player:KilledMonsterCredit(THYALA)
        end
    end
end)

-- 14395：点击倒地的哨兵，他跟着走，走到王子身边就算救回。
local carried = {}                          -- 哨兵编号 -> 正在带他的人

local function Release(watchman, delay)
    carried[watchman:GetGUIDLow()] = nil
    watchman:RemoveEvents()
    watchman:DespawnOrUnsummon(delay)
end

RegisterCreatureGossipEvent(WATCHMAN, 1, function(_, player, watchman)
    player:GossipComplete()
    local id = watchman:GetGUIDLow()
    if not Needs(player, BREATH_QUEST) or carried[id] then
        return
    end
    local owner, seconds = player:GetGUID(), 0
    carried[id] = owner
    watchman:SetStandState(0)
    watchman:SendUnitSay("咳咳……扶我一把，别把我丢在这儿。", 0)
    watchman:MoveFollow(player, 2, 3.14)
    player:SendAreaTriggerMessage("把他带到利亚姆王子身边。")
    watchman:RegisterEvent(function(_, _, _, who)
        seconds = seconds + 1
        local saver = GetPlayerByGUID(owner)
        if not Needs(saver, BREATH_QUEST) or seconds > FOLLOW_SECONDS or saver:GetMapId() ~= MAP or who:GetDistance(saver) > FOLLOW_LIMIT then
            Release(who, 0)
            return
        end
        if who:GetNearestCreature(PRINCE_REACH, PRINCE) then
            saver:KilledMonsterCredit(WATCHMAN)
            who:SendUnitSay("得救了……谢谢你！", 0)
            Release(who, 4000)
        end
    end, 1000, 0)
end)

-- 14401：第一次抱猫时卢修斯偷袭；打死他之后再点猫。
local cleared = {}                          -- 角色编号 -> 已经打退卢修斯

RegisterCreatureGossipEvent(CHANCE, 1, function(_, player, cat)
    player:GossipComplete()
    if not Needs(player, CAT_QUEST) then
        return
    end
    local id = player:GetGUIDLow()
    if cleared[id] then
        cleared[id] = nil
        player:KilledMonsterCredit(CHANCE)
        player:SendAreaTriggerMessage("你把小运抱了起来。回去找薇儿外婆吧。")
        cat:DespawnOrUnsummon(2000)
        return
    end
    local lucius = cat:GetNearestCreature(60, LUCIUS)
    if lucius and lucius:IsAlive() then
        return
    end
    lucius = cat:SpawnCreature(LUCIUS, LUCIUS_AT[1], LUCIUS_AT[2], LUCIUS_AT[3], LUCIUS_AT[4], 4, 60000)
    if lucius then
        lucius:SendUnitYell("想抱走这只猫？先问问我！", 0)
        lucius:AttackStart(player)
    end
end)

RegisterCreatureEvent(LUCIUS, 4, function(_, lucius)
    for _, player in pairs(lucius:GetPlayersInRange(50)) do
        if Needs(player, CAT_QUEST) then
            cleared[player:GetGUIDLow()] = true
            player:SendAreaTriggerMessage("卢修斯倒下了。现在可以抱起小运了。")
        end
    end
end)
