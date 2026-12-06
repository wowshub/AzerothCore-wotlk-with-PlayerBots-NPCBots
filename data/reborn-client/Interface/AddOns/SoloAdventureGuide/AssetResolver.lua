local Guide = _G.SoloAdventureGuide

local AssetResolver = {
    root = "Interface\\AddOns\\SoloAdventureGuide\\Textures\\",
}
Guide.AssetResolver = AssetResolver

local function normalizedKey(value)
    local key = tostring(value or ""):gsub("/", "\\")
    key = key:gsub("^[/\\]+", "")
    if key == "" or key:find("..", 1, true) then
        return nil
    end
    return key
end
function AssetResolver:IsNativePath(value)
    return type(value) == "string"
        and value:match("^Interface\\") ~= nil
end

function AssetResolver:Resolve(value)
    if type(value) ~= "string" or value == "" then
        return value
    end
    if self:IsNativePath(value) then
        return value:gsub("/", "\\")
    end
    local key = normalizedKey(value)
    if not key then
        return nil
    end
    return self.root .. key
end

function AssetResolver:Relative(value)
    if type(value) ~= "string" then
        return value
    end
    local normalized = value:gsub("/", "\\")
    if normalized:sub(1, #self.root) == self.root then
        return normalized:sub(#self.root + 1)
    end
    return normalizedKey(normalized)
end
