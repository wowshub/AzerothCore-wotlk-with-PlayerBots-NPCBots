local Guide = _G.SoloAdventureGuide or {}
_G.SoloAdventureGuide = Guide

local EncounterData = {}
Guide.AdventureGuideEncounterData = EncounterData

local HEROIC_FALLBACK = {
    [2] = 0,
    [3] = 1,
}

function EncounterData:GetBosses(mapID, difficulty, source, lfgDungeonID)
    source = source or Guide.AdventureGuideEncounterIndex or {}
    local mapData = source[tonumber(mapID)]
    if not mapData then
        return {}
    end

    difficulty = tonumber(difficulty) or 0
    local rows = mapData[difficulty]
    if not rows and HEROIC_FALLBACK[difficulty] ~= nil then
        rows = mapData[HEROIC_FALLBACK[difficulty]]
    end
    if not rows then
        return {}
    end

    local result = {}
    for index, row in ipairs(rows) do
        result[index] = row
    end
    table.sort(result, function(left, right)
        if left.orderIndex == right.orderIndex then
            if left.encounterIndex == right.encounterIndex then
                return left.id < right.id
            end
            return (left.encounterIndex or 0) < (right.encounterIndex or 0)
        end
        return (left.orderIndex or 0) < (right.orderIndex or 0)
    end)
    lfgDungeonID = tonumber(lfgDungeonID)
    if lfgDungeonID then
        local targetIndex
        for index, row in ipairs(result) do
            if tonumber(row.lastEncounterDungeon) == lfgDungeonID then
                targetIndex = index
                break
            end
        end
        if targetIndex then
            local startIndex = 1
            for index = targetIndex - 1, 1, -1 do
                if tonumber(result[index].lastEncounterDungeon) ~= 0 then
                    startIndex = index + 1
                    break
                end
            end
            local wing = {}
            for index = startIndex, targetIndex do
                wing[#wing + 1] = result[index]
            end
            return wing
        end
        return {}
    end
    return result
end
