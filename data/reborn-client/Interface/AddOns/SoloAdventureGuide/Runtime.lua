local Guide = _G.SoloAdventureGuide
local API = Guide.CoreAPI

local Runtime = {
    initialized = false,
    subscriptions = {},
}
Guide.Runtime = Runtime

function Runtime:Initialize()
    if self.initialized then
        return true
    end
    self.initialized = true
    for _, name in ipairs(Guide.moduleOrder or {}) do
        local module = Guide.modules[name]
        if module and type(module.Initialize) == "function" then
            local ok, message = pcall(module.Initialize, module)
            if not ok then
                API.Diagnostics:Record(
                    "error",
                    "guide_module_initialize_failed",
                    {module = name, message = tostring(message)}
                )
            end
        end
    end
    Guide.Dispatch("ADVENTURE_GUIDE_READY")
    return true
end

Runtime.subscriptions[#Runtime.subscriptions + 1] =
    API.EventBus:Subscribe("core:player_login", function()
        Runtime:Initialize()
    end, "SoloAdventureGuide")
Runtime.subscriptions[#Runtime.subscriptions + 1] =
    API.EventBus:Subscribe("core:player_entering_world", function()
        Guide.Dispatch("PLAYER_ENTERING_WORLD")
    end, "SoloAdventureGuide")
