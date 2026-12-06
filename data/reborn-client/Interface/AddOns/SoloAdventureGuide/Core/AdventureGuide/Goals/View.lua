local Guide = _G.SoloAdventureGuide

local View = {}
Guide.AdventureGuideGoalsView = View

local ROUTE_LABELS = {
    home = "故乡",
    main = "主线",
    optional = "可选",
    public = "公共",
}

local function createGoalCard(parent)
    local metrics = Guide.AdventureGuideCardGrid:GetPreset("goals")
    local card = CreateFrame("Button", nil, parent)
    card:SetWidth(metrics.cardWidth)
    card:SetHeight(metrics.cardHeight)
    card:SetBackdrop({
        bgFile = "Interface\\Buttons\\WHITE8X8",
        edgeFile = "Interface\\Buttons\\WHITE8X8",
        tile = true,
        tileSize = 16,
        edgeSize = 1,
        insets = {left = 1, right = 1, top = 1, bottom = 1},
    })
    card:SetBackdropColor(0.07, 0.075, 0.095, 0.92)
    card:SetBackdropBorderColor(0.85, 0.65, 0.22, 0.85)
    card:SetBackdropColor(0.035, 0.032, 0.028, 0.90)

    card.accent = card:CreateTexture(nil, "ARTWORK")
    card.accent:SetWidth(3)
    card.accent:SetPoint("TOPLEFT", card, "TOPLEFT", 4, -5)
    card.accent:SetPoint("BOTTOMLEFT", card, "BOTTOMLEFT", 4, 5)

    card.title = card:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    card.title:SetPoint("TOPLEFT", card, "TOPLEFT", 11, -8)
    card.title:SetPoint("TOPRIGHT", card, "TOPRIGHT", -66, -8)
    card.title:SetJustifyH("LEFT")

    card.condition = card:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    card.condition:SetPoint("TOPLEFT", card, "TOPLEFT", 11, -30)
    card.condition:SetPoint("RIGHT", card, "RIGHT", -9, 0)
    card.condition:SetHeight(14)
    card.condition:SetJustifyH("LEFT")
    card.condition:SetTextColor(0.70, 0.67, 0.58)

    card.status = Guide.AdventureGuideStateBadge:Create(card)
    card.status:SetPoint("TOPRIGHT", card, "TOPRIGHT", -8, -9)

    card.progressBar = Guide.AdventureGuideProgressBar:Create(card, 210, 9)
    card.progressBar:SetPoint("BOTTOMLEFT", card, "BOTTOMLEFT", 10, 8)

    card.highlight = card:CreateTexture(nil, "HIGHLIGHT")
    card.highlight:SetAllPoints(card)
    card.highlight:SetTexture(1.00, 0.78, 0.18, 0.08)
    return card
end

local function setupGoalCard(renderer, card, item)
    card.entry = item
    card.title:SetText(item.title)
    local routeLabel = ROUTE_LABELS[item.routeKind]
    card.condition:SetText(routeLabel
        and (routeLabel .. " · " .. item.condition) or item.condition)
    card.status:SetState(item.state)
    card.progressBar:SetProgress(Guide.AdventureGuideProgressBar:BuildModel(
        item.progress.completed, item.progress.total, item.progress.state))

    local style = Guide.AdventureGuideStateBadge:GetStyle(item.state)
    card.accent:SetTexture(style.color[1], style.color[2], style.color[3], 0.95)
    card:SetBackdropBorderColor(style.color[1], style.color[2], style.color[3], 0.58)

    if renderer:CanOpen(item) then
        card:SetAlpha(1)
        card:SetScript("OnClick", function() renderer:Open(item) end)
    else
        card:SetAlpha(0.90)
        card:SetScript("OnClick", nil)
    end
    card:SetScript("OnEnter", function(owner)
        if not GameTooltip then return end
        GameTooltip:SetOwner(owner, "ANCHOR_RIGHT")
        GameTooltip:SetText(item.title)
        GameTooltip:AddLine(item.condition, 0.84, 0.80, 0.68, true)
        GameTooltip:Show()
    end)
    card:SetScript("OnLeave", function()
        if GameTooltip then GameTooltip:Hide() end
    end)
    card:Show()
end

local function createSectionHeader(parent)
    local header = CreateFrame("Frame", nil, parent)
    header:SetHeight(68)

    header.title = header:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    header.title:SetPoint("TOPLEFT", header, "TOPLEFT", 4, 0)

    header.subtitle = header:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    header.subtitle:SetPoint("TOPLEFT", header.title, "BOTTOMLEFT", 0, -2)
    header.subtitle:SetTextColor(0.58, 0.55, 0.48)

    header.summary = header:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    header.summary:SetPoint("TOPRIGHT", header, "TOPRIGHT", -4, -1)

    header.divider = header:CreateTexture(nil, "BORDER")
    header.divider:SetTexture(0.56, 0.43, 0.18, 0.52)
    header.divider:SetHeight(1)
    header.divider:SetPoint("TOPLEFT", header, "TOPLEFT", 4, -34)
    header.divider:SetPoint("RIGHT", header, "RIGHT", -4, 0)

    header.empty = header:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    header.empty:SetPoint("TOPLEFT", header, "TOPLEFT", 8, -47)
    header.empty:SetText("暂无已接入的目标")
    header.empty:SetTextColor(0.48, 0.48, 0.48)
    return header
end

local function setupSectionHeader(header, section)
    header.title:SetText(section.title)
    header.subtitle:SetText(section.subtitle)
    if section.total > 0 then
        header.summary:SetText("已完成 " .. tostring(section.completed)
            .. "/" .. tostring(section.total))
        header.empty:Hide()
    else
        header.summary:SetText("暂无目标")
        header.empty:Show()
    end
    header:Show()
end

function View:Build(parent)
    local renderer = {
        parent = parent,
        context = Guide.AdventureGuideJourneyModel:GetPlayerContext(),
        cardPool = {},
        sectionHeaderPool = {},
        filterButtons = {},
    }

    renderer.title = parent:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    renderer.title:SetPoint("TOPLEFT", parent, "TOPLEFT", 20, -15)
    renderer.title:SetText("冒险成就")

    renderer.identity = parent:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.identity:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -20, -17)

    renderer.summary = parent:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    renderer.summary:SetPoint("TOPLEFT", renderer.title, "BOTTOMLEFT", 0, -8)
    renderer.summary:SetText("总完成度")

    renderer.summaryBar = Guide.AdventureGuideProgressBar:Create(parent, 220, 14)
    renderer.summaryBar:SetPoint("LEFT", renderer.summary, "RIGHT", 10, 0)

    renderer.scroll = CreateFrame("ScrollFrame",
        "SoloAdventureGuideGoalsScrollFrame",
        parent, "UIPanelScrollFrameTemplate")
    renderer.scroll:SetPoint("TOPLEFT", parent, "TOPLEFT", 14, -58)
    renderer.scroll:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -24, 13)
    renderer.scroll:EnableMouseWheel(true)

    renderer.grid = CreateFrame("Frame", nil, renderer.scroll)
    renderer.grid:SetWidth(748)
    renderer.grid:SetHeight(1)
    renderer.scroll:SetScrollChild(renderer.grid)

    function renderer:CanOpen(item)
        return item and (item.sourceType == "journey"
            or item.sourceType == "epic_line")
    end

    function renderer:Open(item)
        if not item or not Guide.AdventureGuide then
            return false
        end
        if item.sourceType == "journey" then
            Guide.AdventureGuide.selectedJourneyKey = item.sourceId
            return Guide.AdventureGuide:SelectPage("journey")
        elseif item.sourceType == "epic_line" then
            Guide.AdventureGuide.selectedEpicLineKey = item.sourceId
            return Guide.AdventureGuide:SelectPage("epic")
        elseif item.sourceType == "raid" then
            return Guide.AdventureGuide:SelectPage("raids")
        elseif item.sourceType == "dungeon" then
            return Guide.AdventureGuide:SelectPage("dungeons")
        end
        return false
    end

    function renderer:LayoutSections()
        local metrics = Guide.AdventureGuideCardGrid:GetPreset("goals")
        Guide.AdventureGuideCardGrid:ReleaseAll(self.cardPool)
        for _, header in ipairs(self.sectionHeaderPool) do header:Hide() end

        local cardIndex = 0
        local offset = 6
        for sectionIndex, section in ipairs(self.model.sections or {}) do
            local header = self.sectionHeaderPool[sectionIndex]
            if not header then
                header = createSectionHeader(self.grid)
                self.sectionHeaderPool[sectionIndex] = header
            end
            header:ClearAllPoints()
            header:SetPoint("TOPLEFT", self.grid, "TOPLEFT", 0, -offset)
            header:SetPoint("TOPRIGHT", self.grid, "TOPRIGHT", -30, -offset)
            setupSectionHeader(header, section)

            if #section.items > 0 then
                local cardsTop = offset + 42
                for localIndex, item in ipairs(section.items) do
                    cardIndex = cardIndex + 1
                    local card = Guide.AdventureGuideCardGrid:Acquire(
                        self.cardPool, cardIndex, self.grid, createGoalCard)
                    setupGoalCard(self, card, item)
                    card:SetWidth(metrics.cardWidth)
                    local x, y = Guide.AdventureGuideCardGrid:GetSlot(
                        localIndex, metrics.columns, metrics.cardWidth,
                        metrics.cardHeight, metrics.horizontalGap, metrics.verticalGap)
                    card:ClearAllPoints()
                    card:SetPoint("TOPLEFT", self.grid, "TOPLEFT", x, -cardsTop + y)
                end
                offset = cardsTop + Guide.AdventureGuideCardGrid:GetContentHeight(
                    #section.items, metrics.columns, metrics.cardHeight,
                    metrics.verticalGap) + 22
            else
                offset = offset + 58
            end
        end
        for index = cardIndex + 1, #self.cardPool do self.cardPool[index]:Hide() end
        self.grid:SetHeight(math.max(354, offset + 4))
    end

    function renderer:Refresh()
        self.model = Guide.AdventureGuideGoalsModel:BuildSections(self.context)
        self.identity:SetText(tostring(self.context.faction or "") .. " · "
            .. tostring(self.context.raceName or self.context.race or ""))
        local summaryState = self.model.total > 0
            and self.model.completed >= self.model.total and "completed" or "active"
        self.summaryBar:SetProgress(Guide.AdventureGuideProgressBar:BuildModel(
            self.model.completed, self.model.total, summaryState))
        self:LayoutSections()
        self.scroll:SetVerticalScroll(0)
    end

    renderer:Refresh()
    parent.adventureGuideRenderer = renderer
    return renderer
end
