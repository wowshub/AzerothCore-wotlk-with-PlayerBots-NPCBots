local Guide = _G.SoloAdventureGuide

local MapCard = {}
Guide.AdventureGuideJourneyMapCard = MapCard

local ROUTE_LABELS = {
    home = "故乡旅程",
    main = "主路线",
    optional = "可选旅程",
    public = "公共旅程",
    unopened = "筹备中",
}

function MapCard:BuildModel(zone, context, progress)
    local routeKind = Guide.AdventureGuideJourneyModel:Classify(zone, context)
    local locked, lockReason = Guide.AdventureGuideJourneyModel:IsLocked(zone, context)
    local state
    if zone.unopened then
        state = "unopened"
    elseif progress and progress.state == "syncing" then
        state = "syncing"
    elseif locked and lockReason == "level" then
        state = "locked"
    else
        state = progress and progress.state or "syncing"
    end

    local minLevel = tonumber(zone.minLevel or zone.min_level) or 0
    local maxLevel = tonumber(zone.maxLevel or zone.max_level) or 0
    local levelLabel
    if maxLevel > 0 then
        levelLabel = tostring(minLevel) .. "-" .. tostring(maxLevel) .. "级"
    elseif minLevel > 0 then
        levelLabel = tostring(minLevel) .. "级以上"
    else
        levelLabel = "等级不限"
    end

    local progressModel
    if zone.unopened then
        progressModel = {
            known = false,
            text = "筹备中",
            fraction = nil,
            state = "unopened",
            total = 0,
        }
    else
        progressModel = Guide.AdventureGuideProgressBar:BuildModel(
            progress and progress.completed,
            progress and progress.total or 0,
            progress and progress.state or "syncing")
    end

    local fallbackImage = zone.fallbackImage or zone.fallback_image
    return {
        key = zone.key,
        zone = zone,
        title = zone.title or zone.key,
        mapFile = zone.mapFile or zone.map_file,
        minLevel = minLevel,
        maxLevel = maxLevel,
        levelLabel = levelLabel,
        routeKind = routeKind,
        routeLabel = ROUTE_LABELS[routeKind] or "旅程",
        state = state,
        progress = progressModel,
        rawProgress = progress,
        image = zone.image or fallbackImage,
        fallbackImage = fallbackImage,
        clickable = not zone.unopened,
    }
end

function MapCard:Create(parent)
    local metrics = Guide.AdventureGuideCardGrid:GetPreset("journey")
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

    card.art = card:CreateTexture(nil, "BACKGROUND")
    card.art:SetPoint("TOPLEFT", card, "TOPLEFT", 4, -4)
    card.art:SetPoint("BOTTOMRIGHT", card, "BOTTOMRIGHT", -4, 4)
    card.art:SetTexCoord(0.04, 0.96, 0.08, 0.92)

    card.shade = card:CreateTexture(nil, "BORDER")
    card.shade:SetTexture(0, 0, 0, 0.55)
    card.shade:SetPoint("BOTTOMLEFT", card, "BOTTOMLEFT", 4, 4)
    card.shade:SetPoint("BOTTOMRIGHT", card, "BOTTOMRIGHT", -4, 4)
    card.shade:SetHeight(54)

    card.title = card:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    card.title:SetPoint("BOTTOMLEFT", card, "BOTTOMLEFT", 10, 37)
    card.title:SetPoint("RIGHT", card, "RIGHT", -10, 0)
    card.title:SetJustifyH("LEFT")

    card.route = card:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    card.route:SetPoint("BOTTOMLEFT", card, "BOTTOMLEFT", 10, 22)

    card.level = card:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    card.level:SetPoint("BOTTOMRIGHT", card, "BOTTOMRIGHT", -10, 22)

    card.progressBar = Guide.AdventureGuideProgressBar:Create(card, 210, 10)
    card.progressBar:SetPoint("BOTTOM", card, "BOTTOM", 0, 8)

    card.status = Guide.AdventureGuideStateBadge:Create(card)
    card.status:SetPoint("TOPRIGHT", card, "TOPRIGHT", -9, -9)
    return card
end

function MapCard:Setup(card, model, onSelect)
    card.entry = model
    card.clickable = model.clickable
    card.art:SetTexture(model.image or model.fallbackImage
        or Guide.AdventureGuideAssets.journalBackground)
    card.title:SetText(model.title)
    card.route:SetText(model.routeLabel)
    card.level:SetText(model.levelLabel)
    card.progressBar:SetProgress(model.progress)
    card.status:SetState(model.state)

    if model.clickable then
        card:SetAlpha(1)
        card.art:SetVertexColor(1, 1, 1)
        card:SetScript("OnClick", function()
            onSelect(model)
        end)
    else
        -- STORY3B: locked cards keep their colours (slightly dimmed) instead of fading to dark.
        card:SetAlpha(1)
        card.art:SetVertexColor(0.82, 0.82, 0.82)
        card:SetScript("OnClick", nil)
    end
    card:Show()
end
