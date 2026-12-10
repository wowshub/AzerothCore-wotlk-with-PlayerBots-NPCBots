-- RebornBoatShop (NAVAL4E): enemy ships on the minimap and on the sea chart (world map of the Endless Sea).
-- mod-reborn-boat sends once a second:  FOES bx:by <TAB> dx:dy:kind:id;...
--   bx:by  your boat's world position; dx:dy  yards from your boat (+X north, +Y west); kind 0 raider, 1 gunboat,
--   2 flagship; id  the ship's unit counter (gives each ship a steady number 1, 2, 3 ...). Nearest first; empty = none.
-- RebornBoatFoes keeps the list for the expedition panel ("nearest ship, N yards").

local PREFIX = "RBSHIP"
local ART = "Interface\\AddOns\\RebornBoatShop\\art\\"
local WHITE = "Interface\\Buttons\\WHITE8X8"
local failed = false
local MAXDOTS = 14
local RADIUS = { [0] = 233.33, 200, 166.67, 133.33, 100, 66.67 }   -- yards from the minimap centre to its edge, outdoors
local COLORS = { [0] = { 1, 0.15, 0.1 }, { 1, 0.6, 0.1 }, { 0.8, 0.3, 1 }, { 0.2, 0.85, 1 } }    -- 3: own team (arena)
local SIZES = { [0] = 7, 7, 11, 7 }
local KINDS = {
    zh = { [0] = "劫掠船", "炮艇", "旗舰", "队友" },
    en = { [0] = "Raider", "Gunboat", "Flagship", "Ally" },
}

RebornBoatFoes = { list = {}, at = 0 }
local numbers, nextNumber = {}, 1

local function Lang() return RebornBoatShopDB and RebornBoatShopDB.lang == "en" and "en" or "zh" end

function RebornBoatFoes.Reset() numbers, nextNumber = {}, 1 end

local dots, pins = {}, {}
local function Dot(i)
    if dots[i] then return dots[i] end
    local f = CreateFrame("Frame", nil, Minimap)
    f:SetFrameStrata("HIGH"); f:SetFrameLevel(Minimap:GetFrameLevel() + 8)
    f:SetWidth(8); f:SetHeight(8)
    f.tex = f:CreateTexture(nil, "OVERLAY"); f.tex:SetTexture(WHITE); f.tex:SetAllPoints()
    f.edge = f:CreateTexture(nil, "BACKGROUND"); f.edge:SetTexture(WHITE); f.edge:SetVertexColor(0, 0, 0, 1)
    f.edge:SetPoint("TOPLEFT", -1, 1); f.edge:SetPoint("BOTTOMRIGHT", 1, -1)
    f:Hide()
    dots[i] = f
    return f
end

local function Compass(dx, dy)
    local east, north = -dy, dx
    local a = math.deg(math.atan2(east, north)) % 360
    local names = { "北", "东北", "东", "东南", "南", "西南", "西", "西北" }
    if Lang() == "en" then names = { "N", "NE", "E", "SE", "S", "SW", "W", "NW" } end
    return names[math.floor((a + 22.5) / 45) % 8 + 1]
end
RebornBoatFoes.Compass = Compass

local function Redraw()
    local list = RebornBoatFoes.list
    local stale = GetTime() - RebornBoatFoes.at > 3
    local radiusYards = RADIUS[Minimap:GetZoom() or 0] or 233.33
    local pixels = Minimap:GetWidth() / 2 - 4
    local rotate = GetCVar("rotateMinimap") == "1"
    local facing = rotate and GetPlayerFacing and GetPlayerFacing() or 0
    local cs, sn = math.cos(facing), math.sin(facing)
    for i = 1, MAXDOTS do
        local d, e = Dot(i), list[i]
        if e and not stale then
            local x, y = -e.dy, e.dx                      -- screen axes: right = east, up = north
            if rotate then x, y = x * cs + y * sn, -x * sn + y * cs end
            local dist = math.sqrt(x * x + y * y)
            local scale = pixels / radiusYards
            local px, py, far = x * scale, y * scale, false
            if dist > radiusYards * 0.96 then
                far = true
                px, py = x / dist * pixels, y / dist * pixels
            end
            local c = COLORS[e.kind] or COLORS[0]
            d.tex:SetVertexColor(c[1], c[2], c[3], far and 0.6 or 1)
            local size = (SIZES[e.kind] or 7) * (far and 0.8 or 1)
            d:SetWidth(size); d:SetHeight(size)
            d:ClearAllPoints(); d:SetPoint("CENTER", Minimap, "CENTER", px, py)
            d:Show()
        else
            d:Hide()
        end
    end
end

-- the sea chart: Zones.lua gives the bounds of the art "RebornSea" (map, left, right, top, bottom in world yards)
local function Pin(i)
    if pins[i] then return pins[i] end
    local p = CreateFrame("Button", nil, WorldMapButton)
    p:SetFrameLevel(WorldMapButton:GetFrameLevel() + 6)
    p:SetWidth(22); p:SetHeight(22)
    p.icon = p:CreateTexture(nil, "ARTWORK"); p.icon:SetTexture(ART .. "FoePin"); p.icon:SetAllPoints()
    p.num = p:CreateFontString(nil, "OVERLAY")
    p.num:SetFont(STANDARD_TEXT_FONT or "Fonts\\FRIZQT__.TTF", 12, "OUTLINE")
    p.num:SetPoint("CENTER", 0, 0)
    p:SetScript("OnEnter", function(self)
        local e = self.foe
        if not e then return end
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        if e.kind == 3 then GameTooltip:AddLine(KINDS[Lang()][3], 0.3, 0.85, 1)
        else GameTooltip:AddLine("#" .. (self.n or "?") .. " " .. (KINDS[Lang()][e.kind] or "?"), 1, 0.3, 0.2) end
        GameTooltip:AddLine(string.format(Lang() == "en" and "%d yd from your boat" or "距离你的船 %d 码", e.dist), 1, 1, 1)
        GameTooltip:Show()
    end)
    p:SetScript("OnLeave", function() GameTooltip:Hide() end)
    p:Hide()
    pins[i] = p
    return p
end

local function RedrawChart()
    local open = WorldMapFrame and WorldMapFrame:IsShown()
    local zone = RebornBoatShopZones and RebornBoatShopZones[GetMapInfo() or ""]
    local list = RebornBoatFoes.list
    local ok = open and zone and (zone[1] == 12900 or zone[1] == 12901) and GetTime() - RebornBoatFoes.at <= 3
    for i = 1, MAXDOTS do
        local e, p = list[i], ok and Pin(i) or pins[i]
        if p then
            if ok and e then
                local mx = (zone[2] - e.y) / (zone[2] - zone[3])
                local my = (zone[4] - e.x) / (zone[4] - zone[5])
                if mx >= 0 and mx <= 1 and my >= 0 and my <= 1 then
                    p.foe, p.n = e, e.n
                    local ally = e.kind == 3
                    p.num:SetText(not ally and e.n or "")
                    if ally then
                        p.icon:SetTexture(WHITE); p.icon:SetVertexColor(COLORS[3][1], COLORS[3][2], COLORS[3][3], 1)
                    else
                        p.icon:SetTexture(ART .. "FoePin"); p.icon:SetVertexColor(1, 1, 1, 1)
                    end
                    local size = ally and 11 or e.kind == 2 and 28 or 22
                    p:SetWidth(size); p:SetHeight(size)
                    p:ClearAllPoints()
                    p:SetPoint("CENTER", WorldMapDetailFrame, "TOPLEFT", mx * WorldMapDetailFrame:GetWidth(), -my * WorldMapDetailFrame:GetHeight())
                    p:Show()
                else
                    p:Hide()
                end
            else
                p:Hide()
            end
        end
    end
end

local function OnServer(msg)
    local bx, by, rest = msg:match("^FOES\t(-?%d+):(-?%d+)\t?(.*)$")
    if not bx then return end
    bx, by = tonumber(bx), tonumber(by)
    local list = {}
    for dx, dy, kind, id in rest:gmatch("(-?%d+):(-?%d+):(%d):(%d+)") do
        local x, y = tonumber(dx), tonumber(dy)
        id = tonumber(id)
        if kind ~= "3" and not numbers[id] then numbers[id] = nextNumber; nextNumber = nextNumber + 1 end
        table.insert(list, { dx = x, dy = y, kind = tonumber(kind), dist = math.sqrt(x * x + y * y),
            x = bx + x, y = by + y, id = id, n = numbers[id] })
    end
    if #list == 0 then RebornBoatFoes.Reset() end
    RebornBoatFoes.list = list
    RebornBoatFoes.at = GetTime()
    Redraw()
    RedrawChart()
end

local clock = CreateFrame("Frame")
clock:RegisterEvent("CHAT_MSG_ADDON")
clock:SetScript("OnEvent", function(_, _, prefix, msg, _, sender)
    if failed or prefix ~= PREFIX or sender ~= UnitName("player") then return end
    local ok, err = pcall(OnServer, msg or "")
    if not ok then failed = true; DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop foes|r " .. tostring(err)) end
end)
local since = 0
clock:SetScript("OnUpdate", function(_, elapsed)
    since = since + elapsed
    if since < 0.1 or failed then return end
    since = 0
    local ok, err = pcall(function() Redraw(); RedrawChart() end)
    if not ok then failed = true; DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop foes|r " .. tostring(err)) end
end)
