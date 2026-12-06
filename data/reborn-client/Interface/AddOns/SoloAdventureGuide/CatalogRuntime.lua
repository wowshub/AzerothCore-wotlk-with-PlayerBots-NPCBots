local Guide = _G.SoloAdventureGuide
local resolver = Guide.AssetResolver

local ASSET_FIELDS = {
    image = true,
    fallbackImage = true,
    fallback_image = true,
    portrait = true,
    background = true,
    texture = true,
}
local function copyCatalog(value, key)
    if type(value) ~= "table" then
        if ASSET_FIELDS[key] and type(value) == "string" then
            return resolver:Resolve(value)
        end
        return value
    end
    local result = {}
    for childKey, childValue in pairs(value) do
        result[childKey] = copyCatalog(childValue, childKey)
    end
    return result
end

Guide.AdventureGuideCatalog = copyCatalog(Guide.GeneratedCatalog or {})

for encounterId, assetKey in pairs(
    Guide.AdventureGuideBossPortraitIndex or {}
) do
    Guide.AdventureGuideBossPortraitIndex[encounterId] =
        resolver:Resolve(assetKey)
end

Guide.CatalogRuntime = {
    raw = Guide.GeneratedCatalog,
    resolved = Guide.AdventureGuideCatalog,
}
