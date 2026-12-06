-- RebornWOW story page (STORY2A): era list on the left, a horizontal node line,
-- and a detail panel (story text + "what you can play" buttons).
local Guide = _G.SoloAdventureGuide

local View = {}
Guide.AdventureGuideStoryView = View

local GOLD = {0.85, 0.65, 0.22}
-- language: saved setting, Chinese by default; the header button switches it
local function isZh()
    local options = SoloAdventureGuideDB and SoloAdventureGuideDB.options
    return not (options and options.lang == "en")
end

local function pick(value)
    if type(value) ~= "table" then return value end
    if isZh() then return value.zh or value.en end
    return value.en or value.zh
end

local function flat(frame, r, g, b, a, br, bg, bb, ba)
    frame:SetBackdrop({
        bgFile = "Interface\\Buttons\\WHITE8X8",
        edgeFile = "Interface\\Buttons\\WHITE8X8",
        tile = false, edgeSize = 1,
        insets = {left = 1, right = 1, top = 1, bottom = 1},
    })
    frame:SetBackdropColor(r, g, b, a)
    frame:SetBackdropBorderColor(br, bg, bb, ba)
end

local function findZone(zoneKey)
    local catalog = Guide.AdventureGuideCatalog
    for _, continent in ipairs(catalog and catalog.continents or {}) do
        for _, zone in ipairs(continent.zones or {}) do
            if zone.key == zoneKey then return zone end
        end
    end
    return nil
end

-- STORY4B: dungeon links open the "副本任务" tab (the compendium is no longer developed).
local function findDungeonZone(name)
    local catalog = Guide.AdventureGuideCatalog
    for _, continent in ipairs(catalog and catalog.continents or {}) do
        if tostring(continent.key):sub(1, 3) == "dg_" then
            for _, zone in ipairs(continent.zones or {}) do
                if zone.title == name then return zone end
            end
        end
    end
    return nil
end

local function openDungeonBook()
    local book = _G.RebornDungeonBookFrame
    if SlashCmdList and SlashCmdList["REBORNDUNGEONBOOK"] then
        if not (book and book:IsShown()) then
            SlashCmdList["REBORNDUNGEONBOOK"]("")
        end
    elseif DEFAULT_CHAT_FRAME then
        DEFAULT_CHAT_FRAME:AddMessage(isZh() and "副本大全未安装" or "Dungeon compendium is not installed")
    end
end

local function playCinema(path)
    if MovieFrame_PlayMovie and MovieFrame then
        pcall(MovieFrame_PlayMovie, MovieFrame, path, 100)
    end
end

-- what one link button does; returns label, enabled, tooltip
local function describeLink(link)
    local name = pick(link)
    if link.kind == "journey" then
        local ok = findZone(link.key) ~= nil
        return (isZh() and "旅程·" or "Journey: ") .. name, ok,
            ok and (isZh() and "在“旅程”里打开这个区域" or "Open this zone in Journey")
            or (isZh() and "该区域旅程尚未开放" or "This zone's journey is not available yet")
    elseif link.kind == "dungeon" then
        local ok = findDungeonZone(link.zh) ~= nil
        return (isZh() and "副本·" or "Dungeon: ") .. name, ok,
            ok and (isZh() and "在“副本任务”里打开这个副本" or "Open this dungeon in Dungeon Quests")
            or (isZh() and "该副本任务清单尚未开放" or "This dungeon is not available yet")
    elseif link.kind == "cinema" then
        local ready = link.ready == true
        return (isZh() and "影片·" or "Film: ") .. name, ready,
            ready and (isZh() and "播放这一章的过场动画（Esc 可跳过）" or "Play this chapter's cinematic (Esc to skip)")
            or (isZh() and "影片尚未导入" or "Film not imported yet")
    end
    return name, false, isZh() and "规划中" or "Planned"
end

local function runLink(link)
    if link.kind == "journey" then
        if Guide.AdventureGuide then
            Guide.AdventureGuide.selectedJourneyKey = link.key
            Guide.AdventureGuide:SelectPage("journey")
        end
    elseif link.kind == "dungeon" then
        local zone = findDungeonZone(link.zh)
        if zone and Guide.AdventureGuide then
            Guide.AdventureGuide.selectedJourneyKey = zone.key
            Guide.AdventureGuide:SelectPage("dungeon")
        end
    elseif link.kind == "cinema" and link.ready then
        playCinema(link.path)
    end
end

local function saved()
    SoloAdventureGuideDB = SoloAdventureGuideDB or {}
    SoloAdventureGuideDB.story = SoloAdventureGuideDB.story or {}
    return SoloAdventureGuideDB.story
end

function View:SetLanguage(lang)
    SoloAdventureGuideDB = SoloAdventureGuideDB or {}
    SoloAdventureGuideDB.options = SoloAdventureGuideDB.options or {}
    SoloAdventureGuideDB.options.lang = (lang == "en") and "en" or "zh"
    local renderer = self.renderer
    if renderer and renderer.Relabel then
        renderer:Relabel()
    end
end

function View:IsChinese()
    return isZh()
end

function View:Build(parent)
    local data = Guide.AdventureGuideStoryData
    local r = {parent = parent, eraButtons = {}, nodeButtons = {}, linkButtons = {}}

    -- left: eras
    r.side = CreateFrame("Frame", nil, parent)
    r.side:SetWidth(160)
    r.side:SetPoint("TOPLEFT", parent, "TOPLEFT", 14, -12)
    r.side:SetPoint("BOTTOMLEFT", parent, "BOTTOMLEFT", 14, 13)
    for index, era in ipairs(data.eras) do
        local button = CreateFrame("Button", nil, r.side, "UIPanelButtonTemplate")
        button:SetWidth(160)
        button:SetHeight(22)
        button:SetPoint("TOPLEFT", r.side, "TOPLEFT", 0, -(index - 1) * 26)
        button:SetText(pick(era.title))
        if era.comingSoon then
            button:Disable()
        end
        local key = era.key
        button:SetScript("OnClick", function() r:SelectEra(key) end)
        button:SetScript("OnEnter", function(self)
            if era.comingSoon then
                GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
                GameTooltip:SetText(isZh() and "筹备中" or "Coming soon")
                GameTooltip:Show()
            end
        end)
        button:SetScript("OnLeave", function() GameTooltip:Hide() end)
        r.eraButtons[index] = button
    end

    -- right: main area
    r.main = CreateFrame("Frame", nil, parent)
    r.main:SetPoint("TOPLEFT", r.side, "TOPRIGHT", 14, 0)
    r.main:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -14, 13)

    r.title = r.main:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    r.title:SetPoint("TOPLEFT", r.main, "TOPLEFT", 2, -2)
    r.blurb = r.main:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    r.blurb:SetPoint("TOPLEFT", r.title, "BOTTOMLEFT", 0, -6)
    r.blurb:SetPoint("RIGHT", r.main, "RIGHT", -4, 0)
    r.blurb:SetJustifyH("LEFT")
    r.blurb:SetTextColor(0.7, 0.67, 0.58)

    -- node line
    r.track = CreateFrame("Frame", nil, r.main)
    r.track:SetHeight(72)
    r.track:SetPoint("TOPLEFT", r.main, "TOPLEFT", 0, -54)
    r.track:SetPoint("TOPRIGHT", r.main, "TOPRIGHT", 0, -54)
    r.line = r.track:CreateTexture(nil, "BORDER")
    r.line:SetTexture(GOLD[1], GOLD[2], GOLD[3], 0.55)
    r.line:SetHeight(2)
    for index = 1, 12 do
        local node = CreateFrame("Button", nil, r.track)
        node:SetWidth(30)
        node:SetHeight(30)
        flat(node, 0.07, 0.075, 0.095, 1, GOLD[1], GOLD[2], GOLD[3], 0.9)
        node.num = node:CreateFontString(nil, "OVERLAY", "GameFontNormal")
        node.num:SetPoint("CENTER", node, "CENTER", 0, 0)
        node.num:SetText(tostring(index))
        node.label = r.track:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
        node.label:SetWidth(112)
        node.label:SetHeight(30)
        node.label:SetPoint("TOP", node, "BOTTOM", 0, -3)
        node.label:SetJustifyV("TOP")
        node:SetScript("OnClick", function() r:SelectNode(index) end)
        node:SetScript("OnEnter", function(self)
            if self.entry then
                GameTooltip:SetOwner(self, "ANCHOR_TOP")
                GameTooltip:SetText(pick(self.entry.title))
                GameTooltip:AddLine(pick(self.entry.tag), 0.84, 0.80, 0.68, true)
                GameTooltip:Show()
            end
        end)
        node:SetScript("OnLeave", function() GameTooltip:Hide() end)
        node:Hide()
        r.nodeButtons[index] = node
    end

    -- detail panel
    r.detail = CreateFrame("Frame", nil, r.main)
    r.detail:SetPoint("TOPLEFT", r.track, "BOTTOMLEFT", 0, -10)
    r.detail:SetPoint("BOTTOMRIGHT", r.main, "BOTTOMRIGHT", 0, 0)
    flat(r.detail, 0.07, 0.075, 0.095, 0.92, GOLD[1], GOLD[2], GOLD[3], 0.85)

    r.nodeTitle = r.detail:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    r.nodeTitle:SetPoint("TOPLEFT", r.detail, "TOPLEFT", 14, -10)
    r.nodeTag = r.detail:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    r.nodeTag:SetPoint("TOPLEFT", r.nodeTitle, "BOTTOMLEFT", 0, -4)
    r.nodeTag:SetPoint("RIGHT", r.detail, "RIGHT", -14, 0)
    r.nodeTag:SetJustifyH("LEFT")
    r.nodeTag:SetTextColor(0.72, 0.60, 0.32)
    r.divider = r.detail:CreateTexture(nil, "BORDER")
    r.divider:SetTexture(GOLD[1], GOLD[2], GOLD[3], 0.45)
    r.divider:SetHeight(1)
    r.divider:SetPoint("TOPLEFT", r.nodeTag, "BOTTOMLEFT", 0, -6)
    r.divider:SetPoint("RIGHT", r.detail, "RIGHT", -14, 0)

    r.linksBox = CreateFrame("Frame", nil, r.detail)
    r.linksBox:SetHeight(60)
    r.linksBox:SetPoint("BOTTOMLEFT", r.detail, "BOTTOMLEFT", 14, 8)
    r.linksBox:SetPoint("BOTTOMRIGHT", r.detail, "BOTTOMRIGHT", -14, 8)
    r.linksHeading = r.detail:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    r.linksHeading:SetPoint("BOTTOMLEFT", r.linksBox, "TOPLEFT", 0, 2)
    r.linksHeading:SetText(isZh() and "你可以体验" or "Play it")

    r.people = r.detail:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    r.people:SetPoint("BOTTOMLEFT", r.linksHeading, "TOPLEFT", 0, 4)
    r.people:SetPoint("RIGHT", r.detail, "RIGHT", -14, 0)
    r.people:SetJustifyH("LEFT")
    r.people:SetTextColor(0.62, 0.58, 0.48)

    r.scroll = CreateFrame("ScrollFrame", "SoloAdventureGuideStoryScrollFrame", r.detail, "UIPanelScrollFrameTemplate")
    r.scroll:SetPoint("TOPLEFT", r.divider, "BOTTOMLEFT", 0, -8)
    r.scroll:SetPoint("BOTTOMRIGHT", r.people, "TOPRIGHT", -18, 6)
    r.scroll:EnableMouseWheel(true)
    r.body = CreateFrame("Frame", nil, r.scroll)
    r.body:SetWidth(400)
    r.body:SetHeight(10)
    r.scroll:SetScrollChild(r.body)
    r.text = r.body:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    r.text:SetPoint("TOPLEFT", r.body, "TOPLEFT", 0, 0)
    r.text:SetJustifyH("LEFT")
    r.text:SetJustifyV("TOP")
    r.text:SetSpacing(4)

    function r:Layout()
        -- nodes spread over the width of the line
        local nodes = self.shown or 0
        local width = self.track:GetWidth() or 0
        if width < 50 then width = 600 end
        for index = 1, 12 do
            local node = self.nodeButtons[index]
            if index <= nodes then
                node:ClearAllPoints()
                node:SetPoint("TOP", self.track, "TOPLEFT", (index - 0.5) * width / nodes, -4)
            end
        end
        self.line:ClearAllPoints()
        if nodes > 0 then
            self.line:SetPoint("LEFT", self.track, "TOPLEFT", width / (2 * nodes), -19)
            self.line:SetPoint("RIGHT", self.track, "TOPRIGHT", -width / (2 * nodes), -19)
            self.line:Show()
        else
            self.line:Hide()
        end
        local textWidth = (self.detail:GetWidth() or 0) - 14 - 14 - 22
        if textWidth < 100 then textWidth = 400 end
        self.body:SetWidth(textWidth)
        self.text:SetWidth(textWidth)
        self.body:SetHeight((self.text:GetStringHeight() or 0) + 12)
        -- link buttons wrap into rows
        local boxWidth = (self.linksBox:GetWidth() or 0)
        if boxWidth < 100 then boxWidth = 560 end
        local x, y = 0, 0
        for _, button in ipairs(self.linkButtons) do
            if button:IsShown() then
                local w = button:GetWidth()
                if x > 0 and x + w > boxWidth then x = 0; y = y + 26 end
                button:ClearAllPoints()
                button:SetPoint("TOPLEFT", self.linksBox, "TOPLEFT", x, -y)
                x = x + w + 6
            end
        end
    end

    function r:SelectEra(key)
        for index, era in ipairs(data.eras) do
            if era.key == key and not era.comingSoon then
                self.era = era
                saved().era = key
                self.eraIndex = index
            end
        end
        for index, button in ipairs(self.eraButtons) do
            local era = data.eras[index]
            if era == self.era then
                button:LockHighlight()
            else
                button:UnlockHighlight()
            end
        end
        local era = self.era
        self.title:SetText(pick(era.title))
        self.blurb:SetText(pick(era.blurb) or "")
        self.shown = #era.nodes
        for index = 1, 12 do
            local node = self.nodeButtons[index]
            local entry = era.nodes[index]
            node.entry = entry
            if entry then
                node.label:SetText(pick(entry.label) or pick(entry.title))
                node:Show()
                node.label:Show()
            else
                node:Hide()
                node.label:Hide()
            end
        end
        local wanted = saved().node and saved().node[key] or 1
        if wanted > #era.nodes then wanted = 1 end
        self:SelectNode(wanted)
    end

    function r:SelectNode(index)
        local era = self.era
        local entry = era and era.nodes[index]
        if not entry then return end
        self.nodeIndex = index
        saved().node = saved().node or {}
        saved().node[era.key] = index
        for i = 1, 12 do
            local node = self.nodeButtons[i]
            if i == index then
                node:SetBackdropColor(GOLD[1] * 0.55, GOLD[2] * 0.55, GOLD[3] * 0.55, 1)
                node.num:SetTextColor(1, 1, 1)
            else
                node:SetBackdropColor(0.07, 0.075, 0.095, 1)
                node.num:SetTextColor(1, 0.82, 0)
            end
        end
        self.nodeTitle:SetText(pick(entry.title))
        self.nodeTag:SetText(pick(entry.tag))
        self.text:SetText(pick(entry.story))
        self.people:SetText((isZh() and "人物：" or "People: ") .. (pick(entry.people) or ""))

        for _, button in ipairs(self.linkButtons) do button:Hide() end
        local links = entry.links or {}
        for i, link in ipairs(links) do
            local button = self.linkButtons[i]
            if not button then
                button = CreateFrame("Button", nil, self.linksBox, "UIPanelButtonTemplate")
                button:SetHeight(22)
                self.linkButtons[i] = button
            end
            local label, enabled, tip = describeLink(link)
            button:SetText(label)
            local textWidth = button:GetFontString() and button:GetFontString():GetStringWidth() or 90
            button:SetWidth(math.max(90, textWidth + 26))
            if enabled then button:Enable() else button:Disable() end
            button:SetScript("OnClick", function() runLink(link) end)
            button:SetScript("OnEnter", function(self)
                GameTooltip:SetOwner(self, "ANCHOR_TOP")
                GameTooltip:SetText(label)
                if tip then GameTooltip:AddLine(tip, 0.84, 0.80, 0.68, true) end
                GameTooltip:Show()
            end)
            button:SetScript("OnLeave", function() GameTooltip:Hide() end)
            button:Show()
        end
        self.scroll:SetVerticalScroll(0)
        self:Layout()
    end

    function r:Relabel()
        for index, button in ipairs(self.eraButtons) do
            button:SetText(pick(data.eras[index].title))
        end
        self.linksHeading:SetText(isZh() and "你可以体验" or "Play it")
        if self.era then
            self:SelectEra(self.era.key)
        end
    end

    function r:Refresh()
        if self.era then
            self:SelectNode(self.nodeIndex or 1)
        end
    end

    r.track:SetScript("OnSizeChanged", function() r:Layout() end)
    r.detail:SetScript("OnSizeChanged", function() r:Layout() end)

    local startKey = saved().era
    local startEra
    for _, era in ipairs(data.eras) do
        if era.key == startKey and not era.comingSoon then startEra = era end
    end
    startEra = startEra or data.eras[1]
    r:SelectEra(startEra.key)
    parent.adventureGuideRenderer = r
    View.renderer = r
    return r
end
