-- CQM1 safe defaults. A deployment-local config loaded earlier may override it.

if rawget(_G, "CQM_NATIVE_MARKER_CONFIG") == nil then
    _G.CQM_NATIVE_MARKER_CONFIG = {
        Enabled = false,
        Mode = "OFF",
        LogLevel = "INFO",
        RefreshDebounceMs = 100,
        RefreshRatePerSecond = 5,
        AllowGuidLow = {},
        CapabilityScope = "CHARACTER",
        CapabilityGuidLow = {},
        CapabilityAccountId = {},
    }
end

return _G.CQM_NATIVE_MARKER_CONFIG
