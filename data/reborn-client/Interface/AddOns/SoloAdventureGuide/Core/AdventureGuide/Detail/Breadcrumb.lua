local Guide = _G.SoloAdventureGuide

local Breadcrumb = {}
Guide.AdventureGuideDetailBreadcrumb = Breadcrumb

function Breadcrumb:Build(pageKey, card, boss)
    local nodes = {
        {target = "list", text = "首页", pageKey = pageKey},
    }
    if card then
        nodes[#nodes + 1] = {target = "instance", text = card.name, card = card}
    end
    if boss then
        nodes[#nodes + 1] = {target = "boss", text = boss.name, boss = boss}
    end
    return nodes
end

function Breadcrumb:Render(rootFrame, pageKey, onSelect)
    local metrics = Guide.AdventureGuideDetailLayout:GetMetrics().breadcrumb
    local frame = CreateFrame("Frame", nil, rootFrame)
    frame:SetWidth(metrics.width)
    frame:SetHeight(metrics.height)
    frame:SetPoint("TOPLEFT", rootFrame, "TOPLEFT", metrics.x, metrics.y)

    frame.home = CreateFrame("Button", nil, frame)
    frame.home:SetWidth(metrics.homeWidth)
    frame.home:SetHeight(30)
    frame.home:SetPoint("LEFT", frame, "LEFT", 0, 0)
    frame.home.background = frame.home:CreateTexture(nil, "BACKGROUND")
    frame.home.background:SetAllPoints(frame.home)
    frame.home.background:SetTexture(Guide.AdventureGuideAssets.atlas)
    frame.home.background:SetTexCoord(unpack(Guide.AdventureGuideAssets.pageHeader))
    frame.home.background:SetVertexColor(0.35, 0.03, 0.02, 0.9)
    frame.home.text = frame.home:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    frame.home.text:SetPoint("CENTER", frame.home, "CENTER", 0, 0)
    frame.home.text:SetText("首页")
    frame.home:SetScript("OnClick", function()
        onSelect(1)
    end)

    frame.arrow = frame:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    frame.arrow:SetPoint("LEFT", frame.home, "RIGHT", 7, 0)
    frame.arrow:SetText(">")

    frame.instance = CreateFrame("Button", nil, frame)
    frame.instance:SetWidth(metrics.instanceWidth)
    frame.instance:SetHeight(30)
    frame.instance:SetPoint("LEFT", frame.arrow, "RIGHT", 9, 0)
    frame.instance.text = frame.instance:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    frame.instance.text:SetAllPoints(frame.instance)
    frame.instance.text:SetJustifyH("LEFT")
    frame.instance:SetScript("OnClick", function()
        onSelect(2)
    end)

    frame.bossArrow = frame:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    frame.bossArrow:SetPoint("LEFT", frame.instance, "RIGHT", 7, 0)
    frame.bossArrow:SetText(">")
    frame.boss = frame:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    frame.boss:SetPoint("LEFT", frame.bossArrow, "RIGHT", 9, 0)
    frame.boss:SetWidth(metrics.bossWidth)
    frame.boss:SetHeight(30)
    frame.boss:SetJustifyH("LEFT")

    function frame:SetSelection(card, boss)
        self.instance.text:SetText(card and card.name or "")
        if card then
            self.instance:Show()
        else
            self.instance:Hide()
        end
        if boss then
            self.boss:SetText(boss.name)
            self.bossArrow:Show()
            self.boss:Show()
        else
            self.bossArrow:Hide()
            self.boss:Hide()
        end
        self.pageKey = pageKey
    end

    function frame:SetCard(card)
        self:SetSelection(card, nil)
    end

    frame:SetSelection(nil, nil)
    frame:Hide()
    return frame
end
