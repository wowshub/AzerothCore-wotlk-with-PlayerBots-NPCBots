local Guide = _G.SoloAdventureGuide
Guide.AdventureGuidePageTemplate:Create({
    key = "companions",
    title = "同伴",
    layout = "companions",
    build = function(parent)
        return Guide.AdventureGuideCompanionsView:Build(parent)
    end,
})
