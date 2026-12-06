local MainQuest = _G.SoloMainQuest
local API = MainQuest.CoreAPI

local Protocol = {
    prefix = "SMQ2",
    nativeMarkerCapability = {
        active = false,
        epoch = 0,
        version = 0,
    },
}
MainQuest.Protocol = Protocol

setmetatable(Protocol, {
    __index = function(_, key)
        if key == "currentSession" then
            return API.Protocol.currentSession
        end
        return nil
    end,
})

local STATES = {
    HIDDEN = true,
    LOCKED = true,
    AVAILABLE = true,
    ACTIVE = true,
    COMPLETE = true,
    COMPLETED = true,
    REWARDED = true,
}

local function unsignedInteger(value, allowZero)
    if type(value) ~= "string" or not value:match("^%d+$") then
        return nil
    end
    local parsed = tonumber(value)
    if not parsed or parsed ~= math.floor(parsed)
        or parsed > 4294967295 then
        return nil
    end
    if not allowZero and parsed == 0 then
        return nil
    end
    return parsed
end

local function numberValue(value)
    local parsed = tonumber(value)
    if not parsed or parsed ~= parsed
        or parsed == math.huge or parsed == -math.huge then
        return nil
    end
    return parsed
end

local function validStoryKey(value)
    return type(value) == "string"
        and value:match("^[%w_%-]+$") ~= nil
end

local function validTypeKey(value)
    return type(value) == "string"
        and value:match("^[%w_%-]+$") ~= nil
end

local function storyScope(stage, storyKey)
    return stage and stage.scope == "story:" .. tostring(storyKey or "")
end

local function identity(fieldIndexes)
    return function(record)
        local fields = record.fields or {}
        local parts = {record.family}
        for _, index in ipairs(fieldIndexes or {}) do
            parts[#parts + 1] = tostring(fields[index] or "")
        end
        return table.concat(parts, "|")
    end
end

local function validTaskType(fields, stage)
    if #fields ~= 8 or not stage or stage.scope ~= "types"
        or not validTypeKey(fields[1])
        or unsignedInteger(fields[2], true) == nil
        or unsignedInteger(fields[3], true) == nil then
        return false
    end
    for index = 4, 7 do
        if type(fields[index]) ~= "string" or fields[index] == "" then
            return false
        end
    end
    local enabled = unsignedInteger(fields[8], true)
    return enabled ~= nil and enabled <= 1
end

local function validEvent(fields, stage)
    if #fields ~= 6 or not stage or stage.scope ~= "events"
        or fields[1] == "" then
        return false
    end
    local scheduledEnd = fields[4] == ""
        or unsignedInteger(fields[4], true) ~= nil
    local state = string.upper(fields[2] or "")
    local characterState = string.upper(fields[6] or "")
    if not ({OPEN = true, CLOSED = true})[state]
        or not scheduledEnd or not STATES[characterState] then
        return false
    end
    fields[2] = state
    fields[5] = string.upper(fields[5] or "")
    fields[6] = characterState
    return true
end

local function validMarker(fields, stage)
    return #fields == 13
        and unsignedInteger(fields[1], false) ~= nil
        and unsignedInteger(fields[3], true) ~= nil
        and validStoryKey(fields[4])
        and storyScope(stage, fields[4])
        and validTypeKey(fields[5])
        and STATES[string.upper(fields[6] or "")] == true
        and unsignedInteger(fields[7], true) ~= nil
        and unsignedInteger(fields[8], true) ~= nil
        and unsignedInteger(fields[9], true) ~= nil
        and unsignedInteger(fields[10], true) ~= nil
        and unsignedInteger(fields[11], true) ~= nil
end

local function validMapPoint(fields, stage)
    if #fields ~= 16
        or unsignedInteger(fields[1], false) == nil
        or unsignedInteger(fields[2], false) == nil
        or unsignedInteger(fields[3], true) == nil
        or not validStoryKey(fields[4])
        or not storyScope(stage, fields[4])
        or not validTypeKey(fields[5])
        or unsignedInteger(fields[6], true) == nil
        or unsignedInteger(fields[7], true) == nil
        or unsignedInteger(fields[8], true) == nil
        or numberValue(fields[9]) == nil
        or numberValue(fields[10]) == nil
        or numberValue(fields[11]) == nil
        or not STATES[string.upper(fields[13] or "")]
        or not ({WORLD_MAP = true, ZONE_MAP = true, INSTANCE_MAP = true})[
            string.upper(fields[14] or "")
        ] then
        return false
    end
    fields[13] = string.upper(fields[13])
    fields[14] = string.upper(fields[14])
    return true
end

local function validVirtualTask(fields, stage)
    if #fields ~= 16 or not stage or stage.scope ~= "virtual_tasks"
        or unsignedInteger(fields[1], false) == nil
        or not validTypeKey(fields[2])
        or not STATES[string.upper(fields[5] or "")]
        or unsignedInteger(fields[6], true) == nil
        or unsignedInteger(fields[7], true) == nil
        or unsignedInteger(fields[8], false) == nil then
        return false
    end
    if tonumber(fields[6]) > 1 then
        return false
    end
    for index = 9, 12 do
        if unsignedInteger(fields[index], true) == nil then
            return false
        end
    end
    return unsignedInteger(fields[16], true) ~= nil
end

local function validVirtualPoint(fields, stage)
    return type(fields) == "table"
        and #fields >= 3
        and #fields <= 32
        and stage
        and stage.scope == "virtual_tasks"
        and unsignedInteger(fields[1], false) ~= nil
end

local function validTracking(fields, stage)
    if #fields ~= 2 or not stage or stage.scope ~= "tracking" then
        return false
    end
    if fields[2] == "TRACKED" then
        return validStoryKey(fields[1])
    end
    return fields[2] == "CLEARED" and fields[1] == ""
end

local function validTrackArguments(arguments)
    return #arguments == 1
        and type(arguments[1]) == "string"
        and (arguments[1] == "" or validStoryKey(arguments[1]))
end

local function registerFamily(name, descriptor)
    local ok, reason = API.Protocol:RegisterRecordFamily(name, descriptor)
    if not ok then
        API.Diagnostics:Record("error", "main_quest_family_registration_failed", {
            family = name,
            reason = tostring(reason or "unknown"),
        })
    end
    return ok
end

function Protocol:SetNativeMarkerCapability(active, epoch, version)
    local normalizedActive = active == true
    local normalizedEpoch = tonumber(epoch) or 0
    local normalizedVersion = tonumber(version) or 0
    local changed = self.nativeMarkerCapability.active ~= normalizedActive
        or self.nativeMarkerCapability.epoch ~= normalizedEpoch
        or self.nativeMarkerCapability.version ~= normalizedVersion
    self.nativeMarkerCapability.active = normalizedActive
    self.nativeMarkerCapability.epoch = normalizedEpoch
    self.nativeMarkerCapability.version = normalizedVersion
    API.Capabilities:Register("CQM1_NATIVE_MARKER", {
        owner = "SoloMainQuest",
        version = tostring(normalizedVersion > 0
            and normalizedVersion or 1),
        state = normalizedActive and "active" or "unavailable",
        metadata = {epoch = normalizedEpoch},
    })
    if changed then
        MainQuest.Dispatch(
            "CQM_NATIVE_MARKER_CAPABILITY",
            normalizedActive,
            normalizedEpoch,
            normalizedVersion
        )
    end
    return true
end

function Protocol:IsNativeMarkerCapabilityActive()
    return self.nativeMarkerCapability.active == true
end

function Protocol:GetCurrentSession()
    return tonumber(API.Protocol.currentSession) or 0
end

function Protocol:SendCommand(kind, ...)
    return API.Protocol:SendCommand(kind, ...)
end

function Protocol:RequestResync(scope)
    return API.Protocol:RequestResync(scope)
end

function Protocol:RequestScope(scope)
    return API.Protocol:RequestScope(scope)
end

function Protocol:AdvertiseCapabilities()
    return API.Protocol:AdvertiseCapabilities()
end

function Protocol:CanonicalChecksum(frames)
    return API.Protocol:CanonicalChecksum(frames)
end

function Protocol:OnMessage(message)
    return API.Protocol:OnMessage(message)
end

function Protocol:Initialize()
    local state = self.nativeMarkerCapability
    self:SetNativeMarkerCapability(
        state.active, state.epoch, state.version
    )
    return true
end

local commandOk, commandReason = API.Protocol:RegisterCommand("TRACK", {
    owner = "SoloMainQuest",
    validate = validTrackArguments,
})
if not commandOk then
    API.Diagnostics:Record("error", "main_quest_command_registration_failed", {
        command = "TRACK",
        reason = tostring(commandReason or "unknown"),
    })
end

registerFamily("TY", {
    owner = "SoloMainQuest",
    validate = validTaskType,
    identity = identity({1}),
    onCommit = function(record)
        if MainQuest.TaskTypes then
            MainQuest.TaskTypes:ApplyServerType(record.fields)
        end
    end,
})
registerFamily("EV", {
    owner = "SoloMainQuest",
    validate = validEvent,
    identity = identity({1}),
})
registerFamily("MK", {
    owner = "SoloMainQuest",
    validate = validMarker,
    identity = identity({1, 2, 3}),
})
registerFamily("MP", {
    owner = "SoloMainQuest",
    validate = validMapPoint,
    identity = identity({1}),
})
registerFamily("VT", {
    owner = "SoloMainQuest",
    validate = validVirtualTask,
    identity = identity({1}),
})
registerFamily("VP", {
    owner = "SoloMainQuest",
    validate = validVirtualPoint,
    identity = identity({1, 2, 3}),
})
registerFamily("TR", {
    owner = "SoloMainQuest",
    validate = validTracking,
    identity = identity({}),
    reduce = function(transaction, record)
        local fields = record.fields or {}
        transaction.character.manualTrackedStory =
            fields[2] == "TRACKED" and fields[1] or nil
        transaction.character.pendingTrackedStory = nil
        return true
    end,
})
registerFamily("CQ", {
    owner = "SoloMainQuest",
    direct = true,
    validate = function(fields)
        return #fields == 3
            and unsignedInteger(fields[1], false) == 1
            and fields[2] == "ACTIVE"
            and unsignedInteger(fields[3], false) ~= nil
    end,
    handle = function(fields)
        return Protocol:SetNativeMarkerCapability(
            true, tonumber(fields[3]), tonumber(fields[1])
        )
    end,
})

Protocol:SetNativeMarkerCapability(false, 0, 1)
MainQuest.RegisterModule("Protocol", Protocol)
