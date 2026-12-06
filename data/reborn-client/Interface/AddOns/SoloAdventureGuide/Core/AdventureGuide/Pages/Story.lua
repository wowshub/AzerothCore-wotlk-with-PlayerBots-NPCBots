local Guide = _G.SoloAdventureGuide
Guide.AdventureGuidePageTemplate:Create({
    key = "story",
    title = "历史故事",
    build = function(parent)
        local ok, result = pcall(Guide.AdventureGuideStoryView.Build, Guide.AdventureGuideStoryView, parent)
        if ok then
            return result
        end
        local message = parent:CreateFontString(nil, "OVERLAY", "GameFontNormal")
        message:SetPoint("CENTER", parent, "CENTER", 0, 0)
        message:SetWidth(600)
        message:SetText("|cffff3030Story page error: " .. tostring(result) .. "|r")
        return {}
    end,
})
