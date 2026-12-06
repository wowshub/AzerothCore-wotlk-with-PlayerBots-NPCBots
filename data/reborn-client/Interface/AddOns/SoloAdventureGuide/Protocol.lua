local Guide = _G.SoloAdventureGuide
local API = Guide.CoreAPI

local Protocol = {
    prefix = "SAG1",
    version = 1,
    serviceActive = false,
    serviceEpoch = 0,
    frame = nil,
}
Guide.Protocol = Protocol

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

local function positiveInteger(value)
    if type(value) ~= "string" or not value:match("^%d+$") then
        return nil
    end
    local parsed = tonumber(value)
    if not parsed or parsed <= 0 or parsed ~= math.floor(parsed)
        or parsed > 4294967295 then
        return nil
    end
    return parsed
end

local function validModelArguments(arguments)
    if #arguments ~= 2 then
        return false
    end
    for _, value in ipairs(arguments) do
        local parsed = tonumber(value)
        if not parsed or parsed <= 0 or parsed ~= math.floor(parsed)
            or parsed > 4294967295 then
            return false
        end
    end
    return true
end

function Protocol:SetServiceState(active, epoch)
    self.serviceActive = active == true
    self.serviceEpoch = tonumber(epoch) or 0
    API.Capabilities:Register("SAG1_MODEL", {
        owner = "SoloAdventureGuide",
        version = tostring(self.version),
        state = self.serviceActive and "active" or "unavailable",
        metadata = {epoch = self.serviceEpoch},
    })
    Guide.Dispatch(
        "ADVENTURE_GUIDE_MODEL_CAPABILITY",
        self.serviceActive,
        self.serviceEpoch,
        self.version
    )
end

function Protocol:IsModelServiceActive()
    return self.serviceActive == true
end

function Protocol:SendOwn(kind, ...)
    local playerName = UnitName and UnitName("player")
    if not SendAddonMessage or not playerName then
        return false, "transport_unavailable"
    end
    local fields = {kind}
    for index = 1, select("#", ...) do
        fields[#fields + 1] = escapeField(select(index, ...))
    end
    SendAddonMessage(
        self.prefix,
        table.concat(fields, "|"),
        "WHISPER",
        playerName
    )
    return true
end

function Protocol:SendCommand(kind, ...)
    local arguments = {...}
    if kind ~= "MODEL" or not validModelArguments(arguments) then
        return false, "invalid_command"
    end
    if self:IsModelServiceActive() then
        return self:SendOwn(kind, ...)
    end
    return API.Protocol:SendCommand(kind, ...)
end

function Protocol:HandleModelAck(fields, firstValueIndex, alreadyDecoded)
    local offset = tonumber(firstValueIndex) or 2
    local requestId = positiveInteger(fields[offset])
    local entry = positiveInteger(fields[offset + 1])
    local status = fields[offset + 2]
    local reason = ""
    if not requestId or not entry then
        return false
    end
    if status == "READY" then
        if fields[offset + 3] ~= nil then
            return false
        end
    elseif status == "DENIED" then
        if not fields[offset + 3] or fields[offset + 3] == ""
            or fields[offset + 4] ~= nil then
            return false
        end
        reason = alreadyDecoded
            and fields[offset + 3]
            or unescapeField(fields[offset + 3])
    else
        return false
    end
    Guide.Dispatch(
        "ADVENTURE_GUIDE_MODEL_ACK",
        requestId,
        entry,
        status,
        reason
    )
    return true
end

function Protocol:OnMessage(message)
    local fields = split(message)
    if fields[1] == "HI" then
        local version = positiveInteger(fields[2])
        local epoch = positiveInteger(fields[4])
        if #fields ~= 4 or version ~= self.version
            or fields[3] ~= "ACTIVE" or not epoch then
            return false
        end
        self:SetServiceState(true, epoch)
        return true
    elseif fields[1] == "MA" then
        return self:HandleModelAck(fields, 2)
    end
    return false
end

function Protocol:Initialize()
    if RegisterAddonMessagePrefix then
        RegisterAddonMessagePrefix(self.prefix)
    end
    self:SetServiceState(false, 0)
    self:SendOwn("HELLO", self.version)
end

function Protocol:InstallTransport()
    if self.frame or type(CreateFrame) ~= "function" then
        return self.frame ~= nil
    end
    local frame = CreateFrame("Frame")
    self.frame = frame
    if frame.RegisterEvent then
        frame:RegisterEvent("CHAT_MSG_ADDON")
    end
    if frame.SetScript then
        frame:SetScript("OnEvent", function(_, event, prefix, message)
            if event == "CHAT_MSG_ADDON"
                and prefix == Protocol.prefix and message then
                Protocol:OnMessage(message)
            end
        end)
    end
    return true
end

local commandOk, commandReason = API.Protocol:RegisterCommand("MODEL", {
    owner = "SoloAdventureGuide",
    validate = validModelArguments,
})
if not commandOk then
    API.Diagnostics:Record("error", "guide_legacy_model_command_failed", {
        reason = tostring(commandReason or "unknown"),
    })
end

local recordOk, recordReason = API.Protocol:RegisterRecordFamily("MA", {
    owner = "SoloAdventureGuide",
    direct = true,
    validate = function(fields)
        if #fields == 3 and fields[3] == "READY" then
            return positiveInteger(fields[1]) ~= nil
                and positiveInteger(fields[2]) ~= nil
        end
        return #fields == 4 and fields[3] == "DENIED"
            and positiveInteger(fields[1]) ~= nil
            and positiveInteger(fields[2]) ~= nil
            and fields[4] ~= ""
    end,
    handle = function(fields)
        local framed = {"MA"}
        for _, value in ipairs(fields or {}) do
            framed[#framed + 1] = value
        end
        return Protocol:HandleModelAck(framed, 2, true)
    end,
})
if not recordOk then
    API.Diagnostics:Record("error", "guide_legacy_model_record_failed", {
        reason = tostring(recordReason or "unknown"),
    })
end

Protocol:InstallTransport()
Guide.RegisterModule("Protocol", Protocol)
