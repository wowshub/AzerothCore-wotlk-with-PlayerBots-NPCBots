-- Shared SMQ2 event bridge. Optional products subscribe through capabilities.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 80_event_bridge.lua")
end

local LOCATION_DEBOUNCE_MS = 200
local AUDIT_BUCKET_COUNT = 300 -- RebornWOW STORY1A: full recheck of one person every 5 minutes; events cover quest changes
local CATALOG_POLL_MS = 60000
local AUDIT_TICK_MS = 1000

SMQ.Runtime.locationGeneration = SMQ.Runtime.locationGeneration or {}
SMQ.Runtime.auditBucket = SMQ.Runtime.auditBucket or 0

local function objectEntry(object)
    if not object then
        return 0
    end
    local ok, entry = pcall(function()
        return object:GetEntry()
    end)
    return ok and tonumber(entry) or 0
end

local function questId(value)
    if type(value) == "number" then
        return value
    end
    if not value then
        return 0
    end
    local ok, id = pcall(function()
        return value:GetId()
    end)
    return ok and tonumber(id) or 0
end

local function invokeTaskAdapter(player, task, reason)
    local taskType = task.taskType
    local adapter = taskType and SMQ.Adapters[taskType.adapterKey] or nil
    local callback = adapter and adapter.OnQuestChanged or nil
    if not callback then
        return
    end
    local ok, message = pcall(callback, player, task, reason)
    if not ok and SMQ.Diagnostics and SMQ.Diagnostics.RecordError then
        SMQ.Diagnostics.RecordError("event_bridge", tostring(message))
    end
end

local function routeTasksIfBoundaryChanged(
    player,
    tasks,
    reason,
    deferReconcile
)
    local session = SMQ.GetSession(player)
    local catalog = SMQ.Catalog
    if not session or not catalog then
        return {}
    end
    local stories = {}
    local storySeen = {}
    local taskSeen = {}
    for _, task in ipairs(tasks or {}) do
        if task and not taskSeen[task.taskId] then
            taskSeen[task.taskId] = true
            local previous = session.taskStates[task.taskId]
            local current = SMQ.QuestState(player, task)
            session.taskStates[task.taskId] = current
            invokeTaskAdapter(player, task, reason)
            if previous and previous ~= current
                and not storySeen[task.storyId] then
                local story = catalog.stories[task.storyId]
                if story then
                    storySeen[task.storyId] = true
                    stories[#stories + 1] = story
                end
            end
        end
    end
    if #stories > 0 and not deferReconcile then
        SMQ.ReconcileStories(player, stories)
    end
    return stories
end

function SMQ.RouteQuestChange(player, changedQuestId, reason)
    local catalog = SMQ.Catalog
    if not catalog or not changedQuestId or changedQuestId <= 0 then
        return
    end
    if #SMQ.AffectedStoriesForQuest(changedQuestId) == 0 then
        return
    end
    local stories = routeTasksIfBoundaryChanged(
        player,
        catalog.Index.quest[changedQuestId],
        reason,
        true
    )
    local seen = {}
    for _, story in ipairs(stories) do
        seen[story.storyId] = true
    end
    local formal = SMQ.FormalStoriesForQuest
        and SMQ.FormalStoriesForQuest(changedQuestId)
        or {}
    for _, story in ipairs(formal) do
        if not seen[story.storyId] then
            seen[story.storyId] = true
            stories[#stories + 1] = story
        end
    end
    if #stories > 0 then
        SMQ.ReconcileStories(player, stories)
    end
end

local function storySet(stories)
    local result = {}
    for _, story in ipairs(stories or {}) do
        result[story.storyId] = story
    end
    return result
end

function SMQ.ReconcileLocation(player)
    local session = SMQ.GetSession(player)
    if not session or not SMQ.Catalog then
        return
    end
    local currentStories = SMQ.StoriesForArea(
        player:GetMapId(),
        player:GetZoneId(),
        player:GetAreaId()
    )
    local currentSet = storySet(currentStories)
    local previousSet = session.locationStories or {}
    for storyId, story in pairs(previousSet) do
        if not currentSet[storyId] then
            SMQ.DispatchAdapters("OnLeaveScope", player, story)
        end
    end
    for storyId, story in pairs(currentSet) do
        if not previousSet[storyId] and SMQ.StoryVisible(player, story) then
            SMQ.DispatchAdapters("OnEnterScope", player, story)
            SMQ.SendStoryScope(player, story, false)
        end
    end
    session.locationStories = currentSet
end

function SMQ.ReconcileEligibility(player)
    local session = SMQ.GetSession(player)
    local catalog = SMQ.Catalog
    if not session or not catalog then
        return
    end
    local localStories = storySet(SMQ.StoriesForArea(
        player:GetMapId(),
        player:GetZoneId(),
        player:GetAreaId()
    ))
    for _, story in pairs(catalog.stories or {}) do
        local scope = "story:" .. story.storyKey
        if SMQ.StoryDiscoverable(player, story)
            and (session.scopeRecords[scope] or localStories[story.storyId]) then
            SMQ.SendStorySummaryDelta(player, story)
            SMQ.SendStoryScope(player, story, false)
        end
    end
end

function SMQ.ScheduleLocationReconcile(player)
    if not player then
        return
    end
    local guid = player:GetGUIDLow()
    local generation = (SMQ.Runtime.locationGeneration[guid] or 0) + 1
    SMQ.Runtime.locationGeneration[guid] = generation
    player:RegisterEvent(function(eventId, delay, repeats, delayedPlayer)
        if delayedPlayer
            and SMQ.Runtime.locationGeneration[guid] == generation then
            SMQ.ReconcileLocation(delayedPlayer)
        end
    end, LOCATION_DEBOUNCE_MS, 1)
end

function SMQ.OnPlayerLogin(event, player, source)
    if not player then
        return false
    end
    if SMQ.LoadCompletionHistory then
        SMQ.LoadCompletionHistory(player)
    end
    local session = SMQ.GetSession(player) or SMQ.NewSession(player)
    session.loginAt = os.time()
    SMQ.SyncOnLogin(player, source or "login")
    SMQ.ReconcileLocation(player)
    SMQ.DispatchCapabilities(
        "login", event, player, source or "login"
    )
    return true
end

local function onLogin(event, player)
    SMQ.OnPlayerLogin(event, player, "login")
end

local function onLogout(event, player)
    SMQ.DispatchCapabilities("logout", event, player)
    if SMQ.ClearCompletionHistory then
        SMQ.ClearCompletionHistory(player)
    end
    if player and type(player.GetGUIDLow) == "function" then
        local guid = player:GetGUIDLow()
        SMQ.Runtime.locationGeneration[guid] = nil
    end
    SMQ.ClearSession(player)
end

local function onQuestAbandon(event, player, changedQuestId)
    local id = tonumber(changedQuestId) or 0
    SMQ.RouteQuestChange(player, id, "abandon")
    SMQ.DispatchCapabilities("quest_abandon", event, player, id)
end

local function onQuestComplete(event, player, quest)
    local id = questId(quest)
    if SMQ.MarkQuestCompletion then
        SMQ.MarkQuestCompletion(player, id)
    end
    SMQ.RouteQuestChange(player, id, "complete")
    SMQ.DispatchCapabilities("quest_complete", event, player, id, quest)
end

local function onQuestAccept(event, player, quest)
    local id = questId(quest)
    SMQ.RouteQuestChange(player, id, "accept")
    SMQ.DispatchCapabilities("quest_accept", event, player, id, quest)
    player:RegisterEvent(function(eventId, delay, repeats, delayedPlayer)
        if delayedPlayer then
            SMQ.RouteQuestChange(delayedPlayer, id, "accept_settled")
        end
    end, 100, 1)
end

local function onKillCreature(event, player, killed)
    local entry = objectEntry(killed)
    if entry > 0 then
        SMQ.DispatchCapabilities(
            "kill_creature", event, player, entry, killed
        )
        routeTasksIfBoundaryChanged(
            player,
            SMQ.TasksForKill(entry),
            "kill"
        )
    end
end

local function onLootItem(event, player, item, count)
    local entry = objectEntry(item)
    if entry > 0 then
        SMQ.DispatchCapabilities(
            "loot_item", event, player, entry, count, item
        )
        routeTasksIfBoundaryChanged(
            player,
            SMQ.TasksForItem(entry),
            "loot"
        )
    end
end

local function onLocationChanged(event, player)
    SMQ.ScheduleLocationReconcile(player)
    SMQ.DispatchCapabilities("location_changed", event, player)
end

local function onLevelChanged(event, player)
    SMQ.ReconcileEligibility(player)
    SMQ.DispatchCapabilities("level_changed", event, player)
end

local function onQuestReward(event, player)
    SMQ.DispatchCapabilities("quest_reward", event, player)
end

local function reconcileOnlineAfterCatalogReload()
    for _, player in ipairs(SMQ.RealPlayers()) do
        if SMQ.LoadCompletionHistory then
            SMQ.LoadCompletionHistory(player)
        end
        SMQ.ReconcileSession(player)
        SMQ.ReconcileLocation(player)
    end
end

local function catalogMetaTick()
    local current = SMQ.Catalog and SMQ.Catalog.meta
    if not current then
        return
    end
    local result = WorldDBQuery([[
        SELECT catalog_version, catalog_checksum
        FROM mod_smq_catalog_meta WHERE id = 1
    ]])
    if not result then
        return
    end
    local version = tonumber(result:GetString(0)) or 0
    local checksum = result:GetString(1) or ""
    if version == current.catalogVersion
        and checksum == current.catalogChecksum then
        return
    end
    local loaded, errors = SMQ.LoadCatalog()
    if loaded then
        print(string.format(
            "[SoloStoryCore] catalog reloaded version=%s",
            tostring(version)
        ))
        SMQ.DispatchCapabilities("catalog_reload", SMQ.Catalog)
        reconcileOnlineAfterCatalogReload()
    elseif SMQ.Diagnostics and SMQ.Diagnostics.RecordError then
        SMQ.Diagnostics.RecordError(
            "catalog_poll", table.concat(errors or {}, "; ")
        )
    end
end

local function auditBucketTick()
    SMQ.Runtime.auditBucket =
        (SMQ.Runtime.auditBucket + 1) % AUDIT_BUCKET_COUNT
    local bucket = SMQ.Runtime.auditBucket
    for _, player in ipairs(SMQ.RealPlayers()) do
        if player:GetGUIDLow() % AUDIT_BUCKET_COUNT == bucket then
            SMQ.AuditSession(player)
        end
    end
end

local function handleHello(sender)
    if not SMQ.GetSession(sender) then
        SMQ.OnPlayerLogin(3, sender, "hello")
    else
        SMQ.SyncOnLogin(sender, "hello")
    end
    SMQ.DispatchCapabilities("client_hello", sender)
    return true
end

local function handleResync(sender, scope)
    return SMQ.ResyncScope(sender, scope)
end

local helloRegistered = SMQ.RegisterAddonCommand(
    "SMQ2", "HELLO", "shared", handleHello
)
local resyncRegistered = SMQ.RegisterAddonCommand(
    "SMQ2", "RESYNC", "shared", handleResync
)
if not helloRegistered or not resyncRegistered then
    error("shared SMQ2 command registration failed")
end

local function onAddonMessage(event, sender, messageType, prefix, message, target)
    if not sender or not message then
        return true
    end
    SMQ.DispatchAddonMessage(sender, prefix, message, target)
    return true
end

SMQ.HandleAddonCommand = onAddonMessage

-- RebornWOW STORY1A: every handler below ignores playerbots
local function humansOnly(handler)
    return function(event, player, ...)
        if not player or SMQ.IsBot(player) then
            return
        end
        return handler(event, player, ...)
    end
end

local function onHumanLogin(event, player, ...)
    SMQ.TrackPlayer(player)
    return onLogin(event, player, ...)
end

local function onHumanLogout(event, player, ...)
    SMQ.UntrackPlayer(player)
    return onLogout(event, player, ...)
end

if not SMQ.Runtime.sharedEventsRegistered then
    RegisterPlayerEvent(3, humansOnly(onHumanLogin))
    RegisterPlayerEvent(4, humansOnly(onHumanLogout))
    RegisterPlayerEvent(7, humansOnly(onKillCreature))
    RegisterPlayerEvent(13, humansOnly(onLevelChanged))
    RegisterPlayerEvent(27, humansOnly(onLocationChanged))
    RegisterPlayerEvent(28, humansOnly(onLocationChanged))
    RegisterPlayerEvent(32, humansOnly(onLootItem))
    RegisterPlayerEvent(51, humansOnly(onQuestReward))
    RegisterPlayerEvent(38, humansOnly(onQuestAbandon))
    RegisterPlayerEvent(47, humansOnly(onLocationChanged))
    RegisterPlayerEvent(54, humansOnly(onQuestComplete))
    RegisterPlayerEvent(63, humansOnly(onQuestAccept))
    RegisterServerEvent(30, humansOnly(onAddonMessage))
    CreateLuaEvent(catalogMetaTick, CATALOG_POLL_MS, 0)
    CreateLuaEvent(auditBucketTick, AUDIT_TICK_MS, 0)
    SMQ.Runtime.sharedEventsRegistered = true
end

SMQ.Modules.event_bridge = {
    loaded = true,
    catalogPollMs = CATALOG_POLL_MS,
    auditTickMs = AUDIT_TICK_MS,
}
