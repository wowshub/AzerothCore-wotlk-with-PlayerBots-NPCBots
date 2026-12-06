local Guide = _G.SoloAdventureGuide or {}
_G.SoloAdventureGuide = Guide

local LootData = {}
Guide.AdventureGuideLootData = LootData

local CLASS_BITS = {
    WARRIOR = 1, PALADIN = 2, HUNTER = 4, ROGUE = 8, PRIEST = 16,
    DEATHKNIGHT = 32, SHAMAN = 64, MAGE = 128, WARLOCK = 256, DRUID = 1024,
}

local DEFAULT_POLICY = {
    equipMinQuality = 2,
    recipeMinQuality = 1,
    companionMinQuality = 3,
    companionSubclasses = {[2] = true, [5] = true},
}

local function classMaskAllowsToken(mask, classToken)
    mask = tonumber(mask) or -1
    classToken = tonumber(classToken) or CLASS_BITS[classToken]
    if mask == -1 or not classToken or classToken < 1 then
        return true
    end
    return mask % (classToken * 2) >= classToken
end

local function copyItem(sourceItem, itemID)
    local item = {}
    for key, value in pairs(sourceItem) do
        item[key] = value
    end
    item.id = tonumber(item.id or item.itemID or itemID)
    return item
end

function LootData:IsImportantItem(item, source)
    if not item then
        return false
    end
    -- Compatibility for hand-authored/legacy sources that predate item metadata.
    if item.quality == nil and item.inventoryType == nil
            and item.itemClass == nil and item.itemSubclass == nil then
        return true
    end
    local quality = tonumber(item.quality) or 0
    local inventoryType = tonumber(item.inventoryType) or 0
    local itemClass = tonumber(item.itemClass) or 0
    local itemSubclass = tonumber(item.itemSubclass) or 0
    local sourcePolicy = source and source.policy or nil
    local equipMinQuality = tonumber(
        sourcePolicy and sourcePolicy.equipMinQuality)
        or DEFAULT_POLICY.equipMinQuality
    local recipeMinQuality = tonumber(
        sourcePolicy and sourcePolicy.recipeMinQuality)
        or DEFAULT_POLICY.recipeMinQuality
    local companionMinQuality = tonumber(
        sourcePolicy and sourcePolicy.companionMinQuality)
        or DEFAULT_POLICY.companionMinQuality
    local companionSubclasses = sourcePolicy and sourcePolicy.companionSubclasses
        or DEFAULT_POLICY.companionSubclasses
    if inventoryType > 0 and quality >= equipMinQuality then
        return true
    end
    if itemClass == 9 and quality >= recipeMinQuality then
        return true
    end
    return itemClass == 15 and companionSubclasses[itemSubclass] == true
        and quality >= companionMinQuality
end

local function collectNormalized(source, bossKey, difficulty, classToken)
    local bosses = source.bosses or {}
    local items = source.items or {}
    local bossData = bosses[tonumber(bossKey)]
    if not bossData then
        return {}
    end
    local result = {}
    for _, itemID in ipairs(bossData[tonumber(difficulty) or 0] or {}) do
        local sourceItem = items[itemID]
        if sourceItem and LootData:IsImportantItem(sourceItem, source)
                and classMaskAllowsToken(sourceItem.allowableClass, classToken) then
            result[#result + 1] = copyItem(sourceItem, itemID)
        end
    end
    return result
end

function LootData:IsAllowedForClass(item, classID)
    local classToken = classID and 2 ^ (tonumber(classID) - 1)
    return item and classMaskAllowsToken(item.allowableClass, classToken) or false
end

function LootData:GetBossLoot(boss, difficulty, classID, source)
    source = source or Guide.AdventureGuideLootIndex or {}
    local creditEntry = boss and tonumber(boss.creditEntry)
    if not creditEntry or tonumber(boss.creditType) ~= 0 then
        return {}
    end
    local classToken = classID and 2 ^ (tonumber(classID) - 1)
    return collectNormalized(source, creditEntry, difficulty, classToken)
end

local encounterCacheSource
local encounterCreditEntries = {}

local function getEncounterCreditEntry(bossID)
    local encounterSource = Guide.AdventureGuideEncounterIndex or {}
    if encounterCacheSource ~= encounterSource then
        encounterCacheSource = encounterSource
        encounterCreditEntries = {}
        for _, mapData in pairs(encounterSource) do
            for _, encounters in pairs(mapData) do
                for _, encounter in ipairs(encounters) do
                    if tonumber(encounter.creditType) == 0 then
                        encounterCreditEntries[tonumber(encounter.id)] = tonumber(encounter.creditEntry)
                    end
                end
            end
        end
    end
    return encounterCreditEntries[tonumber(bossID)]
end

function LootData:GetForBoss(bossID, difficulty, classToken, source)
    difficulty = tonumber(difficulty) or 0
    if source then
        if source.bosses and source.items then
            return collectNormalized(source, bossID, difficulty, classToken)
        end
        local bossData = source[tonumber(bossID)]
        local result = {}
        for _, sourceItem in ipairs(bossData and bossData[difficulty] or {}) do
            if LootData:IsImportantItem(sourceItem)
                    and classMaskAllowsToken(sourceItem.allowableClass, classToken) then
                result[#result + 1] = copyItem(sourceItem)
            end
        end
        return result
    end

    local generated = Guide.AdventureGuideLootIndex or {}
    local creditEntry = getEncounterCreditEntry(bossID)
    if not creditEntry and generated.bosses and generated.bosses[tonumber(bossID)] then
        creditEntry = tonumber(bossID)
    end
    if not creditEntry then
        return {}
    end
    return collectNormalized(generated, creditEntry, difficulty, classToken)
end
