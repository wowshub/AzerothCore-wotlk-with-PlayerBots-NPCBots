-- SMQ2 scoped atomic batches and per-character session fingerprints.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 70_sync.lua")
end

local PREFIX = "SMQ2"
local CHAT_MSG_WHISPER = 7
local PROTOCOL_VERSION = 2
local MAX_FRAME_BYTES = 239
local RESYNC_INTERVAL_SECONDS = 30
local HASH_MODULUS = 2147483647
local UINT32_MAX = 4294967295
local BEGIN_FRAME = "BG|"
local END_FRAME = "EN|"

local SHARED_MESSAGE_FAMILIES = {
    HI = true,
    YS = true,
    YD = true,
    CH = true,
    CP = true,
    FN = true,
    AV = true,
    TK = true,
}

SMQ.Runtime.serverRecordFamilies =
    SMQ.Runtime.serverRecordFamilies or {}
for family in pairs(SHARED_MESSAGE_FAMILIES) do
    SMQ.Runtime.serverRecordFamilies[family] = {
        owner = "shared",
    }
end

function SMQ.RegisterServerRecordFamily(family, owner)
    if type(family) ~= "string" or not family:match("^[A-Z][A-Z0-9]*$")
        or type(owner) ~= "string" or owner == "" then
        return false, "invalid server record family"
    end
    if SMQ.Runtime.serverRecordFamilies[family] then
        return false, "server record family already registered"
    end
    SMQ.Runtime.serverRecordFamilies[family] = {owner = owner}
    return true
end

function SMQ.ServerRecordFamilyOwner(family)
    local descriptor = SMQ.Runtime.serverRecordFamilies[family]
    return descriptor and descriptor.owner or nil
end

function SMQ.EscapeField(value)
    local escaped = tostring(value or "")
    escaped = escaped:gsub("%%", "%%25")
    escaped = escaped:gsub("|", "%%7C")
    escaped = escaped:gsub("\r", "%%0D")
    escaped = escaped:gsub("\n", "%%0A")
    return escaped
end

local function utf8CharacterLength(firstByte)
    if firstByte < 128 then
        return 1
    elseif firstByte < 224 then
        return 2
    elseif firstByte < 240 then
        return 3
    end
    return 4
end

function SMQ.SplitUtf8Chunks(value, byteLimit)
    value = tostring(value or "")
    byteLimit = tonumber(byteLimit) or 0
    if byteLimit <= 0 then
        return {}
    end
    local chunks = {}
    local current = {}
    local currentBytes = 0
    local index = 1
    while index <= #value do
        local characterBytes = utf8CharacterLength(string.byte(value, index))
        if index + characterBytes - 1 > #value then
            characterBytes = 1
        end
        local character = value:sub(index, index + characterBytes - 1)
        if currentBytes > 0 and currentBytes + characterBytes > byteLimit then
            chunks[#chunks + 1] = table.concat(current)
            current = {}
            currentBytes = 0
        end
        current[#current + 1] = character
        currentBytes = currentBytes + characterBytes
        index = index + characterBytes
    end
    if #current > 0 or #chunks == 0 then
        chunks[#chunks + 1] = table.concat(current)
    end
    return chunks
end

local function splitForEscapedBudget(value, byteLimit)
    value = tostring(value or "")
    local chunks = {}
    local current = {}
    local currentBytes = 0
    local index = 1
    while index <= #value do
        local characterBytes = utf8CharacterLength(string.byte(value, index))
        if index + characterBytes - 1 > #value then
            characterBytes = 1
        end
        local character = value:sub(index, index + characterBytes - 1)
        local escapedBytes = #SMQ.EscapeField(character)
        if currentBytes > 0 and currentBytes + escapedBytes > byteLimit then
            chunks[#chunks + 1] = table.concat(current)
            current = {}
            currentBytes = 0
        end
        current[#current + 1] = character
        currentBytes = currentBytes + escapedBytes
        index = index + characterBytes
    end
    if #current > 0 or #chunks == 0 then
        chunks[#chunks + 1] = table.concat(current)
    end
    return chunks
end

local function encodedFields(fields)
    local encoded = {}
    for index, value in ipairs(fields or {}) do
        encoded[index] = SMQ.EscapeField(value)
    end
    return encoded
end

local function recordContent(record)
    local parts = {record.family}
    local fields = encodedFields(record.fields)
    for _, value in ipairs(fields) do
        parts[#parts + 1] = value
    end
    return table.concat(parts, "|")
end

local function recordFrame(record, sessionId, batchId, sequence)
    local parts = {record.family, sessionId, batchId, sequence}
    local fields = encodedFields(record.fields)
    for _, value in ipairs(fields) do
        parts[#parts + 1] = value
    end
    return table.concat(parts, "|")
end

function SMQ.CanonicalChecksum(values)
    local hash = 0
    local canonical = table.concat(values or {}, "\n")
    for index = 1, #canonical do
        hash = (hash * 131 + string.byte(canonical, index)) % HASH_MODULUS
    end
    return string.format("%08x", hash)
end

local function recordsFingerprint(records)
    local canonical = {}
    for _, record in ipairs(records or {}) do
        canonical[#canonical + 1] = recordContent(record)
    end
    return SMQ.CanonicalChecksum(canonical)
end

local function recordIdentity(record)
    local fields = record.fields or {}
    local identityFields = {record.family, fields[1] or ""}
    if record.family == "CH" then
        identityFields[#identityFields + 1] = fields[2] or ""
        identityFields[#identityFields + 1] = fields[3] or ""
        identityFields[#identityFields + 1] = fields[4] or ""
    elseif record.family == "CP" then
        identityFields[#identityFields + 1] = fields[2] or ""
    elseif record.family == "FN" then
        identityFields[#identityFields + 1] = fields[2] or ""
    else
        local extensionFields = SMQ.GetRecordIdentityFields(record)
        if extensionFields then
            identityFields = {record.family}
            for _, value in ipairs(extensionFields) do
                identityFields[#identityFields + 1] = value
            end
        end
    end
    local encoded = {}
    for index, value in ipairs(identityFields) do
        encoded[index] = SMQ.EscapeField(value)
    end
    return table.concat(encoded, "|")
end

local function appendChapterProgressRecords(records, story, summary)
    for _, chapterSummary in ipairs(summary.chapters or {}) do
        local fields = {
            story.storyKey,
            chapterSummary.chapterNo,
            chapterSummary.state,
            chapterSummary.completed,
            chapterSummary.total,
            chapterSummary.currentQuestId,
        }
        if story.formalSource or story.formalDataPresent then
            fields[#fields + 1] = chapterSummary.required
            fields[#fields + 1] = chapterSummary.operator
            fields[#fields + 1] = chapterSummary.amount
            fields[#fields + 1] = chapterSummary.total
        end
        records[#records + 1] = {
            family = "CP",
            fields = fields,
        }
    end
end

local function clientSupports(player, capability)
    local session = SMQ.GetSession and SMQ.GetSession(player) or nil
    return session and session.clientCapabilities
        and session.clientCapabilities[capability] == true
end

SMQ.ClientSupports = clientSupports

function SMQ.ResetClientCapabilities(player)
    local session = SMQ.GetSession and SMQ.GetSession(player) or nil
    if not session then return false end
    session.clientCapabilities = {}
    return true
end

local function appendFormalNodeRecords(records, player, story)
    if not (story.formalSource or story.formalDataPresent)
        or not clientSupports(player, "FORMAL_TREE_V1") then
        return
    end
    local visible = {}
    local teamBit = SMQ.TeamBit(player)
    for _, node in pairs(story.completionNodes or {}) do
        if node.chapterNo and SMQ.MaskAllows(node.teamMask, teamBit) then
            visible[#visible + 1] = node
        end
    end
    table.sort(visible, function(left, right)
        if (left.chapterNo or 0) ~= (right.chapterNo or 0) then
            return (left.chapterNo or 0) < (right.chapterNo or 0)
        end
        if (left.nodeDepth or 0) ~= (right.nodeDepth or 0) then
            return (left.nodeDepth or 0) < (right.nodeDepth or 0)
        end
        return tostring(left.nodeKey) < tostring(right.nodeKey)
    end)
    for _, node in ipairs(visible) do
        local result = SMQ.EvaluateFormalNode(player, story, node.nodeKey)
        if result and result.visible then
            records[#records + 1] = {
                family = "FN",
                fields = {
                    story.storyKey,
                    node.nodeKey,
                    node.chapterNo,
                    node.parentNodeKey or "",
                    node.nodeKind,
                    node.completionOperator,
                    node.completionAmount,
                    node.teamMask,
                    result.completed,
                    result.required,
                    result.total,
                    result.complete and 1 or 0,
                    node.questId or 0,
                },
            }
        end
    end
end

local function copyRecordMap(source)
    local target = {}
    for key, record in pairs(source or {}) do
        target[key] = record
    end
    return target
end

local function mergeScopeRecords(current, mode, records)
    local merged = mode == "REPLACE" and {} or copyRecordMap(current)
    for _, record in ipairs(records or {}) do
        merged[recordIdentity(record)] = record
    end
    return merged
end

local function recordMapFingerprint(recordMap)
    local keys = {}
    for key in pairs(recordMap or {}) do
        keys[#keys + 1] = key
    end
    table.sort(keys)
    local canonical = {}
    for _, key in ipairs(keys) do
        canonical[#canonical + 1] = recordContent(recordMap[key])
    end
    return SMQ.CanonicalChecksum(canonical)
end

local function validRecord(record)
    return type(record) == "table"
        and SMQ.Runtime.serverRecordFamilies[record.family] ~= nil
        and type(record.fields) == "table"
end

function SMQ.BuildBatch(sessionId, batchId, scope, mode, revision, records)
    if mode ~= "REPLACE" and mode ~= "DELTA" then
        return false, {"unsupported batch mode: " .. tostring(mode)}
    end
    local recordFrames = {}
    for sequence, record in ipairs(records or {}) do
        if not validRecord(record) then
            return false, {"invalid SMQ2 record at sequence " .. sequence}
        end
        local frame = recordFrame(record, sessionId, batchId, sequence)
        if #frame > MAX_FRAME_BYTES then
            return false, {"SMQ2 record exceeds 239 bytes at sequence " .. sequence}
        end
        recordFrames[#recordFrames + 1] = frame
    end
    local checksum = SMQ.CanonicalChecksum(recordFrames)
    local begin = BEGIN_FRAME .. table.concat({
        sessionId,
        batchId,
        SMQ.EscapeField(scope),
        mode,
        revision,
        #recordFrames,
        checksum,
    }, "|")
    local finish = END_FRAME .. table.concat({sessionId, batchId, checksum}, "|")
    if #begin > MAX_FRAME_BYTES or #finish > MAX_FRAME_BYTES then
        return false, {"SMQ2 envelope exceeds 239 bytes"}
    end
    local frames = {begin}
    for _, frame in ipairs(recordFrames) do
        frames[#frames + 1] = frame
    end
    frames[#frames + 1] = finish
    return true, frames, checksum
end

local function nextSessionId()
    -- The client validates SMQ2 envelope identifiers as uint32 values.
    -- Epoch seconds preserve ordering, while the remembered value keeps
    -- sessions unique when more than one is created in the same second.
    local sessionId = math.floor(tonumber(os.time()) or 0)
    if sessionId < 1 or sessionId > UINT32_MAX then
        error("SMQ2 session clock is outside the uint32 range")
    end
    local previous = tonumber(SMQ.Runtime.lastProtocolSessionId) or 0
    if sessionId <= previous then
        sessionId = previous + 1
    end
    if sessionId > UINT32_MAX then
        error("SMQ2 session identifier exhausted the uint32 range")
    end
    SMQ.Runtime.lastProtocolSessionId = sessionId
    return sessionId
end

function SMQ.NewSession(player)
    local guid = player:GetGUIDLow()
    local session = {
        id = nextSessionId(),
        guid = guid,
        nextBatchId = 1,
        scopeFingerprints = {},
        scopeRevisions = {},
        scopeRecords = {},
        taskStates = {},
        locationStories = {},
        visibleSummaryFingerprint = nil,
        lastResyncAt = {},
        lastSendAt = 0,
        manualStoryId = nil,
        clientCapabilities = {},
    }
    SMQ.Sessions[guid] = session
    return session
end

function SMQ.GetSession(player)
    return SMQ.Sessions[player:GetGUIDLow()]
end

function SMQ.AllowResync(player, scope, now)
    local session = SMQ.GetSession(player)
    if not session then
        return false
    end
    now = tonumber(now) or os.time()
    local previous = session.lastResyncAt[scope]
    if previous and now - previous < RESYNC_INTERVAL_SECONDS then
        return false
    end
    session.lastResyncAt[scope] = now
    return true
end

local function emitFrames(player, frames)
    if not SMQ.ShouldSendSMQ2(player) then
        return
    end
    for _, message in ipairs(frames) do
        player:SendAddonMessage(PREFIX, message, CHAT_MSG_WHISPER, player)
    end
end

function SMQ.SendScope(player, scope, mode, revision, records, force)
    local session = SMQ.GetSession(player)
    if not session then
        return false, "session missing"
    end
    local finalRecords = mergeScopeRecords(session.scopeRecords[scope], mode, records)
    local fingerprint = recordMapFingerprint(finalRecords)
    if not force and session.scopeFingerprints[scope] == fingerprint then
        return true, 0
    end

    local batchId = session.nextBatchId
    session.nextBatchId = batchId + 1
    local ok, framesOrErrors = SMQ.BuildBatch(session.id, batchId, scope, mode, revision, records)
    if not ok then
        if SMQ.Diagnostics and SMQ.Diagnostics.RecordError then
            for _, message in ipairs(framesOrErrors) do
                SMQ.Diagnostics.RecordError("sync", message)
            end
        end
        return false, framesOrErrors
    end

    local frames = framesOrErrors
    session.scopeFingerprints[scope] = fingerprint
    session.scopeRevisions[scope] = revision
    session.scopeRecords[scope] = finalRecords
    session.lastSendAt = os.time()
    emitFrames(player, frames)
    return true, #frames
end

local function orderedStories(catalog, player)
    local result = {}
    for _, story in pairs(catalog.stories or {}) do
        if SMQ.StoryDiscoverable(player, story) then
            result[#result + 1] = story
        end
    end
    table.sort(result, function(left, right)
        if left.sortOrder ~= right.sortOrder then
            return left.sortOrder < right.sortOrder
        end
        return left.storyKey < right.storyKey
    end)
    return result
end

local function catalogRevision()
    return SMQ.Catalog and SMQ.Catalog.meta and SMQ.Catalog.meta.catalogVersion or 0
end

SMQ.GetCatalogRevision = catalogRevision

local function handshakeRecords()
    local meta = SMQ.Catalog.meta or {}
    return {{
        family = "HI",
        fields = {PROTOCOL_VERSION, meta.catalogVersion or 0, meta.catalogChecksum or ""},
    }}
end

function SMQ.BuildStorySummaryRecord(player, story)
    local summary = SMQ.StorySummary(player, story)
    return {
        family = "YS",
        fields = {story.storyKey, summary.state, summary.completed, summary.total, story.contentVersion},
    }
end

local function storySummaryRecords(player)
    local records = {}
    for _, story in ipairs(orderedStories(SMQ.Catalog, player)) do
        records[#records + 1] = SMQ.BuildStorySummaryRecord(player, story)
    end
    return records
end

local function appendTextRecords(records, story)
    local textItems = {}
    for _, item in pairs(SMQ.Catalog.texts or {}) do
        if item.storyId == story.storyId then
            textItems[#textItems + 1] = item
        end
    end
    table.sort(textItems, function(left, right)
        if left.sortOrder ~= right.sortOrder then
            return left.sortOrder < right.sortOrder
        end
        return left.storyTextId < right.storyTextId
    end)
    for _, item in ipairs(textItems) do
        local chunks = splitForEscapedBudget(item.bodyText, 110)
        for chunkIndex, chunk in ipairs(chunks) do
            records[#records + 1] = {
                family = "CH",
                fields = {
                    story.storyKey,
                    item.textKey,
                    item.locale,
                    chunkIndex,
                    #chunks,
                    chunk,
                },
            }
        end
    end
end

local function appendTaskRecords(records, player, story)
    for _, task in ipairs(story.tasks or {}) do
        local state = SMQ.QuestState(player, task)
        local trackerVisible = (
            SMQ.AreaTaskTrackerVisible
            and SMQ.AreaTaskTrackerVisible(player, task)
        ) or (
            SMQ.WorldEventTrackerVisible
            and SMQ.WorldEventTrackerVisible(player, task)
        )
        local worldEvent = SMQ.Catalog.eventByTask
            and SMQ.Catalog.eventByTask[task.taskId]
        records[#records + 1] = {
            family = "TK",
            fields = {
                task.taskId,
                task.questId,
                task.typeKey,
                task.variantKey,
                state,
                task.displayOrder,
                trackerVisible and 1 or 0,
                worldEvent and worldEvent.eventKey or "",
                task.questTitle,
            },
        }
    end
end

local function storyDetailRecords(player, story)
    local summary = SMQ.StorySummary(player, story)
    local records = {
        {
            family = "YD",
            fields = {story.storyKey, summary.state, summary.completed, summary.total, story.contentVersion},
        },
        {
            family = "AV",
            fields = {story.storyKey, 1},
        },
    }
    appendChapterProgressRecords(records, story, summary)
    appendFormalNodeRecords(records, player, story)
    appendTaskRecords(records, player, story)
    appendTextRecords(records, story)
    SMQ.AppendStoryCapabilityRecords(records, player, story, summary)
    return records
end

function SMQ.SendStoryScope(player, story, force)
    if not story or not SMQ.StoryDiscoverable(player, story) then
        return true, 0
    end
    return SMQ.SendScope(
        player,
        "story:" .. story.storyKey,
        "REPLACE",
        catalogRevision(),
        storyDetailRecords(player, story),
        force
    )
end

function SMQ.SendStorySummaryDelta(player, story)
    if not story or not SMQ.StoryDiscoverable(player, story) then
        return true, 0
    end
    return SMQ.SendScope(
        player,
        "stories",
        "DELTA",
        catalogRevision(),
        {SMQ.BuildStorySummaryRecord(player, story)},
        false
    )
end

function SMQ.ReconcileStories(player, stories)
    local seen = {}
    for _, story in ipairs(stories or {}) do
        if story and not seen[story.storyId] then
            seen[story.storyId] = true
            SMQ.SendStorySummaryDelta(player, story)
            SMQ.SendStoryScope(player, story, false)
        end
    end
end

function SMQ.BuildProvidedScopeRecords(player, scope)
    local provider = SMQ.GetScopeProvider(scope)
    if not provider or not SMQ.ScopeProviderActive(provider) then
        return nil, "scope provider unavailable"
    end
    local ok, records = pcall(provider.records, player, SMQ.Catalog)
    if not ok then
        return nil, tostring(records)
    end
    if type(records) ~= "table" then
        return nil, "scope provider returned invalid records"
    end
    return records, provider
end

function SMQ.SendProvidedScope(player, scope, force, mode)
    local records, provider = SMQ.BuildProvidedScopeRecords(player, scope)
    if not records then
        return false, provider
    end
    return SMQ.SendScope(
        player,
        scope,
        mode or provider.mode or "REPLACE",
        catalogRevision(),
        records,
        force == true
    )
end

function SMQ.ResyncScope(player, scope)
    scope = tostring(scope or "")
    if not SMQ.ShouldSendSMQ2(player) or not SMQ.Catalog or not SMQ.GetSession(player) then
        return false, "SMQ2 unavailable"
    end

    if scope == "cap:FORMAL_TREE_V1" then
        local session = SMQ.GetSession(player)
        session.clientCapabilities = session.clientCapabilities or {}
        session.clientCapabilities.FORMAL_TREE_V1 = true
        local sent = 0
        for scopeKey in pairs(session.scopeRecords or {}) do
            local storyKey = string.match(scopeKey, "^story:([%w_%-]+)$")
            local story = storyKey and SMQ.Catalog.storyByKey[storyKey] or nil
            if story and SMQ.StoryDiscoverable(player, story) then
                local ok, count = SMQ.SendStoryScope(player, story, true)
                if ok then sent = sent + (tonumber(count) or 0) end
            end
        end
        return true, sent
    end

    local revision = catalogRevision()
    local sender
    if scope == "handshake" then
        sender = function()
            return SMQ.SendScope(player, scope, "REPLACE", revision, handshakeRecords(), true)
        end
    elseif scope == "stories" then
        sender = function()
            return SMQ.SendScope(player, scope, "REPLACE", revision, storySummaryRecords(player), true)
        end
    elseif SMQ.ScopeProviderActive(SMQ.GetScopeProvider(scope)) then
        sender = function()
            return SMQ.SendProvidedScope(player, scope, true)
        end
    else
        local storyKey = string.match(scope, "^story:([%w_%-]+)$")
        local story = storyKey and SMQ.Catalog.storyByKey[storyKey] or nil
        if story and SMQ.StoryDiscoverable(player, story) then
            sender = function()
                return SMQ.SendStoryScope(player, story, true)
            end
        end
    end

    if not sender then
        return false, "unsupported scope"
    end
    if not SMQ.AllowResync(player, scope, os.time()) then
        return false, "rate limited"
    end
    return sender()
end

local function addStoryScope(target, seen, story)
    if story and not seen[story.storyId] then
        seen[story.storyId] = true
        target[#target + 1] = story
    end
end

function SMQ.BuildLoginScopes(player, session)
    local scopes = {}
    local seen = {}
    for _, story in ipairs(SMQ.StoriesForArea(player:GetMapId(), player:GetZoneId(), player:GetAreaId())) do
        if SMQ.StoryDiscoverable(player, story) then
            addStoryScope(scopes, seen, story)
        end
    end
    for _, task in pairs(SMQ.Catalog.tasks or {}) do
        local state = SMQ.QuestState(player, task)
        if state == SMQ.TaskState.ACTIVE or state == SMQ.TaskState.COMPLETE then
            addStoryScope(scopes, seen, SMQ.Catalog.stories[task.storyId])
        end
    end
    if session.manualStoryId then
        local manual = SMQ.Catalog.stories[session.manualStoryId]
        if manual and SMQ.StoryVisible(player, manual) then
            addStoryScope(scopes, seen, manual)
        end
    end
    table.sort(scopes, function(left, right)
        if left.sortOrder ~= right.sortOrder then
            return left.sortOrder < right.sortOrder
        end
        return left.storyKey < right.storyKey
    end)
    return scopes
end

local function sendLoginProviderPhase(player, force, phase)
    local providerScopes = {}
    for scope, provider in pairs(SMQ.Runtime.scopeProviders or {}) do
        local providerPhase = provider.phase or "after_stories"
        if provider.login and providerPhase == phase
            and SMQ.ScopeProviderActive(provider) then
            providerScopes[#providerScopes + 1] = {
                scope = scope,
                order = tonumber(provider.order) or 1000,
            }
        end
    end
    table.sort(providerScopes, function(left, right)
        if left.order ~= right.order then
            return left.order < right.order
        end
        return left.scope < right.scope
    end)
    for _, descriptor in ipairs(providerScopes) do
        SMQ.SendProvidedScope(player, descriptor.scope, force)
    end
end

local function sendProjection(player, force)
    local session = SMQ.GetSession(player)
    if not session or not SMQ.Catalog then
        return false
    end
    local revision = catalogRevision()
    SMQ.SendScope(player, "handshake", "REPLACE", revision, handshakeRecords(), force)
    sendLoginProviderPhase(player, force, "before_stories")
    local summaries = storySummaryRecords(player)
    session.visibleSummaryFingerprint = recordsFingerprint(summaries)
    SMQ.SendScope(player, "stories", "REPLACE", revision, summaries, force)
    sendLoginProviderPhase(player, force, "after_stories")
    for _, story in ipairs(SMQ.BuildLoginScopes(player, session)) do
        SMQ.SendStoryScope(player, story, force)
    end
    for taskId, task in pairs(SMQ.Catalog.tasks or {}) do
        session.taskStates[taskId] = SMQ.QuestState(player, task)
    end
    return true
end

function SMQ.AuditSession(player)
    local session = SMQ.GetSession(player)
    if not session or not SMQ.Catalog then
        return false
    end
    local changedStories = {}
    local storySeen = {}
    for taskId, task in pairs(SMQ.Catalog.tasks or {}) do
        local previous = session.taskStates[taskId]
        local current = SMQ.QuestState(player, task)
        session.taskStates[taskId] = current
        if previous and previous ~= current and not storySeen[task.storyId] then
            local story = SMQ.Catalog.stories[task.storyId]
            if story then
                storySeen[task.storyId] = true
                changedStories[#changedStories + 1] = story
            end
        end
    end
    local summaries = storySummaryRecords(player)
    session.visibleSummaryFingerprint = recordsFingerprint(summaries)
    local ok, result = SMQ.SendScope(player, "stories", "REPLACE", catalogRevision(), summaries, false)
    if #changedStories > 0 then
        SMQ.ReconcileStories(player, changedStories)
    end
    return ok, result
end

function SMQ.ReconcileSession(player)
    return sendProjection(player, false)
end

local function delayedReconcile(eventId, delay, repeats, player)
    if player then
        SMQ.ReconcileSession(player)
    end
end

function SMQ.SyncOnLogin(player, source)
    local session = SMQ.GetSession(player) or SMQ.NewSession(player)
    source = tostring(source or "login")
    local initialProjection = session.projectionInitialized ~= true
    local force = initialProjection
    if source == "hello" then
        if session.loginHelloPending then
            session.loginHelloPending = false
        else
            force = true -- A later HELLO is a real client /reload and must rebuild state.
        end
    end
    if initialProjection then
        SMQ.ResetClientCapabilities(player)
        SMQ.DispatchCapabilities(
            "before_login_sync", player, session, source
        )
    end
    sendProjection(player, force)
    session.projectionInitialized = true
    if source == "login" then session.loginHelloPending = true end
    if not session.loginReconcileScheduled then
        session.loginReconcileScheduled = true
        player:RegisterEvent(delayedReconcile, 3000, 1)
    end
    return force
end

SMQ.Modules.sync = {
    loaded = true,
    prefix = PREFIX,
    protocolVersion = PROTOCOL_VERSION,
}
