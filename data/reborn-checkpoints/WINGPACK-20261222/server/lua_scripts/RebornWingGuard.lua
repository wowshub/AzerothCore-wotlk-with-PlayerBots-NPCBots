-- WING1A V3 + BACKPACK1B: the client crashes when the character model is rebuilt (druid form, demon form, ghost wolf,
-- spirit form...) while a wing or backpack is attached to it. So it is taken off for that time and put back after.
-- A wing and a backpack are tracked separately ("w" and "b"), so both can be worn together.
local FORM_SPELLS = {
    [5487] = true, [9634] = true, [768] = true, [783] = true, [1066] = true, [33943] = true, [40120] = true,
    [24858] = true, [33891] = true, -- druid
    [47241] = true,                 -- warlock Metamorphosis
    [2645] = true,                  -- shaman Ghost Wolf
}
local FAMILIES = { "w", "b" }
-- Hozen (112) and Mantid (106) hang the client for good when a backpack is on the character: not allowed until that is fixed.
local NO_PACK_RACE = { [112] = true, [106] = true }

RebornWingGuard = {}
local tracked = {} -- guid low -> { guid, w = { id, hidden, calm }, b = { ... } }

local function family(id) return id >= 9840000 and "b" or "w" end

local function transformed(player)
    return not player:IsAlive() or player:GetDisplayId() ~= player:GetNativeDisplayId()
end

local function wornOn(player, fam)
    for id in pairs(RebornWings or {}) do
        if family(id) == fam and player:HasAura(id) then return id end
    end
end

local function forgetIfEmpty(low)
    local t = tracked[low]
    if t and not t.w and not t.b then tracked[low] = nil end
end

-- Remember what should be on the back; id 0 forgets that family.
function RebornWingGuard.Set(player, id, fam)
    local low = player:GetGUIDLow()
    if id == 0 then
        local t = tracked[low]
        if t then t[fam or "w"] = nil; forgetIfEmpty(low) end
        return
    end
    local t = tracked[low] or { guid = player:GetGUID() }
    tracked[low] = t
    t[family(id)] = { id = id, calm = 0 }
end

function RebornWingGuard.Wanted(player, fam)
    local t = tracked[player:GetGUIDLow()]
    local entry = t and t[fam or "w"]
    return entry and entry.id
end

-- true when it cannot be attached right now; it is then put on later.
function RebornWingGuard.Defer(player, id)
    if not transformed(player) then return false end
    RebornWingGuard.Set(player, id)
    tracked[player:GetGUIDLow()][family(id)].hidden = true
    return true
end

local function takeOff(player, entry)
    player:RemoveAura(entry.id)
    entry.hidden, entry.calm = true, 0
end

-- before the form changes the model
RegisterPlayerEvent(5, function(_, player, spell)
    if not FORM_SPELLS[spell:GetEntry()] then return end
    local low = player:GetGUIDLow()
    for _, fam in ipairs(FAMILIES) do
        local id = wornOn(player, fam)
        if id then
            RebornWingGuard.Set(player, id)
            takeOff(player, tracked[low][fam])
        elseif tracked[low] and tracked[low][fam] then
            tracked[low][fam].calm = 0
        end
    end
end)

CreateLuaEvent(function()
    for low, t in pairs(tracked) do
        local player = GetPlayerByGUID(t.guid)
        if not player then
            tracked[low] = nil
        else
            for _, fam in ipairs(FAMILIES) do
                local entry = t[fam]
                if entry then
                    if transformed(player) then
                        if player:HasAura(entry.id) then takeOff(player, entry) end
                        entry.calm = 0
                    elseif entry.hidden then
                        entry.calm = entry.calm + 1
                        if entry.calm >= 2 then -- the model has been rebuilt on the client by now
                            player:AddAura(entry.id, player)
                            entry.hidden = false
                        end
                    elseif not player:HasAura(entry.id) then
                        t[fam] = nil -- the player cancelled the buff
                    end
                end
            end
            forgetIfEmpty(low)
        end
    end
end, 500, 0)

function RebornWingGuard.PackBlocked(player) return NO_PACK_RACE[player:GetRace()] == true end

local function stripPack(player) -- a backpack saved on such a character is taken off before the client can load it
    if not RebornWingGuard.PackBlocked(player) then return end
    for id in pairs(RebornWings or {}) do
        if family(id) == "b" and player:HasAura(id) then player:RemoveAura(id) end
    end
end

local function remember(player)
    stripPack(player)
    for _, fam in ipairs(FAMILIES) do
        local id = wornOn(player, fam)
        if id then RebornWingGuard.Set(player, id) end
    end
end
RegisterPlayerEvent(3, function(_, player) remember(player) end)
for _, player in ipairs(GetPlayersInWorld() or {}) do remember(player) end
