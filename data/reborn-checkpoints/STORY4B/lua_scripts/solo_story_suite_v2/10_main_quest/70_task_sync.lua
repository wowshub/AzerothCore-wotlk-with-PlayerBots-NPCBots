-- MainQuest-owned SMQ2 record families and scope providers.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ or not SMQ.Modules or not SMQ.Modules.sync then
    error("SoloStory shared sync must load before 70_task_sync.lua")
end

local NPC_MARKER = 1

function SMQ.MarkerRoleAllowsState(role, state)
    role = string.upper(tostring(role or ""))
    state = string.upper(tostring(state or ""))
    if role == "STARTER" then
        return state == "AVAILABLE"
    end
    if role == "ENDER" then
        return state == "ACTIVE" or state == "COMPLETE"
    end
    return true
end

function SMQ.NormalizeMarkerName(name)
    return string.lower((tostring(name or ""):gsub("%s+", "")))
end

local TASK_FAMILIES = {
    "TY",
    "EV",
    "MK",
    "MP",
    "VT",
    "VP",
    "TR",
}

for _, family in ipairs(TASK_FAMILIES) do
    local ok, reason = SMQ.RegisterServerRecordFamily(
        family, "main_quest"
    )
    if not ok then
        error(
            "MainQuest record family registration failed: "
                .. family .. ": " .. tostring(reason)
        )
    end
end

SMQ.RegisterRecordIdentity("MK", "main_quest", function(record)
    local fields = record.fields or {}
    return {fields[1] or "", fields[2] or "", fields[3] or ""}
end)

SMQ.RegisterRecordIdentity("VP", "main_quest", function(record)
    local fields = record.fields or {}
    return {fields[1] or "", fields[2] or "", fields[3] or ""}
end)

local function orderedTypes(catalog)
    local result = {}
    for _, taskType in pairs(catalog and catalog.typeByKey or {}) do
        result[#result + 1] = taskType
    end
    table.sort(result, function(left, right)
        if left.displayOrder ~= right.displayOrder then
            return left.displayOrder < right.displayOrder
        end
        return left.typeKey < right.typeKey
    end)
    return result
end

local function typeRecords()
    local records = {}
    for _, taskType in ipairs(orderedTypes(SMQ.Catalog)) do
        records[#records + 1] = {
            family = "TY",
            fields = {
                taskType.typeKey,
                taskType.behaviorFlags,
                taskType.npcPriority,
                taskType.iconAvailable,
                taskType.iconActive,
                taskType.iconComplete,
                taskType.mapIcon,
                1,
            },
        }
    end
    return records
end

local function taskStoryRecords(player, story)
    local records = {}
    for _, task in ipairs(story.tasks or {}) do
        local state = SMQ.QuestState(player, task)
        for _, point in ipairs(task.points or {}) do
            records[#records + 1] = {
                family = "MP",
                fields = {
                    point.taskPointId,
                    task.taskId,
                    task.questId,
                    story.storyKey,
                    task.typeKey,
                    point.mapId,
                    point.zoneId,
                    point.areaId,
                    point.mapX,
                    point.mapY,
                    point.displayRadius,
                    point.iconKey,
                    state,
                    point.clientMapScope
                        or point.client_map_scope
                        or "WORLD_MAP",
                    point.clientMapFile
                        or point.client_map_file
                        or story.mapFile
                        or "",
                    point.pointKey
                        or point.point_key
                        or ("legacy_" .. tostring(point.taskPointId)),
                },
            }
        end

        local behaviorFlags =
            task.taskType and task.taskType.behaviorFlags or 0
        local allowsNpcMarker =
            math.floor(behaviorFlags / NPC_MARKER) % 2 == 1
            and task.typeKey ~= "area"
            and task.typeKey ~= "world_event"
        local hasMarkerState = state == SMQ.TaskState.AVAILABLE
            or state == SMQ.TaskState.ACTIVE
            or state == SMQ.TaskState.COMPLETE
        if hasMarkerState and allowsNpcMarker then
            for _, object in ipairs(task.objects or {}) do
                if object.objectType == "C"
                    and SMQ.MarkerRoleAllowsState(
                        object.objectRole, state
                    ) then
                    local priority =
                        task.taskType and task.taskType.npcPriority or 0
                    records[#records + 1] = {
                        family = "MK",
                        fields = {
                            object.objectEntry,
                            SMQ.NormalizeMarkerName(object.objectName),
                            task.questId,
                            story.storyKey,
                            task.typeKey,
                            state,
                            priority,
                            object.mapId,
                            object.zoneId,
                            object.areaId,
                            task.displayOrder,
                            task.questTitle,
                            object.objectRole,
                        },
                    }
                end
            end
        end
    end
    return records
end

function SMQ.BuildEventRecord(event, player)
    local runtime = SMQ.Catalog.eventRuntime[event.eventId]
    local schedule = SMQ.Catalog.schedules[event.scheduleId]
    local task = SMQ.Catalog.tasks[event.taskId]
    return {
        family = "EV",
        fields = {
            event.eventKey,
            runtime and runtime.actualState or "CLOSED",
            runtime and runtime.occurrenceId or "",
            runtime and (
                runtime.scheduledEndEpoch or runtime.scheduledEnd
            ) or "",
            schedule and schedule.scheduleType or "",
            player and task and SMQ.QuestState(player, task) or "HIDDEN",
        },
    }
end

local function eventRecords(player)
    local records = {}
    local events = {}
    for _, event in pairs(SMQ.Catalog.events or {}) do
        events[#events + 1] = event
    end
    table.sort(events, function(left, right)
        return left.eventKey < right.eventKey
    end)
    for _, event in ipairs(events) do
        records[#records + 1] = SMQ.BuildEventRecord(event, player)
    end
    return records
end

function SMQ.SendEventDelta(player, event)
    return SMQ.SendScope(
        player,
        "events",
        "DELTA",
        SMQ.GetCatalogRevision(),
        {SMQ.BuildEventRecord(event, player)},
        true
    )
end

local function virtualTaskMapFile(task)
    for _, polygon in pairs(task and task.poiPolygons or {}) do
        if polygon.mapFile and polygon.mapFile ~= "" then
            return polygon.mapFile
        end
    end
    return ""
end

local function virtualTaskRecords(player)
    local records = {}
    local session = SMQ.GetSession(player)
    local definitions = {}
    for _, definition in pairs(SMQ.Catalog.virtualTasks or {}) do
        definitions[#definitions + 1] = definition
    end
    table.sort(definitions, function(left, right)
        return left.taskId < right.taskId
    end)
    for _, definition in ipairs(definitions) do
        local task = definition.task
        if task and SMQ.TaskVisible(player, task) then
            local progress = session
                and session.virtualTasks
                and session.virtualTasks[definition.taskId]
                or nil
            records[#records + 1] = {
                family = "VT",
                fields = {
                    definition.taskId,
                    task.typeKey,
                    task.questTitle,
                    task.objectiveText,
                    progress and progress.state or "HIDDEN",
                    progress and progress.visible and 1 or 0,
                    progress and progress.progressCount or 0,
                    definition.requiredCount,
                    definition.rewardXp,
                    definition.rewardMoney,
                    definition.rewardItemId,
                    definition.rewardItemCount,
                    definition.repeatPolicy,
                    progress and progress.occurrenceKey or "",
                    virtualTaskMapFile(task),
                    task.questId,
                },
            }
        end
    end
    return records
end

function SMQ.SendVirtualTaskScope(player, force)
    return SMQ.SendProvidedScope(
        player, "virtual_tasks", force == true
    )
end

function SMQ.BuildTrackAckRecord(storyKey, tracked)
    return {
        family = "TR",
        fields = {
            storyKey or "",
            tracked and "TRACKED" or "CLEARED",
        },
    }
end

local function trackingRecords(player)
    local session = SMQ.GetSession(player)
    local story = session
        and session.manualStoryId
        and SMQ.Catalog.stories[session.manualStoryId]
        or nil
    return {
        SMQ.BuildTrackAckRecord(
            story and story.storyKey or "",
            story ~= nil
        ),
    }
end

function SMQ.SendTrackAck(player, storyKey, tracked)
    return SMQ.SendScope(
        player,
        "tracking",
        "DELTA",
        SMQ.GetCatalogRevision(),
        {SMQ.BuildTrackAckRecord(storyKey, tracked)},
        true
    )
end

function SMQ.LoadManualTracking(player, session)
    local result = CharDBQuery(string.format(
        "SELECT COALESCE(manual_tracked_story_id, 0) "
            .. "FROM mod_smq_character_settings WHERE guid = %s",
        tostring(player:GetGUIDLow())
    ))
    session.manualStoryId =
        result and tonumber(result:GetString(0)) or nil
    if session.manualStoryId == 0 then
        session.manualStoryId = nil
    end
end

local registrations = {
    SMQ.RegisterScopeProvider("types", {
        owner = "main_quest",
        capability = "main_quest",
        login = true,
        phase = "before_stories",
        order = 10,
        records = typeRecords,
    }),
    SMQ.RegisterScopeProvider("events", {
        owner = "main_quest",
        capability = "main_quest",
        login = true,
        order = 20,
        records = eventRecords,
    }),
    SMQ.RegisterScopeProvider("virtual_tasks", {
        owner = "main_quest",
        capability = "main_quest",
        login = true,
        order = 30,
        records = virtualTaskRecords,
    }),
    SMQ.RegisterScopeProvider("tracking", {
        owner = "main_quest",
        capability = "main_quest",
        login = false,
        records = trackingRecords,
    }),
    SMQ.RegisterStoryRecordContributor("main_quest", {
        owner = "main_quest",
        capability = "main_quest",
        records = taskStoryRecords,
    }),
}

for _, registered in ipairs(registrations) do
    if not registered then
        error("MainQuest sync extension registration failed")
    end
end

SMQ.Modules.main_quest_sync = {
    loaded = true,
    families = TASK_FAMILIES,
}
