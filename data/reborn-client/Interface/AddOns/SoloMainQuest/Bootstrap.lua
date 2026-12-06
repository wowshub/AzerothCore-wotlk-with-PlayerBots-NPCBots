local MainQuest = _G.SoloMainQuest or {}
_G.SoloMainQuest = MainQuest

local Core = _G.SoloStoryCore
if type(Core) ~= "table" or type(Core.GetAPI) ~= "function" then
    error("SoloMainQuest requires SoloStoryCore API v1")
end
local API, apiError = Core.GetAPI(1)
if not API then
    error("SoloMainQuest cannot acquire SoloStoryCore API v1: "
        .. tostring(apiError or "unknown"))
end

MainQuest.name = "SoloMainQuest"
MainQuest.version = "0.1.0-alpha.3"
MainQuest.prefix = "SMQ2"
MainQuest.CoreAPI = API
MainQuest.modules = MainQuest.modules or {}
MainQuest.moduleOrder = MainQuest.moduleOrder or {}
MainQuest.listenerTokens = MainQuest.listenerTokens or {}

MainQuest.textures = {
    available =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\AvailableCampaignQuest",
    active =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\IncompleteCampaignQuest",
    complete =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\CompleteCampaignQuest",
    incomplete =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\IncompleteCampaignQuest",
    locked =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\IncompleteQuestlineQuest",
    important =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\AvailableChallengeQuest",
    completeImportant =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\CompleteChallengeQuest",
    incompleteImportant =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\IncompleteChallengeQuest",
    statusBar =
        "Interface\\AddOns\\SoloMainQuest\\Textures\\SMQ_StatusBar",
}

MainQuest.chapterStateLabel = {
    not_started = "未开始",
    syncing = "同步中",
    unavailable = "不可用",
    available = "可接",
    active = "进行中",
    completed = "已完成",
    locked = "未开放",
}

MainQuest.chapterStateColor = {
    not_started = "|cffb9b9b9",
    syncing = "|cff8ea7b9",
    unavailable = "|cff777777",
    available = "|cffffd200",
    active = "|cff9fd8ff",
    completed = "|cff70e070",
    locked = "|cff777777",
}

local DEFAULT_OPTIONS = {
    enableMapMarkers = true,
    showMapPanel = true,
    debug = false,
}

local DEFAULT_WORLD_MAP_FILTERS = {
    chapter = true,
    route = true,
    area = true,
    challenge = true,
    epic = true,
    recruitment = true,
    world_event = true,
}

local function copyBooleanWhitelist(source, defaults)
    local result = {}
    source = type(source) == "table" and source or {}
    for key, defaultValue in pairs(defaults) do
        local value = source[key]
        if type(value) == "boolean" then
            result[key] = value
        else
            result[key] = defaultValue
        end
    end
    return result
end

local function copyPosition(source)
    if type(source) ~= "table" then
        return nil
    end
    local point = source.point
    local relativePoint = source.relativePoint
    if type(point) ~= "string" or type(relativePoint) ~= "string" then
        return nil
    end
    return {
        point = point,
        relativePoint = relativePoint,
        x = tonumber(source.x) or 0,
        y = tonumber(source.y) or 0,
    }
end

local function characterKey()
    local realm = GetRealmName and GetRealmName() or "unknown-realm"
    local name = UnitName and UnitName("player") or "unknown-player"
    return tostring(realm) .. ":" .. tostring(name)
end

local legacyDatabase = type(_G.SoloMainQuestDB) == "table"
    and _G.SoloMainQuestDB
    or {}
_G.SoloMainQuestDB = legacyDatabase

local productDatabase = legacyDatabase.solo_story_suite_v2
if type(productDatabase) ~= "table" then
    productDatabase = {
        schema_version = 1,
        migration_version = 1,
        options = copyBooleanWhitelist(
            legacyDatabase.options, DEFAULT_OPTIONS
        ),
        world_map_task_type_filters = copyBooleanWhitelist(
            legacyDatabase.worldMapTaskTypeFilters,
            DEFAULT_WORLD_MAP_FILTERS
        ),
        characters = {},
    }
    local oldCharacters = legacyDatabase.characters
    local oldCharacter = type(oldCharacters) == "table"
        and oldCharacters[characterKey()]
        or nil
    local oldPosition = oldCharacter
        and copyPosition(oldCharacter.objectiveTrackerPosition)
        or nil
    if oldPosition then
        productDatabase.characters[characterKey()] = {
            objective_tracker_position = oldPosition,
        }
    end
    legacyDatabase.solo_story_suite_v2 = productDatabase
end

productDatabase.schema_version = 1
productDatabase.migration_version = 1
productDatabase.options = copyBooleanWhitelist(
    productDatabase.options, DEFAULT_OPTIONS
)
productDatabase.world_map_task_type_filters = copyBooleanWhitelist(
    productDatabase.world_map_task_type_filters,
    DEFAULT_WORLD_MAP_FILTERS
)
productDatabase.characters =
    type(productDatabase.characters) == "table"
    and productDatabase.characters
    or {}

MainQuest.ProductDB = productDatabase

function MainQuest.GetProductCharacter()
    local key = characterKey()
    local character = productDatabase.characters[key]
    if type(character) ~= "table" then
        character = {}
        productDatabase.characters[key] = character
    end
    return character
end

function MainQuest.StoryChapterKey(storyKey, chapterNo)
    return tostring(storyKey or "") .. ":" .. tostring(chapterNo or 0)
end

function MainQuest.NormalizeName(name)
    if not name or name == "" then
        return nil
    end
    return string.lower(string.gsub(tostring(name), "%s+", ""))
end

function MainQuest.NormalizeQuestTitle(title)
    if not title or title == "" then
        return nil
    end
    local normalized = tostring(title)
    normalized = string.gsub(normalized, "|c%x%x%x%x%x%x%x%x", "")
    normalized = string.gsub(normalized, "|r", "")
    normalized = string.gsub(normalized, "|T.-|t", "")
    normalized = string.gsub(normalized, "^%s+", "")
    normalized = string.gsub(normalized, "%s+$", "")
    normalized = string.gsub(normalized, "%s+", "")
    return normalized ~= "" and normalized or nil
end

function MainQuest.UnitEntry(unit)
    local guid = UnitGUID and UnitGUID(unit)
    if not guid then
        return nil
    end
    if string.sub(guid, 1, 2) == "0x" then
        return tonumber(string.sub(guid, 7, 12), 16)
    end
    local unitType, _, _, _, _, entry
    if strsplit then
        unitType, _, _, _, _, entry = strsplit("-", guid)
    else
        local fields = {}
        for value in string.gmatch(guid, "[^-]+") do
            fields[#fields + 1] = value
        end
        unitType, entry = fields[1], fields[6]
    end
    if unitType == "Creature" or unitType == "Vehicle" then
        return tonumber(entry)
    end
    return nil
end

function MainQuest.GetOption(key)
    local value = productDatabase.options[key]
    if type(value) == "boolean" then
        return value
    end
    return DEFAULT_OPTIONS[key]
end

function MainQuest.SetOption(key, value)
    if DEFAULT_OPTIONS[key] == nil then
        return false
    end
    productDatabase.options[key] = value == true
    MainQuest.Dispatch("OPTIONS_CHANGED", key, value == true)
    return true
end

function MainQuest.IsWorldMapTaskTypeVisible(typeKey)
    local value = productDatabase.world_map_task_type_filters[typeKey]
    return type(value) ~= "boolean" or value
end

function MainQuest.SetWorldMapTaskTypeVisible(typeKey, enabled)
    if DEFAULT_WORLD_MAP_FILTERS[typeKey] == nil then
        return false
    end
    local visible = enabled == true
    productDatabase.world_map_task_type_filters[typeKey] = visible
    MainQuest.Dispatch("WORLD_MAP_FILTER_CHANGED", typeKey, visible)
    return true
end

function MainQuest.RegisterModule(name, module)
    if type(name) ~= "string" or name == "" or type(module) ~= "table" then
        return false
    end
    if not MainQuest.modules[name] then
        MainQuest.moduleOrder[#MainQuest.moduleOrder + 1] = name
    end
    MainQuest.modules[name] = module
    MainQuest[name] = module
    return true
end

local function eventTopic(eventName)
    return "main_quest:event:" .. tostring(eventName or "")
end

function MainQuest.RegisterListener(eventName, callback)
    local token, reason = API.EventBus:Subscribe(
        eventTopic(eventName), callback, "SoloMainQuest"
    )
    if token then
        MainQuest.listenerTokens[#MainQuest.listenerTokens + 1] = token
    end
    return token, reason
end

function MainQuest.Dispatch(eventName, ...)
    return API.EventBus:Publish(eventTopic(eventName), ...)
end

function MainQuest.Print(message)
    local frame = DEFAULT_CHAT_FRAME or _G.ChatFrame1
    if frame and frame.AddMessage then
        frame:AddMessage("|cff33ff99SoloMainQuest|r " .. tostring(message))
    end
end

function MainQuest.Debug(message)
    if MainQuest.GetOption("debug") then
        MainQuest.Print(message)
    end
end

local StateStore = {}
MainQuest.StateStore = StateStore

function StateStore:GetCharacter()
    return API.StateStore:GetCharacter()
end

function StateStore:GetScope(scopeKey)
    return API.StateStore:GetScope(scopeKey)
end

function StateStore:GetFreshness(scopeKey)
    return API.StateStore:GetFreshness(scopeKey)
end

function StateStore:Subscribe(scopeKey, callback, owner)
    return API.StateStore:Subscribe(
        scopeKey, callback, owner or "SoloMainQuest"
    )
end

function StateStore:SetBatchError(message)
    return API.StateStore:SetBatchError(message)
end

function StateStore:Diagnostics()
    local result = {
        markers = 0,
        mapPoints = 0,
        chapters = 0,
        virtualTasks = 0,
    }
    local chapterKeys = {}
    local character = API.StateStore:GetCharacter()
    for _, scope in pairs(character.scopes or {}) do
        for _, record in pairs(scope.records or {}) do
            if record.family == "MK" then
                result.markers = result.markers + 1
            elseif record.family == "MP" then
                result.mapPoints = result.mapPoints + 1
            elseif record.family == "VT" then
                result.virtualTasks = result.virtualTasks + 1
            elseif record.family == "CP" then
                local fields = record.fields or {}
                chapterKeys[tostring(fields[1] or "") .. ":"
                    .. tostring(fields[2] or "")] = true
            end
        end
    end
    for _ in pairs(chapterKeys) do
        result.chapters = result.chapters + 1
    end
    return result
end

MainQuest.Visibility = API.Visibility
MainQuest.ProgressProjection = API.ProgressProjection

function MainQuest.GetStory(storyKey)
    local runtime = MainQuest.CatalogRuntime
    return runtime and runtime:GetStory(storyKey)
        or API.StoryRepository:GetStory(storyKey)
end

function MainQuest.GetStoriesByMapFile(mapFile)
    local runtime = MainQuest.CatalogRuntime
    if runtime then
        return runtime:GetStoriesByMapFile(mapFile)
    end
    return API.StoryRepository:GetStoriesByMap(mapFile)
end

function MainQuest.IsCqmNativeMarkerActive()
    return MainQuest.Protocol
        and MainQuest.Protocol.IsNativeMarkerCapabilityActive
        and MainQuest.Protocol:IsNativeMarkerCapabilityActive()
        or false
end
