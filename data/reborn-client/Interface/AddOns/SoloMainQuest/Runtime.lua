local MainQuest = _G.SoloMainQuest
local API = MainQuest.CoreAPI

local Runtime = {
    initialized = false,
    frame = nil,
    subscriptions = {},
}
MainQuest.Runtime = Runtime

local PRODUCT_EVENTS = {
    "PLAYER_TARGET_CHANGED",
    "WORLD_MAP_UPDATE",
    "QUEST_LOG_UPDATE",
    "ZONE_CHANGED",
    "ZONE_CHANGED_NEW_AREA",
}

function Runtime:Initialize()
    if self.initialized then
        return true
    end
    if not MainQuest.CatalogRuntime
        or not MainQuest.CatalogRuntime:IsReady() then
        API.Diagnostics:Record("error", "main_quest_runtime_catalog_unavailable", {
            reason = MainQuest.CatalogRuntime
                and MainQuest.CatalogRuntime:GetFailure()
                or "missing_runtime",
        })
        return false
    end

    MainQuest.TaskTypes:Initialize()
    self.initialized = true
    for _, name in ipairs(MainQuest.moduleOrder or {}) do
        local module = MainQuest.modules[name]
        if module and type(module.Initialize) == "function" then
            local ok, message = pcall(module.Initialize, module)
            if not ok then
                API.Diagnostics:Record(
                    "error",
                    "main_quest_module_initialize_failed",
                    {module = name, message = tostring(message)}
                )
            end
        end
    end
    MainQuest.Dispatch("PLAYER_LOGIN")
    MainQuest.Dispatch("MAIN_QUEST_READY")
    return true
end

function Runtime:InstallEventBridge()
    if self.frame then
        return true
    end
    if type(CreateFrame) ~= "function" then
        API.Diagnostics:Record(
            "warning", "main_quest_event_frame_unavailable"
        )
        return false
    end
    local frame = CreateFrame("Frame")
    self.frame = frame
    if frame.RegisterEvent then
        for _, eventName in ipairs(PRODUCT_EVENTS) do
            frame:RegisterEvent(eventName)
        end
    end
    if frame.SetScript then
        frame:SetScript("OnEvent", function(_, event, ...)
            MainQuest.Dispatch(event, ...)
        end)
    end
    return true
end

Runtime.subscriptions[#Runtime.subscriptions + 1] =
    API.EventBus:Subscribe("core:player_login", function()
        Runtime:Initialize()
        local diagnostics = MainQuest.StateStore:Diagnostics()
        MainQuest.Print(
            "loaded " .. tostring(diagnostics.markers)
                .. " task marker links."
        )
    end, "SoloMainQuest")

Runtime.subscriptions[#Runtime.subscriptions + 1] =
    API.EventBus:Subscribe("core:player_entering_world", function()
        MainQuest.Dispatch("PLAYER_ENTERING_WORLD")
    end, "SoloMainQuest")

Runtime.subscriptions[#Runtime.subscriptions + 1] =
    API.EventBus:Subscribe("protocol:committed", function(
        scopeKey, mode, revision
    )
        MainQuest.Dispatch(
            "SMQ_STATE_COMMITTED", scopeKey, mode, revision
        )
        MainQuest.Dispatch("STATUS_UPDATED", scopeKey)
    end, "SoloMainQuest")

Runtime:InstallEventBridge()

SLASH_SOLOMAINQUEST1 = "/smq"
SlashCmdList = SlashCmdList or {}
SlashCmdList.SOLOMAINQUEST = function(message)
    local command = string.lower(
        tostring(message or ""):match("^%s*(%S+)") or ""
    )
    if command == "resettracker" then
        local tracker = MainQuest.modules
            and MainQuest.modules.ObjectiveTracker
        if tracker and tracker.ResetPosition then
            tracker:ResetPosition()
            MainQuest.Print("额外目标位置已恢复默认。")
        end
        return
    end
    local character = MainQuest.StateStore:GetCharacter()
    local diagnostics = MainQuest.StateStore:Diagnostics()
    MainQuest.Print(
        "protocol=SMQ2 catalog="
            .. tostring(character.catalog_revision or 0)
            .. " session="
            .. tostring(MainQuest.Protocol:GetCurrentSession())
    )
    MainQuest.Print(
        "markers=" .. tostring(diagnostics.markers)
            .. " mapPoints=" .. tostring(diagnostics.mapPoints)
            .. " chapters=" .. tostring(diagnostics.chapters)
            .. " virtualTasks=" .. tostring(diagnostics.virtualTasks)
    )
end
