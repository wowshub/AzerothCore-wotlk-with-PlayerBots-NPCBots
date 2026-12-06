local Guide = _G.SoloAdventureGuide

local Navigation = {}
Guide.AdventureGuideNavigation = Navigation

local buttons = {}
local RETAIL_TAB_LAYOUT = {
    template = "CharacterFrameTabButtonTemplate",
    startX = 11,
    overlap = 15,
}

function Navigation:GetRetailTabLayout()
    return RETAIL_TAB_LAYOUT
end

local function setTabSelected(button, selected)
    if selected then
        PanelTemplates_SelectTab(button)
    else
        PanelTemplates_DeselectTab(button)
    end
end

function Navigation:Build(parent)
    if #buttons > 0 then
        return
    end

    local pages = Guide.AdventureGuide:GetPages()
    local previousButton
    for index, page in ipairs(pages) do
        -- This is the client-owned 3.3.5 tab template: it carries the proper
        -- metal caps, independent tab body, text placement, and hover art.
        local button = CreateFrame("Button", "SoloAdventureGuideTab" .. index,
            parent, RETAIL_TAB_LAYOUT.template)
        button:SetText(page.title)
        PanelTemplates_TabResize(button, 0, nil, 160)
        if previousButton then
            button:SetPoint("LEFT", previousButton, "RIGHT", -RETAIL_TAB_LAYOUT.overlap, 0)
        else
            button:SetPoint("TOPLEFT", parent, "BOTTOMLEFT", RETAIL_TAB_LAYOUT.startX, 2)
        end

        button.pageKey = page.key
        button:SetScript("OnClick", function(self)
            Guide.AdventureGuide:SelectPage(self.pageKey)
        end)
        buttons[#buttons + 1] = button
        previousButton = button
    end
end

function Navigation:Refresh(selectedKey)
    for _, button in ipairs(buttons) do
        setTabSelected(button, button.pageKey == selectedKey)
    end
end
