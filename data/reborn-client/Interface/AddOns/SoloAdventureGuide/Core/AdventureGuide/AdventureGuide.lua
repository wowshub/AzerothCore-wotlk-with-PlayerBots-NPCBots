local Guide = _G.SoloAdventureGuide

local AdventureGuide = {}
Guide.AdventureGuide = AdventureGuide
Guide.RegisterModule("AdventureGuide", AdventureGuide)

-- Reborn change (STORY1B): dungeon/raid tabs are hidden; the server's random
-- dungeon finder and the dungeon compendium cover them.
local HIDDEN_PAGES = { dungeons = true, raids = true, companions = true }

function AdventureGuide:GetPages()
    if not self.visiblePages then
        local list = {}
        for _, page in ipairs(Guide.AdventureGuidePages) do
            if not HIDDEN_PAGES[page.key] then
                list[#list + 1] = page
            end
        end
        self.visiblePages = list
    end
    return self.visiblePages
end

function AdventureGuide:GetSelectedPage()
    local selectedKey = self.selectedKey or "story"
    for _, page in ipairs(self:GetPages()) do
        if page.key == selectedKey then
            return page
        end
    end
    return nil
end

function AdventureGuide:SelectPage(key)
    local selectedPage
    for _, page in ipairs(self:GetPages()) do
        if page.key == key then
            selectedPage = page
            break
        end
    end
    if not selectedPage then
        return false
    end

    self.selectedKey = selectedPage.key
    if Guide.AdventureGuideFrame and Guide.AdventureGuideFrame.ShowPage then
        Guide.AdventureGuideFrame:ShowPage(selectedPage)
    end
    if Guide.AdventureGuideNavigation and Guide.AdventureGuideNavigation.Refresh then
        Guide.AdventureGuideNavigation:Refresh(selectedPage.key)
    end
    return true
end

function AdventureGuide:Open()
    local frame = Guide.AdventureGuideFrame:Build()
    Guide.AdventureGuideNavigation:Build(frame)
    self:SelectPage(self.selectedKey or "story")
    frame:Show()
end

function AdventureGuide:Close()
    local frame = Guide.AdventureGuideFrame:GetFrame()
    if frame then
        frame:Hide()
    end
end

function AdventureGuide:Toggle()
    local frame = Guide.AdventureGuideFrame:GetFrame()
    if frame and frame:IsShown() then
        self:Close()
    else
        self:Open()
    end
end

function AdventureGuide:Initialize()
    local frame = Guide.AdventureGuideFrame:Build()
    Guide.AdventureGuideNavigation:Build(frame)
    Guide.AdventureGuideButton:Build()
    self:SelectPage(self.selectedKey or "story")
end
