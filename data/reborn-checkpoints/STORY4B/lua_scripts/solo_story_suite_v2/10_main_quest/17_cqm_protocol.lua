-- CQM1 sidecar codec and phase-3 ALLOWLIST sender.
-- Frames are sent before the matching native questgiver packet; the native packet is never changed.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ or not SMQ.CQM or type(SMQ.CQM.Resolve) ~= "function" then
    error("CQM resolver must load before 17_cqm_protocol.lua")
end

local CQM = SMQ.CQM
local PREFIX = "CQM1"
local CHAT_MSG_WHISPER = 7
local MAX_FRAME_BYTES = 239
local MAX_BATCH_COUNT = 4096
local UINT32_MAX = 4294967295
local UINT32_MODULUS = 4294967296

CQM.ProtocolPrefix = PREFIX
CQM.MaxFrameBytes = MAX_FRAME_BYTES

local categoryIds = {
    normal = 0,
    important = 1,
    legendary = 2,
    campaign = 3,
    calling = 4,
    meta = 5,
    recurring = 6,
    questline = 7,
    bonusobjective = 8,
    threat = 9,
    worldquest = 10,
    challenge = 1,
    epic = 2,
    chapter = 3,
    recruitment = 4,
    route = 7,
    area = 8,
    worldevent = 10,
}

local function asUInt32(value, allowZero)
    local number = tonumber(value)
    local minimum = allowZero and 0 or 1
    if not number or number ~= math.floor(number) or number < minimum or number > UINT32_MAX then
        return nil
    end
    return number
end

local function opcodeText(opcode)
    opcode = tonumber(opcode)
    if opcode ~= 0x183 and opcode ~= 0x418 then
        return nil
    end
    return string.format("%03X", opcode)
end

function CQM.EncodeCategory(value)
    local number = tonumber(value)
    if not number and type(value) == "string" then
        local normalized = value:lower():gsub("[%s_%-]", "")
        number = categoryIds[normalized]
        if number == nil and #value == 1 then
            number = tonumber(value, 36)
        end
    end
    if not number or number ~= math.floor(number) or number < 0 or number > 10 then
        return nil, "invalid_category"
    end
    return number < 10 and tostring(number) or string.char(string.byte("A") + number - 10)
end

function CQM.DecodeCategory(character)
    if type(character) ~= "string" or #character ~= 1 then
        return nil, "invalid_category"
    end
    local number = tonumber(character, 36)
    if not number or number < 0 or number > 10 or character:upper() ~= CQM.EncodeCategory(number) then
        return nil, "invalid_category"
    end
    return number
end

function CQM.EncodeCategoryVector(values)
    if type(values) ~= "table" then
        return nil, "invalid_vector"
    end
    if #values > MAX_BATCH_COUNT then
        return nil, "count_too_large"
    end
    local result = {}
    for index, value in ipairs(values) do
        local character, reason = CQM.EncodeCategory(value)
        if not character then
            return nil, reason, index
        end
        result[index] = character
    end
    return table.concat(result)
end

local function validateCategoryChars(characters)
    if type(characters) ~= "string" or #characters > MAX_BATCH_COUNT then
        return false, #tostring(characters)
    end
    for index = 1, #characters do
        if not CQM.DecodeCategory(characters:sub(index, index)) then
            return false, index
        end
    end
    return true
end

function CQM.ProtocolChecksum(epoch, seq, opcode, count, categoryChars)
    local opText = opcodeText(opcode)
    epoch = asUInt32(epoch, false)
    seq = asUInt32(seq, false)
    count = asUInt32(count, true)
    if not epoch or not seq or not opText or not count or type(categoryChars) ~= "string" then
        return nil, "invalid_checksum_input"
    end
    local input = table.concat({ epoch, seq, opText, count, categoryChars }, "|")
    local hash = 5381
    for index = 1, #input do
        hash = (hash * 33 + input:byte(index)) % UINT32_MODULUS
    end
    return string.format("%08X", hash)
end

local function batchFrame(epoch, seq, opText, count, part, parts, chunk, checksum)
    return table.concat({ "B", epoch, seq, opText, count, part, parts, chunk, checksum }, "|")
end

function CQM.EncodeSidecarFrames(epoch, seq, opcode, categoryChars)
    epoch = asUInt32(epoch, false)
    seq = asUInt32(seq, false)
    local opText = opcodeText(opcode)
    local validChars = validateCategoryChars(categoryChars)
    if not epoch or not seq or not opText or not validChars then
        return nil, "invalid_frame_input"
    end
    local count = #categoryChars
    local checksum = CQM.ProtocolChecksum(epoch, seq, opcode, count, categoryChars)
    if opcode == 0x183 then
        if count ~= 1 then
            return nil, "single_count_mismatch"
        end
        local frame = table.concat({ "S", epoch, seq, opText, 1, categoryChars, checksum }, "|")
        if #frame > MAX_FRAME_BYTES then
            return nil, "frame_too_large"
        end
        return { frame }, {
            checksum = checksum, count = count, parts = 1, vectorBytes = count,
        }
    end

    local parts = 1
    local capacity = 0
    for _ = 1, 8 do
        local emptyFrame = batchFrame(epoch, seq, opText, count, parts, parts, "", checksum)
        capacity = MAX_FRAME_BYTES - #emptyFrame
        if capacity < 1 then
            return nil, "frame_header_too_large"
        end
        local required = math.max(1, math.ceil(count / capacity))
        if required == parts then
            break
        end
        parts = required
    end

    local frames = {}
    for part = 1, parts do
        local first = (part - 1) * capacity + 1
        local chunk = categoryChars:sub(first, first + capacity - 1)
        local frame = batchFrame(epoch, seq, opText, count, part, parts, chunk, checksum)
        if #frame > MAX_FRAME_BYTES then
            return nil, "frame_too_large"
        end
        frames[part] = frame
    end
    return frames, {
        checksum = checksum, count = count, parts = parts, vectorBytes = count,
    }
end

local function splitFields(frame)
    local fields = {}
    for value in (frame .. "|"):gmatch("(.-)|") do
        fields[#fields + 1] = value
    end
    return fields
end

function CQM.ParseSidecarFrame(frame)
    if type(frame) ~= "string" or #frame == 0 or #frame > MAX_FRAME_BYTES then
        return nil, "invalid_frame_length"
    end
    local fields = splitFields(frame)
    local kind = fields[1]
    local expectedFields = kind == "B" and 9 or (kind == "S" and 7 or 0)
    if expectedFields == 0 or #fields ~= expectedFields then
        return nil, "invalid_frame_shape"
    end
    local epoch = asUInt32(fields[2], false)
    local seq = asUInt32(fields[3], false)
    local opcode = tonumber(fields[4], 16)
    local count = asUInt32(fields[5], true)
    if not epoch or not seq or not opcodeText(opcode) or not count then
        return nil, "invalid_frame_field"
    end
    if kind == "S" then
        if opcode ~= 0x183 or count ~= 1 or not CQM.DecodeCategory(fields[6]) then
            return nil, "single_field_mismatch"
        end
        return {
            kind = kind, epoch = epoch, seq = seq, opcode = opcode, count = count,
            part = 1, parts = 1, chunk = fields[6], checksum = fields[7],
        }
    end
    local part = asUInt32(fields[6], false)
    local parts = asUInt32(fields[7], false)
    if opcode ~= 0x418 or not part or not parts or part > parts then
        return nil, "batch_field_mismatch"
    end
    local validChunk = validateCategoryChars(fields[8])
    if not validChunk then
        return nil, "invalid_category"
    end
    return {
        kind = kind, epoch = epoch, seq = seq, opcode = opcode, count = count,
        part = part, parts = parts, chunk = fields[8], checksum = fields[9],
    }
end

function CQM.DecodeSidecarFrames(frames)
    if type(frames) ~= "table" or #frames == 0 then
        return nil, "missing_part"
    end
    local parsed = {}
    local seenParts = {}
    for index, frame in ipairs(frames) do
        local item, reason = CQM.ParseSidecarFrame(frame)
        if not item then
            return nil, reason
        end
        if index > 1 then
            local first = parsed[1]
            if item.kind ~= first.kind or item.epoch ~= first.epoch or item.seq ~= first.seq
                or item.opcode ~= first.opcode or item.count ~= first.count
                or item.parts ~= first.parts or item.checksum ~= first.checksum then
                return nil, "frame_identity_mismatch"
            end
        end
        if seenParts[item.part] then
            return nil, "duplicate_part"
        end
        if item.part ~= index then
            return nil, "part_out_of_order"
        end
        seenParts[item.part] = true
        parsed[index] = item
    end
    local first = parsed[1]
    if #parsed ~= first.parts then
        return nil, "missing_part"
    end
    local chunks = {}
    for index, item in ipairs(parsed) do
        chunks[index] = item.chunk
    end
    local categoryChars = table.concat(chunks)
    if #categoryChars ~= first.count then
        return nil, "count_mismatch"
    end
    local checksum = CQM.ProtocolChecksum(
        first.epoch, first.seq, first.opcode, first.count, categoryChars)
    if checksum ~= first.checksum then
        return nil, "checksum_mismatch"
    end
    local categories = {}
    for index = 1, #categoryChars do
        categories[index] = CQM.DecodeCategory(categoryChars:sub(index, index))
    end
    return {
        epoch = first.epoch,
        seq = first.seq,
        opcode = first.opcode,
        count = first.count,
        categoryChars = categoryChars,
        categories = categories,
        checksum = checksum,
        parts = first.parts,
    }
end

local function playerGuidLow(player)
    if not player or type(player.GetGUIDLow) ~= "function" then
        return nil
    end
    local ok, value = pcall(player.GetGUIDLow, player)
    value = ok and tonumber(tostring(value)) or nil
    return asUInt32(value, false)
end

local protocolSession

local function capabilityState(guidLow)
    CQM.Runtime.capabilities = CQM.Runtime.capabilities or {}
    return CQM.Runtime.capabilities[guidLow]
end

function CQM.HasCapability(player)
    local guidLow = playerGuidLow(player)
    local state = guidLow and capabilityState(guidLow) or nil
    return state and state.accepted == true or false
end

function CQM.ClearCapability(player, reason)
    local guidLow = playerGuidLow(player)
    if not guidLow then return false end
    CQM.Runtime.capabilities = CQM.Runtime.capabilities or {}
    local existed = CQM.Runtime.capabilities[guidLow] ~= nil
    CQM.Runtime.capabilities[guidLow] = nil
    if type(CQM.Log) == "function" then
        CQM.Log("INFO", "capability_clear", {
            guid_low = guidLow,
            reason = reason or "lifecycle_reset",
            result = existed and "cleared" or "not_active",
        })
    end
    return existed
end

function CQM.NotifyAddonGate(player)
    if not CQM.HasCapability(player) or not player
        or type(player.SendAddonMessage) ~= "function" then
        return false, "capability_missing"
    end
    local guidLow = playerGuidLow(player)
    local session = guidLow and protocolSession(guidLow) or nil
    if not session then return false, "session_unavailable" end
    local ok, message = pcall(player.SendAddonMessage, player, "SMQ2",
        table.concat({"CQ", CQM.ProtocolVersion or 1, "ACTIVE", session.epoch}, "|"),
        CHAT_MSG_WHISPER, player)
    if type(CQM.Log) == "function" then
        CQM.Log(ok and "INFO" or "WARN", "addon_gate_notify", {
            epoch = session.epoch,
            guid_low = guidLow,
            result = ok and "sent" or "failed",
            reason = ok and "capability_active" or tostring(message),
        })
    end
    return ok, ok and "notified" or tostring(message)
end

function CQM.CanSendToPlayer(player)
    local guidLow = playerGuidLow(player)
    if not guidLow then return false, "guid_unavailable" end
    if CQM.IsAllowlistMode and CQM.IsAllowlistMode() then
        return CQM.IsGuidAllowed and CQM.IsGuidAllowed(guidLow) or false,
            CQM.IsGuidAllowed and CQM.IsGuidAllowed(guidLow)
                and "allowlist" or "guid_not_allowed"
    end
    if CQM.IsCapabilityMode and CQM.IsCapabilityMode() then
        local rolloutEligible, rolloutReason
        if CQM.IsCapabilityRolloutEligible then
            rolloutEligible, rolloutReason = CQM.IsCapabilityRolloutEligible(player)
        else
            rolloutEligible, rolloutReason = false, "rollout_unavailable"
        end
        if not rolloutEligible then return false, rolloutReason end
        return CQM.HasCapability(player), CQM.HasCapability(player)
            and rolloutReason or "capability_missing"
    end
    return false, "send_disabled"
end

local function nextEpoch()
    local current = CQM.Runtime.nextEpoch
    if not current then
        current = math.floor((tonumber(os.time()) or 1) % UINT32_MAX)
    end
    current = current % UINT32_MAX + 1
    CQM.Runtime.nextEpoch = current
    return current
end

protocolSession = function(guidLow)
    CQM.Runtime.protocolSessions = CQM.Runtime.protocolSessions or {}
    local session = CQM.Runtime.protocolSessions[guidLow]
    if not session then
        session = { epoch = nextEpoch(), seq = 0, ackSent = false }
        CQM.Runtime.protocolSessions[guidLow] = session
    end
    return session
end

function CQM.ResetProtocolSession(player, reason)
    local guidLow = playerGuidLow(player)
    if not guidLow then
        return false
    end
    CQM.Runtime.protocolSessions = CQM.Runtime.protocolSessions or {}
    local existed = CQM.Runtime.protocolSessions[guidLow] ~= nil
    CQM.Runtime.protocolSessions[guidLow] = nil
    if type(CQM.Log) == "function" then
        CQM.Log("INFO", "session_reset", {
            guid_low = guidLow,
            reason = reason or "lifecycle_reset",
            result = existed and "cleared" or "not_active",
        })
    end
    return existed
end

local function nextSequence(session)
    session.seq = session.seq % UINT32_MAX + 1
    return session.seq
end

local function trafficBucket()
    local minute = math.floor((tonumber(os.time()) or 0) / 60)
    local traffic = CQM.Runtime.traffic
    if not traffic then
        traffic = { minute = minute, frames = 0, bytes = 0, totalFrames = 0, totalBytes = 0 }
        CQM.Runtime.traffic = traffic
    elseif traffic.minute ~= minute then
        traffic.minute = minute
        traffic.frames = 0
        traffic.bytes = 0
    end
    return traffic
end

local function recordTraffic(frame)
    local traffic = trafficBucket()
    local bytes = #PREFIX + 1 + #frame
    traffic.frames = traffic.frames + 1
    traffic.bytes = traffic.bytes + bytes
    traffic.totalFrames = traffic.totalFrames + 1
    traffic.totalBytes = traffic.totalBytes + bytes
    return bytes, traffic
end

local function sendFrame(player, frame, fields)
    if not player or type(player.SendAddonMessage) ~= "function" then
        return false, "send_binding_unavailable"
    end
    local ok, errorMessage = pcall(
        player.SendAddonMessage, player, PREFIX, frame, CHAT_MSG_WHISPER, player)
    if not ok then
        return false, tostring(errorMessage)
    end
    local bytes, traffic = recordTraffic(frame)
    if type(CQM.Log) == "function" then
        fields = fields or {}
        fields.bytes = bytes
        fields.minute_bytes = traffic.bytes
        fields.minute_frames = traffic.frames
        CQM.Log("TRACE", "frame_send", fields)
    end
    return true, bytes
end

function CQM.HandleHello(player, message)
    if type(message) ~= "string" or #message == 0 or #message > MAX_FRAME_BYTES then
        return false, "invalid_hello_length"
    end
    local fields = splitFields(message)
    if #fields ~= 4 or fields[1] ~= "H" or fields[2] ~= tostring(CQM.ProtocolVersion or 1)
        or not fields[3]:match("^[%w%._%-]+$") or #fields[3] > 64
        or not fields[4]:match("^[%w_,%-]+$") or #fields[4] > 120 then
        return false, "invalid_hello_shape"
    end
    local supportsNative = false
    for capability in fields[4]:gmatch("[^,]+") do
        if capability == "NATIVE_MARKER_V1" then supportsNative = true end
    end
    if not supportsNative then return false, "required_capability_missing" end

    local guidLow = playerGuidLow(player)
    if not guidLow then return false, "guid_unavailable" end
    local rolloutEligible, rolloutReason = false, "send_disabled"
    if CQM.IsAllowlistMode and CQM.IsAllowlistMode() then
        rolloutEligible = CQM.IsGuidAllowed and CQM.IsGuidAllowed(guidLow) or false
        rolloutReason = rolloutEligible and "allowlist" or "guid_not_allowed"
    elseif CQM.IsCapabilityMode and CQM.IsCapabilityMode() then
        if CQM.IsCapabilityRolloutEligible then
            rolloutEligible, rolloutReason = CQM.IsCapabilityRolloutEligible(player)
        else
            rolloutEligible, rolloutReason = false, "rollout_unavailable"
        end
    end
    if not rolloutEligible then
        if type(CQM.Log) == "function" then
            CQM.Log("INFO", "capability_hello", {
                build = fields[3],
                capabilities = fields[4],
                guid_low = guidLow,
                reason = rolloutReason,
                result = "rollout_denied",
            })
        end
        return false, rolloutReason
    end
    CQM.Runtime.capabilities = CQM.Runtime.capabilities or {}
    CQM.Runtime.capabilities[guidLow] = {
        accepted = true,
        build = fields[3],
        capabilities = fields[4],
        acceptedAt = os.time(),
    }
    local smqSession = SMQ.GetSession and SMQ.GetSession(player) or nil
    if smqSession then
        smqSession.clientCapabilities = smqSession.clientCapabilities or {}
        smqSession.clientCapabilities.CQM1 = true
    end

    local session = protocolSession(guidLow)
    local ack = table.concat({
        "A", CQM.ProtocolVersion or 1, session.epoch,
        CQM.Runtime.catalogRevision or 0,
    }, "|")
    local sent, bytesOrReason = sendFrame(player, ack, {
        epoch = session.epoch, kind = "A", guid_low = guidLow,
    })
    if not sent then return false, "ack_send_failed:" .. tostring(bytesOrReason) end
    session.ackSent = true

    local notified = CQM.NotifyAddonGate(player)
    if not notified then return false, "addon_gate_notify_failed" end
    if type(CQM.Log) == "function" then
        CQM.Log("INFO", "capability_hello", {
            build = fields[3],
            capabilities = fields[4],
            epoch = session.epoch,
            guid_low = guidLow,
            rollout = rolloutReason,
            result = "acknowledged",
        })
    end
    if CQM.ScheduleVisibleRefresh then
        CQM.ScheduleVisibleRefresh(player, "capability_hello", true)
    end
    return true, "acknowledged"
end

local function decisionVector(parsed, summary)
    local values = {}
    for index = 1, parsed.count do
        local decision = summary.decisions and summary.decisions[index]
        values[index] = decision and decision.category or 0
    end
    return CQM.EncodeCategoryVector(values)
end

function CQM.SendSidecarForBatch(player, parsed, summary)
    local result = {
        send_enabled = false,
        reason = "send_disabled",
        frame_count = 0,
        frame_bytes = 0,
        vector_bytes = 0,
    }
    local eligible, eligibility = CQM.CanSendToPlayer(player)
    if not eligible then
        result.reason = eligibility
        return result
    end
    local guidLow = playerGuidLow(player)
    local categoryChars, vectorReason = decisionVector(parsed, summary)
    if not categoryChars then
        result.reason = vectorReason or "vector_encode_failed"
        return result
    end
    local session = protocolSession(guidLow)
    result.epoch = session.epoch
    if not session.ackSent then
        local ack = table.concat({
            "A", CQM.ProtocolVersion or 1, session.epoch,
            CQM.Runtime.catalogRevision or 0,
        }, "|")
        local sent, bytesOrReason = sendFrame(player, ack, {
            epoch = session.epoch, kind = "A", guid_low = guidLow,
        })
        if not sent then
            result.reason = "ack_send_failed"
            result.error = bytesOrReason
            return result
        end
        session.ackSent = true
        result.frame_count = result.frame_count + 1
        result.frame_bytes = result.frame_bytes + bytesOrReason
        if type(CQM.Log) == "function" then
            CQM.Log("INFO", "session_ready", {
                catalog_revision = CQM.Runtime.catalogRevision or 0,
                epoch = session.epoch,
                guid_low = guidLow,
                reason = eligibility .. "_first_visible_batch",
            })
        end
    end

    local seq = nextSequence(session)
    local frames, metadata = CQM.EncodeSidecarFrames(session.epoch, seq, parsed.opcode, categoryChars)
    if not frames then
        result.reason = metadata or "frame_encode_failed"
        return result
    end
    result.seq = seq
    result.vector_bytes = metadata.vectorBytes
    for part, frame in ipairs(frames) do
        local sent, bytesOrReason = sendFrame(player, frame, {
            checksum = metadata.checksum,
            count = parsed.count,
            epoch = session.epoch,
            opcode = string.format("0x%03X", parsed.opcode),
            part = part,
            parts = #frames,
            seq = seq,
        })
        if not sent then
            result.reason = "frame_send_failed"
            result.error = bytesOrReason
            return result
        end
        result.frame_count = result.frame_count + 1
        result.frame_bytes = result.frame_bytes + bytesOrReason
    end
    local traffic = trafficBucket()
    result.send_enabled = true
    result.reason = "sent_before_native"
    result.minute_frames = traffic.frames
    result.minute_bytes = traffic.bytes
    result.total_frames = traffic.totalFrames
    result.total_bytes = traffic.totalBytes
    return result
end

SMQ.Modules.cqm_protocol = {
    loaded = true,
}
