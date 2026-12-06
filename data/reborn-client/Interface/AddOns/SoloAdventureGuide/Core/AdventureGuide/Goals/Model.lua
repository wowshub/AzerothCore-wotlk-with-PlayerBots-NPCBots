local Guide = _G.SoloAdventureGuide

local Model = {}
Guide.AdventureGuideGoalsModel = Model

local CATEGORIES = {
    {key = "all", label = "全部"},
    {key = "journey", label = "旅程"},
    {key = "epic_line", label = "史诗任务线"},
    {key = "challenge", label = "挑战"},
    {key = "dungeon", label = "副本"},
}

local SECTION_DEFINITIONS = {
    {key = "active", title = "正在推进", subtitle = "进行中与待领取目标"},
    {key = "journey_main", title = "主线旅程", subtitle = "当前角色的主要冒险路线"},
    {key = "journey_optional", title = "可选旅程", subtitle = "其他可探索地区"},
    {key = "epic_line", title = "史诗任务线", subtitle = "跨地区的长篇目标"},
    {key = "challenge", title = "挑战目标", subtitle = "精英与特殊挑战"},
    {key = "dungeon", title = "副本目标", subtitle = "地下城与团队副本"},
}

local STATE_RANK = {
    claimable = 1,
    active = 2,
    available = 3,
    locked = 4,
    syncing = 5,
    completed = 6,
}

local function findZone(sourceId)
    for _, continent in ipairs(Guide.AdventureGuideCatalog and Guide.AdventureGuideCatalog.continents or {}) do
        for _, zone in ipairs(continent.zones or {}) do
            if zone.key == sourceId then
                return zone
            end
        end
    end
    return nil
end

local function categoryMatches(goal, selectedCategory)
    if not selectedCategory or selectedCategory == "all" then
        return true
    end
    if selectedCategory == "dungeon" then
        return goal.category == "dungeon" or goal.category == "raid"
            or goal.sourceType == "dungeon" or goal.sourceType == "raid"
    end
    return goal.category == selectedCategory or goal.sourceType == selectedCategory
end

local function goalState(progress, zone, context)
    if progress.claimable then
        return "claimable"
    end
    local state = progress.state or "unknown"
    if zone and state ~= "completed" then
        local locked, reason = Guide.AdventureGuideJourneyModel:IsLocked(zone, context)
        if locked and reason == "level" then
            return "locked"
        end
    end
    if state == "not_started" then
        return "available"
    end
    return state
end

function Model:GetCategories()
    return CATEGORIES
end

function Model:GetSectionDefinitions()
    return SECTION_DEFINITIONS
end

function Model:Build(context, selectedCategory, stateStore)
    context = context or Guide.AdventureGuideJourneyModel:GetPlayerContext()
    local items = {}
    local seenSources = {}

    for _, goal in ipairs(Guide.AdventureGuideCatalog and Guide.AdventureGuideCatalog.goals or {}) do
        local sourceType = goal.sourceType or goal.source_type
        local sourceId = goal.sourceId or goal.source_id
        local sourceIdentity = tostring(sourceType or "") .. ":" .. tostring(sourceId or "")
        local providerAvailable = sourceType and Guide.AdventureGuideProgress
            and Guide.AdventureGuideProgress:HasProvider(sourceType)
        if providerAvailable and categoryMatches(goal, selectedCategory)
            and not seenSources[sourceIdentity] then
            local zone
            local visible = true
            if sourceType == "journey" then
                zone = findZone(sourceId)
                visible = zone ~= nil and not zone.unopened
                    and Guide.AdventureGuideJourneyModel:IsVisible(zone, context)
            elseif sourceType == "epic_line" and Guide.AdventureGuideEpicLines then
                local line = Guide.AdventureGuideEpicLines:Find(sourceId)
                visible = line ~= nil
                    and Guide.AdventureGuideEpicLines:IsVisible(line, context)
            end

            if visible then
                local progress = Guide.AdventureGuideProgress:Get(
                    sourceType, sourceId, stateStore, context)
                if progress and progress.state ~= "unopened" then
                    seenSources[sourceIdentity] = true
                    local state = goalState(progress, zone, context)
                    items[#items + 1] = {
                        key = goal.key,
                        title = goal.title or sourceId,
                        category = goal.category or sourceType,
                        sourceType = sourceType,
                        sourceId = sourceId,
                        sortOrder = tonumber(goal.sortOrder or goal.sort_order) or 0,
                        condition = goal.condition or "完成全部相关章节",
                        reward = goal.reward,
                        progress = progress,
                        state = state,
                        routeKind = zone
                            and Guide.AdventureGuideJourneyModel:Classify(zone, context) or nil,
                    }
                end
            end
        end
    end

    table.sort(items, function(left, right)
        local leftRank = STATE_RANK[left.state] or 99
        local rightRank = STATE_RANK[right.state] or 99
        if leftRank ~= rightRank then
            return leftRank < rightRank
        end
        if left.sortOrder ~= right.sortOrder then
            return left.sortOrder < right.sortOrder
        end
        return tostring(left.key or "") < tostring(right.key or "")
    end)

    local completed = 0
    local syncing = 0
    for _, item in ipairs(items) do
        if item.state == "completed" or item.state == "claimable" then
            completed = completed + 1
        elseif item.state == "syncing" then
            syncing = syncing + 1
        end
    end

    return {
        category = selectedCategory or "all",
        items = items,
        completed = completed,
        total = #items,
        syncing = syncing,
    }
end

local function sectionKeyForItem(item)
    if item.state == "claimable" or item.state == "active" then
        return "active"
    end
    if item.sourceType == "journey" then
        if item.routeKind == "home" or item.routeKind == "main" then
            return "journey_main"
        end
        return "journey_optional"
    end
    if item.sourceType == "epic_line" or item.category == "epic_line" then
        return "epic_line"
    end
    if item.sourceType == "challenge" or item.category == "challenge" then
        return "challenge"
    end
    if item.sourceType == "dungeon" or item.sourceType == "raid"
        or item.category == "dungeon" or item.category == "raid" then
        return "dungeon"
    end
    return "challenge"
end

function Model:BuildSections(context, stateStore)
    local overview = self:Build(context, "all", stateStore)
    local sections = {}
    local sectionByKey = {}
    for _, definition in ipairs(SECTION_DEFINITIONS) do
        local section = {
            key = definition.key,
            title = definition.title,
            subtitle = definition.subtitle,
            items = {},
            completed = 0,
            total = 0,
        }
        sections[#sections + 1] = section
        sectionByKey[section.key] = section
    end

    for _, item in ipairs(overview.items) do
        local section = sectionByKey[sectionKeyForItem(item)]
        if section then
            section.items[#section.items + 1] = item
            section.total = section.total + 1
            if item.state == "completed" or item.state == "claimable" then
                section.completed = section.completed + 1
            end
        end
    end

    return {
        category = "overview",
        items = overview.items,
        sections = sections,
        completed = overview.completed,
        total = overview.total,
        syncing = overview.syncing,
    }
end
