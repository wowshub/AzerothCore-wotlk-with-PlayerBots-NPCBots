local Core = _G.SoloStoryCore

local EventBus = {
    listeners = {},
    tokenToTopic = {},
    nextToken = 0,
}
Core.EventBus = EventBus

function EventBus:Subscribe(topic, callback, owner)
    if type(topic) ~= "string" or topic == "" or type(callback) ~= "function" then
        return nil, "invalid_subscription"
    end
    self.nextToken = self.nextToken + 1
    local token = self.nextToken
    self.listeners[topic] = self.listeners[topic] or {}
    self.listeners[topic][token] = {
        callback = callback,
        owner = tostring(owner or "anonymous"),
    }
    self.tokenToTopic[token] = topic
    return token
end

function EventBus:Unsubscribe(token)
    local topic = self.tokenToTopic[token]
    if not topic then
        return false
    end
    if self.listeners[topic] then
        self.listeners[topic][token] = nil
    end
    self.tokenToTopic[token] = nil
    return true
end

function EventBus:Publish(topic, ...)
    local source = self.listeners[topic]
    if not source then
        return 0, 0
    end
    local ordered = {}
    for token, listener in pairs(source) do
        ordered[#ordered + 1] = {
            token = token,
            callback = listener.callback,
            owner = listener.owner,
        }
    end
    table.sort(ordered, function(left, right)
        return left.token < right.token
    end)

    local delivered = 0
    local failed = 0
    for _, listener in ipairs(ordered) do
        local ok, message = pcall(listener.callback, ...)
        if ok then
            delivered = delivered + 1
        else
            failed = failed + 1
            Core.Diagnostics:Record("error", "event_listener_failed", {
                topic = topic,
                owner = listener.owner,
                message = tostring(message),
            })
        end
    end
    return delivered, failed
end
