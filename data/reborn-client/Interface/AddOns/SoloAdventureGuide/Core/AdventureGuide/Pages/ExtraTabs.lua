-- RebornWOW (STORY3D): three extra tabs built from the journey view.
--   史诗级别 : the epic quest lines only
--   特色冒险 : the "feature" cards (Ashbringer, Children's Week, picks ...)
--   新增经典 : CoA (飞升) and Turtle WoW cards
local Guide = _G.SoloAdventureGuide

Guide.AdventureGuidePageTemplate:Create({
    key = "epic",
    title = "史诗级别",
    build = function(parent)
        return Guide.AdventureGuideJourneyView:Build(parent, {
            key = "epic",
            title = "史诗级别",
            include = {feature = true},
            showCards = false,
            hideRoute = true,
            epicHeading = "史诗任务线",
            epicEmptyText = "更多史诗任务线（灰烬使者等）将在内容确认后开放",
        })
    end,
})

Guide.AdventureGuidePageTemplate:Create({
    key = "feature",
    title = "特色冒险",
    build = function(parent)
        return Guide.AdventureGuideJourneyView:Build(parent, {
            key = "feature",
            title = "特色冒险",
            include = {feature = true},
            showEpic = false,
            hideRoute = true,
        })
    end,
})

Guide.AdventureGuidePageTemplate:Create({
    key = "classic",
    title = "新增经典",
    build = function(parent)
        return Guide.AdventureGuideJourneyView:Build(parent, {
            key = "classic",
            title = "新增经典（飞升 · 乌龟服）",
            include = {coa = true, turtle = true},
            showEpic = false,
            hideRoute = true,
        })
    end,
})
