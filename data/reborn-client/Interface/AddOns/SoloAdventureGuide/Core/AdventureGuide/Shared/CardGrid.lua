local Guide = _G.SoloAdventureGuide

local CardGrid = {}
Guide.AdventureGuideCardGrid = CardGrid

local PRESETS = {
    journey = {
        columns = 3,
        cardWidth = 230,
        cardHeight = 112,
        horizontalGap = 14,
        verticalGap = 14,
    },
    goals = {
        columns = 3,
        cardWidth = 230,
        cardHeight = 72,
        horizontalGap = 14,
        verticalGap = 10,
    },
    epic = {
        columns = 3,
        cardWidth = 230,
        cardHeight = 92,
        horizontalGap = 14,
        verticalGap = 12,
    },
    companions = {
        columns = 3,
        cardWidth = 230,
        cardHeight = 132,
        horizontalGap = 14,
        verticalGap = 14,
    },
}

for _, preset in pairs(PRESETS) do
    preset.minCardWidth = preset.cardWidth
end

-- Reborn (STORY1B V3): the window can be resized. Fit as many columns as the
-- width allows (never narrower than the original card) and stretch the cards.
function CardGrid:SetAvailableWidth(width)
    width = tonumber(width) or 0
    for _, preset in pairs(PRESETS) do
        local gap = preset.horizontalGap
        local columns = math.max(1, math.floor((width + gap) / (preset.minCardWidth + gap)))
        preset.columns = columns
        preset.cardWidth = math.max(preset.minCardWidth,
            math.floor((width - gap * (columns - 1)) / columns))
    end
end

function CardGrid:GetPreset(name)
    return PRESETS[name]
end

function CardGrid:GetSlot(index, columns, cardWidth, cardHeight, horizontalGap, verticalGap)
    index = math.max(1, tonumber(index) or 1)
    columns = math.max(1, tonumber(columns) or 1)
    cardWidth = tonumber(cardWidth) or 0
    cardHeight = tonumber(cardHeight) or 0
    horizontalGap = tonumber(horizontalGap) or 0
    verticalGap = tonumber(verticalGap) or 0
    local offset = index - 1
    local column = offset % columns + 1
    local row = math.floor(offset / columns) + 1
    local x = (column - 1) * (cardWidth + horizontalGap)
    local y = -(row - 1) * (cardHeight + verticalGap)
    return x, y, row, column
end

function CardGrid:GetContentHeight(count, columns, cardHeight, verticalGap)
    count = math.max(0, tonumber(count) or 0)
    if count == 0 then
        return 0
    end
    columns = math.max(1, tonumber(columns) or 1)
    cardHeight = tonumber(cardHeight) or 0
    verticalGap = tonumber(verticalGap) or 0
    local rows = math.ceil(count / columns)
    return rows * cardHeight + (rows - 1) * verticalGap
end

function CardGrid:Acquire(pool, index, parent, factory)
    local card = pool[index]
    if not card then
        card = factory(parent)
        pool[index] = card
    elseif card.SetParent and parent then
        card:SetParent(parent)
    end
    if card.Show then
        card:Show()
    end
    return card
end

function CardGrid:ReleaseAll(pool)
    for _, card in ipairs(pool or {}) do
        if card.Hide then
            card:Hide()
        end
    end
end

function CardGrid:Layout(pool, count, presetName)
    local preset = assert(PRESETS[presetName], "unknown card grid preset")
    for index = 1, math.min(count or 0, #(pool or {})) do
        local card = pool[index]
        local x, y = self:GetSlot(index, preset.columns, preset.cardWidth,
            preset.cardHeight, preset.horizontalGap, preset.verticalGap)
        card:SetWidth(preset.cardWidth)
        card:ClearAllPoints()
        card:SetPoint("TOPLEFT", card:GetParent(), "TOPLEFT", x, y)
    end
    return self:GetContentHeight(count, preset.columns, preset.cardHeight, preset.verticalGap)
end
