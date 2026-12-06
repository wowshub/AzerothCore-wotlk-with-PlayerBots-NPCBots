-- Read-only observer for native questgiver status packets (3.3.5a build 12340).

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ or not SMQ.CQM or type(SMQ.CQM.Resolve) ~= "function" then
    error("CQM resolver must load before 16_cqm_packet_observer.lua")
end

local CQM = SMQ.CQM
local PACKET_EVENT_ON_SEND = 7
local SMSG_QUESTGIVER_STATUS = 0x183
local SMSG_QUESTGIVER_STATUS_MULTIPLE = 0x418
local SINGLE_BYTES = 9
local MULTIPLE_HEADER_BYTES = 4
local RECORD_BYTES = 9
local MAX_BATCH_COUNT = 4096

CQM.NativeOpcodes = {
    Single = SMSG_QUESTGIVER_STATUS,
    Multiple = SMSG_QUESTGIVER_STATUS_MULTIPLE,
}

local function parseFailure(reason, position, expected, actual)
    return nil, {
        reason = reason,
        position = position or 0,
        expected = expected or 0,
        actual = actual or 0,
    }
end

-- On the Win64 server WorldPacket::size() is size_t. mod-ALE exposes 64-bit
-- integers as numeric userdata, whose tostring value is the decimal number.
local function packetNumber(value)
    if type(value) == "number" then
        return value
    end
    return tonumber(tostring(value))
end

local function readRecord(packet, position)
    local okGuid, guid = pcall(function()
        return packet:ReadGUID()
    end)
    if not okGuid or guid == nil then
        return parseFailure("guid_read_failed", position)
    end
    local okStatus, status = pcall(function()
        return packet:ReadUByte()
    end)
    status = packetNumber(status)
    if not okStatus or not status then
        return parseFailure("status_read_failed", position + 8)
    end
    if status < 0 or status > 10 or status ~= math.floor(status) then
        return parseFailure("invalid_native_status", position + 8, 10, status)
    end
    return {
        guid = guid,
        guidText = tostring(guid),
        status = status,
    }
end

function CQM.ParseQuestStatusPacket(packet, opcode)
    if not packet or type(packet.GetSize) ~= "function" then
        return parseFailure("invalid_packet", 0)
    end
    local okSize, size = pcall(function()
        return packet:GetSize()
    end)
    size = packetNumber(size)
    if not okSize or not size or size < 0 or size ~= math.floor(size) then
        return parseFailure("size_read_failed", 0)
    end

    if opcode == SMSG_QUESTGIVER_STATUS then
        if size ~= SINGLE_BYTES then
            return parseFailure("length_mismatch", 0, SINGLE_BYTES, size)
        end
        local record, failure = readRecord(packet, 0)
        if not record then
            return nil, failure
        end
        return { opcode = opcode, bytes = size, count = 1, records = { record } }
    end

    if opcode ~= SMSG_QUESTGIVER_STATUS_MULTIPLE then
        return parseFailure("unsupported_opcode", 0, 0, opcode)
    end
    if size < MULTIPLE_HEADER_BYTES then
        return parseFailure("length_mismatch", 0, MULTIPLE_HEADER_BYTES, size)
    end

    local okCount, count = pcall(function()
        return packet:ReadULong()
    end)
    count = packetNumber(count)
    if not okCount or not count or count < 0 or count ~= math.floor(count) then
        return parseFailure("count_read_failed", 0)
    end
    if count > MAX_BATCH_COUNT then
        return parseFailure("count_too_large", 0, MAX_BATCH_COUNT, count)
    end
    local expected = MULTIPLE_HEADER_BYTES + RECORD_BYTES * count
    if size ~= expected then
        return parseFailure("length_mismatch", 4, expected, size)
    end

    local records = {}
    for index = 1, count do
        local position = MULTIPLE_HEADER_BYTES + (index - 1) * RECORD_BYTES
        local record, failure = readRecord(packet, position)
        if not record then
            return nil, failure
        end
        records[index] = record
    end
    return { opcode = opcode, bytes = size, count = count, records = records }
end

local function defaultGuidEntryProvider(guid)
    if type(GetGUIDEntry) ~= "function" then
        return nil, "guid_entry_binding_unavailable"
    end
    return GetGUIDEntry(guid)
end

CQM.GuidEntryProvider = defaultGuidEntryProvider

local function candidateQuestIds(decision)
    local ids = {}
    local seen = {}
    for _, candidate in ipairs(decision.candidates or {}) do
        local questId = tonumber(candidate.questId) or 0
        if not seen[questId] then
            ids[#ids + 1] = questId
            seen[questId] = true
        end
    end
    table.sort(ids)
    return table.concat(ids, ",")
end

local function shouldLogDecision(record, decision)
    local now = os.time()
    local key = table.concat({
        record.guidText or "none",
        tostring(record.status),
        tostring(decision.category),
        tostring(decision.reason),
    }, "|")
    CQM.Runtime.decisionLogAt = CQM.Runtime.decisionLogAt or {}
    local last = CQM.Runtime.decisionLogAt[key]
    if last and now - last < 10 then
        return false
    end
    CQM.Runtime.decisionLogAt[key] = now
    return true
end

local function logDecision(record, decision)
    if not shouldLogDecision(record, decision) then
        return
    end
    for _, candidate in ipairs(decision.candidates or {}) do
        CQM.Log("DEBUG", "resolver_candidate", {
            category = candidate.category,
            entry = decision.entry,
            guid = record.guidText,
            npc_priority = candidate.npcPriority,
            quest = candidate.questId,
            role = candidate.role,
            status = candidate.status,
        })
    end
    if decision.classified then
        CQM.Log("DEBUG", "resolver_winner", {
            category = decision.category,
            entry = decision.entry,
            guid = record.guidText,
            quest = decision.winner and decision.winner.questId or 0,
            reason = decision.reason,
            status = record.status,
        })
    elseif decision.reason == "no_exact_match" or decision.reason == "exact_status_unavailable" then
        CQM.Log("WARN", "resolver_no_exact_match", {
            candidates = candidateQuestIds(decision),
            entry = decision.entry,
            guid = record.guidText,
            reason = decision.reason,
            status = record.status,
        })
    end
end

function CQM.ResolveObservedBatch(player, parsed)
    local classified = 0
    local normal = 0
    local decisions = {}
    local entryProvider = CQM.GuidEntryProvider or defaultGuidEntryProvider
    for index, record in ipairs(parsed.records or {}) do
        local okEntry, entry, entryReason = pcall(entryProvider, record.guid)
        entry = tonumber(entry)
        local decision
        if not okEntry or not entry or entry <= 0 then
            decision = {
                category = "Normal",
                classified = false,
                entry = 0,
                nativeStatus = record.status,
                reason = okEntry and (entryReason or "entry_decode_failed") or "entry_provider_error",
                candidates = {},
            }
        else
            decision = CQM.Resolve(player, entry, record.status)
        end
        decisions[index] = decision
        if decision.classified then
            classified = classified + 1
        else
            normal = normal + 1
        end
        logDecision(record, decision)
    end
    return {
        classified = classified,
        normal = normal,
        decisions = decisions,
    }
end

function CQM.ObserveQuestStatusPacket(packet, player, opcode)
    local started = os.clock()
    local parsed, failure = CQM.ParseQuestStatusPacket(packet, opcode)
    if not parsed then
        CQM.Log("ERROR", "packet_parse_failed", {
            actual = failure and failure.actual or 0,
            bytes = packet and packet.GetSize and packet:GetSize() or 0,
            expected = failure and failure.expected or 0,
            opcode = string.format("0x%03X", opcode or 0),
            position = failure and failure.position or 0,
            reason = failure and failure.reason or "unknown",
        })
        return false, failure
    end
    local summary = CQM.ResolveObservedBatch(player, parsed)
    local sendResult = {
        send_enabled = false,
        reason = "observe_only",
        frame_count = 0,
        frame_bytes = 0,
        vector_bytes = 0,
    }
    if type(CQM.SendSidecarForBatch) == "function" then
        local sendOk, value = pcall(CQM.SendSidecarForBatch, player, parsed, summary)
        if sendOk and type(value) == "table" then
            sendResult = value
        elseif not sendOk then
            sendResult.reason = "sidecar_sender_error"
            CQM.Log("ERROR", "frame_send_failed", {
                opcode = string.format("0x%03X", opcode),
                reason = value,
                result = "native_preserved",
            })
        end
    end
    CQM.Log("INFO", "batch_summary", {
        bytes = parsed.bytes,
        classified = summary.classified,
        count = parsed.count,
        duration_us = math.floor((os.clock() - started) * 1000000),
        epoch = sendResult.epoch or 0,
        frame_bytes = sendResult.frame_bytes or 0,
        frame_count = sendResult.frame_count or 0,
        normal = summary.normal,
        opcode = string.format("0x%03X", opcode),
        send_enabled = sendResult.send_enabled == true,
        send_reason = sendResult.reason or "none",
        seq = sendResult.seq or 0,
        vector_bytes = sendResult.vector_bytes or 0,
    })
    return true, summary, parsed, sendResult
end

local function packetCallback(_, packet, player)
    local opcode = packet and packet.GetOpcode and packet:GetOpcode() or 0
    local ok, errorMessage = pcall(CQM.ObserveQuestStatusPacket, packet, player, opcode)
    if not ok then
        CQM.Log("ERROR", "observer_failed", {
            opcode = string.format("0x%03X", tonumber(opcode) or 0),
            reason = errorMessage,
        })
    end
    -- PacketHooks.cpp cancels only on boolean false. Always preserve the native packet.
    return true
end

function CQM.UnregisterPacketObservers()
    local registrations = CQM.Runtime.packetObserverCancels or {}
    for _, cancel in ipairs(registrations) do
        pcall(cancel)
    end
    CQM.Runtime.packetObserverCancels = {}
    CQM.Runtime.packetObserversRegistered = false
end

function CQM.RegisterPacketObservers()
    if not CQM.ShouldObserveNativePackets or not CQM.ShouldObserveNativePackets()
        or CQM.Runtime.packetObserversRegistered then
        return false
    end
    if type(RegisterPacketEvent) ~= "function" then
        CQM.Log("ERROR", "observer_register_failed", { reason = "binding_unavailable" })
        return false
    end
    local registrations = {}
    for _, opcode in ipairs({ SMSG_QUESTGIVER_STATUS, SMSG_QUESTGIVER_STATUS_MULTIPLE }) do
        local ok, cancel = pcall(RegisterPacketEvent, opcode, PACKET_EVENT_ON_SEND, packetCallback)
        if not ok or type(cancel) ~= "function" then
            for _, registeredCancel in ipairs(registrations) do
                pcall(registeredCancel)
            end
            CQM.Log("ERROR", "observer_register_failed", {
                opcode = string.format("0x%03X", opcode),
                reason = ok and "cancel_handle_missing" or cancel,
            })
            return false
        end
        registrations[#registrations + 1] = cancel
    end
    CQM.Runtime.packetObserverCancels = registrations
    CQM.Runtime.packetObserversRegistered = true
    CQM.Log("INFO", "observer_start", {
        mode = CQM.Config and CQM.Config.Mode or "OFF",
        opcodes = "0x183,0x418",
        result = CQM.IsAllowlistMode and CQM.IsAllowlistMode()
            and "registered_allowlist_sidecar"
            or (CQM.IsCapabilityMode and CQM.IsCapabilityMode()
                and "registered_capability_sidecar" or "registered_read_only"),
        send_enabled = (CQM.IsAllowlistMode and CQM.IsAllowlistMode())
            or (CQM.IsCapabilityMode and CQM.IsCapabilityMode()) or false,
    })
    return true
end

SMQ.Modules.cqm_packet_observer = {
    loaded = true,
}
