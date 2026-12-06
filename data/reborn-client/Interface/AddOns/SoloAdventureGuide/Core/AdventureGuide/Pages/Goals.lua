local Guide = _G.SoloAdventureGuide
Guide.AdventureGuidePageTemplate:Create({
    key = "goals",
    title = "冒险成就",
    build = function(parent)
        return Guide.AdventureGuideGoalsView:Build(parent)
    end,
})
