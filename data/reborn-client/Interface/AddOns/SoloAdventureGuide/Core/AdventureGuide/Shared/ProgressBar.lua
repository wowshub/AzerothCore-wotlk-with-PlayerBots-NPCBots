local Guide = _G.SoloAdventureGuide

local ProgressBar = {}
Guide.AdventureGuideProgressBar = ProgressBar

local function clamp(value, minimum, maximum)
    return math.max(minimum, math.min(maximum, value))
end

function ProgressBar:BuildModel(completed, total, state)
    total = math.max(0, tonumber(total) or 0)
    if completed == nil or state == "syncing" or state == "unknown" then
        return {
            known = false,
            completed = nil,
            total = total,
            fraction = nil,
            text = "同步中",
            state = state or "unknown",
        }
    end

    completed = math.max(0, tonumber(completed) or 0)
    local fraction = total > 0 and clamp(completed / total, 0, 1) or 0
    return {
        known = true,
        completed = completed,
        total = total,
        fraction = fraction,
        text = tostring(completed) .. "/" .. tostring(total),
        state = state or "available",
    }
end

function ProgressBar:Create(parent, width, height)
    width = tonumber(width) or 180
    height = tonumber(height) or 14
    local bar = CreateFrame("Frame", nil, parent)
    bar:SetWidth(width)
    bar:SetHeight(height)

    bar.background = bar:CreateTexture(nil, "BACKGROUND")
    bar.background:SetAllPoints(bar)
    bar.background:SetTexture(0.05, 0.05, 0.05, 0.82)

    bar.fill = bar:CreateTexture(nil, "ARTWORK")
    bar.fill:SetPoint("TOPLEFT", bar, "TOPLEFT", 1, -1)
    bar.fill:SetPoint("BOTTOMLEFT", bar, "BOTTOMLEFT", 1, 1)
    bar.fill:SetTexture(0.86, 0.66, 0.16, 0.92)

    bar.label = bar:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    bar.label:SetPoint("CENTER", bar, "CENTER", 0, 0)

    function bar:SetProgress(model)
        model = model or ProgressBar:BuildModel(nil, 0, "unknown")
        self.model = model
        self.label:SetText(model.text)
        if model.known then
            self.fill:SetWidth(math.max(1, (self:GetWidth() or width) * (model.fraction or 0)))
            self.fill:Show()
        else
            self.fill:Hide()
        end
    end

    bar:SetScript("OnSizeChanged", function(self)
        if self.model then self:SetProgress(self.model) end
    end)

    return bar
end
