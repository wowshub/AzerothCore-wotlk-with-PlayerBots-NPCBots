local Core = _G.SoloStoryCore

local Visibility = {}
Core.Visibility = Visibility

local function maskAllows(mask, bit)
    mask = tonumber(mask) or 0
    bit = tonumber(bit) or 0
    if mask == 0 then
        return true
    end
    return bit > 0 and math.floor(mask / bit) % 2 == 1
end

local function localTeamBit()
    local faction = UnitFactionGroup and UnitFactionGroup("player")
    if faction == "Alliance" then
        return 1
    elseif faction == "Horde" then
        return 2
    end
    return nil
end

function Visibility:TeamMaskVisible(mask)
    local bit = localTeamBit()
    if not bit then
        return false, "unknown_team"
    end
    if not maskAllows(mask, bit) then
        return false, "team_mask"
    end
    return true
end

function Visibility:LocalStoryVisible(story)
    if not story then
        return false, "missing_story"
    end
    return self:TeamMaskVisible(story.team_mask)
end

function Visibility:ServerStoryVisible(storyKey)
    local scope = Core.StateStore:GetScope("stories")
    if not scope then
        return false, "stories_scope_missing"
    end
    for _, record in pairs(scope.records or {}) do
        if record.family == "YS"
            and record.fields
            and record.fields[1] == storyKey then
            return true
        end
    end
    return false, "server_story_hidden"
end

function Visibility:StoryVisible(story)
    local localVisible, localReason = self:LocalStoryVisible(story)
    if not localVisible then
        return false, localReason
    end
    return self:ServerStoryVisible(story.story_key or story.storyKey)
end

function Visibility:VisibleStoriesForMap(map)
    local visible = {}
    for _, story in ipairs(Core.StoryRepository:GetStoriesByMap(map)) do
        if self:StoryVisible(story) then
            visible[#visible + 1] = story
        end
    end
    return visible
end
