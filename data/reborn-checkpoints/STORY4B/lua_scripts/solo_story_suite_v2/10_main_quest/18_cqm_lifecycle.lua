-- Debounced visible quest-giver refresh and CQM session lifecycle.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ or not SMQ.CQM then
    error("CQM protocol must load before 18_cqm_lifecycle.lua")
end

local CQM = SMQ.CQM
CQM.Runtime.refreshStates = CQM.Runtime.refreshStates or {}

local function playerGuidLow(player)
    if not player or type(player.GetGUIDLow) ~= "function" then
        return nil
    end
    local ok, value = pcall(player.GetGUIDLow, player)
    value = ok and tonumber(tostring(value)) or nil
    if not value or value < 0 or value > 4294967295 or value ~= math.floor(value) then
        return nil
    end
    return value
end

local function canRefresh(player)
    local guidLow = playerGuidLow(player)
    if not guidLow then
        return false, "guid_unavailable"
    end
    if CQM.IsAllowlistMode and CQM.IsAllowlistMode() then
        if CQM.IsGuidAllowed and CQM.IsGuidAllowed(guidLow) then
            return true, "allowlist"
        end
        return false, "guid_not_allowed"
    end
    if CQM.IsCapabilityMode and CQM.IsCapabilityMode() then
        if CQM.HasCapability and CQM.HasCapability(player) then
            return true, "capability"
        end
        return false, "capability_missing"
    end
    return false, "send_disabled"
end

CQM.CanRefreshPlayer = canRefresh

local function refreshState(guidLow)
    local state = CQM.Runtime.refreshStates[guidLow]
    if not state then
        state = {
            scheduled = false,
            merged = 0,
            reasons = {},
            runCount = 0,
            loginQueued = false,
            loginCompleted = false,
            sessionResetQueued = false,
            rateSecond = nil,
            rateCount = 0,
        }
        CQM.Runtime.refreshStates[guidLow] = state
    end
    return state
end

local function sortedReasons(reasons)
    local values = {}
    for reason in pairs(reasons or {}) do
        values[#values + 1] = reason
    end
    table.sort(values)
    return table.concat(values, ",")
end

local function log(level, event, fields)
    if type(CQM.Log) == "function" then
        CQM.Log(level, event, fields)
    end
end

function CQM.ScheduleVisibleRefresh(player, reason, loginOnce, resetSession)
    local allowed, eligibility = canRefresh(player)
    local guidLow = playerGuidLow(player)
    if not allowed then
        log("DEBUG", "refresh_schedule", {
            guid_low = guidLow,
            reason = reason or "unspecified",
            result = "skipped",
            eligibility = eligibility,
        })
        return false, eligibility
    end
    if type(player.RegisterEvent) ~= "function"
        or type(player.RefreshCqmVisibleQuestGiverStatuses) ~= "function" then
        return false, "refresh_binding_unavailable"
    end

    local state = refreshState(guidLow)
    if resetSession and not state.sessionResetQueued then
        state.sessionResetQueued = true
        if CQM.ResetProtocolSession then
            CQM.ResetProtocolSession(player, reason or "location_change")
        end
    end
    if loginOnce and (state.loginQueued or state.loginCompleted) then
        return false, "login_refresh_already_scheduled"
    end
    reason = tostring(reason or "unspecified")
    state.reasons[reason] = true
    if state.scheduled then
        state.merged = state.merged + 1
        return true, "merged"
    end

    state.scheduled = true
    if loginOnce then state.loginQueued = true end
    local delay = tonumber(CQM.Config and CQM.Config.RefreshDebounceMs) or 100
    local ok, message = pcall(function()
        player:RegisterEvent(function(eventId, actualDelay, repeats, delayedPlayer)
            local current = CQM.Runtime.refreshStates[guidLow]
            if current ~= state then return end
            state.scheduled = false
            state.sessionResetQueued = false
            if not delayedPlayer then
                state.reasons = {}
                return
            end
            local second = tonumber(os.time()) or 0
            if state.rateSecond ~= second then
                state.rateSecond = second
                state.rateCount = 0
            end
            local limit = tonumber(CQM.Config and CQM.Config.RefreshRatePerSecond) or 5
            if state.rateCount >= limit then
                log("WARN", "rate_limited", {
                    guid_low = guidLow,
                    reason = sortedReasons(state.reasons),
                    result = "native_refresh_skipped",
                    requests = state.rateCount,
                })
                state.reasons = {}
                return
            end
            state.rateCount = state.rateCount + 1
            local reasons = sortedReasons(state.reasons)
            local merged = state.merged
            state.reasons = {}
            state.merged = 0
            local sent, sendResult = pcall(
                delayedPlayer.RefreshCqmVisibleQuestGiverStatuses, delayedPlayer)
            if sent and sendResult ~= false then
                state.runCount = state.runCount + 1
                if loginOnce then state.loginCompleted = true end
                log("INFO", "refresh_run", {
                    guid_low = guidLow,
                    reason = reasons,
                    result = "native_visible_set_requested",
                    debounce_merged = merged,
                    run_count = state.runCount,
                })
            else
                log("ERROR", "refresh_run", {
                    guid_low = guidLow,
                    reason = reasons,
                    result = "binding_failed",
                    error = tostring(sendResult),
                })
            end
        end, delay, 1)
    end)
    if not ok then
        state.scheduled = false
        state.loginQueued = false
        return false, tostring(message)
    end
    log("DEBUG", "refresh_schedule", {
        debounce_ms = delay,
        guid_low = guidLow,
        reason = reason,
        result = "scheduled",
    })
    return true, "scheduled"
end

function CQM.ResetLifecycle(player, reason)
    local guidLow = playerGuidLow(player)
    if guidLow then
        CQM.Runtime.refreshStates[guidLow] = nil
    end
    if CQM.ResetProtocolSession then
        CQM.ResetProtocolSession(player, reason or "logout")
    end
    if CQM.ClearCapability then
        CQM.ClearCapability(player, reason or "logout")
    end
    if SMQ.ResetClientCapabilities then
        SMQ.ResetClientCapabilities(player)
    end
end

SMQ.Modules.cqm_lifecycle = {
    loaded = true,
}
