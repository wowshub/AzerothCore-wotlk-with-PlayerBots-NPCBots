local Guide = _G.SoloAdventureGuide

local CompletionPanel = {}
Guide.AdventureGuideJourneyCompletionPanel = CompletionPanel

local CATEGORY_DEFINITIONS = {
    {key = "main", title = "主线章节", sourceType = "journey"},
    {key = "side", title = "支线任务", sourceType = "side"},
    {key = "challenge", title = "挑战任务", sourceType = "challenge"},
    {key = "epic", title = "史诗任务", sourceType = "epic_task"},
    {key = "dungeon", title = "地下城任务", sourceType = "dungeon_task"},
}

local function knownCategory(definition, progress)
    local completed = tonumber(progress and progress.completed) or 0
    local total = tonumber(progress and progress.total) or 0
    return {
        key = definition.key,
        title = definition.title,
        sourceType = definition.sourceType,
        state = progress and progress.state or "unknown",
        completed = completed,
        total = total,
        label = tostring(completed) .. "/" .. tostring(total),
        known = true,
    }
end

local function unknownCategory(definition)
    return {
        key = definition.key,
        title = definition.title,
        sourceType = definition.sourceType,
        state = "unknown",
        completed = nil,
        total = nil,
        label = "暂无记录",
        known = false,
    }
end

function CompletionPanel:BuildModel(zone, journeyProgress, stateStore, context)
    local model = {categories = {}}
    for _, definition in ipairs(CATEGORY_DEFINITIONS) do
        local progress
        local hasProvider = Guide.AdventureGuideProgress
            and Guide.AdventureGuideProgress:HasProvider(definition.sourceType)
        if definition.key == "main" then
            progress = journeyProgress
            hasProvider = progress ~= nil or hasProvider
        elseif hasProvider then
            local completionSources = zone and (zone.completionSources or zone.completion_sources) or {}
            local sourceId = completionSources[definition.key] or (zone and zone.key)
            progress = Guide.AdventureGuideProgress:Get(
                definition.sourceType, sourceId, stateStore, context)
        end
        if hasProvider and progress and progress.completed ~= nil then
            model.categories[#model.categories + 1] = knownCategory(definition, progress)
        else
            model.categories[#model.categories + 1] = unknownCategory(definition)
        end
    end
    return model
end

function CompletionPanel:Create(parent)
    local panel = CreateFrame("Frame", nil, parent)
    panel:SetWidth(250)
    panel:SetHeight(145)
    panel.rows = {}

    panel.heading = panel:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    panel.heading:SetPoint("TOPLEFT", panel, "TOPLEFT", 0, 0)
    panel.heading:SetText("任务完成情况")

    function panel:Render(model)
        for index, category in ipairs(model and model.categories or {}) do
            local row = self.rows[index]
            if not row then
                row = self:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
                row:SetPoint("TOPLEFT", self, "TOPLEFT", 0, -22 - ((index - 1) * 21))
                row:SetPoint("RIGHT", self, "RIGHT", 0, 0)
                row:SetJustifyH("LEFT")
                self.rows[index] = row
            end
            row:SetText(category.title .. "  " .. category.label)
            if row.SetTextColor then
                if category.known then
                    row:SetTextColor(0.92, 0.86, 0.68)
                else
                    row:SetTextColor(0.55, 0.55, 0.55)
                end
            end
            row:Show()
        end
        for index = #(model and model.categories or {}) + 1, #self.rows do
            self.rows[index]:Hide()
        end
    end

    return panel
end
