local Core = _G.SoloStoryCore or {}
_G.SoloStoryCore = Core

Core.name = "SoloStoryCore"
Core.prefix = "SMQ2"
Core.apiMajor = 1
Core.apiVersion = "0.1.0"
Core.cacheSchema = 1

function Core.StoryChapterKey(storyKey, chapterNo)
    return tostring(storyKey or "") .. ":" .. tostring(chapterNo or 0)
end

function Core.ShallowCopy(source)
    if type(source) ~= "table" then
        return source
    end
    local result = {}
    for key, value in pairs(source) do
        result[key] = value
    end
    return result
end

function Core.GetAPI(requiredMajor)
    local required = tonumber(requiredMajor)
    if required and required ~= Core.apiMajor then
        return nil, "unsupported_api_major"
    end
    if not Core.API then
        return nil, "api_not_ready"
    end
    return Core.API
end
