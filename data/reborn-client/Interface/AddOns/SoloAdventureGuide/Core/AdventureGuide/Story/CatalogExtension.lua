-- RebornWOW catalog extension (STORY2B): extra journey categories next to the
-- four original continents. Loaded right after Generated\AdventureGuideCatalog.lua.
--
-- Every entry here is a placeholder card ("unopened" = shows "coming soon") until
-- its story line exists in SoloStoryCore. To open one: add storyKeys, drop
-- "unopened", and put its key in ART_READY once Journeys\<key>.tga is delivered.
local Guide = _G.SoloAdventureGuide
local catalog = Guide.GeneratedCatalog
if type(catalog) ~= "table" or type(catalog.continents) ~= "table" then
    return
end

-- Zone cards whose real scene art (256x128 TGA in Textures\Journeys) has been
-- delivered. Add a key here to switch its card from the generic map to the art.
local ART_READY = {
    -- exiles_reach = true,
}

local function zone(key, title, minLevel, maxLevel, order, mapFile)
    return {
        key = key,
        title = title,
        mapFile = mapFile or "",
        minLevel = minLevel or 0,
        maxLevel = maxLevel or 0,
        sortOrder = order,
        storyKeys = {},
        homeRaces = {},
        mainRaces = {},
        teamMask = 3,
        fallbackImage = "Journeys/eastern_kingdoms",
        image = ART_READY[key] and ("Journeys/" .. key) or nil,
        unopened = true,
    }
end

local extra = {
    {
        key = "newstart", sortOrder = 50, title = "新出生地",
        zones = {
            -- exiles_reach_horde / exiles_reach_alliance come from the generated catalog (STORY3A).
            zone("zephras", "泽风岛", 0, 0, 20),
            zone("gilneas", "吉尔尼斯", 0, 0, 30),
            zone("haranir", "哈兰达尔", 0, 0, 40),
            zone("fading_island", "消逝岛", 0, 0, 50),
        },
    },
    {
        key = "feature", sortOrder = 60, title = "特色冒险",
        zones = {
            zone("feature_ashbringer", "灰烬使者", 0, 0, 10),
            zone("feature_childrens_week", "儿童周", 0, 0, 20),
            zone("feature_turtle_picks", "乌龟服精选", 0, 0, 30),
            zone("feature_coa_picks", "飞升精选", 0, 0, 40),
            zone("feature_rewards", "有益的任务", 0, 0, 50),
        },
    },
    {
        key = "coa", sortOrder = 70, title = "飞升",
        zones = {
            zone("coa_northshire_back", "北郡后山", 0, 0, 10),
            zone("coa_valley_cave", "试炼谷洞窟", 0, 0, 20),
            zone("coa_more", "更多飞升任务", 0, 0, 30),
        },
    },
    {
        key = "turtle", sortOrder = 80, title = "乌龟服",
        zones = {
            zone("turtle_crescent_grove", "新月林地", 32, 0, 10),
            zone("turtle_more", "更多乌龟服任务", 0, 0, 20),
        },
    },
}

-- A continent that the generated catalog already has (newstart, since STORY3A) is
-- merged: our placeholder cards are appended after the real ones.
local function findContinent(key)
    for _, continent in ipairs(catalog.continents) do
        if continent.key == key then return continent end
    end
end

for _, continent in ipairs(extra) do
    local existing = findContinent(continent.key)
    if existing then
        existing.sortOrder = continent.sortOrder
        local have = {}
        for _, z in ipairs(existing.zones) do have[z.key] = true end
        local nextOrder = 100
        for _, z in ipairs(continent.zones) do
            if not have[z.key] then
                z.sortOrder = nextOrder + z.sortOrder
                existing.zones[#existing.zones + 1] = z
            end
        end
    else
        catalog.continents[#catalog.continents + 1] = continent
    end
end

-- STORY4A: dungeon-quest eras. The generated catalog has dg_c1..dg_c3 with the dungeons
-- that have quest lists; everything else from the compendium shows as a "筹备中" card.
local placeholders = Guide.DungeonPlaceholders
if type(placeholders) == "table" then
    for _, entry in ipairs(placeholders) do
        local key = "dg_" .. entry.cat
        local continent = findContinent(key)
        if not continent then
            continent = {key = key, sortOrder = entry.sortOrder, title = entry.title, zones = {}}
            catalog.continents[#catalog.continents + 1] = continent
        else
            continent.sortOrder = entry.sortOrder
        end
        for index, dungeon in ipairs(entry.dungeons or {}) do
            continent.zones[#continent.zones + 1] =
                zone("dg_" .. dungeon[1], dungeon[2], dungeon[3], 0, 500 + index)
        end
        if #continent.zones == 0 then
            continent.zones[1] = zone("dg_more_" .. entry.cat, "更多副本任务", 0, 0, 900)
        end
    end
end
