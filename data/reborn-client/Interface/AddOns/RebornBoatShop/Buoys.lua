-- RebornBoatShop (SHIPA3): flag markers for the sea-route buoys on the world map and the minimap,
-- and the round boat button beside the minimap.

local ART = "Interface\\AddOns\\RebornBoatShop\\art\\"
local ZONES = RebornBoatShopZones       -- Zones.lua: art name -> { map, left, right, top, bottom }

-- Same places as the buoys of mod-reborn-boat (PORTS). +x is north, +y is west.
local BUOYS = {
    { map = 0, x = -8303, y = 1602, zh = "暴风城港口航标", en = "Stormwind Harbor buoy" },
    { map = 0, x = -14298, y = 800, zh = "藏宝海湾航标", en = "Booty Bay buoy" },
    { map = 1, x = -1020, y = -3994, zh = "棘齿城航标", en = "Ratchet buoy" },
    { map = 12900, x = -90, y = 0, zh = "返航航标", en = "Return buoy", back = true },
}

-- yards across the minimap at zoom 0..5, outdoors
local DIAMETER = { [0] = 466.6667, 400, 333.3333, 266.6667, 200, 133.3333 }

local function DB() return RebornBoatShopDB end

-- marker styles: texture, and where the foot of the pole is (from the left, from the bottom)
local STYLES = {
    { zh = "阵营旗子", en = "faction flag", fx = 0.25, fy = 0.20, size = 28 },
    { zh = "红色船锚", en = "red anchor", fx = 0.50, fy = 0.50, size = 22, texture = ART .. "anchor" },
    { zh = "红色三角旗", en = "red pennant", fx = 0.23, fy = 0.02, size = 22, texture = ART .. "flag" },
}

local function Style()
    return STYLES[(DB() and DB().style) or 1] or STYLES[1]
end

local function Texture()
    local style = Style()
    if style.texture then return style.texture end
    -- the game's own battleground flags
    local side = UnitFactionGroup("player") == "Horde" and "Horde" or "Alliance"
    return "Interface\\WorldStateFrame\\" .. side .. "Flag"
end

local worldPins, miniPins, button = {}, {}, nil
local here = {}                       -- { map, x, y } of the player when it can be told

local function Zh() return not DB() or DB().lang ~= "en" end

local function Distance(b)
    if here.map ~= b.map then return end
    return math.sqrt((b.x - here.x) ^ 2 + (b.y - here.y) ^ 2)
end

local function Tooltip(self)
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine(Zh() and self.buoy.zh or self.buoy.en, 1, 0.82, 0)
    local d = Distance(self.buoy)
    if d then
        GameTooltip:AddLine(string.format(Zh() and "约 %d 码" or "about %d yd", d), 1, 1, 1)
    end
    local sail = Zh() and "开船到光柱旁停几秒即可启航" or "Stop your boat beside it for a few seconds to set sail"
    if self.buoy.back then
        sail = Zh() and "开船到光柱旁停几秒即可返航" or "Stop your boat beside it for a few seconds to sail home"
    end
    GameTooltip:AddLine(sail,
        0.7, 0.8, 0.85)
    GameTooltip:Show()
end

local function Flag(parent, size, buoy)
    local pin = CreateFrame("Button", nil, parent)
    pin:SetWidth(size)
    pin:SetHeight(size)
    local t = pin:CreateTexture(nil, "OVERLAY")
    t:SetAllPoints(pin)
    pin.icon = t
    pin.buoy = buoy
    pin:SetScript("OnEnter", Tooltip)
    pin:SetScript("OnLeave", function() GameTooltip:Hide() end)
    pin:Hide()
    return pin
end

---------------------------------------------------------------------------------------------------------------------
-- world map

local function UpdateWorldMap()
    if not WorldMapFrame or not WorldMapFrame:IsShown() then return end
    local zone = ZONES[GetMapInfo() or ""]
    local level = GetCurrentMapDungeonLevel and GetCurrentMapDungeonLevel() or 0
    for i, buoy in ipairs(BUOYS) do
        local pin = worldPins[i]
        if not pin then
            pin = Flag(WorldMapButton, 22, buoy)
            pin:SetFrameLevel(WorldMapButton:GetFrameLevel() + 5)
            worldPins[i] = pin
        end
        local shown = false
        if zone and zone[1] == buoy.map and level == 0 and not (DB() and DB().noFlags) then
            local mx = (zone[2] - buoy.y) / (zone[2] - zone[3])
            local my = (zone[4] - buoy.x) / (zone[4] - zone[5])
            if mx >= 0 and mx <= 1 and my >= 0 and my <= 1 then
                local style = Style()
                pin:SetWidth(style.size)
                pin:SetHeight(style.size)
                pin.icon:SetTexture(Texture())
                pin:ClearAllPoints()
                -- the foot of the pole stands on the spot
                pin:SetPoint("BOTTOMLEFT", WorldMapDetailFrame, "TOPLEFT",
                    mx * WorldMapDetailFrame:GetWidth() - style.fx * style.size,
                    -my * WorldMapDetailFrame:GetHeight() - style.fy * style.size)
                shown = true
            end
        end
        if shown then pin:Show() else pin:Hide() end
    end
end

---------------------------------------------------------------------------------------------------------------------
-- where am I, and the minimap

local function Locate()
    here.map = nil
    local x, y = GetPlayerMapPosition("player")
    local open = WorldMapFrame and WorldMapFrame:IsShown()
    if (x == 0 and y == 0) and not open then
        SetMapToCurrentZone()
        x, y = GetPlayerMapPosition("player")
    end
    if x == 0 and y == 0 then return end
    local zone = ZONES[GetMapInfo() or ""]
    if not zone then return end
    -- with the world map open on some other place the position reads 0, 0 and was dropped above
    here.map = zone[1]
    here.y = zone[2] - x * (zone[2] - zone[3])
    here.x = zone[4] - y * (zone[4] - zone[5])
end

local function UpdateMinimap()
    Locate()
    local nearest, best
    for i, buoy in ipairs(BUOYS) do
        local d = Distance(buoy)
        if d and (not best or d < best) then nearest, best = i, d end
    end
    local radius = (DIAMETER[Minimap:GetZoom()] or DIAMETER[0]) / 2
    local pixels = Minimap:GetWidth() / 2
    for i, buoy in ipairs(BUOYS) do
        local pin = miniPins[i]
        if not pin then
            pin = Flag(Minimap, 16, buoy)
            pin:SetFrameLevel(Minimap:GetFrameLevel() + 5)
            miniPins[i] = pin
        end
        local d = Distance(buoy)
        -- every buoy in range; beyond the rim only the nearest one, pointing the way
        if d and not (DB() and DB().noFlags) and (d < radius or i == nearest) then
            local east, north = here.y - buoy.y, buoy.x - here.x
            if GetCVar("rotateMinimap") == "1" and GetPlayerFacing then
                local f = GetPlayerFacing() or 0
                east, north = east * math.cos(f) + north * math.sin(f), north * math.cos(f) - east * math.sin(f)
            end
            local k = pixels / radius
            if d > radius * 0.92 then k = pixels * 0.92 / d end
            pin:ClearAllPoints()
            pin.icon:SetTexture(Texture())
            pin:SetPoint("CENTER", Minimap, "CENTER", east * k, north * k)
            pin:Show()
        else
            pin:Hide()
        end
    end
end

---------------------------------------------------------------------------------------------------------------------
-- the round button

local function PlaceButton()
    local angle = math.rad(DB().angle or 200)
    local r = Minimap:GetWidth() / 2 + 10
    button:ClearAllPoints()
    button:SetPoint("CENTER", Minimap, "CENTER", math.cos(angle) * r, math.sin(angle) * r)
end

local function BuildButton()
    button = CreateFrame("Button", "RebornBoatShopMinimapButton", Minimap)
    button:SetWidth(31)
    button:SetHeight(31)
    button:SetFrameStrata("MEDIUM")
    button:SetFrameLevel(Minimap:GetFrameLevel() + 8)
    local icon = button:CreateTexture(nil, "BACKGROUND")
    icon:SetTexture(ART .. "button")
    icon:SetWidth(21)
    icon:SetHeight(21)
    icon:SetPoint("TOPLEFT", button, "TOPLEFT", 6, -5)
    local border = button:CreateTexture(nil, "OVERLAY")
    border:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
    border:SetWidth(53)
    border:SetHeight(53)
    border:SetPoint("TOPLEFT", button, "TOPLEFT", 0, 0)
    button:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")
    button:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    button:RegisterForDrag("LeftButton")
    button:SetScript("OnClick", function(_, mouse)
        if mouse == "RightButton" and IsShiftKeyDown() then
            DB().style = ((DB().style or 1) % #STYLES) + 1
            DB().noFlags = nil
            UpdateMinimap()
            UpdateWorldMap()
            DEFAULT_CHAT_FRAME:AddMessage("|cffffd100RebornBoatShop|r " ..
                (Zh() and ("航标图标：" .. Style().zh) or ("Buoy marker: " .. Style().en)))
        elseif mouse == "RightButton" then
            DB().noFlags = not DB().noFlags or nil
            UpdateMinimap()
            UpdateWorldMap()
            DEFAULT_CHAT_FRAME:AddMessage("|cffffd100RebornBoatShop|r " ..
                (DB().noFlags and (Zh() and "航标旗子已隐藏。" or "Buoy flags hidden.")
                    or (Zh() and "航标旗子已显示。" or "Buoy flags shown.")))
        else
            RebornBoatShop_Toggle()
        end
    end)
    button:SetScript("OnDragStart", function(self)
        self:SetScript("OnUpdate", function()
            local x, y = GetCursorPosition()
            local scale = Minimap:GetEffectiveScale()
            local cx, cy = Minimap:GetCenter()
            DB().angle = math.deg(math.atan2(y / scale - cy, x / scale - cx))
            PlaceButton()
        end)
    end)
    button:SetScript("OnDragStop", function(self) self:SetScript("OnUpdate", nil) end)
    button:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_LEFT")
        GameTooltip:AddLine(Zh() and "购船图鉴" or "Boat Catalog", 1, 0.82, 0)
        GameTooltip:AddLine(Zh() and "左键打开 · 右键显示/隐藏航标 · Shift+右键换图标 · 拖动换位置"
            or "Left: open - Right: show/hide buoys - Shift+right: marker style - Drag to move", 1, 1, 1)
        GameTooltip:Show()
    end)
    button:SetScript("OnLeave", function() GameTooltip:Hide() end)
    PlaceButton()
end

---------------------------------------------------------------------------------------------------------------------

local driver = CreateFrame("Frame")
local wait = 0
driver:RegisterEvent("PLAYER_LOGIN")
driver:RegisterEvent("WORLD_MAP_UPDATE")
driver:SetScript("OnEvent", function(_, event)
    local ok, err = pcall(function()
        if event == "PLAYER_LOGIN" then
            if DB() then BuildButton() end
        else
            UpdateWorldMap()
        end
    end)
    if not ok then DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop|r " .. tostring(err)) end
end)
local failed
driver:SetScript("OnUpdate", function(_, elapsed)
    wait = wait + elapsed
    if wait < 0.2 or failed or not button then return end
    wait = 0
    local ok, err = pcall(function()
        UpdateMinimap()
        UpdateWorldMap()
    end)
    if not ok then
        failed = true           -- say it once, not five times a second
        DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop|r " .. tostring(err))
    end
end)
