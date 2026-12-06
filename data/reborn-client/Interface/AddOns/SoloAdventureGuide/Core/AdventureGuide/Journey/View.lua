local Guide = _G.SoloAdventureGuide

local View = {}
Guide.AdventureGuideJourneyView = View

-- STORY3D: this view is reused by several pages (opts.include / opts.exclude choose
-- the continents, opts.showCards / opts.showEpic choose the sections).
local function continentAllowed(opts, continent)
    if not opts then return true end
    if opts.include and not opts.include[continent.key] then return false end
    if opts.exclude and opts.exclude[continent.key] then return false end
    local key = tostring(continent.key)
    if opts.includePrefix and key:sub(1, #opts.includePrefix) ~= opts.includePrefix then return false end
    if opts.excludePrefix and key:sub(1, #opts.excludePrefix) == opts.excludePrefix then return false end
    return true
end

local function allowedContinents(opts)
    local list = {}
    for _, continent in ipairs(Guide.AdventureGuideCatalog and Guide.AdventureGuideCatalog.continents or {}) do
        if continentAllowed(opts, continent) then
            list[#list + 1] = continent
        end
    end
    return list
end

local function findContinent(continentKey, opts)
    for _, continent in ipairs(Guide.AdventureGuideCatalog and Guide.AdventureGuideCatalog.continents or {}) do
        if continent.key == continentKey and continentAllowed(opts, continent) then
            return continent
        end
    end
    return nil
end

local function currentMapFile()
    if not GetMapInfo then
        return nil
    end
    local mapFile = GetMapInfo()
    return mapFile ~= "" and mapFile or nil
end

local function continentForJourney(journeyKey, context, opts)
    if not journeyKey then return nil end
    for _, continent in ipairs(allowedContinents(opts)) do
        for _, zone in ipairs(continent.zones or {}) do
            if zone.key == journeyKey
                and (zone.unopened or Guide.AdventureGuideJourneyModel:IsVisible(zone, context)) then
                return continent
            end
        end
    end
    return nil
end

function View:GetDefaultContinent(context, mapFile, opts)
    local fallback
    for _, continent in ipairs(allowedContinents(opts)) do
        fallback = fallback or continent
        for _, zone in ipairs(continent.zones or {}) do
            local zoneMapFile = zone.mapFile or zone.map_file
            if zoneMapFile == mapFile
                and Guide.AdventureGuideJourneyModel:IsVisible(zone, context) then
                return continent
            end
        end
    end
    return fallback
end

local function routeSummary(context)
    local routes = {}
    for _, continent in ipairs(Guide.AdventureGuideCatalog and Guide.AdventureGuideCatalog.continents or {}) do
        for _, zone in ipairs(continent.zones or {}) do
            local routeKind = Guide.AdventureGuideJourneyModel:Classify(zone, context)
            if not zone.unopened and (routeKind == "home" or routeKind == "main") then
                routes[#routes + 1] = zone
            end
        end
    end
    table.sort(routes, function(left, right)
        local leftOrder = tonumber(left.sortOrder or left.sort_order) or 0
        local rightOrder = tonumber(right.sortOrder or right.sort_order) or 0
        if leftOrder ~= rightOrder then
            return leftOrder < rightOrder
        end
        return tostring(left.key) < tostring(right.key)
    end)
    local names = {}
    for _, zone in ipairs(routes) do
        names[#names + 1] = zone.title
    end
    return #names > 0 and table.concat(names, " → ") or "暂无主路线"
end

function View:BuildDirectoryModel(context, continentKey, mapFile, stateStore, opts)
    context = context or Guide.AdventureGuideJourneyModel:GetPlayerContext()
    local continent = findContinent(continentKey, opts)
        or self:GetDefaultContinent(context, mapFile, opts)
    if not continent then
        return {
            continent = {key = "none", title = "暂无大陆", zones = {}},
            cards = {},
            continents = {},
            routeSummary = "暂无主路线",
        }
    end

    local zones = Guide.AdventureGuideJourneyModel:SortZones(
        continent.zones or {}, context, mapFile)
    local cards = {}
    for _, zone in ipairs(opts and opts.showCards == false and {} or zones) do
        local progress
        if zone.unopened then
            progress = {state = "unopened", completed = nil, total = 0}
        else
            progress = Guide.AdventureGuideProgress:Get(
                "journey", zone.key, stateStore, context)
        end
        cards[#cards + 1] = Guide.AdventureGuideJourneyMapCard:BuildModel(
            zone, context, progress)
    end

    local epicLines = (not opts or opts.showEpic ~= false) and Guide.AdventureGuideEpicLines
        and Guide.AdventureGuideEpicLines:BuildModels(
            context, Guide.AdventureGuideCatalog, stateStore) or {}
    return {
        continent = continent,
        cards = cards,
        epicLines = epicLines,
        continents = allowedContinents(opts),
        routeSummary = routeSummary(context),
    }
end

function View:Build(parent, opts)
    opts = opts or {}
    local context = Guide.AdventureGuideJourneyModel:GetPlayerContext()
    local mapFile = currentMapFile()
    local initialContinent = self:GetDefaultContinent(context, mapFile, opts)
    local showCards = opts.showCards ~= false
    local continentList = allowedContinents(opts)
    local showButtons = #continentList > 1
    local renderer = {
        opts = opts,
        parent = parent,
        context = context,
        mapFile = mapFile,
        selectedContinent = initialContinent and initialContinent.key or nil,
        cardPool = {},
        continentButtons = {},
        epicPool = {},
    }

    renderer.title = parent:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    renderer.title:SetPoint("TOPLEFT", parent, "TOPLEFT", 20, -15)
    renderer.title:SetText(opts.title or "地域探险")

    renderer.identity = parent:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.identity:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -20, -17)
    renderer.identity:SetText(tostring(context.faction or "") .. " · "
        .. tostring(context.raceName or context.race or ""))

    for _, continent in ipairs(showButtons and continentList or {}) do
        local button = CreateFrame("Button", nil, parent, "UIPanelButtonTemplate")
        button:SetWidth(92)
        button:SetHeight(22)
        button:SetText(continent.title)
        local continentKey = continent.key
        button:SetScript("OnClick", function()
            renderer:Refresh(continentKey)
        end)
        renderer.continentButtons[#renderer.continentButtons + 1] = button
    end

    renderer.route = parent:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.route:SetPoint("TOPLEFT", parent, "TOPLEFT", 20, -72)
    renderer.route:SetPoint("RIGHT", parent, "RIGHT", -20, 0)
    renderer.route:SetJustifyH("LEFT")
    if opts.hideRoute or not showCards then renderer.route:Hide() end

    renderer.scroll = CreateFrame("ScrollFrame",
        "SoloAdventureGuideJourneyScrollFrame" .. (opts.key and ("_" .. opts.key) or ""),
        parent, "UIPanelScrollFrameTemplate")
    renderer.scroll:SetPoint("TOPLEFT", parent, "TOPLEFT", 14, -94)
    renderer.scroll:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -24, 13)
    renderer.scroll:EnableMouseWheel(true)

    renderer.grid = CreateFrame("Frame", nil, renderer.scroll)
    renderer.grid:SetWidth(748)
    renderer.grid:SetHeight(1)
    renderer.scroll:SetScrollChild(renderer.grid)

    renderer.empty = renderer.grid:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    renderer.empty:SetPoint("TOP", renderer.grid, "TOP", 0, -45)
    renderer.empty:SetText("该大陆暂无适用于当前角色的旅程")

    renderer.epicHeading = renderer.grid:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    renderer.epicHeading:SetText(opts.epicHeading or "史诗任务线")
    renderer.epicEmpty = renderer.grid:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.epicEmpty:SetText(opts.epicEmptyText or "史诗任务线将在内容确认后开放")

    -- Continent buttons wrap into rows when the window is narrow (STORY4A: 14 eras).
    function renderer:LayoutButtons()
        local buttons = self.continentButtons
        local rows = 0
        if #buttons > 0 then
            local width = (self.parent:GetWidth() or 800) - 36
            local gap = 4
            -- each button is as wide as its text (min 92) so labels never overflow
            local x, row = 0, 0
            for _, button in ipairs(buttons) do
                local textWidth = 0
                local fontString = button.GetFontString and button:GetFontString()
                if fontString and fontString.GetStringWidth then
                    textWidth = tonumber(fontString:GetStringWidth()) or 0
                end
                local buttonWidth = math.max(92, math.floor(textWidth + 28))
                if x > 0 and x + buttonWidth > width then
                    x = 0
                    row = row + 1
                end
                button:SetWidth(buttonWidth)
                button:ClearAllPoints()
                button:SetPoint("TOPLEFT", self.parent, "TOPLEFT", 18 + x, -44 - row * 26)
                x = x + buttonWidth + gap
            end
            rows = row + 1
        end
        local routeShown = not (self.opts.hideRoute or self.opts.showCards == false)
        local top
        if rows == 0 then
            top = 52
        else
            top = 66 + (rows - 1) * 26 + (routeShown and 28 or 8)
        end
        self.route:ClearAllPoints()
        self.route:SetPoint("TOPLEFT", self.parent, "TOPLEFT", 20, -(top - 22))
        self.route:SetPoint("RIGHT", self.parent, "RIGHT", -20, 0)
        self.scroll:ClearAllPoints()
        self.scroll:SetPoint("TOPLEFT", self.parent, "TOPLEFT", 14, -top)
        self.scroll:SetPoint("BOTTOMRIGHT", self.parent, "BOTTOMRIGHT", -24, 13)
    end

    function renderer:OpenJourney(cardModel)
        if not cardModel or not cardModel.clickable then
            return false
        end
        self.selectedJourneyKey = cardModel.key
        if Guide.AdventureGuide then
            Guide.AdventureGuide.selectedJourneyKey = nil
            Guide.AdventureGuide.activeJourneyKey = cardModel.key
        end
        if Guide.AdventureGuideJourneyDetail
            and Guide.AdventureGuideJourneyDetail.Show then
            return Guide.AdventureGuideJourneyDetail:Show(self, cardModel)
        end
        return true
    end

    function renderer:Refresh(continentKey)
        self:LayoutButtons()
        local previousScroll = self.scroll.GetVerticalScroll
            and self.scroll:GetVerticalScroll() or 0
        local resetScroll = continentKey ~= nil
        if continentKey then
            self.selectedContinent = continentKey
        end
        local pendingKey = Guide.AdventureGuide
            and Guide.AdventureGuide.selectedJourneyKey or nil
        local pendingContinent = continentForJourney(pendingKey, self.context, self.opts)
        if pendingContinent then
            self.selectedContinent = pendingContinent.key
            resetScroll = true
        end
        self.model = View:BuildDirectoryModel(
            self.context, self.selectedContinent, self.mapFile, nil, self.opts)
        self.selectedContinent = self.model.continent.key
        self.route:SetText("我的主路线：" .. self.model.routeSummary)

        Guide.AdventureGuideCardGrid:ReleaseAll(self.cardPool)
        local pendingCard
        for index, cardModel in ipairs(self.model.cards) do
            local card = Guide.AdventureGuideCardGrid:Acquire(
                self.cardPool, index, self.grid, function(owner)
                    return Guide.AdventureGuideJourneyMapCard:Create(owner)
                end)
            Guide.AdventureGuideJourneyMapCard:Setup(card, cardModel, function(selected)
                self:OpenJourney(selected)
            end)
            if pendingKey and cardModel.key == pendingKey then
                pendingCard = cardModel
            end
        end
        local mapHeight = Guide.AdventureGuideCardGrid:Layout(
            self.cardPool, #self.model.cards, "journey")
        if #self.model.cards > 0 or self.opts.showCards == false then
            self.empty:Hide()
        else
            self.empty:Show()
        end

        local epicOffset = math.max(80, mapHeight + 26)
        if self.opts.showCards == false then epicOffset = 6 end
        if self.opts.showEpic == false then
            self.epicHeading:Hide()
        end
        self.epicHeading:ClearAllPoints()
        self.epicHeading:SetPoint("TOPLEFT", self.grid, "TOPLEFT", 4, -epicOffset)
        self.epicEmpty:ClearAllPoints()
        self.epicEmpty:SetPoint("TOPLEFT", self.epicHeading, "BOTTOMLEFT", 0, -12)
        local epicHeight = 0
        if Guide.AdventureGuideEpicLines then
            epicHeight = Guide.AdventureGuideEpicLines:Render(
                self.grid, self.epicPool, self.model.epicLines, epicOffset + 32)
        end
        if self.opts.showEpic == false or #(self.model.epicLines or {}) > 0 then
            self.epicEmpty:Hide()
        else
            self.epicEmpty:Show()
        end
        self.grid:SetHeight(math.max(318, epicOffset + math.max(70, epicHeight + 46)))
        self.scroll:SetVerticalScroll(resetScroll and 0 or previousScroll)
        if pendingKey and Guide.AdventureGuide then
            Guide.AdventureGuide.selectedJourneyKey = nil
        end
        if pendingCard then
            self:OpenJourney(pendingCard)
        end
    end

    renderer:Refresh(renderer.selectedContinent)
    parent.adventureGuideRenderer = renderer
    return renderer
end
