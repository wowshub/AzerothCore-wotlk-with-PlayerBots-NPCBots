-- RebornShop (SHOP1A): per-character permanent unlocks for mounts, companions, form looks and transmog looks.
-- Kinds: 1 mount spell, 2 companion spell, 3 form / demon look (display id), 4 transmog appearance (item entry), 5 wings (aura spell).
-- Prices: world.reborn_shop_price (no row = DEFAULT_COPPER, sold for gold). GMs edit them in game.
-- Unlocks: characters.character_reborn_unlock. Addon prefix RBSHOP, fields separated by tabs.
local PREFIX = "RBSHOP"
local DEFAULT_COPPER = 10000      -- 1 gold
local GM_RANK = 2                 -- lowest account level that may set prices and grant
local MAX_COPPER = 2000000000
local MODE_BUY, MODE_QUEST, MODE_ACHIEVE, MODE_EVENT, MODE_HIDDEN = 0, 1, 2, 3, 4

RebornShop = RebornShop or {}
local owned = {}                  -- guid -> { ["kind:id"] = true }, filled on demand

local function unlocks(guid)
    local set = owned[guid]
    if set then return set end
    set = {}
    local q = CharDBQuery("SELECT `kind`, `id` FROM `character_reborn_unlock` WHERE `guid` = " .. guid)
    if q then
        repeat set[q:GetUInt32(0) .. ":" .. q:GetUInt32(1)] = true until not q:NextRow()
    end
    owned[guid] = set
    return set
end

-- GM accounts use everything without paying, so that it can be tested quickly
local function isGameMaster(player) return player:GetGMRank() >= GM_RANK end

local function priceOf(kind, id)
    local q = WorldDBQuery(string.format("SELECT `mode`, `copper`, `note` FROM `reborn_shop_price` WHERE `kind` = %d AND `id` = %d", kind, id))
    if q then return q:GetUInt32(0), q:GetUInt32(1), q:GetString(2) end
    return MODE_BUY, DEFAULT_COPPER, ""
end

function RebornShop.Unlock(player, kind, id, copper, source)
    local guid = player:GetGUIDLow()
    local set = unlocks(guid)
    if set[kind .. ":" .. id] then return end
    set[kind .. ":" .. id] = true
    CharDBExecute(string.format("REPLACE INTO `character_reborn_unlock` (`guid`, `kind`, `id`, `copper`, `source`) VALUES (%d, %d, %d, %d, '%s')",
        guid, kind, id, copper or 0, source or "buy"))
end

-- What applying this appearance costs now: 0 once unlocked, nil when gold cannot unlock it.
function RebornShop.TransmogPrice(player, entry)
    if isGameMaster(player) or unlocks(player:GetGUIDLow())["4:" .. entry] then return 0 end
    local mode, copper = priceOf(4, entry)
    if mode ~= MODE_BUY then return nil end
    return copper
end

-- May this character ever have it: true, or false when it is not for sale to them at all.
local function eligible(player, kind, id)
    if kind == 1 or kind == 2 then
        local q = WorldDBQuery(string.format("SELECT `racemask`, `classmask` FROM `reborn_shop_catalog` WHERE `kind` = %d AND `id` = %d", kind, id))
        if not q then return false end
        local race, class = q:GetUInt32(0), q:GetUInt32(1)
        if race ~= 0 and bit_and(race, player:GetRaceMask()) == 0 then return false end
        if class ~= 0 and bit_and(class, player:GetClassMask()) == 0 then return false end
        return true
    elseif kind == 3 then
        local q = WorldDBQuery("SELECT `category` FROM `reborn_look` WHERE `display` = " .. id)
        if not q then return false end
        return player:GetClass() == (q:GetUInt32(0) <= 7 and 11 or 9)
    elseif kind == 5 then
        return RebornWings ~= nil and RebornWings[id] == true
    elseif kind == 4 then
        return WorldDBQuery("SELECT 1 FROM `item_template` WHERE `entry` = " .. id .. " AND `class` IN (2, 4)") ~= nil
    end
    return false
end

local function has(player, kind, id)
    if (kind == 1 or kind == 2) and player:HasSpell(id) then return true end
    return unlocks(player:GetGUIDLow())[kind .. ":" .. id] == true
end

local function send(player, ...)
    player:SendAddonMessage(PREFIX, table.concat({ ... }, "\t"), 7, player)
end

local function info(player, kind, id)
    local mode, copper, note = priceOf(kind, id)
    local state = has(player, kind, id) and 1 or (eligible(player, kind, id) and 0 or 2)
    if state == 0 and isGameMaster(player) then
        if kind == 1 or kind == 2 then
            state = 4                        -- mounts and companions have to be learned: one free click
        elseif kind == 3 then
            RebornShop.Unlock(player, kind, id, 0, "gm") -- mod-reborn-looks reads the unlock table
            state = 1
        else
            state = 3                        -- usable at once, nothing recorded
        end
    end
    send(player, "i", kind, id, state, mode, copper, player:GetGMRank() >= GM_RANK and 1 or 0, note)
end

local function give(player, kind, id, copper, source)
    if kind == 1 or kind == 2 then player:LearnSpell(id) end
    RebornShop.Unlock(player, kind, id, copper, source)
end

local function buy(player, kind, id)
    if has(player, kind, id) then return send(player, "msg", "owned") end
    if not eligible(player, kind, id) then return send(player, "msg", "noteligible") end
    if isGameMaster(player) then
        give(player, kind, id, 0, "gm")
        return send(player, "msg", "claimed")
    end
    local mode, copper = priceOf(kind, id)
    if mode ~= MODE_BUY then return send(player, "msg", "notforsale") end
    if player:GetCoinage() < copper then return send(player, "msg", "nomoney") end
    player:ModifyMoney(-copper)
    give(player, kind, id, copper, "buy")
    send(player, "msg", "bought")
end

local function setPrice(player, kind, id, mode, copper, note)
    if player:GetGMRank() < GM_RANK then return send(player, "msg", "denied") end
    if not mode or mode < MODE_BUY or mode > MODE_HIDDEN or not copper or copper < 0 or copper > MAX_COPPER then
        return send(player, "msg", "badvalue")
    end
    note = (note or ""):gsub("[%c]", " "):sub(1, 120):gsub("\\", "\\\\"):gsub("'", "''")
    WorldDBExecute(string.format("REPLACE INTO `reborn_shop_price` (`kind`, `id`, `mode`, `copper`, `note`) VALUES (%d, %d, %d, %d, '%s')",
        kind, id, mode, copper, note))
    send(player, "msg", "saved")
    return true
end

local function grant(player, kind, id)
    if player:GetGMRank() < GM_RANK then return send(player, "msg", "denied") end
    local target = player:GetSelection()
    target = target and target:ToPlayer() or player
    if has(target, kind, id) then return send(player, "msg", "targetowned") end
    if not eligible(target, kind, id) then return send(player, "msg", "targetnoteligible") end
    give(target, kind, id, 0, "gm")
    send(player, "msg", "granted")
    if target:GetGUIDLow() ~= player:GetGUIDLow() then
        send(target, "msg", "received")
        info(target, kind, id)
    end
end

-- wings and backpacks: one of each at a time, both are auras the client draws on the back (BACKPACK1B).
-- Backpack spells are 9840001 and up; every other entry in RebornWings is a wing.
local function family(id) return id >= 9840000 and "b" or "w" end

local function sendWings(player)
    local worn, mine = { w = 0, b = 0 }, {}
    local set = unlocks(player:GetGUIDLow())
    for id in pairs(RebornWings or {}) do
        local f = family(id)
        if player:HasAura(id) or (RebornWingGuard and RebornWingGuard.Wanted(player, f) == id) then worn[f] = id end
        if set["5:" .. id] then mine[#mine + 1] = id end
    end
    send(player, "wings", worn.w)
    send(player, "pack", worn.b)
    for i = 1, #mine, 20 do
        send(player, "wown", table.concat(mine, ",", i, math.min(i + 19, #mine)))
    end
end

local function wear(player, id, fam)
    if id ~= 0 then
        if not (RebornWings and RebornWings[id]) then return end
        if not (has(player, 5, id) or isGameMaster(player)) then return send(player, "msg", "notowned") end
        fam = family(id)
        if fam == "b" and RebornWingGuard and RebornWingGuard.PackBlocked(player) then return send(player, "msg", "norace") end
    else
        fam = (fam == "b") and "b" or "w"
    end
    for other in pairs(RebornWings or {}) do
        if family(other) == fam and player:HasAura(other) then player:RemoveAura(other) end
    end
    local later = id ~= 0 and RebornWingGuard and RebornWingGuard.Defer(player, id)
    if not later then
        if id ~= 0 then player:AddAura(id, player) end
        if RebornWingGuard then RebornWingGuard.Set(player, id, fam) end
    end
    send(player, "msg", later and "later" or (id ~= 0 and "worn" or "unworn"))
    sendWings(player)
end

RegisterServerEvent(30, function(_, player, _, prefix, msg)
    if prefix ~= PREFIX or not player then return end
    local f = {}
    for part in ((msg or "") .. "\t"):gmatch("([^\t]*)\t") do f[#f + 1] = part end
    local command = f[1]
    if command == "gm" then
        send(player, "gm", player:GetGMRank() >= GM_RANK and 1 or 0)
        return false
    end
    if command == "wings" then
        sendWings(player)
        return false
    elseif command == "wear" then
        local id = tonumber(f[3])
        if id then wear(player, id, f[4]) end
        return false
    end
    local kind, id, saved = tonumber(f[2]), tonumber(f[3]), false
    if not kind or not id or kind < 1 or kind > 5 or id < 1 or kind % 1 ~= 0 or id % 1 ~= 0 then return false end
    if command == "buy" then buy(player, kind, id)
    elseif command == "set" then saved = setPrice(player, kind, id, tonumber(f[4]), tonumber(f[5]), f[6])
    elseif command == "grant" then grant(player, kind, id)
    elseif command ~= "q" then return false end
    -- WorldDBExecute is queued, so a fresh price is echoed from the request itself.
    if saved then
        send(player, "i", kind, id, has(player, kind, id) and 1 or 0, tonumber(f[4]), tonumber(f[5]), 1, f[6] or "")
    else
        info(player, kind, id)
    end
    return false
end)

RegisterPlayerEvent(4, function(_, player) owned[player:GetGUIDLow()] = nil end) -- logout
