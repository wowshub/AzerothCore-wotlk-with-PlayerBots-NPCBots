local Core = _G.SoloStoryCore

local Capabilities = {
    registry = {},
}
Core.Capabilities = Capabilities

local function validName(name)
    return type(name) == "string"
        and name ~= ""
        and name:match("^[%w_%.:%-]+$") ~= nil
end

local function publicEntry(entry)
    if not entry then
        return nil
    end
    return {
        name = entry.name,
        owner = entry.owner,
        version = entry.version,
        state = entry.state,
        metadata = Core.ShallowCopy(entry.metadata),
    }
end

function Capabilities:Register(name, descriptor)
    descriptor = descriptor or {}
    if not validName(name) or type(descriptor) ~= "table" then
        return false, "invalid_capability"
    end
    local owner = tostring(descriptor.owner or "")
    if owner == "" then
        return false, "missing_owner"
    end
    local previous = self.registry[name]
    if previous and previous.owner ~= owner then
        return false, "owner_conflict"
    end
    local entry = {
        name = name,
        owner = owner,
        version = tostring(descriptor.version or "1"),
        state = descriptor.state == nil and "registered" or descriptor.state,
        metadata = Core.ShallowCopy(descriptor.metadata),
    }
    self.registry[name] = entry
    Core.EventBus:Publish("capability:" .. name, publicEntry(entry))
    Core.EventBus:Publish("capability:*", name, publicEntry(entry))
    return true, publicEntry(entry)
end

function Capabilities:Get(name)
    return publicEntry(self.registry[name])
end

function Capabilities:Subscribe(name, callback, owner)
    if not validName(name) and name ~= "*" then
        return nil, "invalid_capability"
    end
    return Core.EventBus:Subscribe("capability:" .. name, callback, owner)
end
