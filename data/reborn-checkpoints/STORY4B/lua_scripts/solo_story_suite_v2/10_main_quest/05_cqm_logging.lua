-- CQM1 structured server logging and safe phase-1 configuration.
-- This module deliberately registers no packet or player events.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 05_cqm_logging.lua")
end

local defaults = {
    Enabled = false,
    Mode = "OFF",
    LogLevel = "INFO",
    RefreshDebounceMs = 100,
    RefreshRatePerSecond = 5,
    AllowGuidLow = {},
    CapabilityScope = "CHARACTER",
    CapabilityGuidLow = {},
    CapabilityAccountId = {},
}

local levels = {
    ERROR = 0,
    WARN = 1,
    INFO = 2,
    DEBUG = 3,
    TRACE = 4,
}

local CQM = {
    ProtocolVersion = 1,
    ConfigWarnings = {},
    Runtime = {
        started = false,
    },
}
SMQ.CQM = CQM

local function warning(reason)
    CQM.ConfigWarnings[#CQM.ConfigWarnings + 1] = reason
end

local function asInteger(value, minimum, maximum, fallback, reason)
    local number = tonumber(value)
    if not number or number ~= math.floor(number) or number < minimum or number > maximum then
        warning(reason)
        return fallback
    end
    return number
end

local function normalizeAllowlist(value)
    if type(value) ~= "table" then
        warning("invalid_allowlist")
        return {}
    end
    local result = {}
    for key, item in pairs(value) do
        local candidate = tonumber(item)
        if item == true then
            candidate = tonumber(key)
        end
        if candidate and candidate > 0 and candidate == math.floor(candidate) then
            result[candidate] = true
        else
            warning("invalid_allowlist_entry")
        end
    end
    return result
end

local source = rawget(_G, "CQM_NATIVE_MARKER_CONFIG")
if source == nil then
    source = {}
    warning("config_missing")
elseif type(source) ~= "table" then
    source = {}
    warning("config_not_table")
end

local config = {}
config.Enabled = source.Enabled == nil and defaults.Enabled or source.Enabled == true
if source.Enabled ~= nil and type(source.Enabled) ~= "boolean" then
    config.Enabled = defaults.Enabled
    warning("invalid_enabled")
end

config.Mode = tostring(source.Mode or defaults.Mode):upper()
if config.Mode ~= "OFF" and config.Mode ~= "OBSERVE" and config.Mode ~= "ALLOWLIST"
    and config.Mode ~= "CAPABILITY" then
    config.Mode = "OFF"
    warning("unsupported_mode")
end

config.LogLevel = tostring(source.LogLevel or defaults.LogLevel):upper()
if levels[config.LogLevel] == nil then
    config.LogLevel = defaults.LogLevel
    warning("invalid_loglevel")
end

config.RefreshDebounceMs = asInteger(
    source.RefreshDebounceMs or defaults.RefreshDebounceMs, 10, 5000,
    defaults.RefreshDebounceMs, "invalid_refresh_debounce")
config.RefreshRatePerSecond = asInteger(
    source.RefreshRatePerSecond or defaults.RefreshRatePerSecond, 1, 100,
    defaults.RefreshRatePerSecond, "invalid_refresh_rate")
config.AllowGuidLow = normalizeAllowlist(source.AllowGuidLow or defaults.AllowGuidLow)
config.CapabilityScope = tostring(source.CapabilityScope or defaults.CapabilityScope):upper()
if config.CapabilityScope ~= "CHARACTER" and config.CapabilityScope ~= "ACCOUNT"
    and config.CapabilityScope ~= "ALL_LOCAL" then
    config.CapabilityScope = defaults.CapabilityScope
    warning("invalid_capability_scope")
end
config.CapabilityGuidLow = normalizeAllowlist(
    source.CapabilityGuidLow or defaults.CapabilityGuidLow)
config.CapabilityAccountId = normalizeAllowlist(
    source.CapabilityAccountId or defaults.CapabilityAccountId)
CQM.Config = config

local function countKeys(value)
    local count = 0
    for _ in pairs(value or {}) do
        count = count + 1
    end
    return count
end

local function safeValue(value)
    if type(value) == "boolean" then
        return value and "1" or "0"
    end
    if type(value) == "number" then
        return tostring(value)
    end
    local text = tostring(value == nil and "none" or value)
    text = text:gsub("[%c%s]+", "_")
    text = text:gsub("[=\"]", "_")
    if #text > 160 then
        text = text:sub(1, 160)
    end
    return text == "" and "none" or text
end

local function timestamp()
    if CQM.TimestampOverride then
        return CQM.TimestampOverride()
    end
    local now = os.time()
    local localTime = os.date("*t", now)
    local utcTime = os.date("!*t", now)
    localTime.isdst = false
    utcTime.isdst = false
    local offsetSeconds = os.difftime(os.time(localTime), os.time(utcTime))
    local sign = offsetSeconds < 0 and "-" or "+"
    local absolute = math.abs(offsetSeconds)
    local hours = math.floor(absolute / 3600)
    local minutes = math.floor((absolute % 3600) / 60)
    return os.date("%Y-%m-%dT%H:%M:%S", now) ..
        string.format(".000%s%02d:%02d", sign, hours, minutes)
end

local function emit(normalizedLevel, line)
    if normalizedLevel == "ERROR" and type(PrintCqmError) == "function" then
        PrintCqmError(line)
    elseif (normalizedLevel == "DEBUG" or normalizedLevel == "TRACE") and
        type(PrintCqmDebug) == "function" then
        PrintCqmDebug(line)
    elseif type(PrintCqmInfo) == "function" then
        PrintCqmInfo(line)
    elseif normalizedLevel == "ERROR" and type(PrintError) == "function" then
        PrintError(line)
    elseif (normalizedLevel == "DEBUG" or normalizedLevel == "TRACE") and
        type(PrintDebug) == "function" then
        PrintDebug(line)
    elseif type(PrintInfo) == "function" then
        PrintInfo(line)
    else
        print(line)
    end
end

function CQM.Log(level, event, fields)
    local normalizedLevel = tostring(level or "INFO"):upper()
    local threshold = levels[config.LogLevel]
    local severity = levels[normalizedLevel]
    if severity == nil then
        normalizedLevel = "INFO"
        severity = levels.INFO
    end
    if severity > threshold then
        return false
    end
    local keys = {}
    for key in pairs(fields or {}) do
        keys[#keys + 1] = tostring(key)
    end
    table.sort(keys)
    local parts = {
        "[CQM] " .. timestamp(),
        "level=" .. normalizedLevel,
        "side=server",
        "event=" .. safeValue(event),
    }
    for _, key in ipairs(keys) do
        parts[#parts + 1] = safeValue(key) .. "=" .. safeValue(fields[key])
    end
    emit(normalizedLevel, table.concat(parts, " "))
    return true
end

function CQM.ServerStart(catalogRevision)
    if CQM.Runtime.started then
        return false
    end
    CQM.Runtime.started = true
    CQM.Runtime.catalogRevision = tonumber(catalogRevision) or 0
    for _, reason in ipairs(CQM.ConfigWarnings) do
        CQM.Log("WARN", "config_warning", {
            reason = reason,
            result = "default_applied",
        })
    end
    CQM.Log("INFO", "server_start", {
        allowlist_count = countKeys(config.AllowGuidLow),
        capability_account_count = countKeys(config.CapabilityAccountId),
        capability_guid_count = countKeys(config.CapabilityGuidLow),
        capability_scope = config.CapabilityScope,
        catalog_revision = CQM.Runtime.catalogRevision,
        enabled = config.Enabled,
        mode = config.Mode,
        protocol = CQM.ProtocolVersion,
        send_enabled = config.Enabled
            and (config.Mode == "ALLOWLIST" or config.Mode == "CAPABILITY"),
    })
    return true
end

function CQM.IsObserveMode()
    return config.Enabled and config.Mode == "OBSERVE"
end

function CQM.IsAllowlistMode()
    return config.Enabled and config.Mode == "ALLOWLIST"
end

function CQM.IsCapabilityMode()
    return config.Enabled and config.Mode == "CAPABILITY"
end

local function safePlayerId(player, methodName)
    if not player or type(player[methodName]) ~= "function" then return nil end
    local ok, value = pcall(player[methodName], player)
    value = ok and tonumber(tostring(value)) or nil
    if not value or value <= 0 or value ~= math.floor(value) then return nil end
    return value
end

function CQM.IsCapabilityRolloutEligible(player)
    if not CQM.IsCapabilityMode() then return false, "capability_mode_disabled" end
    if config.CapabilityScope == "ALL_LOCAL" then
        return true, "rollout_all_local"
    end
    if config.CapabilityScope == "ACCOUNT" then
        local accountId = safePlayerId(player, "GetAccountId")
        if not accountId then return false, "account_unavailable" end
        return config.CapabilityAccountId[accountId] == true,
            config.CapabilityAccountId[accountId] == true
                and "rollout_account" or "account_not_allowed"
    end
    local guidLow = safePlayerId(player, "GetGUIDLow")
    if not guidLow then return false, "guid_unavailable" end
    return config.CapabilityGuidLow[guidLow] == true,
        config.CapabilityGuidLow[guidLow] == true
            and "rollout_character" or "guid_not_allowed"
end

function CQM.ShouldObserveNativePackets()
    return config.Enabled and (config.Mode == "OBSERVE" or config.Mode == "ALLOWLIST"
        or config.Mode == "CAPABILITY")
end

function CQM.IsGuidAllowed(guidLow)
    guidLow = tonumber(guidLow)
    return CQM.IsAllowlistMode() and guidLow ~= nil and config.AllowGuidLow[guidLow] == true
end

SMQ.Modules.cqm_logging = {
    loaded = true,
}
