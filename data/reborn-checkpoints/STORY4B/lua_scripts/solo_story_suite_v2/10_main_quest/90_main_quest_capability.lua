-- MainQuest optional server capability and event subscriptions.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStory shared server must load before MainQuest capability")
end

local requiredModules = {
    "cqm_logging",
    "cqm_resolver",
    "cqm_packet_observer",
    "cqm_protocol",
    "cqm_lifecycle",
    "area_tasks",
    "virtual_tasks",
    "world_events",
    "epic_unlocks",
    "recruitment",
    "main_quest_sync",
}

for _, moduleName in ipairs(requiredModules) do
    local module = SMQ.Modules[moduleName]
    if not module or not module.loaded then
        error("MainQuest required module is not loaded: " .. moduleName)
    end
end

local POSITION_TICK_MS = 1000

local function scheduleCqmRefresh(player, reason, loginOnce, resetSession)
    if SMQ.CQM and SMQ.CQM.ScheduleVisibleRefresh then
        return SMQ.CQM.ScheduleVisibleRefresh(
            player, reason, loginOnce, resetSession
        )
    end
    return false, "cqm_unavailable"
end

local function hasAreaTasks()
    for _, task in pairs(SMQ.Catalog and SMQ.Catalog.tasks or {}) do
        if task.typeKey == "area" then
            return true
        end
    end
    return false
end

local function hasPositionWork()
    return hasAreaTasks()
        or next(SMQ.Catalog and SMQ.Catalog.virtualTasks or {}) ~= nil
end

local function positionTick()
    for _, player in ipairs(SMQ.RealPlayers()) do
        if SMQ.ReconcileAreaTaskPositions then
            SMQ.ReconcileAreaTaskPositions(player)
        end
        if SMQ.ReconcileVirtualTasks then
            SMQ.ReconcileVirtualTasks(player, "position")
        end
    end
end

local function startPositionTimer()
    if SMQ.Runtime.mainQuestPositionTimerRegistered then
        return true
    end
    if not hasPositionWork() then
        return false, "no_position_work"
    end
    CreateLuaEvent(positionTick, POSITION_TICK_MS, 0)
    SMQ.Runtime.mainQuestPositionTimerRegistered = true
    return true
end

local function registerRecruitmentHooks()
    if not next(SMQ.Catalog and SMQ.Catalog.recruitmentByBot or {}) then
        return false, "no_recruitment_entries"
    end
    SMQ.RegisterRecruitmentGossipHooks()
    return true
end

local function saveManualTracking(player, story)
    local session = SMQ.GetSession(player)
    if not session then
        return false
    end
    session.manualStoryId = story and story.storyId or nil
    local storyValue = story and tostring(story.storyId) or "NULL"
    CharDBExecute(string.format([[
        INSERT INTO mod_smq_character_settings
            (guid, manual_tracked_story_id, ui_revision)
        VALUES (%s, %s, 0)
        ON DUPLICATE KEY UPDATE
            manual_tracked_story_id = VALUES(manual_tracked_story_id)
    ]], tostring(player:GetGUIDLow()), storyValue))
    SMQ.SendTrackAck(
        player,
        story and story.storyKey or "",
        story ~= nil
    )
    return true
end

local function handleTrack(player, storyKey)
    local capability = SMQ.GetCapability("main_quest")
    if not capability or not capability.active then
        return false, "main_quest_unavailable"
    end
    if storyKey == "" then
        return saveManualTracking(player, nil)
    end
    local story = SMQ.Catalog and SMQ.Catalog.storyByKey[storyKey]
    if story and SMQ.StoryVisible(player, story) then
        return saveManualTracking(player, story)
    end
    local session = SMQ.GetSession(player)
    local current = session
        and session.manualStoryId
        and SMQ.Catalog.stories[session.manualStoryId]
        or nil
    SMQ.SendTrackAck(
        player,
        current and current.storyKey or "",
        current ~= nil
    )
    return false, "story_unavailable"
end

local function handleCqmHello(player, argument, message)
    local capability = SMQ.GetCapability("main_quest")
    if not capability or not capability.active then
        return false, "main_quest_unavailable"
    end
    local ok, result, reason = pcall(
        SMQ.CQM.HandleHello, player, message
    )
    if not ok or result ~= true then
        SMQ.CQM.Log("WARN", "capability_hello", {
            guid_low = player.GetGUIDLow and player:GetGUIDLow() or 0,
            reason = ok and reason or result,
            result = "rejected",
        })
        return false, tostring(ok and reason or result)
    end
    return true
end

local function setCqmCatalogRevision(revision)
    revision = tonumber(revision) or 0
    if SMQ.CQM.Runtime.started then
        SMQ.CQM.Runtime.catalogRevision = revision
        return true
    end
    return SMQ.CQM.ServerStart(revision)
end

local trackRegistered = SMQ.RegisterAddonCommand(
    "SMQ2", "TRACK", "main_quest", handleTrack
)
local cqmRegistered = SMQ.RegisterAddonCommand(
    "CQM1", "H", "main_quest", handleCqmHello
)
if not trackRegistered or not cqmRegistered then
    error("MainQuest addon command registration failed")
end

local function enableMainQuest()
    local revision = SMQ.GetCatalogRevision
        and SMQ.GetCatalogRevision()
        or 0
    setCqmCatalogRevision(revision)
    SMQ.CQM.RegisterPacketObservers()
    if SMQ.Catalog then
        SMQ.ReconcileWorldEventRuntime(os.time())
        SMQ.StartWorldEventScheduler()
        startPositionTimer()
        registerRecruitmentHooks()
    end
    return true
end

local events = {
    before_login_sync = function(player, session)
        SMQ.LoadManualTracking(player, session)
        SMQ.LoadVirtualProgress(player)
        SMQ.ReconcileVirtualTasks(player, "login", true)
    end,
    login = function(event, player)
        SMQ.DispatchAdapters("OnLogin", player, SMQ.Catalog)
        scheduleCqmRefresh(player, "login", true)
    end,
    logout = function(event, player)
        if SMQ.CQM and SMQ.CQM.ResetLifecycle then
            SMQ.CQM.ResetLifecycle(player, "logout")
        end
    end,
    quest_abandon = function(event, player)
        scheduleCqmRefresh(player, "quest_abandon")
    end,
    quest_complete = function(event, player)
        scheduleCqmRefresh(player, "quest_complete")
    end,
    quest_accept = function(event, player)
        scheduleCqmRefresh(player, "quest_accept")
    end,
    quest_reward = function(event, player)
        scheduleCqmRefresh(player, "quest_reward")
    end,
    kill_creature = function(event, player, entry)
        SMQ.OnVirtualKill(player, entry)
    end,
    loot_item = function(event, player, entry, count)
        SMQ.OnVirtualLoot(player, entry, count)
        scheduleCqmRefresh(player, "item_condition")
    end,
    location_changed = function(event, player)
        scheduleCqmRefresh(
            player, "location_change", false, true
        )
    end,
    level_changed = function(event, player)
        scheduleCqmRefresh(player, "level_change")
    end,
    client_hello = function(player)
        if SMQ.CQM and SMQ.CQM.NotifyAddonGate then
            SMQ.CQM.NotifyAddonGate(player)
        end
    end,
    catalog_reload = function()
        local revision = SMQ.GetCatalogRevision()
        setCqmCatalogRevision(revision)
        SMQ.ReconcileWorldEventRuntime(os.time())
        SMQ.StartWorldEventScheduler()
        startPositionTimer()
        registerRecruitmentHooks()
        for _, player in ipairs(SMQ.RealPlayers()) do
            SMQ.LoadVirtualProgress(player)
            SMQ.ReconcileVirtualTasks(
                player, "catalog_reload", true
            )
            SMQ.ReconcileAreaTasks(player, "catalog_reload")
            scheduleCqmRefresh(player, "catalog_reload")
        end
    end,
}

local registered, reason = SMQ.RegisterCapability("main_quest", {
    owner = "SoloMainQuest",
    version = 1,
    OnEnable = enableMainQuest,
    events = events,
})
if not registered then
    error("MainQuest capability registration failed: " .. tostring(reason))
end

SMQ.Modules.main_quest_capability = {
    loaded = true,
    positionTickMs = POSITION_TICK_MS,
}
