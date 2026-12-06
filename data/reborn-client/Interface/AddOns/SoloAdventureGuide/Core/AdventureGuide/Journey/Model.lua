local Guide = _G.SoloAdventureGuide

local Model = {}
Guide.AdventureGuideJourneyModel = Model

local function contains(values, expected)
    for _, value in ipairs(values or {}) do
        if value == expected then
            return true
        end
    end
    return false
end

local function factionBit(faction)
    if faction == "Alliance" then
        return 1
    elseif faction == "Horde" then
        return 2
    end
    return nil
end

local function maskAllows(mask, bit)
    mask = tonumber(mask) or 0
    if not bit then
        return false
    end
    if mask == 0 then
        return true
    end
    return math.floor(mask / bit) % 2 == 1
end

local function entryValue(entry, camelName, snakeName)
    if entry[camelName] ~= nil then
        return entry[camelName]
    end
    return entry[snakeName]
end

function Model:GetPlayerContext()
    local raceName, raceToken
    if UnitRace then
        raceName, raceToken = UnitRace("player")
    end
    return {
        faction = UnitFactionGroup and UnitFactionGroup("player") or nil,
        race = raceToken,
        raceName = raceName,
        level = UnitLevel and UnitLevel("player") or 0,
    }
end

function Model:IsVisible(entry, context)
    if not entry then
        return false
    end
    context = context or self:GetPlayerContext()
    local bit = factionBit(context.faction)
    local mask = entryValue(entry, "teamMask", "team_mask")
    return maskAllows(mask, bit)
end

function Model:Classify(entry, context)
    context = context or self:GetPlayerContext()
    if not self:IsVisible(entry, context) then
        return nil
    end
    if entry.unopened then
        return "unopened"
    end

    local homeRaces = entryValue(entry, "homeRaces", "home_races")
    if contains(homeRaces, context.race) then
        return "home"
    end
    local mainRaces = entryValue(entry, "mainRaces", "main_races")
    if contains(mainRaces, context.race) then
        return "main"
    end

    local mask = tonumber(entryValue(entry, "teamMask", "team_mask")) or 0
    if mask == 0 or mask == 3 then
        return "public"
    end
    return "optional"
end

function Model:IsLocked(entry, context)
    context = context or self:GetPlayerContext()
    if entry and entry.unopened then
        return true, "unopened"
    end
    if not self:IsVisible(entry, context) then
        return true, "hidden"
    end
    local minLevel = tonumber(entryValue(entry, "minLevel", "min_level")) or 0
    if (tonumber(context.level) or 0) < minLevel then
        return true, "level"
    end
    return false, nil
end

local CLASSIFICATION_RANK = {
    home = 1,
    main = 2,
    optional = 3,
    public = 4,
    unopened = 5,
}

function Model:SortZones(entries, context, currentMapFile)
    context = context or self:GetPlayerContext()
    local visible = {}
    for _, entry in ipairs(entries or {}) do
        if self:IsVisible(entry, context) then
            visible[#visible + 1] = entry
        end
    end

    table.sort(visible, function(left, right)
        local leftMapFile = entryValue(left, "mapFile", "map_file")
        local rightMapFile = entryValue(right, "mapFile", "map_file")
        local leftCurrent = leftMapFile == currentMapFile and 0 or 1
        local rightCurrent = rightMapFile == currentMapFile and 0 or 1
        if leftCurrent ~= rightCurrent then
            return leftCurrent < rightCurrent
        end

        local leftRank = CLASSIFICATION_RANK[self:Classify(left, context)] or 99
        local rightRank = CLASSIFICATION_RANK[self:Classify(right, context)] or 99
        if leftRank ~= rightRank then
            return leftRank < rightRank
        end

        local leftOrder = tonumber(entryValue(left, "sortOrder", "sort_order")) or 0
        local rightOrder = tonumber(entryValue(right, "sortOrder", "sort_order")) or 0
        if leftOrder ~= rightOrder then
            return leftOrder < rightOrder
        end

        local leftTitle = tostring(left.title or left.key or "")
        local rightTitle = tostring(right.title or right.key or "")
        if leftTitle ~= rightTitle then
            return leftTitle < rightTitle
        end
        return tostring(left.key or "") < tostring(right.key or "")
    end)
    return visible
end
