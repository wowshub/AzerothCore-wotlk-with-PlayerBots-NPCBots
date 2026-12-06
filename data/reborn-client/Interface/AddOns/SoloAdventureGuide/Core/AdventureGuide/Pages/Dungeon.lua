-- RebornWOW (STORY4A): "副本任务" tab. One card per dungeon, progress x/N, detail lists
-- the dungeon's quests. Continents are the compendium eras (dg_c1 ... dg_c12, dg_coa, dg_tw).
local Guide = _G.SoloAdventureGuide

Guide.AdventureGuidePageTemplate:Create({
    key = "dungeon",
    title = "副本任务",
    build = function(parent)
        return Guide.AdventureGuideJourneyView:Build(parent, {
            key = "dungeon",
            title = "副本任务",
            includePrefix = "dg_",
            showEpic = false,
            hideRoute = true,
        })
    end,
})
