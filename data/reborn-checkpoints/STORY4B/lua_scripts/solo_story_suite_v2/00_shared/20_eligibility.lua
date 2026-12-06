-- SMQ2 character eligibility. These functions are pure projections over core Player APIs.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 20_eligibility.lua")
end

local TEAM_ID_ALLIANCE = 0
local TEAM_ID_HORDE = 1
local TEAM_MASK_ALLIANCE = 1
local TEAM_MASK_HORDE = 2
local TEAM_MASK_BOTH = 3

-- RebornWOW STORY1A: team, race and class cannot change while the character is online; one sync pass asked the core
-- for them about two hundred thousand times. Remember them per player object.
local identityCache = setmetatable({}, {__mode = "k"})

function SMQ.Identity(player)
    local cached = identityCache[player]
    if not cached then
        cached = {team = player:GetTeam(), race = player:GetRaceMask(), class = player:GetClassMask()}
        identityCache[player] = cached
    end
    return cached
end

function SMQ.TeamBit(player)
    local teamId = SMQ.Identity(player).team
    if teamId == TEAM_ID_ALLIANCE then
        return TEAM_MASK_ALLIANCE
    end
    if teamId == TEAM_ID_HORDE then
        return TEAM_MASK_HORDE
    end
    return 0
end

function SMQ.MaskAllows(mask, bit)
    mask = tonumber(mask) or 0
    bit = tonumber(bit) or 0
    if mask == 0 then
        return true
    end
    if bit <= 0 then
        return false
    end
    return math.floor(mask / bit) % 2 == 1
end

local function levelAllows(player, story)
    local level = player:GetLevel()
    local minimum = tonumber(story.minLevel) or 0
    local maximum = tonumber(story.maxLevel) or 0
    return (minimum == 0 or level >= minimum) and (maximum == 0 or level <= maximum)
end

function SMQ.StoryDiscoverable(player, story)
    if not player or not story then
        return false
    end
    local teamMask = tonumber(story.teamMask) or TEAM_MASK_BOTH
    if not SMQ.MaskAllows(teamMask, SMQ.TeamBit(player)) then
        return false
    end
    if not SMQ.MaskAllows(story.raceMask, SMQ.Identity(player).race) then
        return false
    end
    if not SMQ.MaskAllows(story.classMask, SMQ.Identity(player).class) then
        return false
    end
    return true
end

function SMQ.StoryVisible(player, story)
    return SMQ.StoryDiscoverable(player, story) and levelAllows(player, story)
end

function SMQ.TaskDiscoverable(player, task)
    if not player or not task or task.disabledReason then
        return false
    end
    local catalog = SMQ.Catalog
    local story = catalog and catalog.stories[task.storyId] or nil
    if not SMQ.StoryDiscoverable(player, story) then
        return false
    end
    if not SMQ.MaskAllows(task.teamMask, SMQ.TeamBit(player)) then
        return false
    end
    if not SMQ.MaskAllows(task.raceMask, SMQ.Identity(player).race) then
        return false
    end
    return SMQ.MaskAllows(task.classMask, SMQ.Identity(player).class)
end

function SMQ.TaskVisible(player, task)
    if not SMQ.TaskDiscoverable(player, task) then
        return false
    end
    local story = SMQ.Catalog and SMQ.Catalog.stories[task.storyId] or nil
    return SMQ.StoryVisible(player, story)
end

SMQ.TeamMask = {
    ALLIANCE = TEAM_MASK_ALLIANCE,
    HORDE = TEAM_MASK_HORDE,
    BOTH = TEAM_MASK_BOTH,
}

SMQ.Modules.eligibility = {
    loaded = true,
}
