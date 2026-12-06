local Guide = _G.SoloAdventureGuide

local ChapterTrack = {}
Guide.AdventureGuideJourneyChapterTrack = ChapterTrack

local TRACK_WIDTH = 704
local COLUMNS = 5
local NODE_WIDTH = 126
local NODE_HEIGHT = 98
local COLUMN_GAP = 18
local ROW_GAP = 22
local ORB_SIZE = 42

local function defaultSelection(chapters)
    for index, chapter in ipairs(chapters or {}) do
        if chapter.status == "active" then
            return index
        end
    end
    for index, chapter in ipairs(chapters or {}) do
        if chapter.status == "available" then
            return index
        end
    end
    for index = #(chapters or {}), 1, -1 do
        if chapters[index].status == "completed" then
            return index
        end
    end
    return #(chapters or {}) > 0 and 1 or nil
end

function ChapterTrack:BuildModel(chapters)
    local model = {
        chapters = chapters or {},
        nodes = {},
        selectedIndex = defaultSelection(chapters),
    }
    for index, chapter in ipairs(model.chapters) do
        model.nodes[#model.nodes + 1] = {
            index = index,
            title = chapter.title,
            label = "第" .. tostring(index) .. "章",
            status = chapter.status or "unknown",
            icon = chapter.icon,
            description = chapter.displayText or chapter.summary,
            progress = (tonumber(chapter.total) or 0) > 0 and chapter.progress or nil,
        }
    end
    return model
end

function ChapterTrack:Select(model, index)
    index = tonumber(index)
    if not model or not index or not model.chapters[index] then
        return nil
    end
    model.selectedIndex = index
    return model.chapters[index]
end

local function styleFor(status)
    return Guide.AdventureGuideStateBadge:GetStyle(status or "unknown")
end

local function createConnector(parent)
    local connector = CreateFrame("Frame", nil, parent)
    connector:SetHeight(6)

    connector.shadow = connector:CreateTexture(nil, "BACKGROUND")
    connector.shadow:SetPoint("TOPLEFT", connector, "TOPLEFT", 0, -1)
    connector.shadow:SetPoint("BOTTOMRIGHT", connector, "BOTTOMRIGHT", 0, -1)
    connector.shadow:SetTexture(0, 0, 0, 0.72)

    connector.rail = connector:CreateTexture(nil, "BORDER")
    connector.rail:SetAllPoints(connector)
    connector.rail:SetTexture(0.20, 0.18, 0.14, 0.95)

    connector.fill = connector:CreateTexture(nil, "ARTWORK")
    connector.fill:SetPoint("TOPLEFT", connector, "TOPLEFT", 1, -1)
    connector.fill:SetPoint("BOTTOMLEFT", connector, "BOTTOMLEFT", 1, 1)
    connector.fill:SetTexture(0.92, 0.66, 0.10, 1)
    return connector
end

local function createNode(parent)
    local button = CreateFrame("Button", nil, parent)
    button:SetWidth(NODE_WIDTH)
    button:SetHeight(NODE_HEIGHT)

    button.orb = CreateFrame("Frame", nil, button)
    button.orb:SetWidth(ORB_SIZE)
    button.orb:SetHeight(ORB_SIZE)
    button.orb:SetPoint("TOP", button, "TOP", 0, -2)
    button.orb:SetBackdrop({
        bgFile = "Interface\\Buttons\\WHITE8X8",
        edgeFile = "Interface\\Buttons\\WHITE8X8",
        tile = true,
        tileSize = 12,
        edgeSize = 1,
        insets = {left = 1, right = 1, top = 1, bottom = 1},
    })
    button.orb:SetBackdropColor(0.07, 0.075, 0.095, 0.92)
    button.orb:SetBackdropBorderColor(0.85, 0.65, 0.22, 0.85)
    button.orb:SetBackdropColor(0.035, 0.03, 0.025, 0.98)

    button.icon = button.orb:CreateTexture(nil, "ARTWORK")
    button.icon:SetPoint("TOPLEFT", button.orb, "TOPLEFT", 8, -8)
    button.icon:SetPoint("BOTTOMRIGHT", button.orb, "BOTTOMRIGHT", -8, 8)

    button.selection = button:CreateTexture(nil, "OVERLAY")
    button.selection:SetTexture("Interface\\Buttons\\UI-ActionButton-Border")
    button.selection:SetBlendMode("ADD")
    button.selection:SetWidth(66)
    button.selection:SetHeight(66)
    button.selection:SetPoint("CENTER", button.orb, "CENTER", 0, 0)
    button.selection:SetVertexColor(1.00, 0.72, 0.10, 0.95)

    button.label = button:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    button.label:SetPoint("TOP", button.orb, "BOTTOM", 0, -4)

    button.title = button:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    button.title:SetPoint("TOP", button.label, "BOTTOM", 0, -2)
    button.title:SetWidth(NODE_WIDTH - 6)
    button.title:SetJustifyH("CENTER")

    button.state = button:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    button.state:SetPoint("TOP", button.title, "BOTTOM", 0, -2)
    return button
end

-- Reborn (STORY3A): the line follows the window width. Returns columns per row,
-- the gap between nodes, the left offset (rows are centered) and the row count.
local function layoutMetrics(nodeCount, width)
    width = tonumber(width) or TRACK_WIDTH
    local columns = math.max(1, math.floor((width + COLUMN_GAP) / (NODE_WIDTH + COLUMN_GAP)))
    local perRow = math.max(1, math.min(nodeCount, columns))
    local gap = COLUMN_GAP
    if perRow > 1 then
        gap = math.max(COLUMN_GAP, math.min(150, (width - perRow * NODE_WIDTH) / (perRow - 1)))
    end
    local used = perRow * NODE_WIDTH + (perRow - 1) * gap
    local offset = math.max(0, (width - used) / 2)
    local rows = math.max(1, math.ceil(nodeCount / columns))
    return columns, gap, offset, rows
end

function ChapterTrack:Create(parent)
    local track = CreateFrame("Frame", nil, parent)
    track.trackWidth = TRACK_WIDTH
    track:SetWidth(TRACK_WIDTH)
    track:SetHeight(NODE_HEIGHT)
    track.nodePool = {}
    track.connectorPool = {}

    function track:SetTrackWidth(width)
        if width == self.trackWidth then return end
        self.trackWidth = width
        self:SetWidth(width)
        if self.model then
            self:Render(self.model, self.onSelect)
        end
    end

    function track:Render(model, onSelect)
        self.model = model
        self.onSelect = onSelect
        local nodes = model and model.nodes or {}
        local columns, gap, offset, rows = layoutMetrics(#nodes, self.trackWidth)
        local connectorIndex = 0

        for index, node in ipairs(nodes) do
            local row = math.floor((index - 1) / columns)
            local column = (index - 1) % columns
            local rowCount = math.min(columns, #nodes - row * columns)
            local x = offset + column * (NODE_WIDTH + gap)
            local y = -row * (NODE_HEIGHT + ROW_GAP)

            local button = self.nodePool[index]
            if not button then
                button = createNode(self)
                self.nodePool[index] = button
            end
            button:ClearAllPoints()
            button:SetPoint("TOPLEFT", self, "TOPLEFT", x, y)
            button.entry = node
            button.label:SetText(node.label)
            button.title:SetText(node.title or "未命名章节")

            local style = styleFor(node.status)
            button.state:SetText(style.label
                .. (node.progress and ("  " .. node.progress) or ""))
            button.state:SetTextColor(style.color[1], style.color[2], style.color[3])
            button.orb:SetBackdropBorderColor(
                style.color[1], style.color[2], style.color[3],
                node.status == "unknown" and 0.46 or 0.92)
            button.icon:SetTexture(node.icon or "Interface\\Icons\\INV_Misc_Map_01")
            button.icon:SetVertexColor(style.color[1], style.color[2], style.color[3])
            if button.icon.SetDesaturated then
                button.icon:SetDesaturated(node.status == "locked"
                    or node.status == "not_started" or node.status == "unknown")
            end

            if model.selectedIndex == index then
                button.selection:Show()
                button.label:SetTextColor(1.00, 0.82, 0.24)
            else
                button.selection:Hide()
                button.label:SetTextColor(0.72, 0.68, 0.58)
            end

            button:SetScript("OnClick", function()
                if onSelect then onSelect(index) end
            end)
            button:SetScript("OnEnter", function(owner)
                if not GameTooltip then return end
                GameTooltip:SetOwner(owner, "ANCHOR_RIGHT")
                GameTooltip:SetText(node.label .. " · " .. (node.title or "章节"))
                if node.description and node.description ~= "" then
                    GameTooltip:AddLine(node.description, 0.84, 0.80, 0.68, true)
                end
                GameTooltip:Show()
            end)
            button:SetScript("OnLeave", function()
                if GameTooltip then GameTooltip:Hide() end
            end)
            button:Show()

            if column < rowCount - 1 then
                connectorIndex = connectorIndex + 1
                local connector = self.connectorPool[connectorIndex]
                if not connector then
                    connector = createConnector(self)
                    self.connectorPool[connectorIndex] = connector
                end
                local connectorWidth = gap + NODE_WIDTH - ORB_SIZE
                connector:ClearAllPoints()
                connector:SetWidth(connectorWidth)
                connector:SetPoint("TOPLEFT", self, "TOPLEFT",
                    x + (NODE_WIDTH + ORB_SIZE) / 2,
                    y - (ORB_SIZE / 2) + 1)
                connector.state = node.status
                local fillFraction = 0
                if node.status == "completed" then
                    fillFraction = 1
                elseif node.status == "active" then
                    fillFraction = 0.5
                end
                connector.fill:SetWidth(math.max(1, (connectorWidth - 2) * fillFraction))
                if fillFraction > 0 then connector.fill:Show() else connector.fill:Hide() end
                connector:Show()
            end
        end

        for index = #nodes + 1, #self.nodePool do
            self.nodePool[index]:Hide()
        end
        for index = connectorIndex + 1, #self.connectorPool do
            self.connectorPool[index]:Hide()
        end
        self:SetHeight(rows * NODE_HEIGHT + (rows - 1) * ROW_GAP)
    end

    return track
end
