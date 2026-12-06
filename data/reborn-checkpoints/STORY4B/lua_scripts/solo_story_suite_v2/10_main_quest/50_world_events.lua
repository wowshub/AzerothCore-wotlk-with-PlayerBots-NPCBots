-- SMQ2 global world-event scheduler. Schedule arithmetic is UTC epoch only.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 50_world_events.lua")
end

local SECONDS_PER_DAY = 86400
local SECONDS_PER_WEEK = 7 * SECONDS_PER_DAY
local SCHEDULER_INTERVAL_MS = 30000
local QUEST_STATUS_NONE = 0
local QUEST_STATUS_COMPLETE = 1
local QUEST_STATUS_INCOMPLETE = 3
local QUEST_STATUS_FAILED = 5
local QUEST_STATUS_REWARDED = 6
local QUEST_LOG_SIZE = 25
local AUTO_ACCEPT = 32
local AUTO_REWARD = 64

local stateRank = {
    PENDING = 0,
    OPEN = 1,
    GRACE = 2,
    CLOSED = 3,
}

local function firstDailyStart(schedule)
    local anchor = tonumber(schedule.anchorEpoch) or 0
    local start = anchor - (anchor % SECONDS_PER_DAY) + (tonumber(schedule.resetHour) or 0) * 3600
    if start < anchor then
        start = start + SECONDS_PER_DAY
    end
    return start
end

local function firstWeeklyStart(schedule)
    local start = firstDailyStart(schedule)
    local weekday = (math.floor(start / SECONDS_PER_DAY) + 4) % 7
    local target = tonumber(schedule.weekday) or 0
    return start + ((target - weekday) % 7) * SECONDS_PER_DAY
end

local function occurrenceStart(schedule, now)
    local anchor = tonumber(schedule.anchorEpoch) or 0
    if schedule.scheduleType == "ONCE" then
        return anchor
    elseif schedule.scheduleType == "DAILY" then
        local first = firstDailyStart(schedule)
        if now < first then
            return first
        end
        return first + math.floor((now - first) / SECONDS_PER_DAY) * SECONDS_PER_DAY
    elseif schedule.scheduleType == "WEEKLY" then
        local first = firstWeeklyStart(schedule)
        if now < first then
            return first
        end
        return first + math.floor((now - first) / SECONDS_PER_WEEK) * SECONDS_PER_WEEK
    elseif schedule.scheduleType == "INTERVAL" then
        local interval = tonumber(schedule.intervalSeconds) or 0
        if interval <= 0 or now < anchor then
            return anchor
        end
        return anchor + math.floor((now - anchor) / interval) * interval
    end
    return nil
end

function SMQ.ResolveOccurrence(schedule, now)
    if not schedule then
        return nil, "schedule_missing"
    end
    now = tonumber(now) or os.time()
    local start = occurrenceStart(schedule, now)
    if not start then
        return nil, "unsupported_schedule_type"
    end
    local finish = start + (tonumber(schedule.durationSeconds) or 0)
    local graceEnd = finish + (tonumber(schedule.graceSeconds) or 0)
    local state
    if now < start then
        state = "PENDING"
    elseif now < finish then
        state = "OPEN"
    elseif now < graceEnd then
        state = "GRACE"
    else
        state = "CLOSED"
    end
    return {
        occurrenceId = tostring(schedule.scheduleKey) .. ":" .. tostring(start),
        scheduledStartEpoch = start,
        scheduledEndEpoch = finish,
        graceEndEpoch = graceEnd,
        actualState = state,
    }
end

local function retainMonotonicRuntime(previous, resolved)
    if not previous then
        return resolved
    end
    local previousStart = tonumber(previous.scheduledStartEpoch) or 0
    if previousStart > resolved.scheduledStartEpoch then
        return previous
    end
    if previous.occurrenceId == resolved.occurrenceId
        and (stateRank[previous.actualState] or 0) > (stateRank[resolved.actualState] or 0) then
        return previous
    end
    return resolved
end

local function runtimeChanged(previous, resolved)
    return not previous
        or previous.occurrenceId ~= resolved.occurrenceId
        or previous.actualState ~= resolved.actualState
end

local function sqlString(value)
    return "'" .. string.gsub(tostring(value or ""), "'", "''") .. "'"
end

local function persistRuntime(event, runtime)
    local catalogVersion = SMQ.Catalog and SMQ.Catalog.meta and SMQ.Catalog.meta.catalogVersion or 0
    WorldDBExecute(string.format([[
        INSERT INTO mod_smq_event_runtime
            (event_id, occurrence_id, scheduled_start, scheduled_end, grace_end, actual_state, catalog_version)
        VALUES
            (%d, %s,
             DATE_ADD('1970-01-01 00:00:00', INTERVAL %d SECOND),
             DATE_ADD('1970-01-01 00:00:00', INTERVAL %d SECOND),
             DATE_ADD('1970-01-01 00:00:00', INTERVAL %d SECOND),
             %s, %s)
        ON DUPLICATE KEY UPDATE
            occurrence_id = VALUES(occurrence_id),
            scheduled_start = VALUES(scheduled_start),
            scheduled_end = VALUES(scheduled_end),
            grace_end = VALUES(grace_end),
            actual_state = VALUES(actual_state),
            catalog_version = VALUES(catalog_version)
    ]], event.eventId, sqlString(runtime.occurrenceId), runtime.scheduledStartEpoch,
        runtime.scheduledEndEpoch, runtime.graceEndEpoch, sqlString(runtime.actualState),
        tostring(catalogVersion)))
    runtime.catalogVersion = catalogVersion
    runtime.scheduledStart = tostring(runtime.scheduledStartEpoch)
    runtime.scheduledEnd = tostring(runtime.scheduledEndEpoch)
    runtime.graceEnd = tostring(runtime.graceEndEpoch)
end

function SMQ.ReconcileWorldEventRuntime(now)
    local catalog = SMQ.Catalog
    if not catalog then
        return 0
    end
    local changes = 0
    for _, event in pairs(catalog.events or {}) do
        local schedule = catalog.schedules[event.scheduleId]
        local resolved, reason = SMQ.ResolveOccurrence(schedule, now)
        if resolved then
            local previous = catalog.eventRuntime[event.eventId]
            resolved = retainMonotonicRuntime(previous, resolved)
            if runtimeChanged(previous, resolved) then
                persistRuntime(event, resolved)
                catalog.eventRuntime[event.eventId] = resolved
                changes = changes + 1
                if SMQ.OnWorldEventRuntimeChanged then
                    SMQ.OnWorldEventRuntimeChanged(event, previous, resolved)
                end
            end
        elseif SMQ.Diagnostics and SMQ.Diagnostics.RecordError then
            SMQ.Diagnostics.RecordError("world_event:" .. tostring(event.eventKey), reason)
        end
    end
    return changes
end

local function hasBehavior(task, flag)
    local value = task and task.taskType and tonumber(task.taskType.behaviorFlags) or 0
    return math.floor(value / flag) % 2 == 1
end

local function eventSession(player)
    local session = SMQ.GetSession(player)
    if not session then
        return nil
    end
    session.worldEventTrackerVisibility = session.worldEventTrackerVisibility or {}
    session.worldEventOccurrences = session.worldEventOccurrences or {}
    return session
end

local function setTrackerVisibility(player, task, visible)
    local session = eventSession(player)
    if not session then
        return false
    end
    visible = visible == true
    if session.worldEventTrackerVisibility[task.taskId] == visible then
        return false
    end
    session.worldEventTrackerVisibility[task.taskId] = visible
    return true
end

function SMQ.WorldEventTrackerVisible(player, task)
    local session = eventSession(player)
    return session and session.worldEventTrackerVisibility[task.taskId] == true or false
end

function SMQ.WorldEventInScope(player, event)
    if not player or not event or player:GetMapId() ~= event.scopeMapId then
        return false
    end
    return (event.scopeZoneId == 0 or player:GetZoneId() == event.scopeZoneId)
        and (event.scopeAreaId == 0 or player:GetAreaId() == event.scopeAreaId)
end

local function questLogHasSpace(player)
    for slot = 0, QUEST_LOG_SIZE - 1 do
        if tonumber(player:GetQuestSlotQuestId(slot)) == 0 then
            return true
        end
    end
    return false
end

local function rewardWorldEvent(player, task)
    if not hasBehavior(task, AUTO_REWARD) or tonumber(task.rewardChoiceCount) ~= 0 then
        return false, "unsafe_auto_reward"
    end
    if not player:CanRewardQuest(task.questId) then
        return false, "core_reward_rejected"
    end
    player:RewardQuest(task.questId)
    local rewarded = player:GetQuestRewardStatus(task.questId)
        or player:GetQuestStatus(task.questId) == QUEST_STATUS_REWARDED
    if rewarded then
        setTrackerVisibility(player, task, false)
        return true, "rewarded"
    end
    return false, "reward_not_committed"
end

local function acceptWorldEvent(player, task)
    if not hasBehavior(task, AUTO_ACCEPT) then
        return false, "auto_accept_disabled"
    end
    local quest = GetQuest(task.questId)
    if not quest then
        return false, "quest_template_missing"
    end
    local canTakeOk, canTake = pcall(function()
        return player:CanTakeQuest(quest, false)
    end)
    if not canTakeOk or not canTake or not questLogHasSpace(player) then
        return false, "core_take_or_log_rejected"
    end
    local canAddOk, canAdd = pcall(function()
        return player:CanAddQuest(quest, false)
    end)
    if not canAddOk or not canAdd then
        return false, "core_add_rejected"
    end
    player:AddQuest(task.questId)
    if player:GetQuestStatus(task.questId) == QUEST_STATUS_NONE then
        return false, "add_not_committed"
    end
    setTrackerVisibility(player, task, true)
    return true, "added"
end

local function expireWorldEvent(player, event, task, status)
    setTrackerVisibility(player, task, false)
    if event.expiryPolicy == "KEEP_INCOMPLETE" then
        return true, "kept"
    end
    if event.expiryPolicy == "REMOVE_INCOMPLETE"
        and (status == QUEST_STATUS_INCOMPLETE or status == QUEST_STATUS_FAILED) then
        player:RemoveQuest(task.questId)
        return player:GetQuestStatus(task.questId) == QUEST_STATUS_NONE, "removed_incomplete"
    end
    return true, "not_removable"
end

local function reconcileWorldEvent(player, event, reason)
    local catalog = SMQ.Catalog
    local task = catalog and catalog.tasks[event.taskId]
    local runtime = catalog and catalog.eventRuntime[event.eventId]
    if not task or not runtime or not SMQ.TaskVisible(player, task) then
        return false, "event_or_task_unavailable"
    end
    local session = eventSession(player)
    if session then
        session.worldEventOccurrences[event.eventId] = runtime.occurrenceId
    end
    local status = player:GetQuestStatus(task.questId)
    if status == QUEST_STATUS_REWARDED or player:GetQuestRewardStatus(task.questId) then
        setTrackerVisibility(player, task, false)
        return true, "reward_locked"
    end
    if status == QUEST_STATUS_COMPLETE or player:CanRewardQuest(task.questId) then
        return rewardWorldEvent(player, task)
    end
    if runtime.actualState == "CLOSED" or runtime.actualState == "PENDING" then
        return expireWorldEvent(player, event, task, status)
    end
    local inScope = SMQ.WorldEventInScope(player, event)
    if status == QUEST_STATUS_INCOMPLETE or status == QUEST_STATUS_FAILED then
        setTrackerVisibility(player, task, inScope)
        return true, inScope and "active_visible" or "active_hidden"
    end
    setTrackerVisibility(player, task, false)
    if runtime.actualState ~= "OPEN" or not inScope then
        return true, "not_accepting"
    end
    return acceptWorldEvent(player, task)
end

function SMQ.ReconcileWorldEvents(player, reason, onlyEvent)
    local events = {}
    if onlyEvent then
        events[1] = onlyEvent
    else
        for _, event in pairs(SMQ.Catalog and SMQ.Catalog.events or {}) do
            events[#events + 1] = event
        end
        table.sort(events, function(left, right)
            return left.eventKey < right.eventKey
        end)
    end
    for _, event in ipairs(events) do
        reconcileWorldEvent(player, event, reason)
    end
end

function SMQ.OnWorldEventRuntimeChanged(event, previous, current)
    for _, player in ipairs(SMQ.RealPlayers()) do
        if SMQ.SendEventDelta then
            SMQ.SendEventDelta(player, event)
        end
        SMQ.ReconcileWorldEvents(player, "schedule_changed", event)
    end
end

SMQ.RegisterAdapter("world_event", {
    OnLogin = function(player)
        SMQ.ReconcileWorldEvents(player, "login")
    end,
    OnEnterScope = function(player)
        SMQ.ReconcileWorldEvents(player, "enter")
    end,
    OnLeaveScope = function(player)
        SMQ.ReconcileWorldEvents(player, "leave")
    end,
    OnQuestChanged = function(player, task, reason)
        if task and task.typeKey == "world_event" then
            local event = SMQ.Catalog and SMQ.Catalog.eventByTask and SMQ.Catalog.eventByTask[task.taskId]
            SMQ.ReconcileWorldEvents(player, reason, event)
        end
    end,
    OnScheduleChanged = function(player, event)
        SMQ.ReconcileWorldEvents(player, "schedule_changed", event)
    end,
})

local function schedulerTick()
    SMQ.ReconcileWorldEventRuntime(os.time())
end

function SMQ.StartWorldEventScheduler()
    if SMQ.Runtime.worldEventSchedulerRegistered then
        return true
    end
    if not next(SMQ.Catalog and SMQ.Catalog.events or {}) then
        return false, "no_world_events"
    end
    CreateLuaEvent(schedulerTick, SCHEDULER_INTERVAL_MS, 0)
    SMQ.Runtime.worldEventSchedulerRegistered = true
    return true
end

SMQ.Modules.world_events = {
    loaded = true,
    intervalMs = SCHEDULER_INTERVAL_MS,
}
