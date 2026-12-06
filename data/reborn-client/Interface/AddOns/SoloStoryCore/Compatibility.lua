local Core = _G.SoloStoryCore

local Compatibility = {}
Core.Compatibility = Compatibility

function Compatibility:CreateProgressAdapter()
    return {
        GetJourneyProgress = function(_, definition, stateStore)
            return Core.ProgressProjection:GetJourney(definition, {
                state_store = stateStore,
            })
        end,
        GetChapterProgress = function(_, storyKey, chapterNo, stateStore)
            return Core.ProgressProjection:GetChapter(
                storyKey,
                chapterNo,
                {state_store = stateStore}
            )
        end,
        GetEpicLineProgress = function(_, definition, stateStore)
            return Core.ProgressProjection:GetEpicLine(definition, {
                state_store = stateStore,
            })
        end,
        GetTaskSummary = function(_, definition, stateStore)
            return Core.ProgressProjection:GetTaskSummary(definition, {
                state_store = stateStore,
            })
        end,
    }
end

function Compatibility:InstallLegacyBridge(target)
    if type(target) ~= "table" then
        return false, "invalid_target"
    end
    target.GetStory = function(storyKey)
        return Core.StoryRepository:GetStory(storyKey)
    end
    target.GetStoriesByMapFile = function(mapFile)
        return Core.StoryRepository:GetStoriesByMap(mapFile)
    end
    target.StoryChapterKey = Core.StoryChapterKey
    target.StateStore = Core.StateStore
    target.Visibility = Core.Visibility
    target.Protocol = Core.Protocol
    target.ProgressProjection = Core.ProgressProjection
    target.SharedProgress = self:CreateProgressAdapter()
    target.RegisterListener = function(eventName, callback)
        return Core.EventBus:Subscribe(
            eventName, callback, "legacy_compatibility"
        )
    end
    target.Dispatch = function(eventName, ...)
        return Core.EventBus:Publish(eventName, ...)
    end
    return true
end
