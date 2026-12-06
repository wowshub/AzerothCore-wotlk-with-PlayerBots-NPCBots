local Core = _G.SoloStoryCore

local Diagnostics = {
    capacity = 100,
    entries = {},
    counters = {},
    sequence = 0,
}
Core.Diagnostics = Diagnostics

local function timestamp()
    if time then
        return time()
    end
    return 0
end

local function safeDetails(details)
    if type(details) ~= "table" then
        return details == nil and nil or tostring(details)
    end
    local result = {}
    for key, value in pairs(details) do
        local valueType = type(value)
        if valueType == "string" or valueType == "number"
            or valueType == "boolean" then
            result[tostring(key)] = value
        end
    end
    return result
end

function Diagnostics:Record(level, code, details)
    self.sequence = self.sequence + 1
    local entry = {
        sequence = self.sequence,
        timestamp = timestamp(),
        level = tostring(level or "info"),
        code = tostring(code or "unspecified"),
        details = safeDetails(details),
    }
    self.entries[#self.entries + 1] = entry
    if #self.entries > self.capacity then
        table.remove(self.entries, 1)
    end
    self.counters[entry.code] = (self.counters[entry.code] or 0) + 1
    return entry.sequence
end

function Diagnostics:Increment(code, amount)
    local key = tostring(code or "unspecified")
    self.counters[key] = (self.counters[key] or 0) + (tonumber(amount) or 1)
    return self.counters[key]
end

function Diagnostics:GetSnapshot()
    local entries = {}
    for index, entry in ipairs(self.entries) do
        entries[index] = {
            sequence = entry.sequence,
            timestamp = entry.timestamp,
            level = entry.level,
            code = entry.code,
            details = Core.ShallowCopy(entry.details),
        }
    end
    return {
        entries = entries,
        counters = Core.ShallowCopy(self.counters),
    }
end
