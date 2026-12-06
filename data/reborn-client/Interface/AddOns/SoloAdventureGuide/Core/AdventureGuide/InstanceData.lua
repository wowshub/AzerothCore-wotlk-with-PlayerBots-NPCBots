local Guide = _G.SoloAdventureGuide

local InstanceData = {}
Guide.AdventureGuideInstanceData = InstanceData

InstanceData.scanLimit = 1000

function InstanceData:ResolveBackgroundTexture(textureKey)
    if not textureKey or textureKey == "" then
        return "Interface\\LFGFrame\\UI-LFG-BACKGROUND-DUNGEONWALL"
    end
    if string.find(textureKey, "\\") then
        return textureKey
    end
    return "Interface\\LFGFrame\\UI-LFG-BACKGROUND-" .. textureKey
end

local function makeLevelLabel(minLevel, maxLevel)
    minLevel = tonumber(minLevel) or 0
    maxLevel = tonumber(maxLevel) or 0
    if minLevel <= 0 and maxLevel <= 0 then
        return ""
    end
    if maxLevel <= minLevel then
        return "等级 " .. tostring(minLevel)
    end
    return "等级 " .. tostring(minLevel) .. "-" .. tostring(maxLevel)
end

local function makeEntry(id, values)
    local name = values[1]
    if not name or name == "" then
        return nil
    end

    local minLevel = values[3]
    local maxLevel = values[4]
    return {
        id = id,
        name = name,
        typeID = tonumber(values[2]) or 0,
        minLevel = tonumber(minLevel) or 0,
        maxLevel = tonumber(maxLevel) or 0,
        recommendedLevel = tonumber(values[5]) or tonumber(minLevel) or 0,
        minRecommendedLevel = tonumber(values[6]) or 0,
        maxRecommendedLevel = tonumber(values[7]) or 0,
        expansionLevel = tonumber(values[8]) or 0,
        groupID = tonumber(values[9]) or 0,
        texture = values[10],
        backgroundTexture = InstanceData:ResolveBackgroundTexture(values[10]),
        difficulty = tonumber(values[11]) or 0,
        maxPlayers = tonumber(values[12]) or 0,
        description = values[13],
        levelLabel = makeLevelLabel(minLevel, maxLevel),
    }
end

local function copyCard(entry, mapID, difficulty)
    local card = {}
    for key, value in pairs(entry) do
        card[key] = value
    end
    card.mapID = mapID
    card.variants = {}
    card.variants[difficulty] = entry
    return card
end

local function getPairDifficulty(entry)
    local expansionLevel = tonumber(entry.expansionLevel)
    local typeID = tonumber(entry.typeID)
    local difficulty = tonumber(entry.difficulty)
    local groupID = tonumber(entry.groupID)

    if expansionLevel == 1 then
        if typeID == 1 and difficulty == 0 and groupID == 2 then
            return 0
        end
        if typeID == 5 and difficulty == 1 and groupID == 3 then
            return 1
        end
    elseif expansionLevel == 2 then
        if typeID == 1 and difficulty == 0 and groupID == 4 then
            return 0
        end
        if typeID == 5 and difficulty == 1 and groupID == 5 then
            return 1
        end
    end
    return nil
end

function InstanceData:GetDifficultyLabel(difficulty, entry, pageKey)
    difficulty = tonumber(difficulty) or 0
    if pageKey == "raids" then
        local players = entry and tonumber(entry.maxPlayers)
        if not players or players <= 0 then
            players = (difficulty == 1 or difficulty == 3) and 25 or 10
        end
        local suffix = (difficulty == 2 or difficulty == 3) and "英雄" or "普通"
        return tostring(players) .. "人" .. suffix
    end
    if difficulty == 1 then
        return "英雄难度"
    end
    return "普通难度"
end

function InstanceData:GetDefaultDifficulty(card)
    if card and card.variants and card.variants[0] then
        return 0
    end
    return 1
end

-- The 3.3.5 API returns a separate LFG id for each difficulty, but does not
-- expose MapID.  The generated DBC sidecar supplies MapID so only the known
-- TBC/Wrath normal + heroic pairs are combined.  Classic deliberately stays
-- unmerged because one map can have several distinct entrances.
function InstanceData:BuildDungeonCards(entries, mapIndex)
    mapIndex = mapIndex or Guide.AdventureGuideLFGDungeonMapIndex or {}
    local cards = {}
    local pairsByMap = {}

    for _, entry in ipairs(entries or {}) do
        local mapRecord = mapIndex[entry.id]
        local mapID = mapRecord and tonumber(mapRecord.mapID)
        local variantDifficulty = getPairDifficulty(entry)
        if mapID and mapID > 0 and variantDifficulty ~= nil then
            local key = tostring(entry.expansionLevel) .. ":" .. tostring(mapID)
            local card = pairsByMap[key]
            if not card then
                card = copyCard(entry, mapID, variantDifficulty)
                pairsByMap[key] = card
                cards[#cards + 1] = card
            elseif not card.variants[variantDifficulty] then
                card.variants[variantDifficulty] = entry
                if variantDifficulty == 0 then
                    for field, value in pairs(entry) do
                        if field ~= "variants" then
                            card[field] = value
                        end
                    end
                end
            else
                -- A duplicate within the same difficulty is not a normal /
                -- heroic pair. Keep it visible rather than silently losing it.
                cards[#cards + 1] = copyCard(entry, mapID, variantDifficulty)
            end
        else
            cards[#cards + 1] = copyCard(entry, mapID, tonumber(entry.difficulty) or 0)
        end
    end
    return cards
end

function InstanceData:BuildRaidCards(entries, mapIndex, mapDifficultyIndex)
    mapIndex = mapIndex or Guide.AdventureGuideLFGDungeonMapIndex or {}
    mapDifficultyIndex = mapDifficultyIndex or Guide.AdventureGuideMapDifficultyIndex or {}
    local cards = {}
    local cardsByMap = {}

    for _, entry in ipairs(entries or {}) do
        local mapRecord = mapIndex[entry.id]
        local mapID = mapRecord and tonumber(mapRecord.mapID)
        local difficulty = tonumber(entry.difficulty) or 0
        if mapID and mapID > 0 then
            local key = tostring(entry.expansionLevel) .. ":" .. tostring(mapID)
            local card = cardsByMap[key]
            if not card then
                card = copyCard(entry, mapID, difficulty)
                cardsByMap[key] = card
                cards[#cards + 1] = card
            elseif not card.variants[difficulty] then
                card.variants[difficulty] = entry
                if difficulty == 0 then
                    for field, value in pairs(entry) do
                        if field ~= "variants" then
                            card[field] = value
                        end
                    end
                end
            end
        else
            cards[#cards + 1] = copyCard(entry, mapID, difficulty)
        end
    end

    for _, card in ipairs(cards) do
        local difficulties = card.mapID and mapDifficultyIndex[card.mapID]
        for difficulty, difficultyData in pairs(difficulties or {}) do
            difficulty = tonumber(difficulty)
            if difficulty and difficulty >= 0 and difficulty <= 3
                and not card.variants[difficulty] then
                local synthetic = {}
                for field, value in pairs(card) do
                    if field ~= "variants" then
                        synthetic[field] = value
                    end
                end
                synthetic.synthetic = true
                synthetic.difficulty = difficulty
                synthetic.maxPlayers = tonumber(difficultyData.maxPlayers) or synthetic.maxPlayers
                card.variants[difficulty] = synthetic
            end
        end
    end
    return cards
end

function InstanceData:Collect(kind, getter, scanLimit)
    getter = getter or GetLFGDungeonInfo
    if type(getter) ~= "function" then
        return {}
    end

    local entries = {}
    for id = 1, scanLimit or self.scanLimit do
        local entry = makeEntry(id, {getter(id)})
        if entry then
            local isRaid = entry.maxPlayers > 5
            if (kind == "raids" and isRaid) or (kind == "dungeons" and not isRaid and entry.maxPlayers > 0) then
                entries[#entries + 1] = entry
            end
        end
    end

    table.sort(entries, function(left, right)
        if left.recommendedLevel == right.recommendedLevel then
            return left.name < right.name
        end
        return left.recommendedLevel < right.recommendedLevel
    end)
    return entries
end

function InstanceData:CollectFromChoiceOrder(order, getter)
    getter = getter or GetLFGDungeonInfo
    if type(order) ~= "table" or type(getter) ~= "function" then
        return {}
    end

    local entries = {}
    for index = 1, #order do
        local id = tonumber(order[index])
        if id and id > 0 then
            local entry = makeEntry(id, {getter(id)})
            if entry then
                entries[#entries + 1] = entry
            end
        end
    end
    return entries
end

function InstanceData:GetForPage(pageKey)
    local getOrder
    local getChoiceInfo
    if pageKey == "dungeons" then
        getOrder = GetLFDChoiceOrder
        getChoiceInfo = GetLFDChoiceInfo
    elseif pageKey == "raids" then
        getOrder = GetLFRChoiceOrder
    end
    if type(getOrder) ~= "function" then
        return {}
    end

    local choices = {}
    if type(getChoiceInfo) == "function" then
        getChoiceInfo(choices)
    end
    local entries = self:CollectFromChoiceOrder(getOrder(choices), GetLFGDungeonInfo)
    local filtered = {}
    for _, entry in ipairs(entries) do
        local typeID = tonumber(entry.typeID)
        local include = (pageKey == "dungeons" and (typeID == 1 or typeID == 5))
            or (pageKey == "raids" and typeID == 2)
        if include then
            filtered[#filtered + 1] = entry
        end
    end
    return filtered
end

function InstanceData:GetActivityCardsForPage(pageKey)
    local entries = self:GetForPage(pageKey)
    if pageKey == "dungeons" then
        return self:BuildDungeonCards(entries)
    elseif pageKey == "raids" then
        return self:BuildRaidCards(entries)
    end
    return entries
end
