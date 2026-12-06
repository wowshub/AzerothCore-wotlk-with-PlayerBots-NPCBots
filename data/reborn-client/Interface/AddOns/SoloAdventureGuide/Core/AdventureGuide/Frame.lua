local Guide = _G.SoloAdventureGuide
local assets = Guide.AdventureGuideAssets

local AdventureGuideFrame = {}
Guide.AdventureGuideFrame = AdventureGuideFrame

local frame
local pageFrames = {}

function AdventureGuideFrame:GetRetailDimensions()
    return 800, 496
end

local function createSimplePage(parent, page)
    local title = parent:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    title:SetPoint("CENTER", parent, "CENTER", 0, 0)
    title:SetText(page.title)
end

function AdventureGuideFrame:Build()
    if frame then
        return frame
    end

    frame = CreateFrame("Frame", "SoloAdventureGuideFrame", UIParent)
    frame:SetWidth(self:GetRetailDimensions())
    frame:SetHeight(select(2, self:GetRetailDimensions()))
    frame:SetPoint("CENTER", UIParent, "CENTER", 0, 20)
    frame:SetFrameStrata("DIALOG")
    frame:SetToplevel(true)
    frame:EnableMouse(true)
    frame:SetMovable(true)
    frame:RegisterForDrag("LeftButton")
    frame:SetScript("OnDragStart", frame.StartMoving)
    frame:SetScript("OnDragStop", frame.StopMovingOrSizing)
    frame:SetResizable(true)
    frame:SetMinResize(800, 496)
    frame:SetMaxResize(1600, 1000)
    frame:SetClampedToScreen(true)
    frame:Hide()

    frame:SetBackdrop({
        bgFile = "Interface\\Buttons\\WHITE8X8",
        edgeFile = "Interface\\Buttons\\WHITE8X8",
        tile = false,
        edgeSize = 1,
        insets = {left = 1, right = 1, top = 1, bottom = 1},
    })
    frame:SetBackdropColor(0.045, 0.05, 0.065, 0.97)
    frame:SetBackdropBorderColor(0.85, 0.65, 0.22, 1)

    frame.header = frame:CreateTexture(nil, "BACKGROUND")
    frame.header:SetTexture(0.075, 0.08, 0.105, 1)
    frame.header:SetPoint("TOPLEFT", frame, "TOPLEFT", 1, -1)
    frame.header:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -1, -1)
    frame.header:SetHeight(56)

    frame.headerLine = frame:CreateTexture(nil, "BORDER")
    frame.headerLine:SetTexture(0.85, 0.65, 0.22, 0.9)
    frame.headerLine:SetPoint("TOPLEFT", frame, "TOPLEFT", 1, -57)
    frame.headerLine:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -1, -57)
    frame.headerLine:SetHeight(1)

    frame.portrait = frame:CreateTexture(nil, "ARTWORK")
    frame.portrait:SetTexture(assets.portrait)
    frame.portrait:SetWidth(44)
    frame.portrait:SetHeight(44)
    frame.portrait:SetPoint("TOPLEFT", frame, "TOPLEFT", 14, -6)

    frame.title = frame:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    frame.title:SetPoint("LEFT", frame.portrait, "RIGHT", 8, 0)
    frame.title:SetText("冒险手册")

    frame.close = CreateFrame("Button", nil, frame, "UIPanelCloseButton")
    frame.close:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -6, -6)

    frame.lang = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
    frame.lang:SetWidth(54)
    frame.lang:SetHeight(22)
    frame.lang:SetPoint("RIGHT", frame.close, "LEFT", -6, 0)
    local function langLabel()
        local story = Guide.AdventureGuideStoryView
        frame.lang:SetText((story and story:IsChinese()) and "EN" or "中文")
    end
    langLabel()
    frame.lang:SetScript("OnClick", function()
        local story = Guide.AdventureGuideStoryView
        if story then
            story:SetLanguage(story:IsChinese() and "en" or "zh")
        end
        langLabel()
    end)
    frame.lang:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
        GameTooltip:SetText("中文 / English")
        GameTooltip:AddLine("切换故事页的语言；旅程页的区域名目前只有中文。", 0.84, 0.80, 0.68, true)
        GameTooltip:Show()
    end)
    frame.lang:SetScript("OnLeave", function() GameTooltip:Hide() end)

    frame.content = CreateFrame("Frame", nil, frame)
    frame.content:SetPoint("TOPLEFT", frame, "TOPLEFT", 7, -62)
    frame.content:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -7, 9)

    frame.background = frame:CreateTexture(nil, "BACKGROUND")
    frame.background:SetTexture(0.03, 0.034, 0.045, 1)
    frame.background:SetAllPoints(frame.content)

    local saved = SoloAdventureGuideDB and SoloAdventureGuideDB.frameSize
    if saved and saved.w and saved.h then
        frame:SetWidth(math.max(800, math.min(1600, saved.w)))
        frame:SetHeight(math.max(496, math.min(1000, saved.h)))
    end

    Guide.AdventureGuideCardGrid:SetAvailableWidth(frame:GetWidth() - 82)

    -- bottom-right grip
    frame.grip = CreateFrame("Button", nil, frame)
    frame.grip:SetWidth(18)
    frame.grip:SetHeight(18)
    frame.grip:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -2, 2)
    frame.grip:SetFrameLevel(frame:GetFrameLevel() + 20)
    frame.grip:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
    frame.grip:SetPushedTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Down")
    frame.grip:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
    -- STORY3C: own sizing from the cursor movement. StartSizing on a CENTER-anchored
    -- frame re-anchors it while dragging and made the window jump; here the window is
    -- pinned by its top-left corner first and the size follows the cursor delta.
    local sizing
    frame.grip:SetScript("OnMouseDown", function(_, button)
        if button and button ~= "LeftButton" then return end
        local fs, us = frame:GetEffectiveScale(), UIParent:GetEffectiveScale()
        local left, top = frame:GetLeft(), frame:GetTop()
        if not left or not top then return end
        local cx, cy = GetCursorPosition()
        frame:ClearAllPoints()
        frame:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", left * fs / us, top * fs / us)
        sizing = {cx = cx, cy = cy, w = frame:GetWidth(), h = frame:GetHeight(), scale = fs, last = 0}
    end)
    local function stopSizing()
        if not sizing then return end
        sizing = nil
        AdventureGuideFrame:ApplySize(true)
    end
    frame.grip:SetScript("OnMouseUp", stopSizing)
    frame:SetScript("OnHide", stopSizing)
    frame.grip:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_LEFT")
        GameTooltip:SetText("拖动调整窗口大小")
        GameTooltip:Show()
    end)
    frame.grip:SetScript("OnLeave", function() GameTooltip:Hide() end)

    -- while dragging the layout is redone at most ~4 times a second
    frame:SetScript("OnUpdate", function(_, elapsed)
        if not sizing then return end
        if not IsMouseButtonDown("LeftButton") then
            stopSizing()
            return
        end
        local x, y = GetCursorPosition()
        local w = sizing.w + (x - sizing.cx) / sizing.scale
        local h = sizing.h + (sizing.cy - y) / sizing.scale
        w = math.max(800, math.min(1600, w))
        h = math.max(496, math.min(1000, h))
        frame:SetWidth(w)
        frame:SetHeight(h)
        sizing.last = sizing.last + elapsed
        if sizing.last >= 0.25 then
            sizing.last = 0
            AdventureGuideFrame:ApplySize(false)
        end
    end)

    return frame
end

-- Fit the cards of every page to the new width; refresh the page being shown.
function AdventureGuideFrame:ApplySize(save)
    if not frame then return end
    local width = frame:GetWidth() - 14
    local gridWidth = width - 38
    Guide.AdventureGuideCardGrid:SetAvailableWidth(gridWidth - 30)
    for key, pageFrame in pairs(pageFrames) do
        local renderer = pageFrame.renderer or pageFrame.adventureGuideRenderer
        if renderer and renderer.grid then
            renderer.grid:SetWidth(gridWidth)
        end
        if pageFrame:IsShown() and renderer and type(renderer.Refresh) == "function" then
            renderer:Refresh()
        end
    end
    if save and SoloAdventureGuideDB then
        SoloAdventureGuideDB.frameSize = {
            w = math.floor(frame:GetWidth() + 0.5),
            h = math.floor(frame:GetHeight() + 0.5),
        }
    end
end

function AdventureGuideFrame:ShowPage(page)
    local guideFrame = self:Build()
    for _, pageFrame in pairs(pageFrames) do
        pageFrame:Hide()
    end

    local pageFrame = pageFrames[page.key]
    if not pageFrame then
        pageFrame = CreateFrame("Frame", nil, guideFrame.content)
        pageFrame:SetAllPoints(guideFrame.content)
        pageFrame:Hide()
        pageFrames[page.key] = pageFrame
    end
    if not pageFrame.built then
        if type(page.build) == "function" then
            pageFrame.renderer = page.build(pageFrame, page)
        elseif page.layout == "encounter" then
            pageFrame.renderer = Guide.AdventureGuideActivityLayout:Build(pageFrame, page)
        else
            createSimplePage(pageFrame, page)
        end
        pageFrame.built = true
        if pageFrame.renderer and pageFrame.renderer.grid then
            pageFrame.renderer.grid:SetWidth(guideFrame:GetWidth() - 52)
        end
    else
        local renderer = pageFrame.renderer or pageFrame.adventureGuideRenderer
        if renderer and type(renderer.Refresh) == "function" then
            renderer:Refresh()
        end
    end
    pageFrame:Show()
end

function AdventureGuideFrame:GetFrame()
    return frame
end
