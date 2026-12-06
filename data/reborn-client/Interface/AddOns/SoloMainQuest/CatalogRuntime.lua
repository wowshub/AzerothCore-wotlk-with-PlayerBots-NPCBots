local MainQuest = _G.SoloMainQuest
local API = MainQuest.CoreAPI

local Runtime = {
    ready = false,
    failure = "not_initialized",
    storiesByKey = {},
    storiesByMapFile = {},
    orderedStories = {},
}
MainQuest.CatalogRuntime = Runtime

MainQuest.stories = {}
MainQuest.storyOrder = {}
MainQuest.mapFileToStories = {}
MainQuest.questPointIndex = {}
MainQuest.markerLinkIndex = {}
MainQuest.questTitleIndex = {}
MainQuest.npcEntryIndex = {}
MainQuest.npcNameIndex = {}
MainQuest.worldEventPoints = {}

local function shallowCopy(source)
    local result = {}
    for key, value in pairs(source or {}) do
        result[key] = value
    end
    return result
end

local function addOrdered(list, value)
    for _, existing in ipairs(list) do
        if existing == value then
            return
        end
    end
    list[#list + 1] = value
end

local function taskIndexes(rawStory)
    local byQuest = {}
    for _, task in ipairs(rawStory.tasks or {}) do
        local questId = tonumber(task.quest_id)
        if questId then
            byQuest[questId] = byQuest[questId] or {}
            byQuest[questId][#byQuest[questId] + 1] = task
        end
    end
    for _, tasks in pairs(byQuest) do
        table.sort(tasks, function(left, right)
            local leftOrder = tonumber(left.display_order) or 999999
            local rightOrder = tonumber(right.display_order) or 999999
            if leftOrder ~= rightOrder then
                return leftOrder < rightOrder
            end
            return (tonumber(left.chapter_no) or 0)
                < (tonumber(right.chapter_no) or 0)
        end)
    end
    return byQuest
end

local function taskFor(byQuest, questId, chapterNo)
    local candidates = byQuest[tonumber(questId)] or {}
    local fallback = candidates[1]
    for _, task in ipairs(candidates) do
        if tonumber(chapterNo)
            and tonumber(task.chapter_no) == tonumber(chapterNo) then
            return task
        end
    end
    return fallback
end

local function markerValue(task)
    return task and task.type_key == "challenge" and 4 or 1
end

local function normalizePoint(raw, story, task)
    local chapterNo = tonumber(raw.chapter_no)
        or tonumber(task and task.chapter_no)
        or 0
    local chapter = story.chaptersById
        and story.chaptersById[chapterNo]
        or nil
    return {
        quest = tonumber(raw.quest_id) or 0,
        story = story.storyKey,
        mapFile = raw.client_map_file or story.mapFile,
        clientMapFile = raw.client_map_file or story.mapFile,
        clientMapScope = raw.client_map_scope or "WORLD_MAP",
        pointKey = raw.point_key,
        map = tonumber(raw.map_id) or 0,
        zone = tonumber(raw.zone_id) or 0,
        area = tonumber(raw.area_id) or 0,
        chapter = chapterNo,
        step = tonumber(task and task.display_order)
            or tonumber(raw.sort_order)
            or 0,
        marker = markerValue(task),
        mapX = tonumber(raw.map_x),
        mapY = tonumber(raw.map_y),
        displayRadius = tonumber(raw.display_radius) or 0,
        objectEntry = tonumber(raw.object_entry) or 0,
        objectType = raw.object_type or "",
        objectName = raw.object_name or "",
        questTitle = task and task.title or "",
        chapterTitle = chapter and chapter.title or "",
        typeKey = task and task.type_key or "chapter",
        variantKey = task and task.variant_key or "default",
    }
end

local function normalizeMarker(raw, story, task)
    return {
        quest = tonumber(raw.quest_id) or 0,
        story = story.storyKey,
        chapter = tonumber(task and task.chapter_no) or 0,
        entry = tonumber(raw.object_entry) or 0,
        name = raw.name or "",
        role = raw.object_role or "",
        objectType = raw.object_type or "",
        map = tonumber(raw.map_id) or 0,
        zone = tonumber(raw.zone_id) or 0,
        area = tonumber(raw.area_id) or 0,
        order = tonumber(raw.priority)
            or tonumber(task and task.display_order)
            or 0,
        title = task and task.title or "",
        marker = markerValue(task),
        typeKey = task and task.type_key or "chapter",
        variantKey = task and task.variant_key or "default",
    }
end

local function candidateIdentity(candidate)
    return table.concat({
        candidate.story or "",
        candidate.quest or 0,
        candidate.entry or 0,
        candidate.role or "",
    }, ":")
end

local function candidateLess(left, right)
    if (left.storyOrder or 9999) ~= (right.storyOrder or 9999) then
        return (left.storyOrder or 9999) < (right.storyOrder or 9999)
    end
    if (left.chapter or 0) ~= (right.chapter or 0) then
        return (left.chapter or 0) < (right.chapter or 0)
    end
    if (left.quest or 0) ~= (right.quest or 0) then
        return (left.quest or 0) < (right.quest or 0)
    end
    return (left.entry or 0) < (right.entry or 0)
end

local function addCandidate(bucket, key, candidate)
    if key == nil or key == "" or key == 0 then
        return
    end
    bucket[key] = bucket[key] or {}
    local identity = candidateIdentity(candidate)
    for _, existing in ipairs(bucket[key]) do
        if candidateIdentity(existing) == identity then
            return
        end
    end
    bucket[key][#bucket[key] + 1] = candidate
    table.sort(bucket[key], candidateLess)
end

local function indexQuestTitle(story, pointOrLink)
    local key = MainQuest.NormalizeQuestTitle(pointOrLink.questTitle
        or pointOrLink.title)
    if not key then
        return
    end
    addCandidate(MainQuest.questTitleIndex, key, {
        quest = tonumber(pointOrLink.quest) or 0,
        story = story.storyKey,
        chapter = tonumber(pointOrLink.chapter) or 0,
        marker = tonumber(pointOrLink.marker) or 1,
        typeKey = pointOrLink.typeKey or "chapter",
        entry = tonumber(pointOrLink.objectEntry or pointOrLink.entry) or 0,
        title = pointOrLink.questTitle or pointOrLink.title or "",
        storyOrder = story.sortOrder or 9999,
    })
end

local function indexMarker(story, link)
    local questId = tonumber(link.quest)
    if not questId then
        return
    end
    local role = link.role or ""
    MainQuest.markerLinkIndex[questId] =
        MainQuest.markerLinkIndex[questId] or {}
    MainQuest.markerLinkIndex[questId][role] =
        MainQuest.markerLinkIndex[questId][role] or {}
    MainQuest.markerLinkIndex[questId][role][
        #MainQuest.markerLinkIndex[questId][role] + 1
    ] = link

    if link.objectType ~= "C" or (tonumber(link.entry) or 0) <= 0 then
        return
    end
    local candidate = {
        quest = questId,
        story = story.storyKey,
        chapter = tonumber(link.chapter) or 0,
        marker = tonumber(link.marker) or 1,
        entry = tonumber(link.entry) or 0,
        name = link.name,
        title = link.title,
        role = role,
        state = "AVAILABLE",
        typeKey = link.typeKey or "chapter",
        displayOrder = tonumber(link.order) or 9999,
        map = tonumber(link.map) or 0,
        zone = tonumber(link.zone) or 0,
        area = tonumber(link.area) or 0,
        storyOrder = story.sortOrder or 9999,
    }
    addCandidate(MainQuest.npcEntryIndex, candidate.entry, candidate)
    addCandidate(
        MainQuest.npcNameIndex,
        MainQuest.NormalizeName(candidate.name),
        candidate
    )
end

local function indexPoint(story, point)
    local questId = tonumber(point.quest)
    if not questId then
        return
    end
    MainQuest.questPointIndex[story.storyKey] =
        MainQuest.questPointIndex[story.storyKey] or {}
    MainQuest.questPointIndex[story.storyKey][questId] =
        MainQuest.questPointIndex[story.storyKey][questId] or {}
    local points = MainQuest.questPointIndex[story.storyKey][questId]
    points[#points + 1] = point
    indexQuestTitle(story, point)
end

local function validProjection(projection)
    if type(projection) ~= "table" or type(projection.meta) ~= "table" then
        return false, "missing_projection"
    end
    local meta = projection.meta
    if meta.projection_name ~= "main_quest" then
        return false, "wrong_projection"
    end
    if tonumber(meta.schema_version) ~= 1 then
        return false, "unsupported_schema"
    end
    if tostring(meta.core_api_version or "") ~= tostring(API.version) then
        return false, "api_version_mismatch"
    end
    if type(projection.stories) ~= "table"
        or type(projection.task_type_registry) ~= "table" then
        return false, "invalid_task_payload"
    end
    local identity = API.StoryRepository:GetCatalogIdentity()
    if not identity then
        return false, "core_catalog_unavailable"
    end
    if tonumber(meta.catalog_revision)
            ~= tonumber(identity.catalog_revision)
        or tostring(meta.catalog_checksum or "")
            ~= tostring(identity.catalog_checksum or "") then
        return false, "core_catalog_identity_mismatch"
    end
    return true
end

function Runtime:Initialize(projection)
    projection = projection or MainQuest.GeneratedCatalog
    local valid, reason = validProjection(projection)
    if not valid then
        self.ready = false
        self.failure = reason
        API.Diagnostics:Record("error", "main_quest_catalog_rejected", {
            reason = tostring(reason),
        })
        return false, reason
    end

    local byKey = {}
    local byMapFile = {}
    local ordered = {}
    local rawSeen = {}
    for _, rawStory in ipairs(projection.stories) do
        local storyKey = rawStory.story_key
        local coreStory = API.StoryRepository:GetStory(storyKey)
        if type(storyKey) ~= "string" or storyKey == ""
            or rawSeen[storyKey] or not coreStory then
            self.ready = false
            self.failure = "invalid_story_projection"
            return false, self.failure
        end
        rawSeen[storyKey] = true

        local story = shallowCopy(coreStory)
        story.coreStory = coreStory
        story.generatedMeta = rawStory
        story.taskProjection = rawStory
        story.questPoints = {}
        story.markerLinks = {}
        story.virtualTasks = rawStory.virtual_tasks or {}
        story.poiPolygons = rawStory.poi_polygons or {}

        local byQuest = taskIndexes(rawStory)
        for _, rawPoint in ipairs(rawStory.points or {}) do
            local task = taskFor(
                byQuest, rawPoint.quest_id, rawPoint.chapter_no
            )
            story.questPoints[#story.questPoints + 1] =
                normalizePoint(rawPoint, story, task)
        end
        for _, rawObject in ipairs(rawStory.objects or {}) do
            local task = taskFor(byQuest, rawObject.quest_id)
            story.markerLinks[#story.markerLinks + 1] =
                normalizeMarker(rawObject, story, task)
        end

        byKey[storyKey] = story
        ordered[#ordered + 1] = story
        local mapFile = story.mapFile
        if mapFile and mapFile ~= "" then
            byMapFile[mapFile] = byMapFile[mapFile] or {}
            byMapFile[mapFile][#byMapFile[mapFile] + 1] = story
        end
    end
    table.sort(ordered, function(left, right)
        if left.sortOrder ~= right.sortOrder then
            return left.sortOrder < right.sortOrder
        end
        return left.storyKey < right.storyKey
    end)
    for _, stories in pairs(byMapFile) do
        table.sort(stories, function(left, right)
            if left.sortOrder ~= right.sortOrder then
                return left.sortOrder < right.sortOrder
            end
            return left.storyKey < right.storyKey
        end)
    end

    self.storiesByKey = byKey
    self.storiesByMapFile = byMapFile
    self.orderedStories = ordered
    self.failure = nil
    self.ready = true

    MainQuest.generatedCatalog = projection
    MainQuest.dataVersion = tostring(projection.meta.catalog_revision)
    MainQuest.stories = byKey
    MainQuest.storyOrder = {}
    MainQuest.mapFileToStories = {}

    for _, story in ipairs(ordered) do
        MainQuest.storyOrder[#MainQuest.storyOrder + 1] = story.storyKey
        if story.mapFile and story.mapFile ~= "" then
            MainQuest.mapFileToStories[story.mapFile] =
                MainQuest.mapFileToStories[story.mapFile] or {}
            addOrdered(
                MainQuest.mapFileToStories[story.mapFile],
                story.storyKey
            )
        end
        for _, point in ipairs(story.questPoints) do
            indexPoint(story, point)
        end
        for _, link in ipairs(story.markerLinks) do
            indexMarker(story, link)
            indexQuestTitle(story, link)
        end
    end
    API.EventBus:Publish("main_quest:catalog_ready", {
        stories = #ordered,
        catalog_revision = tonumber(projection.meta.catalog_revision),
        projection_sha256 = projection.meta.projection_sha256,
    })
    return true
end

function Runtime:IsReady()
    return self.ready == true
end

function Runtime:GetFailure()
    return self.failure
end

function Runtime:GetStory(storyKey)
    return self.ready and self.storiesByKey[storyKey] or nil
end

function Runtime:GetStoriesByMapFile(mapFile)
    local result = {}
    for index, story in ipairs(
        self.ready and self.storiesByMapFile[mapFile] or {}
    ) do
        result[index] = story
    end
    return result
end

function MainQuest.GetQuestPoints(storyKey, questId)
    local byStory = MainQuest.questPointIndex[storyKey]
    return byStory and byStory[tonumber(questId)] or {}
end

function MainQuest.GetMarkerLinks(questId, role)
    local byQuest = MainQuest.markerLinkIndex[tonumber(questId)]
    if not byQuest then
        return {}
    end
    if role and byQuest[role] then
        return byQuest[role]
    end
    local result = {}
    for _, links in pairs(byQuest) do
        for _, link in ipairs(links) do
            result[#result + 1] = link
        end
    end
    return result
end

function MainQuest.FindQuestCandidatesByTitle(title)
    local key = MainQuest.NormalizeQuestTitle(title)
    return key and MainQuest.questTitleIndex[key] or {}
end

function MainQuest.FindQuestByTitle(title)
    return MainQuest.FindQuestCandidatesByTitle(title)[1]
end

function MainQuest.GetWorldEventPoints(mapFile)
    local result = {}
    for _, point in ipairs(MainQuest.worldEventPoints) do
        local story = point.story and Runtime:GetStory(point.story)
        local visible = not story or API.Visibility:StoryVisible(story)
        if visible and (not mapFile or point.mapFile == mapFile) then
            result[#result + 1] = point
        end
    end
    return result
end

Runtime:Initialize()
