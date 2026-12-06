local Guide = _G.SoloAdventureGuide
Guide.AdventureGuidePageTemplate:Create({
    key = "journey",
    title = "地域探险",
    build = function(parent)
        return Guide.AdventureGuideJourneyView:Build(parent, {
            exclude = {feature = true, coa = true, turtle = true},
            excludePrefix = "dg_",
            showEpic = false,
        })
    end,
})
