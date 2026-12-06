local Guide = _G.SoloAdventureGuide

local BossList = {}
Guide.AdventureGuideDetailBossList = BossList

local ROW_METRICS = {
    width = 325,
    height = 64,
    spacing = 6,
    imageWidth = 128,
    imageHeight = 64,
    imageX = -4,
    imageY = 0,
}
local POOL_SIZE = 7
local SCROLLBAR_OFFSETS = {x = 5, top = -5, bottom = 5}
local PORTRAIT_TREATMENT = {
    fadeWidth = 42,
    backdropLeft = {0.10, 0.055, 0.020, 1.00},
    backdropRight = {0.32, 0.180, 0.060, 1.00},
    fadeLeft = {0.25, 0.13, 0.04, 0.00},
    fadeRight = {0.32, 0.18, 0.06, 0.88},
}

function BossList:GetRowMetrics()
    return ROW_METRICS
end

function BossList:GetPoolSize()
    return POOL_SIZE
end

function BossList:GetScrollbarOffsets()
    return SCROLLBAR_OFFSETS
end

function BossList:GetPortraitTreatment()
    return PORTRAIT_TREATMENT
end

function BossList:ResolvePortrait(boss)
    local index = Guide.AdventureGuideBossPortraitIndex or {}
    return boss and index[boss.id] or Guide.AdventureGuideAssets.bossDefault
end

local function setAtlasRegion(texture, coordinates)
    texture:SetTexture(Guide.AdventureGuideAssets.atlas)
    texture:SetTexCoord(unpack(coordinates))
end

local function setGradient(texture, orientation, startColor, endColor)
    texture:SetGradientAlpha(orientation,
        startColor[1], startColor[2], startColor[3], startColor[4],
        endColor[1], endColor[2], endColor[3], endColor[4])
end

local function createRow(parent, pane)
    local row = CreateFrame("Button", nil, parent)
    row:SetWidth(ROW_METRICS.width)
    row:SetHeight(ROW_METRICS.height)

    row.normal = row:CreateTexture(nil, "BACKGROUND")
    row.normal:SetAllPoints(row)
    setAtlasRegion(row.normal, Guide.AdventureGuideAssets.bossRow.normal)

    row.pushed = row:CreateTexture(nil, "BACKGROUND")
    row.pushed:SetAllPoints(row)
    setAtlasRegion(row.pushed, Guide.AdventureGuideAssets.bossRow.pushed)
    row.pushed:Hide()

    row.highlight = row:CreateTexture(nil, "HIGHLIGHT")
    row.highlight:SetAllPoints(row)
    row.highlight:SetBlendMode("ADD")
    setAtlasRegion(row.highlight, Guide.AdventureGuideAssets.bossRow.highlight)

    row.imageBackdrop = row:CreateTexture(nil, "BORDER")
    row.imageBackdrop:SetTexture(1, 1, 1, 1)
    row.imageBackdrop:SetWidth(ROW_METRICS.imageWidth)
    row.imageBackdrop:SetHeight(ROW_METRICS.imageHeight)
    row.imageBackdrop:SetPoint("TOPLEFT", row, "TOPLEFT",
        ROW_METRICS.imageX, ROW_METRICS.imageY)
    setGradient(row.imageBackdrop, "HORIZONTAL",
        PORTRAIT_TREATMENT.backdropLeft,
        PORTRAIT_TREATMENT.backdropRight)

    row.image = row:CreateTexture(nil, "ARTWORK")
    row.image:SetTexture(Guide.AdventureGuideAssets.bossDefault)
    row.image:SetBlendMode("BLEND")
    row.image:SetWidth(ROW_METRICS.imageWidth)
    row.image:SetHeight(ROW_METRICS.imageHeight)
    row.image:SetPoint("TOPLEFT", row, "TOPLEFT",
        ROW_METRICS.imageX, ROW_METRICS.imageY)

    row.imageFade = row:CreateTexture(nil, "OVERLAY")
    row.imageFade:SetTexture(1, 1, 1, 1)
    row.imageFade:SetBlendMode("BLEND")
    row.imageFade:SetWidth(PORTRAIT_TREATMENT.fadeWidth)
    row.imageFade:SetHeight(ROW_METRICS.imageHeight)
    row.imageFade:SetPoint("RIGHT", row.image, "RIGHT", 0, 0)
    setGradient(row.imageFade, "HORIZONTAL",
        PORTRAIT_TREATMENT.fadeLeft,
        PORTRAIT_TREATMENT.fadeRight)

    row.name = row:CreateFontString(nil, "OVERLAY", "GameFontNormalMed3")
    row.name:SetWidth(160)
    row.name:SetHeight(40)
    row.name:SetPoint("LEFT", row, "LEFT", 105, -3)
    row.name:SetJustifyH("LEFT")
    row.name:SetJustifyV("MIDDLE")
    row.name:SetTextColor(0.827, 0.659, 0.463)

    row:SetScript("OnMouseDown", function(self)
        self.pushed:Show()
    end)
    row:SetScript("OnMouseUp", function(self)
        self.pushed:Hide()
    end)
    row:SetScript("OnClick", function(self)
        if self.boss then
            pane:SetSelectedBoss(self.boss)
            if pane.onSelect then
                pane.onSelect(self.boss)
            end
        end
    end)
    return row
end

function BossList:Build(parent, pageKey, onSelect)
    local metrics = Guide.AdventureGuideDetailLayout:GetMetrics().bossPane
    local pane = CreateFrame("Frame", nil, parent)
    pane:SetWidth(metrics.width)
    pane:SetHeight(metrics.height)
    pane:SetPoint("BOTTOMLEFT", parent, "BOTTOMLEFT", metrics.x, metrics.y)
    pane.onSelect = onSelect
    pane.bosses = {}
    pane.rows = {}

    local suffix = pageKey == "raids" and "Raids" or "Dungeons"
    pane.scroll = CreateFrame("ScrollFrame",
        "SoloAdventureGuide" .. suffix .. "DetailBossScrollFrame",
        pane, "UIPanelScrollFrameTemplate")
    pane.scroll:SetAllPoints(pane)
    pane.scrollBar = _G[pane.scroll:GetName() .. "ScrollBar"]
    if pane.scrollBar then
        pane.scrollBar:ClearAllPoints()
        pane.scrollBar:SetPoint("TOPLEFT", pane, "TOPRIGHT",
            SCROLLBAR_OFFSETS.x, SCROLLBAR_OFFSETS.top)
        pane.scrollBar:SetPoint("BOTTOMLEFT", pane, "BOTTOMRIGHT",
            SCROLLBAR_OFFSETS.x, SCROLLBAR_OFFSETS.bottom)
    end

    pane.child = CreateFrame("Frame", nil, pane.scroll)
    pane.child:SetWidth(ROW_METRICS.width + 10)
    pane.child:SetHeight(metrics.height)
    pane.scroll:SetScrollChild(pane.child)

    pane.placeholder = pane.child:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    pane.placeholder:SetPoint("CENTER", pane.child, "CENTER", 0, 20)
    pane.placeholder:SetText("没有首领数据")

    for index = 1, POOL_SIZE do
        pane.rows[index] = createRow(pane.child, pane)
    end

    function pane:RefreshRows()
        local step = ROW_METRICS.height + ROW_METRICS.spacing
        local offset = math.floor((self.scroll:GetVerticalScroll() or 0) / step)
        for index, row in ipairs(self.rows) do
            local boss = self.bosses[offset + index]
            if boss then
                row.boss = boss
                row.name:SetText(boss.name)
                row.image:SetTexture(BossList:ResolvePortrait(boss))
                row:ClearAllPoints()
                row:SetPoint("TOPLEFT", self.child, "TOPLEFT", 10,
                    -(offset * step) - ((index - 1) * step))
                if self.selectedBoss and self.selectedBoss.id == boss.id then
                    row:LockHighlight()
                else
                    row:UnlockHighlight()
                end
                row:Show()
            else
                row.boss = nil
                row.image:SetTexture(Guide.AdventureGuideAssets.bossDefault)
                row:Hide()
            end
        end
    end

    function pane:SetBosses(bosses)
        self.bosses = bosses or {}
        self.selectedBoss = nil
        local step = ROW_METRICS.height + ROW_METRICS.spacing
        self.child:SetHeight(math.max(metrics.height, #self.bosses * step + 20))
        self.scroll:SetVerticalScroll(0)
        if #self.bosses > 0 then
            self.placeholder:Hide()
        else
            self.placeholder:Show()
        end
        self:RefreshRows()
    end

    function pane:SetSelectedBoss(boss)
        self.selectedBoss = boss
        self:RefreshRows()
    end

    pane.scroll:HookScript("OnVerticalScroll", function()
        pane:RefreshRows()
    end)
    pane:SetBosses({})
    return pane
end
