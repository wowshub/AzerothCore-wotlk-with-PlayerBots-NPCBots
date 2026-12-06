local Guide = _G.SoloAdventureGuide

local Tabs = {}
Guide.AdventureGuideDetailTabs = Tabs

local DEFINITIONS = {
    {
        key = "overview", title = "总览",
        selectedIcon = {0.90234375, 0.99609375, 0.26953125, 0.31152344},
        normalIcon = {0.85546875, 0.94921875, 0.52441406, 0.56640625},
    },
    {
        key = "loot", title = "战利品",
        selectedIcon = {0.6328125, 0.7265625, 0.61816406, 0.66015625},
        normalIcon = {0.73046875, 0.82421875, 0.61816406, 0.66015625},
    },
    {
        key = "abilities", title = "技能",
        selectedIcon = {0.806640625, 0.8984375, 0.70703125, 0.748046875},
        normalIcon = {0.904296875, 0.99609375, 0.70703125, 0.748046875},
    },
}

function Tabs:GetDefinitions()
    return DEFINITIONS
end

function Tabs:GetDefaultKey()
    return "overview"
end

function Tabs:ResolveModeForBoss(currentMode, boss)
    if not boss and currentMode == "abilities" then
        return "overview"
    end
    return currentMode or self:GetDefaultKey()
end

local function setAtlasRegion(texture, coordinates)
    texture:SetTexture(Guide.AdventureGuideAssets.atlas)
    texture:SetTexCoord(unpack(coordinates))
end

function Tabs:Build(parent, onSelect)
    local metrics = Guide.AdventureGuideDetailLayout:GetMetrics().modeTab
    local buttons = {}
    local previous
    for index, definition in ipairs(DEFINITIONS) do
        local button = CreateFrame("Button", nil, parent)
        button:SetWidth(metrics.width)
        button:SetHeight(metrics.height)
        if previous then
            button:SetPoint("TOP", previous, "BOTTOM", 0, metrics.gap)
        else
            button:SetPoint("TOPLEFT", parent, "TOPRIGHT", -4, -35)
        end

        button.background = button:CreateTexture(nil, "BACKGROUND")
        button.background:SetAllPoints(button)
        setAtlasRegion(button.background, Guide.AdventureGuideAssets.detailTab.normal)

        button.highlight = button:CreateTexture(nil, "HIGHLIGHT")
        button.highlight:SetAllPoints(button)
        button.highlight:SetBlendMode("ADD")
        setAtlasRegion(button.highlight, Guide.AdventureGuideAssets.detailTab.highlight)

        button.icon = button:CreateTexture(nil, "ARTWORK")
        button.icon:SetWidth(48)
        button.icon:SetHeight(43)
        button.icon:SetPoint("CENTER", button, "CENTER", 0, 0)
        setAtlasRegion(button.icon, definition.normalIcon)

        button.definition = definition
        button:SetScript("OnClick", function(self)
            onSelect(self.definition.key)
        end)
        button:SetScript("OnEnter", function(self)
            GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
            GameTooltip:SetText(self.definition.title)
            GameTooltip:Show()
        end)
        button:SetScript("OnLeave", function()
            GameTooltip:Hide()
        end)
        buttons[index] = button
        previous = button
    end
    self:Refresh(buttons, self:GetDefaultKey())
    return buttons
end

function Tabs:Refresh(buttons, selectedKey)
    for _, button in ipairs(buttons or {}) do
        local selected = button.definition.key == selectedKey
        setAtlasRegion(button.background, selected
            and Guide.AdventureGuideAssets.detailTab.selected
            or Guide.AdventureGuideAssets.detailTab.normal)
        setAtlasRegion(button.icon, selected
            and button.definition.selectedIcon
            or button.definition.normalIcon)
    end
end
