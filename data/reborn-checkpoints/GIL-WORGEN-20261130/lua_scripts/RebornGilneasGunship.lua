-- GIL8C / GIL8D (Claude): Endgame helper. Tells the rider where the gunship is, and drops an explosive on a grunt when the
-- hippogryph flies close to it (shooting them still works). Server only.
local MAP = 12654
local QUEST, GRUNT, HIPPOGRYPH = 26706, 42141, 9196503
local INCOMPLETE = 3
local REACH = 40
local told = {}      -- player guid -> told this ride
local wait = {}      -- player guid -> seconds until the next bomb

local function Say(player, text)
    player:SendAreaTriggerMessage(text)
    player:SendBroadcastMessage(text)
end

local function Update()
    for _, player in ipairs(GetPlayersInWorld()) do
        if player:GetMapId() == MAP and player:GetQuestStatus(QUEST) == INCOMPLETE then
            local guid = player:GetGUIDLow()
            if player:IsOnVehicle() and player:GetNearestCreature(10, HIPPOGRYPH) then
                if not told[guid] then
                    told[guid] = true
                    Say(player, "敌船在正西方向的海面上(打开地图看黄色标记)。飞到甲板上方就会投下炸药，用技能轰击也可以。")
                end
                wait[guid] = math.max(0, (wait[guid] or 0) - 1)
                if wait[guid] == 0 then
                    local grunt = player:GetNearestCreature(REACH, GRUNT, 0, 1)
                    if grunt then
                        wait[guid] = 2
                        grunt:DespawnOrUnsummon(0)          -- it comes back after its respawn time
                        player:KilledMonsterCredit(GRUNT)
                        Say(player, "炸药投下，轰！")
                    end
                end
            else
                told[guid] = nil
            end
        end
    end
end
CreateLuaEvent(Update, 1000, 0)
