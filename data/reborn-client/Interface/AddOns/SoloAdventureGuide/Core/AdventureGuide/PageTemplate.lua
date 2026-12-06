local Guide = _G.SoloAdventureGuide

local PageTemplate = {}
Guide.AdventureGuidePageTemplate = PageTemplate
Guide.AdventureGuidePages = Guide.AdventureGuidePages or {}

function PageTemplate:Register(page)
    Guide.AdventureGuidePages[#Guide.AdventureGuidePages + 1] = page
    return page
end

function PageTemplate:Create(key, title, layout)
    local page
    if type(key) == "table" then
        page = key
        page.layout = page.layout or "simple"
    else
        page = {
            key = key,
            title = title,
            layout = layout or "simple",
        }
    end
    return self:Register(page)
end
