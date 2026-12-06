local Guide = _G.SoloAdventureGuide

local Layout = {}
Guide.AdventureGuideDetailLayout = Layout

local METRICS = {
    frame = {width = 785, height = 425},
    breadcrumb = {
        width = 620, height = 34, x = 61, y = -22,
        homeWidth = 90, instanceWidth = 250, bossWidth = 220,
    },
    bossPane = {width = 338, height = 382, x = 25, y = 1},
    contentPane = {width = 390, height = 425, x = -1, y = 2},
    lore = {
        width = 390, height = 382, x = 3, y = -9,
        texCoord = {0, 0.7617187, 0, 0.76171875},
    },
    contentTitle = {
        width = 220, height = 14, point = "TOPLEFT", x = 41, y = -24,
    },
    bossModel = {width = 360, height = 330, x = 0, y = -58},
    contentScroll = {width = 350, height = 383},
    difficultyMenu = {width = 100, height = 32, x = -19, y = -13},
    lootFilters = {height = 32, y = -55, gap = 10},
    lootScroll = {width = 350, height = 328, x = -5, y = -97},
    modeTab = {width = 63, height = 57, gap = 2},
}

function Layout:GetMetrics()
    return METRICS
end
