-- GIL2B：吉尔尼斯(地图 12654)第二批职业课。接到练习任务后教会对应技能
-- (3.3.5 的任务数据没有“接任务即学会”的写法)。
-- 练习计数由服务端 smart_scripts 完成：血牙狼人被该技能打中就记一次。

local MAP = 12654
local INCOMPLETE = 3
local LESSONS = {
    [14266] = 100,  -- 战士：冲锋
    [14272] = 2098, -- 盗贼：刺骨
    [14274] = 172,  -- 术士：腐蚀术
    [14276] = 1978, -- 猎人：毒蛇钉刺
    [14281] = 122,  -- 法师：冰霜新星
    [14279] = 589,  -- 牧师：暗言术：痛
    [14283] = 8921, -- 德鲁伊：月火术
}

local function Teach()
    for _, player in ipairs(GetPlayersInWorld()) do
        if player:GetMapId() == MAP then
            for quest, spell in pairs(LESSONS) do
                if player:GetQuestStatus(quest) == INCOMPLETE and not player:HasSpell(spell) then
                    player:LearnSpell(spell)
                end
            end
        end
    end
end

CreateLuaEvent(Teach, 1000, 0)

print(">>Script: RebornGilneasClass loading...OK")
