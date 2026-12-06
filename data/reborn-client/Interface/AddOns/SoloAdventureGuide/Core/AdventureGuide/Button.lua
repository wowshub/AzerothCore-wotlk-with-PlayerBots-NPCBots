local Guide = _G.SoloAdventureGuide
local assets = Guide.AdventureGuideAssets

local AdventureGuideButton = {}
Guide.AdventureGuideButton = AdventureGuideButton

local button

function AdventureGuideButton:GetDefaultPosition()
    return "BOTTOMRIGHT", -28, 210
end

function AdventureGuideButton:RestorePosition(target)
    local saved = SoloAdventureGuideDB and SoloAdventureGuideDB.adventureGuideButtonPosition
    local point, x, y = self:GetDefaultPosition()
    if saved and saved.point and saved.x ~= nil and saved.y ~= nil then
        point, x, y = saved.point, saved.x, saved.y
    end
    target:ClearAllPoints()
    target:SetPoint(point, UIParent, point, x, y)
end

function AdventureGuideButton:SavePosition(target)
    local point, _, relativePoint, x, y = target:GetPoint(1)
    if point and relativePoint then
        SoloAdventureGuideDB.adventureGuideButtonPosition = {
            point = point,
            x = x,
            y = y,
        }
    end
end

function AdventureGuideButton:Build()
    if button then
        return button
    end

    button = CreateFrame("Button", "SoloAdventureGuideButton", UIParent)
    button:SetWidth(46)
    button:SetHeight(46)
    button:SetFrameStrata("MEDIUM")
    button:SetMovable(true)
    button:RegisterForDrag("LeftButton")
    self:RestorePosition(button)

    button.icon = button:CreateTexture(nil, "ARTWORK")
    button.icon:SetTexture(assets.portrait)
    button.icon:SetAllPoints(button)

    button.highlight = button:CreateTexture(nil, "HIGHLIGHT")
    button.highlight:SetTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")
    button.highlight:SetBlendMode("ADD")
    button.highlight:SetPoint("CENTER", button, "CENTER", 0, 0)
    button.highlight:SetWidth(64)
    button.highlight:SetHeight(64)

    button:SetScript("OnClick", function()
        Guide.AdventureGuide:Toggle()
    end)
    button:SetScript("OnDragStart", function(self)
        self:StartMoving()
    end)
    button:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        AdventureGuideButton:SavePosition(self)
    end)
    button:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_LEFT")
        GameTooltip:SetText("冒险手册")
        GameTooltip:AddLine("左键打开；拖动可调整位置。", 0.8, 0.8, 0.8)
        GameTooltip:Show()
    end)
    button:SetScript("OnLeave", function()
        GameTooltip:Hide()
    end)
    return button
end
