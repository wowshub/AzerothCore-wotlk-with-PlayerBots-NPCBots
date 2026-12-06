local Guide = _G.SoloAdventureGuide

local EpicLines = {}
Guide.AdventureGuideEpicLines = EpicLines

local function field(entry, camelName, snakeName)
    if entry and entry[camelName] ~= nil then
        return entry[camelName]
    end
    return entry and entry[snakeName]
end

local function findZone(zoneKey, catalog)
    for _, continent in ipairs(catalog and catalog.continents or {}) do
        for _, zone in ipairs(continent.zones or {}) do
            if zone.key == zoneKey then return zone end
        end
    end
    return nil
end

function EpicLines:Find(lineKey, catalog)
    catalog = catalog or Guide.AdventureGuideCatalog or {}
    for _, line in ipairs(catalog.epicLines or catalog.epic_lines or {}) do
        if line.key == lineKey then return line end
    end
    return nil
end

function EpicLines:IsVisible(line, context)
    return line ~= nil and Guide.AdventureGuideJourneyModel:IsVisible(line, context)
end

function EpicLines:CollectStoryKeys(line, catalog)
    catalog = catalog or Guide.AdventureGuideCatalog or {}
    local result = {}
    local seen = {}
    local function add(storyKey)
        if storyKey and storyKey ~= "" and not seen[storyKey] then
            seen[storyKey] = true
            result[#result + 1] = storyKey
        end
    end
    for _, zoneKey in ipairs(field(line, "zoneKeys", "zone_keys") or {}) do
        local zone = findZone(zoneKey, catalog)
        for _, storyKey in ipairs(field(zone, "storyKeys", "story_keys") or {}) do
            add(storyKey)
        end
    end
    for _, storyKey in ipairs(field(line, "storyKeys", "story_keys") or {}) do
        add(storyKey)
    end
    return result
end

function EpicLines:GetProgress(line, catalog, stateStore, context)
    if not line then
        return nil
    end
    local definition = {}
    for key, value in pairs(line) do
        definition[key] = value
    end
    definition.storyKeys = self:CollectStoryKeys(
        line,
        catalog or Guide.AdventureGuideCatalog or {}
    )
    return Guide.CoreAPI.ProgressProjection:GetEpicLine(definition, {
        state_store = stateStore or Guide.StateStore,
    })
end

function EpicLines:RegisterProgressProvider(catalog)
    catalog = catalog or Guide.AdventureGuideCatalog or {}
    local lines = catalog.epicLines or catalog.epic_lines or {}
    if #lines == 0 then return false end
    Guide.AdventureGuideProgress:RegisterProvider("epic_line", function(sourceId, stateStore, context)
        local line = EpicLines:Find(sourceId, catalog)
        if not line or not EpicLines:IsVisible(line, context) then return nil end
        return EpicLines:GetProgress(line, catalog, stateStore, context)
    end)
    return true
end

function EpicLines:BuildModels(context, catalog, stateStore)
    catalog = catalog or Guide.AdventureGuideCatalog or {}
    local models = {}
    for _, line in ipairs(catalog.epicLines or catalog.epic_lines or {}) do
        if self:IsVisible(line, context) then
            local progress = Guide.AdventureGuideProgress:HasProvider("epic_line")
                and Guide.AdventureGuideProgress:Get("epic_line", line.key, stateStore, context)
                or nil
            local progressModel = Guide.AdventureGuideProgressBar:BuildModel(
                progress and progress.completed,
                progress and progress.total or 0,
                progress and progress.state or "syncing")
            models[#models + 1] = {
                key = line.key,
                line = line,
                title = line.title or line.key,
                summary = line.summary or "跨地区史诗任务线",
                image = line.image or field(line, "fallbackImage", "fallback_image"),
                fallbackImage = field(line, "fallbackImage", "fallback_image"),
                sortOrder = tonumber(field(line, "sortOrder", "sort_order")) or 0,
                state = progress and progress.state or "syncing",
                rawProgress = progress,
                progress = progressModel,
            }
        end
    end
    table.sort(models, function(left, right)
        if left.sortOrder ~= right.sortOrder then return left.sortOrder < right.sortOrder end
        return tostring(left.key) < tostring(right.key)
    end)
    return models
end

function EpicLines:CreateCard(parent)
    local metrics = Guide.AdventureGuideCardGrid:GetPreset("epic")
    local card = CreateFrame("Button", nil, parent)
    card:SetWidth(metrics.cardWidth)
    card:SetHeight(metrics.cardHeight)
    card:SetBackdrop({
        bgFile = "Interface\\Buttons\\WHITE8X8",
        edgeFile = "Interface\\Buttons\\WHITE8X8",
        tile = true,
        tileSize = 12,
        edgeSize = 1,
        insets = {left = 1, right = 1, top = 1, bottom = 1},
    })
    card:SetBackdropColor(0.07, 0.075, 0.095, 0.92)
    card:SetBackdropBorderColor(0.85, 0.65, 0.22, 0.85)
    card.art = card:CreateTexture(nil, "BACKGROUND")
    card.art:SetPoint("TOPLEFT", card, "TOPLEFT", 4, -4)
    card.art:SetPoint("BOTTOMRIGHT", card, "BOTTOMRIGHT", -4, 4)
    card.art:SetAlpha(0.32)
    card.title = card:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    card.title:SetPoint("TOPLEFT", card, "TOPLEFT", 10, -9)
    card.title:SetPoint("RIGHT", card, "RIGHT", -10, 0)
    card.title:SetJustifyH("LEFT")
    card.summary = card:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    card.summary:SetPoint("TOPLEFT", card, "TOPLEFT", 10, -30)
    card.summary:SetPoint("RIGHT", card, "RIGHT", -10, 0)
    card.summary:SetJustifyH("LEFT")
    card.progressBar = Guide.AdventureGuideProgressBar:Create(card, 208, 10)
    card.progressBar:SetPoint("BOTTOM", card, "BOTTOM", 0, 9)
    card.status = Guide.AdventureGuideStateBadge:Create(card)
    card.status:SetPoint("TOPRIGHT", card, "TOPRIGHT", -8, -8)
    return card
end

function EpicLines:SetupCard(card, model)
    card.entry = model
    card.art:SetTexture(model.image or model.fallbackImage
        or Guide.AdventureGuideAssets.journalBackground)
    card.title:SetText(model.title)
    card.summary:SetText(model.summary)
    card.progressBar:SetProgress(model.progress)
    card.status:SetState(model.state)
    card:SetScript("OnClick", nil)
    card:Show()
end

function EpicLines:Render(parent, pool, models, offset)
    pool = pool or {}
    models = models or {}
    offset = tonumber(offset) or 0
    Guide.AdventureGuideCardGrid:ReleaseAll(pool)
    local preset = Guide.AdventureGuideCardGrid:GetPreset("epic")
    for index, model in ipairs(models) do
        local card = Guide.AdventureGuideCardGrid:Acquire(pool, index, parent, function(owner)
            return EpicLines:CreateCard(owner)
        end)
        self:SetupCard(card, model)
        local x, y = Guide.AdventureGuideCardGrid:GetSlot(index, preset.columns,
            preset.cardWidth, preset.cardHeight, preset.horizontalGap, preset.verticalGap)
        card:ClearAllPoints()
        card:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y - offset)
    end
    return Guide.AdventureGuideCardGrid:GetContentHeight(
        #models, preset.columns, preset.cardHeight, preset.verticalGap)
end

EpicLines:RegisterProgressProvider(Guide.AdventureGuideCatalog)
