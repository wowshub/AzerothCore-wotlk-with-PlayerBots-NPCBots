local Guide = _G.SoloAdventureGuide
local CoreProgress = Guide.CoreAPI.ProgressProjection

local Progress = {
    providers = {},
}
Guide.AdventureGuideProgress = Progress

local function findJourney(sourceId)
    local catalog = Guide.AdventureGuideCatalog or {}
    for _, continent in ipairs(catalog.continents or {}) do
        for _, zone in ipairs(continent.zones or {}) do
            if zone.key == sourceId then
                return zone
            end
        end
    end
    return nil
end
local function projectionOptions(stateStore)
    if not stateStore then
        return nil
    end
    return {state_store = stateStore}
end

function Progress:RegisterProvider(sourceType, provider)
    if type(sourceType) ~= "string" or sourceType == ""
        or (type(provider) ~= "function" and type(provider) ~= "table") then
        return false
    end
    self.providers[sourceType] = provider
    return true
end

function Progress:HasProvider(sourceType)
    return self.providers[sourceType] ~= nil
end

function Progress:Get(sourceType, sourceId, stateStore, context)
    local provider = self.providers[sourceType]
    if type(provider) == "function" then
        return provider(sourceId, stateStore, context)
    elseif type(provider) == "table" and type(provider.Get) == "function" then
        return provider:Get(sourceId, stateStore, context)
    end
    return nil
end

function Progress:GetJourneyProgress(zone, stateStore)
    if not zone then
        return nil
    end
    return CoreProgress:GetJourney(zone, projectionOptions(stateStore))
end

function Progress:GetJourneyTaskProgress(
    zone,
    acceptedTypes,
    stateStore,
    sourceType
)
    if not zone then
        return nil
    end
    return CoreProgress:GetTaskSummary({
        key = zone.key,
        storyKeys = zone.storyKeys or zone.story_keys or {},
        acceptedTypes = acceptedTypes,
        sourceType = sourceType,
    }, projectionOptions(stateStore))
end

Progress:RegisterProvider("journey", function(sourceId, stateStore)
    local zone = findJourney(sourceId)
    return zone and Progress:GetJourneyProgress(zone, stateStore) or nil
end)

local JOURNEY_TASK_TYPES = {
    side = {route = true, area = true},
    challenge = {challenge = true},
    epic_task = {epic = true},
}

for sourceType, acceptedTypes in pairs(JOURNEY_TASK_TYPES) do
    Progress:RegisterProvider(sourceType, function(sourceId, stateStore)
        local zone = findJourney(sourceId)
        return zone and Progress:GetJourneyTaskProgress(
            zone,
            acceptedTypes,
            stateStore,
            sourceType
        ) or nil
    end)
end
