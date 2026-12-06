local Guide = _G.SoloAdventureGuide

local View = {}
Guide.AdventureGuideCompanionsView = View

function View:BuildModel()
    local model = {cards = {}}
    for index = 1, 6 do
        model.cards[#model.cards + 1] = {
            key = "placeholder_" .. tostring(index),
            title = "同伴档案",
            subtitle = "功能尚未开放",
            state = "disabled",
            clickable = false,
            image = Guide.AdventureGuideAssets.companionSilhouette,
            tooltip = "同伴功能将在后续开放",
        }
    end
    return model
end

local function createCard(parent)
    local metrics = Guide.AdventureGuideCardGrid:GetPreset("companions")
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
    card:SetBackdropColor(0.035, 0.035, 0.04, 0.92)
    card:SetBackdropBorderColor(0.31, 0.31, 0.33, 0.88)
    card:EnableMouse(true)

    card.art = card:CreateTexture(nil, "ARTWORK")
    card.art:SetWidth(92)
    card.art:SetHeight(116)
    card.art:SetPoint("LEFT", card, "LEFT", 5, 0)
    card.art:SetTexCoord(0.06, 0.94, 0.04, 0.96)
    card.art:SetVertexColor(0.68, 0.70, 0.72)

    card.divider = card:CreateTexture(nil, "BORDER")
    card.divider:SetTexture(0.52, 0.46, 0.34, 0.42)
    card.divider:SetWidth(1)
    card.divider:SetPoint("TOPLEFT", card, "TOPLEFT", 102, -10)
    card.divider:SetPoint("BOTTOMLEFT", card, "BOTTOMLEFT", 102, 10)

    card.title = card:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    card.title:SetPoint("TOPLEFT", card, "TOPLEFT", 114, -30)
    card.title:SetPoint("RIGHT", card, "RIGHT", -10, 0)
    card.title:SetJustifyH("LEFT")

    card.subtitle = card:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    card.subtitle:SetPoint("TOPLEFT", card.title, "BOTTOMLEFT", 0, -9)
    card.subtitle:SetPoint("RIGHT", card, "RIGHT", -10, 0)
    card.subtitle:SetJustifyH("LEFT")
    card.subtitle:SetTextColor(0.52, 0.52, 0.54)

    card.status = card:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    card.status:SetPoint("BOTTOMLEFT", card, "BOTTOMLEFT", 114, 24)
    card.status:SetText("档案未开放")
    card.status:SetTextColor(0.48, 0.48, 0.50)
    return card
end

local function setupCard(card, model)
    card.entry = model
    card.art:SetTexture(model.image)
    card.title:SetText(model.title)
    card.subtitle:SetText(model.subtitle)
    card:SetAlpha(0.86)
    card:SetScript("OnClick", nil)
    card:SetScript("OnEnter", function(owner)
        if GameTooltip then
            GameTooltip:SetOwner(owner, "ANCHOR_RIGHT")
            GameTooltip:SetText(model.tooltip)
            GameTooltip:Show()
        end
    end)
    card:SetScript("OnLeave", function()
        if GameTooltip then GameTooltip:Hide() end
    end)
    card:Show()
end

function View:Build(parent)
    local renderer = {parent = parent, cardPool = {}}
    renderer.title = parent:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    renderer.title:SetPoint("TOPLEFT", parent, "TOPLEFT", 20, -17)
    renderer.title:SetText("同伴")

    renderer.intro = parent:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    renderer.intro:SetPoint("TOPLEFT", renderer.title, "BOTTOMLEFT", 0, -10)
    renderer.intro:SetText("这里将记录与你并肩冒险的伙伴")

    renderer.note = parent:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.note:SetPoint("TOPLEFT", renderer.intro, "BOTTOMLEFT", 0, -6)
    renderer.note:SetText("当前仅展示档案席位，后续功能开放前不会读取任何角色数据。")
    renderer.note:SetTextColor(0.55, 0.55, 0.57)

    renderer.scroll = CreateFrame("ScrollFrame",
        "SoloAdventureGuideCompanionsScrollFrame",
        parent, "UIPanelScrollFrameTemplate")
    renderer.scroll:SetPoint("TOPLEFT", parent, "TOPLEFT", 14, -88)
    renderer.scroll:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -24, 13)
    renderer.scroll:EnableMouseWheel(true)

    renderer.grid = CreateFrame("Frame", nil, renderer.scroll)
    renderer.grid:SetWidth(748)
    renderer.grid:SetHeight(1)
    renderer.scroll:SetScrollChild(renderer.grid)

    function renderer:Refresh()
        self.model = View:BuildModel()
        Guide.AdventureGuideCardGrid:ReleaseAll(self.cardPool)
        for index, model in ipairs(self.model.cards) do
            local card = Guide.AdventureGuideCardGrid:Acquire(
                self.cardPool, index, self.grid, createCard)
            setupCard(card, model)
        end
        local height = Guide.AdventureGuideCardGrid:Layout(
            self.cardPool, #self.model.cards, "companions")
        self.grid:SetHeight(math.max(318, height))
        self.scroll:SetVerticalScroll(0)
    end

    renderer:Refresh()
    parent.adventureGuideRenderer = renderer
    return renderer
end
