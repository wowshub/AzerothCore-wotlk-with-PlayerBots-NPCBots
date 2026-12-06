-- SMQ2 scoped area tasks. AzerothCore remains authoritative for quest progress and rewards.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 45_area_tasks.lua")
end

local QUEST_STATUS_NONE = 0
local QUEST_STATUS_COMPLETE = 1
local QUEST_STATUS_INCOMPLETE = 3
local QUEST_STATUS_FAILED = 5
local QUEST_STATUS_REWARDED = 6
local QUEST_LOG_SIZE = 25
local AUTO_ACCEPT = 32
local AUTO_REWARD = 64
local NOTICE_COOLDOWN_SECONDS = 60

local function hasBehavior(task, flag)
    local value = task and task.taskType and tonumber(task.taskType.behaviorFlags) or 0
    return math.floor(value / flag) % 2 == 1
end

local function areaSession(player)
    local session = SMQ.GetSession(player)
    if not session then
        return nil
    end
    session.areaTrackerVisibility = session.areaTrackerVisibility or {}
    session.areaFailures = session.areaFailures or {}
    session.areaNotices = session.areaNotices or {}
    return session
end

local function locationMatches(trigger, mapId, zoneId, areaId)
    if tonumber(trigger.mapId) ~= tonumber(mapId) then
        return false
    end
    local triggerZone = tonumber(trigger.zoneId) or 0
    local triggerArea = tonumber(trigger.areaId) or 0
    return (triggerZone == 0 or triggerZone == tonumber(zoneId))
        and (triggerArea == 0 or triggerArea == tonumber(areaId))
end

local function pointInPolygon(x, y, points)
    if not points or #points < 3 then
        return false
    end
    local inside = false
    local previous = #points
    for current = 1, #points do
        local a = points[current]
        local b = points[previous]
        if ((a.y > y) ~= (b.y > y))
            and x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x then
            inside = not inside
        end
        previous = current
    end
    return inside
end

function SMQ.AreaTaskInScope(player, task)
    if not player or not task or task.typeKey ~= "area" then
        return false
    end
    local mapId = player:GetMapId()
    local zoneId = player:GetZoneId()
    local areaId = player:GetAreaId()
    local hasPoiPolygon = false
    for _, polygon in pairs(task.poiPolygons or {}) do
        if polygon and polygon.points and #polygon.points >= 3 then
            hasPoiPolygon = true
            if tonumber(polygon.mapId) == tonumber(mapId)
                and pointInPolygon(player:GetX(), player:GetY(), polygon.points) then
                return true
            end
        end
    end
    if hasPoiPolygon then
        return false
    end
    local included = false
    for _, trigger in ipairs(task.triggers or {}) do
        if locationMatches(trigger, mapId, zoneId, areaId) then
            if trigger.matchMode == "EXCLUDE" then
                return false
            elseif trigger.matchMode == "INCLUDE" then
                included = true
            end
        end
    end
    return included
end

local function setTrackerVisibility(player, task, visible)
    local session = areaSession(player)
    if not session then
        return false
    end
    visible = visible == true
    if session.areaTrackerVisibility[task.taskId] == visible then
        return false
    end
    session.areaTrackerVisibility[task.taskId] = visible
    return true
end

function SMQ.AreaTaskTrackerVisible(player, task)
    local session = areaSession(player)
    return session and session.areaTrackerVisibility[task.taskId] == true or false
end

local function recordFailure(player, task, kind, reason)
    local session = areaSession(player)
    if not session then
        return false, kind .. ":" .. reason
    end
    local now = os.time()
    session.areaFailures[task.taskId] = {kind = kind, reason = reason, at = now}
    local previousNotice = session.areaNotices[task.taskId] or 0
    if kind == "retryable" and now - previousNotice >= NOTICE_COOLDOWN_SECONDS then
        session.areaNotices[task.taskId] = now
        pcall(function()
            player:SendBroadcastMessage("区域任务暂时无法处理：" .. tostring(reason))
        end)
    end
    return false, kind .. ":" .. reason
end

local function questLogHasSpace(player)
    for slot = 0, QUEST_LOG_SIZE - 1 do
        if tonumber(player:GetQuestSlotQuestId(slot)) == 0 then
            return true
        end
    end
    return false
end

local function rewardIfComplete(player, task, status)
    if status ~= QUEST_STATUS_COMPLETE and not player:CanRewardQuest(task.questId) then
        return false, "not_complete"
    end
    if not hasBehavior(task, AUTO_REWARD) then
        return recordFailure(player, task, "permanent", "auto_reward_disabled")
    end
    if tonumber(task.rewardChoiceCount) ~= 0 then
        return recordFailure(player, task, "permanent", "reward_choice_not_supported")
    end
    if not player:CanRewardQuest(task.questId) then
        return recordFailure(player, task, "retryable", "core_reward_rejected")
    end
    player:RewardQuest(task.questId)
    local rewarded = player:GetQuestRewardStatus(task.questId)
        or player:GetQuestStatus(task.questId) == QUEST_STATUS_REWARDED
    if not rewarded then
        return recordFailure(player, task, "retryable", "reward_not_committed")
    end
    setTrackerVisibility(player, task, false)
    return true, "rewarded"
end

local function acceptIfEligible(player, task)
    if not hasBehavior(task, AUTO_ACCEPT) then
        return recordFailure(player, task, "permanent", "auto_accept_disabled")
    end
    local quest = GetQuest(task.questId)
    if not quest then
        return recordFailure(player, task, "permanent", "quest_template_missing")
    end
    local canTakeOk, canTake = pcall(function()
        return player:CanTakeQuest(quest, false)
    end)
    if not canTakeOk or not canTake then
        return recordFailure(player, task, "retryable", "core_take_rejected")
    end
    if not questLogHasSpace(player) then
        return recordFailure(player, task, "retryable", "quest_log_full")
    end
    local canAddOk, canAdd = pcall(function()
        return player:CanAddQuest(quest, false)
    end)
    if not canAddOk or not canAdd then
        return recordFailure(player, task, "retryable", "core_add_rejected")
    end
    player:AddQuest(task.questId)
    local addedStatus = player:GetQuestStatus(task.questId)
    if addedStatus == QUEST_STATUS_NONE then
        return recordFailure(player, task, "retryable", "add_not_committed")
    end
    if addedStatus == QUEST_STATUS_COMPLETE or player:CanRewardQuest(task.questId) then
        return rewardIfComplete(player, task, addedStatus)
    end
    setTrackerVisibility(player, task, true)
    return true, "added"
end

function SMQ.ReconcileAreaTask(player, task, reason)
    if not task or task.typeKey ~= "area" or task.enabled == false then
        return recordFailure(player, task or {taskId = 0}, "permanent", "task_disabled")
    end
    if task.virtualDefinition then
        setTrackerVisibility(player, task, false)
        return true, "virtual_owned"
    end
    local status = player:GetQuestStatus(task.questId)
    if status == QUEST_STATUS_REWARDED or player:GetQuestRewardStatus(task.questId) then
        setTrackerVisibility(player, task, false)
        return true, "rewarded"
    end
    if status == QUEST_STATUS_COMPLETE or player:CanRewardQuest(task.questId) then
        return rewardIfComplete(player, task, status)
    end

    local scoped = SMQ.AreaTaskInScope(player, task)
    if status == QUEST_STATUS_INCOMPLETE or status == QUEST_STATUS_FAILED then
        setTrackerVisibility(player, task, scoped)
        return true, scoped and "active_visible" or "active_hidden"
    end
    setTrackerVisibility(player, task, false)
    if not scoped then
        return true, "out_of_scope"
    end
    -- Eligibility is a normal content gate, not an operational failure.  Check it
    -- only after the player actually enters the task POI so the global position
    -- tick does not turn every distant or level-gated area task into chat spam.
    if not SMQ.TaskVisible(player, task) then
        return true, "not_eligible"
    end
    return acceptIfEligible(player, task)
end

local function areaTasks(story)
    local tasks = {}
    if story then
        for _, task in ipairs(story.tasks or {}) do
            if task.typeKey == "area" then
                if not task.virtualDefinition then
                tasks[#tasks + 1] = task
                end
            end
        end
        return tasks
    end
    for _, task in pairs(SMQ.Catalog and SMQ.Catalog.tasks or {}) do
        if task.typeKey == "area" then
            if not task.virtualDefinition then
            tasks[#tasks + 1] = task
            end
        end
    end
    table.sort(tasks, function(left, right)
        return left.taskId < right.taskId
    end)
    return tasks
end

function SMQ.ReconcileAreaTasks(player, reason, story)
    local changedStories = {}
    for _, task in ipairs(areaTasks(story)) do
        local session = areaSession(player)
        local previous = session and session.areaTrackerVisibility[task.taskId] == true or false
        local ok, result = SMQ.ReconcileAreaTask(player, task, reason)
        local current = session and session.areaTrackerVisibility[task.taskId] == true or false
        if previous ~= current or result == "added" or result == "rewarded" then
            changedStories[task.storyId] = true
        end
    end
    for storyId in pairs(changedStories) do
        local changedStory = SMQ.Catalog and SMQ.Catalog.stories[storyId]
        if changedStory and SMQ.SendStoryScope then
            SMQ.SendStoryScope(player, changedStory, false)
        end
    end
end

-- RebornWOW STORY1A: the once-a-second check used to walk every area task for every person. Only these can change:
-- area quests in the quest log, ones currently shown, and (only when auto accept is on) the ones on this map.
local areaIndex = setmetatable({}, {__mode = "k"})

local function indexFor(catalog)
    local index = areaIndex[catalog]
    if index then
        return index
    end
    index = {byQuest = {}, byMap = {}, anywhere = {}, byId = {}, auto = false}
    for _, task in ipairs(areaTasks(nil)) do
        index.byQuest[task.questId] = task
        index.byId[task.taskId] = task
        index.auto = index.auto or hasBehavior(task, AUTO_ACCEPT)
        local maps = {}
        for _, trigger in ipairs(task.triggers or {}) do
            maps[tonumber(trigger.mapId) or -1] = true
        end
        for _, polygon in pairs(task.poiPolygons or {}) do
            maps[tonumber(polygon.mapId) or -1] = true
        end
        if next(maps) == nil then
            index.anywhere[#index.anywhere + 1] = task
        end
        for mapId in pairs(maps) do
            index.byMap[mapId] = index.byMap[mapId] or {}
            table.insert(index.byMap[mapId], task)
        end
    end
    areaIndex[catalog] = index
    return index
end

function SMQ.ReconcileAreaTaskPositions(player)
    local session = areaSession(player)
    if not session or not SMQ.Catalog then
        return
    end
    local index = indexFor(SMQ.Catalog)
    if next(index.byQuest) == nil then
        return
    end
    local list, seen = {}, {}
    local function add(task)
        if task and not seen[task.taskId] then
            seen[task.taskId] = true
            list[#list + 1] = task
        end
    end
    for slot = 0, QUEST_LOG_SIZE - 1 do
        add(index.byQuest[tonumber(player:GetQuestSlotQuestId(slot)) or 0])
    end
    for taskId, visible in pairs(session.areaTrackerVisibility) do
        if visible then
            add(index.byId[taskId])
        end
    end
    if index.auto then
        for _, task in ipairs(index.byMap[tonumber(player:GetMapId())] or {}) do
            add(task)
        end
        for _, task in ipairs(index.anywhere) do
            add(task)
        end
    end
    if #list > 0 then
        SMQ.ReconcileAreaTasks(player, "position", {tasks = list})
    end
end

SMQ.RegisterAdapter("area", {
    OnLogin = function(player)
        SMQ.ReconcileAreaTasks(player, "login")
    end,
    OnEnterScope = function(player, story)
        SMQ.ReconcileAreaTasks(player, "enter", story)
    end,
    OnLeaveScope = function(player, story)
        SMQ.ReconcileAreaTasks(player, "leave", story)
    end,
    OnQuestChanged = function(player, task, reason)
        if task and task.typeKey == "area" then
            local story = SMQ.Catalog and SMQ.Catalog.stories[task.storyId]
            SMQ.ReconcileAreaTasks(player, reason, story)
        end
    end,
})

SMQ.Modules.area_tasks = {
    loaded = true,
    noticeCooldownSeconds = NOTICE_COOLDOWN_SECONDS,
}
