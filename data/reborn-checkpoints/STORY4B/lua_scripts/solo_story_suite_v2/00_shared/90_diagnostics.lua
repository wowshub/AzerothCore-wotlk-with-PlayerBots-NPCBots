-- SMQ2 diagnostics are intentionally read-only with respect to catalog/state tables.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 90_diagnostics.lua")
end

local function countKeys(value)
    local count = 0
    for _ in pairs(value or {}) do
        count = count + 1
    end
    return count
end

function SMQ.Diagnostics.RecordError(component, message)
    local errors = SMQ.Diagnostics.errors
    errors[#errors + 1] = {
        component = component,
        message = message,
        timestamp = os.time(),
    }
end

function SMQ.Diagnostics.CatalogSummary()
    local catalog = SMQ.Catalog
    if not catalog then
        return {
            loaded = false,
            sessionCount = countKeys(SMQ.Sessions),
            errorCount = #SMQ.Diagnostics.errors,
        }
    end
    return {
        loaded = true,
        schemaVersion = catalog.meta and catalog.meta.schemaVersion or 0,
        catalogVersion = catalog.meta and catalog.meta.catalogVersion or 0,
        checksum = catalog.meta and catalog.meta.catalogChecksum or "",
        storyCount = countKeys(catalog.stories),
        chapterCount = countKeys(catalog.chapters),
        taskCount = countKeys(catalog.tasks),
        pointCount = countKeys(catalog.taskPoints),
        eventCount = countKeys(catalog.events),
        warningCount = #(catalog.warnings or {}),
        errorCount = #SMQ.Diagnostics.errors,
        sessionCount = countKeys(SMQ.Sessions),
    }
end

function SMQ.Diagnostics.PrintStatus()
    local summary = SMQ.Diagnostics.CatalogSummary()
    if not summary.loaded then
        print("[SoloStoryCore] SMQ2 catalog not loaded; sessions=" .. summary.sessionCount ..
            " errors=" .. summary.errorCount)
        return
    end
    print(string.format(
        "[SoloStoryCore] SMQ2 catalog version=%s stories=%d chapters=%d tasks=%d points=%d events=%d sessions=%d warnings=%d errors=%d",
        tostring(summary.catalogVersion), summary.storyCount, summary.chapterCount, summary.taskCount,
        summary.pointCount, summary.eventCount, summary.sessionCount, summary.warningCount, summary.errorCount
    ))
end

SMQ.Modules.diagnostics = {
    loaded = true,
}
