local Guide = _G.SoloAdventureGuide
local resolve = function(key)
    return Guide.AssetResolver:Resolve(key)
end

Guide.AdventureGuideAssets = {
    atlas = resolve("UI-EncounterJournalTextures"),
    tile = resolve("UI-EncounterJournalTextures_Tile"),
    journalBackground = resolve("UI-EJ-JournalBG"),
    journalBackgroundTexCoord = {0, 786 / 1024, 0, 426 / 512},
    loreBackground = resolve("UI-EJ-LOREBG-Default"),
    bossDefault = resolve("UI-EJ-BOSS-Default"),
    instanceSelectBackground = resolve("UI-EJ-Cataclysm"),
    instanceSelectBackgrounds = {
        [0] = resolve("UI-EJ-Classic"),
        [1] = resolve("UI-EJ-BurningCrusade"),
        [2] = resolve("UI-EJ-WrathoftheLichKing"),
    },
    portrait = resolve("RebornBookIcon"),
    companionSilhouette = resolve("CompanionSilhouette"),
    tab = {
        selected = {0.12890625, 0.25195313, 0.90332031, 0.95898438},
        normal = {0.25585938, 0.37890625, 0.90332031, 0.95898438},
        highlight = {0.00195313, 0.12500000, 0.90332031, 0.95898438},
    },
    dungeonCard = {
        normal = {0.00195313, 0.34179688, 0.42871094, 0.52246094},
        pushed = {0.00195313, 0.34179688, 0.33300781, 0.42675781},
        highlight = {0.34570313, 0.68554688, 0.33300781, 0.42675781},
    },
    filterBar = {0.00195313, 0.62695313, 0.58886719, 0.61621094},
    pageHeader = {0.35937500, 0.99609375, 0.85253906, 0.88085938},
    detailTab = {
        normal = {0.25585938, 0.37890625, 0.90332031, 0.95898438},
        selected = {0.12890625, 0.25195313, 0.90332031, 0.95898438},
        highlight = {0.00195313, 0.125, 0.90332031, 0.95898438},
    },
    detailPageHeader = {
        left = {0, 0.755859375, 0.9599609375, 1},
        right = {0.755859375, 0, 0.9599609375, 1},
    },
    bossRow = {
        normal = {0.00195313, 0.63671875, 0.21386719, 0.26757813},
        pushed = {0.00195313, 0.63671875, 0.10253906, 0.15625},
        highlight = {0.00195313, 0.63671875, 0.15820313, 0.21191406},
    },
    lootRow = {0.00195313, 0.62890625, 0.61816406, 0.66210938},
}
