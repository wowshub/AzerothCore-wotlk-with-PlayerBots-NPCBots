local Core = _G.SoloStoryCore

local Runtime = {
    frame = nil,
    installed = false,
}
Core.Runtime = Runtime

function Runtime:OnEvent(event, ...)
    if event == "PLAYER_LOGIN" then
        Core.StateStore:Initialize()
        if RegisterAddonMessagePrefix then
            RegisterAddonMessagePrefix(Core.prefix)
        end
        Core.Protocol:SendCommand("HELLO")
        Core.Protocol:AdvertiseCapabilities()
        Core.EventBus:Publish("core:player_login")
    elseif event == "PLAYER_ENTERING_WORLD" then
        Core.StateStore:RefreshCacheVisibility()
        Core.EventBus:Publish("core:player_entering_world")
    elseif event == "CHAT_MSG_ADDON" then
        local prefix, message = ...
        if prefix == Core.prefix and message then
            Core.Protocol:OnMessage(message)
        end
    end
end

function Runtime:Install()
    if self.installed then
        return true
    end
    self.installed = true
    if type(CreateFrame) ~= "function" then
        Core.Diagnostics:Record("warning", "transport_frame_unavailable")
        return false
    end
    local frame = CreateFrame("Frame")
    self.frame = frame
    if frame.RegisterEvent then
        frame:RegisterEvent("PLAYER_LOGIN")
        frame:RegisterEvent("PLAYER_ENTERING_WORLD")
        frame:RegisterEvent("CHAT_MSG_ADDON")
    end
    if frame.SetScript then
        frame:SetScript("OnEvent", function(_, event, ...)
            Runtime:OnEvent(event, ...)
        end)
        frame:SetScript("OnUpdate", function()
            Core.Protocol:OnUpdate()
        end)
    end
    return true
end

Runtime:Install()
