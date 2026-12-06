-- Shared dependency validation, catalog bootstrap, and capability activation.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 99_shared_bootstrap.lua")
end

local requiredModules = {
    "shared_entry",
    "catalog",
    "eligibility",
    "completion_history",
    "progress",
    "sync",
    "event_bridge",
    "diagnostics",
}

for _, moduleName in ipairs(requiredModules) do
    local module = SMQ.Modules[moduleName]
    if not module or not module.loaded then
        error("shared required module is not loaded: " .. moduleName)
    end
end

function SMQ.StartShared()
    if SMQ.Runtime.sharedStarted then
        return true, SMQ.Runtime.catalogReady
    end

    local loaded, result = SMQ.LoadCatalog()
    SMQ.Runtime.catalogReady = loaded == true
    if loaded then
        local summary = SMQ.Diagnostics.CatalogSummary()
        print(string.format(
            "[SoloStoryCore] SMQ2 catalog loaded: "
                .. "version=%s stories=%d chapters=%d tasks=%d",
            tostring(summary.catalogVersion),
            summary.storyCount,
            summary.chapterCount,
            summary.taskCount
        ))
    else
        print(
            "[SoloStoryCore] SMQ2 catalog load failed: "
                .. table.concat(result or {}, "; ")
        )
    end

    SMQ.Runtime.sharedStarted = true
    SMQ.EnableRegisteredCapabilities()
    return true, loaded
end

if not SMQ.Runtime.sharedEventsRegistered then
    error("shared event bridge did not register SMQ2 events")
end

SMQ.StartShared()

SMQ.Modules.shared_bootstrap = {
    loaded = true,
}
