local Guide = _G.SoloAdventureGuide
local assets = Guide.AdventureGuideAssets

local ActivityLayout = {}
Guide.AdventureGuideActivityLayout = ActivityLayout

local INSTANCE_SELECT_METRICS = {
    width = 748,
    height = 367,
    columns = 4,
    cardWidth = 174,
    cardHeight = 96,
    gap = 15,
    scrollable = true,
}

local EXPANSION_LABELS = {
    [0] = "经典旧世",
    [1] = "燃烧的远征",
    [2] = "巫妖王之怒",
}

local PAGE_TITLES = {
    dungeons = "地下城",
    raids = "团队副本",
}

local function setAtlasRegion(texture, coordinates)
    texture:SetTexture(assets.atlas)
    texture:SetTexCoord(unpack(coordinates))
end

function ActivityLayout:GetInstanceEntries(pageKey)
    local instanceData = Guide.AdventureGuideInstanceData
    if instanceData and instanceData.GetActivityCardsForPage then
        return instanceData:GetActivityCardsForPage(pageKey)
    end
    return {}
end

function ActivityLayout:FilterEntriesByExpansion(entries, expansionLevel)
    if expansionLevel == nil then
        return entries
    end
    local filtered = {}
    for _, entry in ipairs(entries) do
        if entry.expansionLevel == expansionLevel then
            filtered[#filtered + 1] = entry
        end
    end
    return filtered
end

function ActivityLayout:GetInstanceSelectMetrics()
    return INSTANCE_SELECT_METRICS
end

function ActivityLayout:IsInstancePage(pageKey)
    return pageKey == "dungeons" or pageKey == "raids"
end

function ActivityLayout:GetWidgetNames(pageKey)
    local suffix = pageKey == "raids" and "Raids" or "Dungeons"
    local prefix = "SoloAdventureGuide" .. suffix
    return {
        expansionDropdown = prefix .. "ExpansionDropdown",
        scrollFrame = prefix .. "ScrollFrame",
        difficultyDropdown = prefix .. "DifficultyDropdown",
    }
end

function ActivityLayout:GetDefaultExpansionForLevel(playerLevel)
    playerLevel = tonumber(playerLevel) or 1
    if playerLevel <= 60 then
        return 0
    elseif playerLevel <= 70 then
        return 1
    end
    return 2
end

function ActivityLayout:ResolveExpansionSelection(playerLevel, currentExpansion, isManualSelection)
    if isManualSelection then
        return currentExpansion
    end
    return self:GetDefaultExpansionForLevel(playerLevel)
end

function ActivityLayout:GetCardGridPosition(index)
    local offset = index - 1
    return offset % INSTANCE_SELECT_METRICS.columns, math.floor(offset / INSTANCE_SELECT_METRICS.columns)
end

local function createCard(parent)
    local card = CreateFrame("Button", nil, parent)
    card:SetWidth(INSTANCE_SELECT_METRICS.cardWidth)
    card:SetHeight(INSTANCE_SELECT_METRICS.cardHeight)

    card.art = card:CreateTexture(nil, "BACKGROUND")
    card.art:SetAllPoints(card)
    card.art:SetTexCoord(0, 0.68359375, 0, 0.7421875)

    card.frame = card:CreateTexture(nil, "ARTWORK")
    card.frame:SetAllPoints(card)

    card.highlight = card:CreateTexture(nil, "HIGHLIGHT")
    card.highlight:SetAllPoints(card)
    card.highlight:SetBlendMode("ADD")
    setAtlasRegion(card.highlight, assets.dungeonCard.highlight)

    card.name = card:CreateFontString(nil, "OVERLAY", "QuestTitleFontBlackShadow")
    card.name:SetPoint("TOP", card, "TOP", 0, -15)
    card.name:SetWidth(150)
    card.name:SetJustifyH("CENTER")

    card.level = card:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    card.level:SetPoint("BOTTOMLEFT", card, "BOTTOMLEFT", 7, 7)
    card.level:Hide()

    card:SetScript("OnEnter", function(self)
        if self.entry then
            GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
            GameTooltip:SetText(self.entry.name)
            GameTooltip:AddLine(self.entry.levelLabel, 0.8, 0.8, 0.8)
            GameTooltip:Show()
        end
    end)
    card:SetScript("OnLeave", function()
        GameTooltip:Hide()
    end)
    return card
end

local function setupCard(card, entry, index, onSelect)
    local column, row = ActivityLayout:GetCardGridPosition(index)
    card:ClearAllPoints()
    card:SetPoint("TOPLEFT", card:GetParent(), "TOPLEFT",
        column * (INSTANCE_SELECT_METRICS.cardWidth + INSTANCE_SELECT_METRICS.gap),
        -row * (INSTANCE_SELECT_METRICS.cardHeight + INSTANCE_SELECT_METRICS.gap))
    card.entry = entry
    if not card.art:SetTexture(entry.backgroundTexture) then
        card.art:SetTexture("Interface\\LFGFrame\\UI-LFG-BACKGROUND-DUNGEONWALL")
    end
    setAtlasRegion(card.frame, assets.dungeonCard.normal)
    card.name:SetText(entry.name)
    card:SetScript("OnClick", function(self)
        onSelect(self.entry)
    end)
    card:Show()
end

local function expansionLabel(expansionLevel)
    return expansionLevel == nil and "所有资料片" or (EXPANSION_LABELS[expansionLevel] or "所有资料片")
end

local function buildInstanceGrid(parent, page)
    local widgetNames = ActivityLayout:GetWidgetNames(page.key)
    local playerLevel = type(UnitLevel) == "function" and UnitLevel("player") or 80
    local renderer = {
        page = page,
        selectedExpansion = ActivityLayout:GetDefaultExpansionForLevel(playerLevel),
        hasManualExpansion = false,
        cardPool = {},
    }

    renderer.background = parent:CreateTexture(nil, "BACKGROUND")
    renderer.background:SetTexture(assets.instanceSelectBackground)
    renderer.background:SetTexCoord(0, 0.763671875, 0, 0.82421875)
    renderer.background:SetPoint("TOPLEFT", parent, "TOPLEFT", 3, -1)
    renderer.background:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -3, 0)

    renderer.title = parent:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    renderer.title:SetPoint("TOPLEFT", parent, "TOPLEFT", 20, -15)
    renderer.title:SetText(PAGE_TITLES[page.key] or page.title)

    renderer.dropdown = CreateFrame("Frame", widgetNames.expansionDropdown, parent, "UIDropDownMenuTemplate")
    renderer.dropdown:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -24, -10)
    UIDropDownMenu_SetWidth(renderer.dropdown, 160)

    renderer.scroll = CreateFrame("ScrollFrame", widgetNames.scrollFrame, parent, "UIPanelScrollFrameTemplate")
    renderer.scroll:SetWidth(INSTANCE_SELECT_METRICS.width)
    renderer.scroll:SetHeight(INSTANCE_SELECT_METRICS.height)
    renderer.scroll:SetPoint("TOPLEFT", parent, "TOPLEFT", 14, -50)

    renderer.grid = CreateFrame("Frame", nil, renderer.scroll)
    renderer.grid:SetWidth(INSTANCE_SELECT_METRICS.width)
    renderer.scroll:SetScrollChild(renderer.grid)

    function renderer:Refresh()
        self.background:SetTexture(assets.instanceSelectBackgrounds[self.selectedExpansion]
            or assets.instanceSelectBackground)
        local entries = ActivityLayout:FilterEntriesByExpansion(
            ActivityLayout:GetInstanceEntries(self.page.key), self.selectedExpansion)
        local rows = math.max(1, math.ceil(#entries / INSTANCE_SELECT_METRICS.columns))
        self.grid:SetHeight(math.max(INSTANCE_SELECT_METRICS.height,
            rows * INSTANCE_SELECT_METRICS.cardHeight + (rows - 1) * INSTANCE_SELECT_METRICS.gap))
        self.scroll:SetVerticalScroll(0)

        for index, card in ipairs(self.cardPool) do
            card:Hide()
            card:SetParent(self.grid)
        end
        for index, entry in ipairs(entries) do
            local card = self.cardPool[index]
            if not card then
                card = createCard(self.grid)
                self.cardPool[index] = card
            end
            setupCard(card, entry, index, function(selectedEntry)
                self:ShowDetails(selectedEntry)
            end)
        end
        UIDropDownMenu_SetText(self.dropdown, expansionLabel(self.selectedExpansion))
    end

    function renderer:ShowList()
        if self.detailView then
            Guide.AdventureGuideDetailView:SelectBreadcrumb(self.detailView.state, 1)
            Guide.AdventureGuideDetailView:Hide(self.detailView)
        end
        self.background:Show()
        self.scroll:Show()
        self.dropdown:Show()
        self.title:Show()
        self.title:SetText(PAGE_TITLES[self.page.key] or self.page.title)
    end

    function renderer:ShowDetails(card)
        if not self.detailView then
            return
        end
        self.background:Hide()
        self.scroll:Hide()
        self.dropdown:Hide()
        self.title:Hide()
        Guide.AdventureGuideDetailView:Show(self.detailView, card)
    end

    local contentFrame = parent:GetParent()
    local rootFrame = contentFrame and contentFrame:GetParent()
    renderer.detailView = Guide.AdventureGuideDetailView:Build(parent, {
        pageKey = page.key,
        rootFrame = rootFrame,
        difficultyDropdownName = widgetNames.difficultyDropdown,
        onBack = function()
            renderer:ShowList()
        end,
    })

    UIDropDownMenu_Initialize(renderer.dropdown, function(_, level)
        for expansionLevel = 0, 2 do
            local info = UIDropDownMenu_CreateInfo()
            info.text = expansionLabel(expansionLevel)
            info.checked = renderer.selectedExpansion == expansionLevel
            info.func = function()
                renderer.selectedExpansion = expansionLevel
                renderer.hasManualExpansion = true
                renderer:Refresh()
            end
            UIDropDownMenu_AddButton(info, level)
        end
    end)
    renderer.levelWatcher = CreateFrame("Frame", nil, parent)
    renderer.levelWatcher:RegisterEvent("PLAYER_LEVEL_UP")
    renderer.levelWatcher:SetScript("OnEvent", function(_, _, newLevel)
        newLevel = tonumber(newLevel)
            or (type(UnitLevel) == "function" and UnitLevel("player"))
        renderer.selectedExpansion = ActivityLayout:ResolveExpansionSelection(
            newLevel, renderer.selectedExpansion, renderer.hasManualExpansion)
        renderer:Refresh()
    end)
    renderer:Refresh()
    return renderer
end

function ActivityLayout:Build(parent, page)
    if self:IsInstancePage(page.key) then
        return buildInstanceGrid(parent, page)
    end

    local title = parent:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    title:SetPoint("CENTER", parent, "CENTER", 0, 0)
    title:SetText(page.title)
end
