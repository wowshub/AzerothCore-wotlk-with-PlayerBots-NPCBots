-- SoloStory shared server kernel.
-- Optional products register capabilities against this namespace.

local Server = rawget(_G, "SoloStoryServer") or {}
_G.SoloStoryServer = Server

Server.apiVersion = 1
Server.Modules = Server.Modules or {}
Server.Adapters = Server.Adapters or {}
Server.Catalog = Server.Catalog or nil
Server.Sessions = Server.Sessions or {}
Server.Diagnostics = Server.Diagnostics or {
    errors = {},
    warnings = {},
    catalogLoads = 0,
}
Server.Runtime = Server.Runtime or {}
Server.Runtime.capabilities = Server.Runtime.capabilities or {}
Server.Runtime.capabilityOrder = Server.Runtime.capabilityOrder or {}
Server.Runtime.scopeProviders = Server.Runtime.scopeProviders or {}
Server.Runtime.storyContributors =
    Server.Runtime.storyContributors or {}
Server.Runtime.storyContributorOrder =
    Server.Runtime.storyContributorOrder or {}
Server.Runtime.recordIdentities = Server.Runtime.recordIdentities or {}
Server.Runtime.addonCommands = Server.Runtime.addonCommands or {}
Server.Runtime.sharedStarted = Server.Runtime.sharedStarted == true
Server.Runtime.sharedEventsRegistered =
    Server.Runtime.sharedEventsRegistered == true
Server.Runtime.entryGeneration = (Server.Runtime.entryGeneration or 0) + 1

-- RebornWOW STORY1A: playerbots are real player objects to the script engine. The story system is only for
-- people, so bots are ignored everywhere and the periodic loops walk a list of real players, not the whole world.
Server.Runtime.realPlayers = Server.Runtime.realPlayers or {}

function Server.IsBot(player)
    local ok, value = pcall(function()
        return player:IsBot()
    end)
    return ok and value == true
end

function Server.TrackPlayer(player)
    if player and not Server.IsBot(player) then
        Server.Runtime.realPlayers[player:GetGUIDLow()] = player:GetGUID()
    end
end

function Server.UntrackPlayer(player)
    if player then
        Server.Runtime.realPlayers[player:GetGUIDLow()] = nil
    end
end

function Server.RealPlayers()
    local list = {}
    for _, guid in pairs(Server.Runtime.realPlayers) do
        local player = GetPlayerByGUID(guid)
        if player then
            list[#list + 1] = player
        end
    end
    return list
end

-- a script reload happens with people already online
for _, player in ipairs(GetPlayersInWorld() or {}) do
    Server.TrackPlayer(player)
end

function Server.ShouldSendSMQ2(player)
    return player ~= nil and not Server.IsBot(player)
end

local function diagnostic(kind, source, message)
    local diagnostics = Server.Diagnostics
    local callback = kind == "warning"
        and diagnostics.RecordWarning
        or diagnostics.RecordError
    if type(callback) == "function" then
        callback(source, tostring(message))
        return
    end
    local target = kind == "warning"
        and diagnostics.warnings
        or diagnostics.errors
    target[#target + 1] = {
        source = tostring(source),
        message = tostring(message),
    }
end

local ADAPTER_KEYS = {
    story = true,
    route = true,
    area = true,
    challenge = true,
    epic = true,
    recruitment = true,
    world_event = true,
}

local ADAPTER_ORDER = {
    "story",
    "route",
    "area",
    "challenge",
    "epic",
    "recruitment",
    "world_event",
}

local ADAPTER_CALLBACKS = {
    "OnLogin",
    "OnEnterScope",
    "OnLeaveScope",
    "OnQuestChanged",
    "OnScheduleChanged",
}

local function noOperation()
end

function Server.RegisterAdapter(key, adapter)
    if not ADAPTER_KEYS[key] then
        return false, "adapter key is not allowlisted: " .. tostring(key)
    end
    if type(adapter) ~= "table" then
        return false, "adapter must be a table: " .. tostring(key)
    end
    for _, callbackName in ipairs(ADAPTER_CALLBACKS) do
        if adapter[callbackName] == nil then
            adapter[callbackName] = noOperation
        elseif type(adapter[callbackName]) ~= "function" then
            return false, "adapter callback must be a function: "
                .. tostring(key) .. "." .. callbackName
        end
    end
    Server.Adapters[key] = adapter
    return true
end

function Server.DispatchAdapters(callbackName, ...)
    for _, key in ipairs(ADAPTER_ORDER) do
        local adapter = Server.Adapters[key]
        local callback = adapter and adapter[callbackName]
        if callback then
            local ok, message = pcall(callback, ...)
            if not ok then
                diagnostic("error", "adapter:" .. key, message)
            end
        end
    end
end

for _, key in ipairs(ADAPTER_ORDER) do
    if not Server.Adapters[key] then
        Server.RegisterAdapter(key, {})
    end
end

local function capabilityName(value)
    return type(value) == "string"
        and value:match("^[a-z][a-z0-9_]*$")
        and value
        or nil
end

function Server.EnableCapability(name)
    local descriptor = Server.Runtime.capabilities[name]
    if not descriptor then
        return false, "unknown capability"
    end
    if descriptor.active then
        return true
    end
    if type(descriptor.OnEnable) == "function" then
        local ok, enabled, reason = pcall(
            descriptor.OnEnable, Server, Server.Catalog
        )
        if not ok or enabled == false then
            descriptor.failure = tostring(ok and reason or enabled)
            diagnostic(
                "error",
                "capability:" .. name,
                descriptor.failure
            )
            return false, descriptor.failure
        end
    end
    descriptor.active = true
    descriptor.failure = nil
    return true
end

function Server.RegisterCapability(name, descriptor)
    name = capabilityName(name)
    if not name then
        return false, "invalid capability name"
    end
    if type(descriptor) ~= "table"
        or type(descriptor.owner) ~= "string"
        or descriptor.owner == "" then
        return false, "capability descriptor requires an owner"
    end
    if Server.Runtime.capabilities[name] then
        return false, "capability already registered"
    end
    descriptor.name = name
    descriptor.active = false
    descriptor.events = type(descriptor.events) == "table"
        and descriptor.events
        or {}
    Server.Runtime.capabilities[name] = descriptor
    Server.Runtime.capabilityOrder[
        #Server.Runtime.capabilityOrder + 1
    ] = name
    if Server.Runtime.sharedStarted then
        return Server.EnableCapability(name)
    end
    return true
end

function Server.GetCapability(name)
    return Server.Runtime.capabilities[name]
end

function Server.DispatchCapabilities(eventName, ...)
    local invoked = 0
    for _, name in ipairs(Server.Runtime.capabilityOrder) do
        local descriptor = Server.Runtime.capabilities[name]
        local callback = descriptor
            and descriptor.active
            and descriptor.events[eventName]
            or nil
        if callback then
            local ok, message = pcall(callback, ...)
            if ok then
                invoked = invoked + 1
            else
                diagnostic(
                    "error",
                    "capability:" .. name .. ":" .. tostring(eventName),
                    message
                )
            end
        end
    end
    return invoked
end

function Server.EnableRegisteredCapabilities()
    local enabled = 0
    for _, name in ipairs(Server.Runtime.capabilityOrder) do
        local ok = Server.EnableCapability(name)
        if ok then
            enabled = enabled + 1
        end
    end
    return enabled
end

function Server.RegisterScopeProvider(scope, descriptor)
    if type(scope) ~= "string" or scope == ""
        or type(descriptor) ~= "table"
        or type(descriptor.owner) ~= "string"
        or type(descriptor.records) ~= "function" then
        return false, "invalid scope provider"
    end
    if Server.Runtime.scopeProviders[scope] then
        return false, "scope provider already registered"
    end
    descriptor.scope = scope
    Server.Runtime.scopeProviders[scope] = descriptor
    return true
end

function Server.GetScopeProvider(scope)
    return Server.Runtime.scopeProviders[scope]
end

function Server.ScopeProviderActive(provider)
    if not provider then
        return false
    end
    if not provider.capability then
        return true
    end
    local capability = Server.GetCapability(provider.capability)
    return capability and capability.active == true
end

function Server.RegisterStoryRecordContributor(name, descriptor)
    if type(name) ~= "string" or name == ""
        or type(descriptor) ~= "table"
        or type(descriptor.owner) ~= "string"
        or type(descriptor.records) ~= "function" then
        return false, "invalid story record contributor"
    end
    if Server.Runtime.storyContributors[name] then
        return false, "story record contributor already registered"
    end
    Server.Runtime.storyContributors[name] = descriptor
    Server.Runtime.storyContributorOrder[
        #Server.Runtime.storyContributorOrder + 1
    ] = name
    return true
end

function Server.AppendStoryCapabilityRecords(records, player, story, summary)
    for _, name in ipairs(Server.Runtime.storyContributorOrder) do
        local descriptor = Server.Runtime.storyContributors[name]
        local active = not descriptor.capability
            or (
                Server.GetCapability(descriptor.capability)
                and Server.GetCapability(descriptor.capability).active
            )
        if active then
            local ok, additions = pcall(
                descriptor.records, player, story, summary
            )
            if ok and type(additions) == "table" then
                for _, record in ipairs(additions) do
                    records[#records + 1] = record
                end
            elseif not ok then
                diagnostic(
                    "error",
                    "story_contributor:" .. name,
                    additions
                )
            end
        end
    end
    return records
end

function Server.RegisterRecordIdentity(family, owner, callback)
    if type(family) ~= "string" or family == ""
        or type(owner) ~= "string" or owner == ""
        or type(callback) ~= "function" then
        return false, "invalid record identity registration"
    end
    if Server.Runtime.recordIdentities[family] then
        return false, "record identity already registered"
    end
    Server.Runtime.recordIdentities[family] = {
        owner = owner,
        callback = callback,
    }
    return true
end

function Server.GetRecordIdentityFields(record)
    local registration =
        Server.Runtime.recordIdentities[record and record.family or ""]
    if not registration then
        return nil
    end
    local ok, result = pcall(registration.callback, record)
    if not ok then
        diagnostic(
            "error",
            "record_identity:" .. tostring(record and record.family),
            result
        )
        return nil
    end
    return type(result) == "table" and result or nil
end

function Server.RegisterAddonCommand(prefix, command, owner, callback)
    if type(prefix) ~= "string" or prefix == ""
        or type(command) ~= "string" or command == ""
        or type(owner) ~= "string" or owner == ""
        or type(callback) ~= "function" then
        return false, "invalid addon command registration"
    end
    prefix = string.upper(prefix)
    command = string.upper(command)
    local byPrefix = Server.Runtime.addonCommands[prefix]
    if not byPrefix then
        byPrefix = {}
        Server.Runtime.addonCommands[prefix] = byPrefix
    end
    if byPrefix[command] then
        return false, "addon command already registered"
    end
    byPrefix[command] = {
        owner = owner,
        callback = callback,
    }
    return true
end

function Server.DispatchAddonMessage(sender, prefix, message, target)
    prefix = string.upper(tostring(prefix or ""))
    local command, argument = string.match(
        tostring(message or ""), "^([^|]+)|?(.*)$"
    )
    command = string.upper(tostring(command or ""))
    local byPrefix = Server.Runtime.addonCommands[prefix]
    local registration = byPrefix and byPrefix[command] or nil
    if not registration then
        return false, "unknown addon command"
    end
    local ok, result, reason = pcall(
        registration.callback,
        sender,
        argument or "",
        message,
        target
    )
    if not ok then
        diagnostic(
            "error",
            "addon_command:" .. prefix .. ":" .. command,
            result
        )
        return false, tostring(result)
    end
    return result ~= false, reason
end

function Server.ClearSession(player)
    if not player or type(player.GetGUIDLow) ~= "function" then
        return false
    end
    local ok, guid = pcall(player.GetGUIDLow, player)
    guid = ok and tonumber(guid) or nil
    if not guid or guid <= 0 then
        return false
    end
    Server.Sessions[guid] = nil
    return true
end

Server.Modules.shared_entry = {
    loaded = true,
    generation = Server.Runtime.entryGeneration,
    apiVersion = Server.apiVersion,
}
