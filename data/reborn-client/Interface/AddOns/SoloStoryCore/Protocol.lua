local Core = _G.SoloStoryCore

local Protocol = {
    currentSession = 0,
    staging = {},
    committed = {},
    lastScopeRequestAt = {},
    recordFamilies = {},
    commands = {},
}
Core.Protocol = Protocol

local HASH_MODULUS = 2147483647
local BATCH_TIMEOUT_SECONDS = 10
local RESYNC_INTERVAL_SECONDS = 30

local function now()
    return GetTime and GetTime() or 0
end

local function escapeField(value)
    local escaped = tostring(value or "")
    escaped = escaped:gsub("%%", "%%25")
    escaped = escaped:gsub("|", "%%7C")
    escaped = escaped:gsub("\r", "%%0D")
    escaped = escaped:gsub("\n", "%%0A")
    return escaped
end

local function unescapeField(value)
    local decoded = tostring(value or "")
    decoded = decoded:gsub("%%0A", "\n")
    decoded = decoded:gsub("%%0D", "\r")
    decoded = decoded:gsub("%%7C", "|")
    decoded = decoded:gsub("%%25", "%%")
    return decoded
end

local function split(message)
    local source = tostring(message or "")
    local result = {}
    local start = 1
    while true do
        local first, last = string.find(source, "|", start, true)
        if not first then
            result[#result + 1] = string.sub(source, start)
            break
        end
        result[#result + 1] = string.sub(source, start, first - 1)
        start = last + 1
    end
    return result
end

local function unsignedInteger(value, allowZero)
    if type(value) ~= "string" or not value:match("^%d+$") then
        return nil
    end
    local parsed = tonumber(value)
    if not parsed or parsed ~= math.floor(parsed) or parsed > 4294967295 then
        return nil
    end
    if not allowZero and parsed == 0 then
        return nil
    end
    return parsed
end

local function validStoryKey(value)
    return type(value) == "string"
        and value:match("^[%w_%-]+$") ~= nil
end

local function storyScope(stage, storyKey)
    return stage and stage.scope == "story:" .. tostring(storyKey or "")
end

local STORY_STATES = {
    HIDDEN = true,
    LOCKED = true,
    AVAILABLE = true,
    ACTIVE = true,
    COMPLETE = true,
    COMPLETED = true,
    REWARDED = true,
}

local function validProgressValues(state, completed, total)
    local normalized = string.upper(tostring(state or ""))
    local completedValue = unsignedInteger(completed, true)
    local totalValue = unsignedInteger(total, true)
    return STORY_STATES[normalized] == true
        and completedValue ~= nil
        and totalValue ~= nil
        and completedValue <= totalValue
end

local function validHandshake(fields)
    return #fields == 3
        and unsignedInteger(fields[1], false) ~= nil
        and unsignedInteger(fields[2], false) ~= nil
        and type(fields[3]) == "string"
        and fields[3] ~= ""
        and #fields[3] <= 128
end

local function validStorySummary(fields, stage, expectedScope)
    if #fields ~= 5 or not validStoryKey(fields[1])
        or not validProgressValues(fields[2], fields[3], fields[4])
        or tostring(fields[5] or "") == "" then
        return false
    end
    if expectedScope == "stories" then
        return stage.scope == "stories"
    end
    return storyScope(stage, fields[1])
end

local function validTextChunk(fields, stage)
    local chunk = unsignedInteger(fields[4], false)
    local total = unsignedInteger(fields[5], false)
    return #fields == 6
        and validStoryKey(fields[1])
        and fields[2] ~= ""
        and fields[3] ~= ""
        and chunk ~= nil
        and total ~= nil
        and chunk <= total
        and storyScope(stage, fields[1])
end

local function validAvailability(fields, stage)
    local available = unsignedInteger(fields[2], true)
    return #fields == 2
        and validStoryKey(fields[1])
        and available ~= nil
        and available <= 1
        and storyScope(stage, fields[1])
end

local function validChapterProgress(fields, stage)
    if (#fields ~= 6 and #fields ~= 10)
        or not validStoryKey(fields[1])
        or not storyScope(stage, fields[1])
        or not unsignedInteger(fields[2], false)
        or not validProgressValues(fields[3], fields[4], fields[5])
        or not unsignedInteger(fields[6], true) then
        return false
    end
    if #fields == 10 then
        local required = unsignedInteger(fields[7], true)
        local operator = string.upper(fields[8] or "")
        local amount = unsignedInteger(fields[9], true)
        local visibleTotal = unsignedInteger(fields[10], true)
        if required == nil or amount == nil or visibleTotal == nil
            or not ({ALL = true, ANY = true})[operator]
            or required > visibleTotal then
            return false
        end
        if operator == "ANY" and (amount == 0 or amount > visibleTotal) then
            return false
        end
    end
    return true
end

local function validFormalNode(fields, stage)
    if #fields ~= 13 then
        return false
    end
    local storyKey = fields[1]
    local nodeKey = fields[2]
    local parentKey = fields[4]
    local kind = string.upper(fields[5] or "")
    local operator = string.upper(fields[6] or "")
    if not validStoryKey(storyKey)
        or not nodeKey:match("^[%w_%.:%-]+$")
        or not storyScope(stage, storyKey)
        or not unsignedInteger(fields[3], false)
        or (parentKey ~= "" and not parentKey:match("^[%w_%.:%-]+$"))
        or not ({ROOT = true, GROUP = true, BRANCH = true, LEAF = true})[kind]
        or not ({ALL = true, ANY = true})[operator] then
        return false
    end
    local amount = unsignedInteger(fields[7], true)
    local teamMask = unsignedInteger(fields[8], true)
    local completed = unsignedInteger(fields[9], true)
    local required = unsignedInteger(fields[10], true)
    local total = unsignedInteger(fields[11], true)
    local complete = unsignedInteger(fields[12], true)
    local questId = unsignedInteger(fields[13], true)
    if amount == nil or teamMask == nil or teamMask > 3
        or completed == nil or required == nil or total == nil
        or complete == nil or complete > 1 or questId == nil
        or completed > total or required > total then
        return false
    end
    if operator == "ANY" and (amount == 0 or amount > total) then
        return false
    end
    if kind == "LEAF" then
        return questId > 0 and parentKey ~= ""
    end
    return questId == 0
end

local function validTask(fields, stage)
    if #fields ~= 9
        or not tostring(stage.scope or ""):match("^story:.+")
        or not unsignedInteger(fields[1], false)
        or not unsignedInteger(fields[2], true)
        or fields[3] == ""
        or not STORY_STATES[string.upper(fields[5] or "")]
        or not unsignedInteger(fields[6], true) then
        return false
    end
    local trackerVisible = unsignedInteger(fields[7], true)
    return trackerVisible ~= nil and trackerVisible <= 1
end

local function familyIdentity(extraFields)
    return function(record)
        local parts = {record.family}
        local fields = record.fields or {}
        for _, index in ipairs(extraFields) do
            parts[#parts + 1] = tostring(fields[index] or "")
        end
        return table.concat(parts, "|")
    end
end

local function validFamilyName(family)
    return type(family) == "string"
        and family:match("^[A-Z][A-Z0-9]$") ~= nil
        and family ~= "BG"
        and family ~= "EN"
end

function Protocol:RegisterRecordFamily(family, descriptor)
    descriptor = descriptor or {}
    if not validFamilyName(family) or type(descriptor) ~= "table" then
        return false, "invalid_record_family"
    end
    local owner = tostring(descriptor.owner or "")
    if owner == "" then
        return false, "missing_owner"
    end
    local previous = self.recordFamilies[family]
    if previous and previous.owner ~= owner then
        return false, "owner_conflict"
    end
    if descriptor.direct == true and type(descriptor.handle) ~= "function" then
        return false, "missing_direct_handler"
    end
    local entry = {
        family = family,
        owner = owner,
        direct = descriptor.direct == true,
        validate = descriptor.validate,
        identity = descriptor.identity,
        reduce = descriptor.reduce,
        onCommit = descriptor.onCommit,
        handle = descriptor.handle,
    }
    self.recordFamilies[family] = entry
    return true
end

function Protocol:GetRecordFamily(family)
    return self.recordFamilies[family]
end

function Protocol:RegisterCommand(kind, descriptor)
    descriptor = descriptor or {}
    if type(kind) ~= "string"
        or kind == ""
        or not kind:match("^[A-Z][A-Z0-9_]*$")
        or type(descriptor) ~= "table" then
        return false, "invalid_command"
    end
    local owner = tostring(descriptor.owner or "")
    if owner == "" then
        return false, "missing_owner"
    end
    local previous = self.commands[kind]
    if previous and previous.owner ~= owner then
        return false, "owner_conflict"
    end
    self.commands[kind] = {
        owner = owner,
        validate = descriptor.validate,
    }
    return true
end

function Protocol:SendCommand(kind, ...)
    local descriptor = self.commands[kind]
    if not descriptor then
        return false, "unregistered_command"
    end
    local arguments = {...}
    if type(descriptor.validate) == "function" then
        local ok, accepted = pcall(descriptor.validate, arguments)
        if not ok or accepted == false then
            return false, "invalid_command_arguments"
        end
    end
    local playerName = UnitName and UnitName("player")
    if not SendAddonMessage or not playerName then
        return false, "transport_unavailable"
    end
    local fields = {kind}
    for index = 1, #arguments do
        fields[#fields + 1] = escapeField(arguments[index])
    end
    SendAddonMessage(
        Core.prefix, table.concat(fields, "|"), "WHISPER", playerName
    )
    return true
end

function Protocol:CanonicalChecksum(frames)
    local hash = 0
    local canonical = table.concat(frames or {}, "\n")
    for index = 1, #canonical do
        hash = (hash * 131 + string.byte(canonical, index)) % HASH_MODULUS
    end
    return string.format("%08x", hash)
end

local function batchKey(session, batch)
    return tostring(session) .. ":" .. tostring(batch)
end

function Protocol:RequestScope(scope)
    if type(scope) ~= "string" or scope == "" or #scope > 160 then
        return false, "invalid_scope"
    end
    local current = now()
    local previous = self.lastScopeRequestAt[scope]
    if previous and current - previous < RESYNC_INTERVAL_SECONDS then
        return false, "throttled"
    end
    self.lastScopeRequestAt[scope] = current
    return self:SendCommand("RESYNC", scope)
end

function Protocol:RequestResync(scope)
    return self:RequestScope(scope)
end

function Protocol:SubscribeCapability(name, callback, owner)
    return Core.Capabilities:Subscribe(name, callback, owner)
end

function Protocol:AdvertiseCapabilities()
    Core.Capabilities:Register("FORMAL_TREE_V1", {
        owner = "SoloStoryCore",
        version = "1",
        state = "supported",
    })
    return self:RequestScope("cap:FORMAL_TREE_V1")
end

function Protocol:Reject(stage, message)
    if stage then
        self.staging[batchKey(stage.session, stage.batch)] = nil
        if stage.scope then
            self:RequestScope(stage.scope)
        end
    end
    Core.StateStore:SetBatchError(message)
    return false
end

function Protocol:Begin(fields)
    if #fields ~= 8 then
        return false
    end
    local session = unsignedInteger(fields[2], false)
    local batch = unsignedInteger(fields[3], false)
    local scope = unescapeField(fields[4])
    local mode = fields[5]
    local revision = unsignedInteger(fields[6], true)
    local expectedCount = unsignedInteger(fields[7], true)
    local checksum = string.lower(fields[8] or "")
    if not session or not batch or scope == ""
        or #scope > 160
        or (mode ~= "REPLACE" and mode ~= "DELTA")
        or revision == nil
        or expectedCount == nil
        or not checksum:match("^[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]$") then
        return false
    end
    if session < self.currentSession then
        return false
    end
    if session > self.currentSession then
        self.currentSession = session
        self.staging = {}
        self.committed = {}
    end
    local key = batchKey(session, batch)
    if self.committed[key] then
        return true
    end
    self.staging[key] = {
        session = session,
        batch = batch,
        scope = scope,
        mode = mode,
        revision = revision,
        expectedCount = expectedCount,
        expectedChecksum = checksum,
        records = {},
        rawFrames = {},
        startedAt = now(),
        invalid = false,
    }
    return true
end

function Protocol:StageRecord(message, fields)
    local family = fields[1]
    local session = unsignedInteger(fields[2], false)
    local batch = unsignedInteger(fields[3], false)
    local sequence = unsignedInteger(fields[4], false)
    if not session or not batch or not sequence
        or session < self.currentSession then
        return false
    end
    local stage = self.staging[batchKey(session, batch)]
    if not stage or sequence > stage.expectedCount then
        return false
    end
    if stage.rawFrames[sequence]
        and stage.rawFrames[sequence] ~= message then
        stage.invalid = true
        return false
    end

    local descriptor = self.recordFamilies[family]
    if not descriptor or descriptor.direct then
        stage.rawFrames[sequence] = message
        stage.records[sequence] = {
            ignored = true,
            family = family,
        }
        Core.Diagnostics:Record("warning", "unknown_record_family", {
            family = tostring(family or ""),
        })
        return true
    end

    local decoded = {}
    for index = 5, #fields do
        decoded[#decoded + 1] = unescapeField(fields[index])
    end
    if type(descriptor.validate) == "function" then
        local ok, accepted = pcall(descriptor.validate, decoded, stage)
        if not ok or accepted ~= true then
            stage.invalid = true
            Core.Diagnostics:Record("warning", "invalid_record", {
                family = family,
            })
            return false
        end
    end
    stage.rawFrames[sequence] = message
    stage.records[sequence] = {
        family = family,
        fields = decoded,
    }
    return true
end

function Protocol:Finish(fields)
    if #fields ~= 4 then
        return false
    end
    local session = unsignedInteger(fields[2], false)
    local batch = unsignedInteger(fields[3], false)
    local checksum = string.lower(fields[4] or "")
    if not session or not batch then
        return false
    end
    local key = batchKey(session, batch)
    if self.committed[key] then
        return true
    end
    local stage = self.staging[key]
    if not stage or stage.invalid or checksum ~= stage.expectedChecksum then
        return self:Reject(stage, "invalid EN or staged batch")
    end

    local ordered = {}
    local rawOrdered = {}
    for sequence = 1, stage.expectedCount do
        if not stage.records[sequence] or not stage.rawFrames[sequence] then
            return self:Reject(
                stage, "missing record " .. tostring(sequence)
            )
        end
        ordered[#ordered + 1] = stage.records[sequence]
        rawOrdered[#rawOrdered + 1] = stage.rawFrames[sequence]
    end
    if self:CanonicalChecksum(rawOrdered) ~= stage.expectedChecksum then
        return self:Reject(stage, "record checksum mismatch")
    end

    local committedRecords = {}
    for _, record in ipairs(ordered) do
        if not record.ignored then
            committedRecords[#committedRecords + 1] = record
        end
    end
    local committed, reason = Core.StateStore:CommitBatch(
        stage.scope,
        stage.mode,
        stage.revision,
        committedRecords,
        session,
        batch
    )
    if not committed then
        return self:Reject(
            stage, "state store rejected batch: " .. tostring(reason or "")
        )
    end

    self.committed[key] = true
    self.staging[key] = nil
    for _, record in ipairs(committedRecords) do
        local descriptor = self.recordFamilies[record.family]
        if descriptor and type(descriptor.onCommit) == "function" then
            local ok, message = pcall(
                descriptor.onCommit, record, stage.scope
            )
            if not ok then
                Core.Diagnostics:Record("error", "record_commit_listener_failed", {
                    family = record.family,
                    owner = descriptor.owner,
                    message = tostring(message),
                })
            end
        end
        Core.EventBus:Publish(
            "protocol:record:" .. record.family, record, stage.scope
        )
    end
    Core.EventBus:Publish(
        "protocol:committed", stage.scope, stage.mode, stage.revision
    )
    return true
end

function Protocol:OnMessage(message)
    local fields = split(message)
    local family = fields[1]
    if family == "BG" then
        return self:Begin(fields)
    elseif family == "EN" then
        return self:Finish(fields)
    end
    local descriptor = self.recordFamilies[family]
    if descriptor and descriptor.direct then
        local decoded = {}
        for index = 2, #fields do
            decoded[#decoded + 1] = unescapeField(fields[index])
        end
        if type(descriptor.validate) == "function" then
            local valid, accepted = pcall(descriptor.validate, decoded)
            if not valid or accepted ~= true then
                return false
            end
        end
        local ok, result = pcall(descriptor.handle, decoded, message)
        if not ok then
            Core.Diagnostics:Record("error", "direct_record_handler_failed", {
                family = family,
                owner = descriptor.owner,
                message = tostring(result),
            })
            return false
        end
        return result ~= false
    end
    return self:StageRecord(message, fields)
end

function Protocol:OnUpdate()
    local current = now()
    local expired = {}
    for key, stage in pairs(self.staging) do
        if current - stage.startedAt >= BATCH_TIMEOUT_SECONDS then
            expired[#expired + 1] = key
        end
    end
    for _, key in ipairs(expired) do
        local stage = self.staging[key]
        self:Reject(stage, "batch timeout")
    end
end

Protocol:RegisterCommand("HELLO", {
    owner = "SoloStoryCore",
    validate = function(arguments)
        return #arguments == 0
    end,
})
Protocol:RegisterCommand("RESYNC", {
    owner = "SoloStoryCore",
    validate = function(arguments)
        return #arguments == 1
            and type(arguments[1]) == "string"
            and arguments[1] ~= ""
    end,
})

Protocol:RegisterRecordFamily("HI", {
    owner = "SoloStoryCore",
    validate = validHandshake,
    identity = familyIdentity({}),
})
Protocol:RegisterRecordFamily("YS", {
    owner = "SoloStoryCore",
    validate = function(fields, stage)
        return validStorySummary(fields, stage, "stories")
    end,
    identity = familyIdentity({1}),
})
Protocol:RegisterRecordFamily("YD", {
    owner = "SoloStoryCore",
    validate = function(fields, stage)
        return validStorySummary(fields, stage, "story")
    end,
    identity = familyIdentity({1}),
})
Protocol:RegisterRecordFamily("CH", {
    owner = "SoloStoryCore",
    validate = validTextChunk,
    identity = familyIdentity({1, 2, 3, 4}),
})
Protocol:RegisterRecordFamily("AV", {
    owner = "SoloStoryCore",
    validate = validAvailability,
    identity = familyIdentity({1}),
})
Protocol:RegisterRecordFamily("CP", {
    owner = "SoloStoryCore",
    validate = validChapterProgress,
    identity = familyIdentity({1, 2}),
})
Protocol:RegisterRecordFamily("FN", {
    owner = "SoloStoryCore",
    validate = validFormalNode,
    identity = familyIdentity({1, 2}),
})
Protocol:RegisterRecordFamily("TK", {
    owner = "SoloStoryCore",
    validate = validTask,
    identity = familyIdentity({1}),
})
