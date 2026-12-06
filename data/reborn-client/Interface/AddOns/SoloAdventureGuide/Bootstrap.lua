local Guide = _G.SoloAdventureGuide or {}
_G.SoloAdventureGuide = Guide

local Core = _G.SoloStoryCore
if type(Core) ~= "table" or type(Core.GetAPI) ~= "function" then
    error("SoloAdventureGuide requires SoloStoryCore API v1")
end
local API, apiError = Core.GetAPI(1)
if not API then
    error("SoloAdventureGuide cannot acquire SoloStoryCore API v1: "
        .. tostring(apiError or "unknown"))
end

Guide.name = "SoloAdventureGuide"
Guide.version = "0.1.0-alpha.3"
Guide.prefix = "SAG1"
Guide.CoreAPI = API
Guide.modules = Guide.modules or {}
Guide.moduleOrder = Guide.moduleOrder or {}
Guide.listenerTokens = Guide.listenerTokens or {}

SoloAdventureGuideDB = SoloAdventureGuideDB or {}

Guide.StateStore = API.StateStore
Guide.Visibility = API.Visibility
Guide.ProgressProjection = API.ProgressProjection

function Guide.GetStory(storyKey)
    return API.StoryRepository:GetStory(storyKey)
end

function Guide.GetStoriesByMapFile(mapFile)
    return API.StoryRepository:GetStoriesByMap(mapFile)
end

function Guide.StoryChapterKey(storyKey, chapterNo)
    return tostring(storyKey or "") .. ":" .. tostring(chapterNo or 0)
end

function Guide.RegisterModule(name, module)
    if type(name) ~= "string" or name == "" or type(module) ~= "table" then
        return false
    end
    if not Guide.modules[name] then
        Guide.moduleOrder[#Guide.moduleOrder + 1] = name
    end
    Guide.modules[name] = module
    Guide[name] = module
    return true
end

function Guide.RegisterListener(eventName, callback)
    local token, reason = API.EventBus:Subscribe(
        eventName, callback, "SoloAdventureGuide"
    )
    if token then
        Guide.listenerTokens[#Guide.listenerTokens + 1] = token
    end
    return token, reason
end

function Guide.Dispatch(eventName, ...)
    return API.EventBus:Publish(eventName, ...)
end

function Guide.Print(message)
    local frame = DEFAULT_CHAT_FRAME or _G.ChatFrame1
    if frame and frame.AddMessage then
        frame:AddMessage("|cffd49b42SoloAdventureGuide|r "
            .. tostring(message))
    end
end

function Guide.Debug(message)
    if SoloAdventureGuideDB
        and SoloAdventureGuideDB.options
        and SoloAdventureGuideDB.options.debug then
        Guide.Print(message)
    end
end
