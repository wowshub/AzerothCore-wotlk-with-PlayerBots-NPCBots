local Guide = _G.SoloAdventureGuide

local ModelRequest = {}
Guide.AdventureGuideModelRequest = ModelRequest

local REQUEST_TIMEOUT_SECONDS = 3
local RATE_LIMIT_RETRY_DELAY_SECONDS = 1.05
local MAX_RATE_LIMIT_RETRIES = 1
local nextRequestId = 0
local warmEntries = {}

local Machine = {}
Machine.__index = Machine

local function isCreatureBoss(boss)
    return boss ~= nil
        and boss.creditType == 0
        and type(boss.creditEntry) == "number"
        and boss.creditEntry > 0
        and boss.creditEntry == math.floor(boss.creditEntry)
end

local function currentTime(machine, value)
    if type(value) == "number" then
        return value
    end
    return machine.now and machine.now() or 0
end

function ModelRequest:Create(protocol, nowProvider)
    return setmetatable({
        protocol = protocol,
        now = nowProvider,
        generation = 0,
        status = "idle",
        entry = nil,
        requestId = nil,
        deadline = nil,
        retryAt = nil,
        retryCount = 0,
        reason = nil,
    }, Machine)
end

function Machine:Release()
    self.generation = self.generation + 1
    self.status = "idle"
    self.entry = nil
    self.requestId = nil
    self.deadline = nil
    self.retryAt = nil
    self.retryCount = 0
    self.reason = nil
    return self.status
end

local function sendCurrentRequest(machine)
    nextRequestId = nextRequestId + 1
    machine.requestId = nextRequestId
    machine.status = "waiting"
    machine.deadline = currentTime(machine) + REQUEST_TIMEOUT_SECONDS
    machine.retryAt = nil

    local sent = false
    if machine.protocol and type(machine.protocol.SendCommand) == "function" then
        local ok, result = pcall(machine.protocol.SendCommand, machine.protocol,
            "MODEL", machine.requestId, machine.entry)
        sent = ok and result == true
    end
    if not sent then
        machine.status = "fallback"
        machine.deadline = nil
        machine.reason = "SEND_FAILED"
    end
    return sent
end

function Machine:SelectBoss(boss)
    self.generation = self.generation + 1
    self.entry = nil
    self.requestId = nil
    self.deadline = nil
    self.retryAt = nil
    self.retryCount = 0
    self.reason = nil

    if boss == nil then
        self.status = "idle"
        return self.status
    end
    if not isCreatureBoss(boss) then
        self.status = "fallback"
        self.reason = "INVALID_BOSS"
        return self.status
    end

    self.entry = boss.creditEntry
    if warmEntries[self.entry] then
        self.status = "apply"
        return self.status
    end

    sendCurrentRequest(self)
    return self.status
end

function Machine:HandleAck(requestId, entry, status, reason)
    if self.status ~= "waiting"
        or requestId ~= self.requestId or entry ~= self.entry then
        return false
    end
    self.deadline = nil
    if status == "READY" then
        self.status = "apply"
        self.reason = nil
    elseif status == "DENIED" and reason == "RATE_LIMIT"
        and self.retryCount < MAX_RATE_LIMIT_RETRIES then
        self.retryCount = self.retryCount + 1
        self.status = "retry_wait"
        self.retryAt = currentTime(self) + RATE_LIMIT_RETRY_DELAY_SECONDS
        self.reason = reason
    else
        self.status = "fallback"
        self.reason = reason or "INVALID_ACK"
    end
    return true
end

function Machine:MarkLoaded(entry)
    if type(entry) ~= "number" or entry <= 0
        or entry ~= math.floor(entry) then
        return false
    end
    warmEntries[entry] = true
    return true
end

function Machine:InvalidateWarm(entry)
    if type(entry) ~= "number" or entry <= 0
        or entry ~= math.floor(entry) then
        return false
    end
    warmEntries[entry] = nil
    return true
end

function Machine:Update(nowValue)
    if self.status == "waiting" then
        local now = currentTime(self, nowValue)
        if now >= self.deadline then
            self.status = "fallback"
            self.deadline = nil
            self.reason = "TIMEOUT"
            return "fallback"
        end
    elseif self.status == "retry_wait" then
        local now = currentTime(self, nowValue)
        if now >= self.retryAt then
            if sendCurrentRequest(self) then
                return "retry", self.entry
            end
            return "fallback"
        end
    elseif self.status == "apply" then
        self.status = "ready"
        return "apply", self.entry
    end
    return nil
end
