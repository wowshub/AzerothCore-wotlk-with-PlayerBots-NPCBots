local Core = _G.SoloStoryCore

local Repository = {
    ready = false,
    failure = "not_initialized",
    storiesByKey = {},
    storiesByMapFile = {},
    storiesByMapId = {},
    orderedStories = {},
    identity = nil,
}
Core.StoryRepository = Repository

local function addIndex(index, key, story)
    if key == nil or key == "" then
        return
    end
    index[key] = index[key] or {}
    index[key][#index[key] + 1] = story
end

local function normalizeChapter(raw)
    local chapter = Core.ShallowCopy(raw)
    chapter.chapter = tonumber(raw.chapter_no) or 0
    chapter.chapterNo = chapter.chapter
    chapter.order = tonumber(raw.sort_order) or chapter.chapter
    chapter.minLevel = tonumber(raw.min_level) or 0
    chapter.story_text = raw.story_text or raw.summary
    chapter.story = raw.story_text or raw.summary
    chapter.completion = raw.completion_text
    return chapter
end

local function normalizeTask(raw)
    local task = Core.ShallowCopy(raw)
    task.questId = tonumber(raw.quest_id) or 0
    task.chapterNo = tonumber(raw.chapter_no) or 0
    task.displayOrder = tonumber(raw.display_order) or 0
    return task
end

local function normalizeStory(raw)
    local story = Core.ShallowCopy(raw)
    story.storyKey = raw.story_key
    story.mapFile = raw.map_file
    story.mapId = tonumber(raw.map_id) or 0
    story.zoneId = tonumber(raw.zone_id) or 0
    story.sortOrder = tonumber(raw.sort_order) or 9999
    story.contentVersion = raw.content_version
    story.dataVersion = raw.content_version
    story.chapterOrder = {}
    story.chaptersById = {}
    story.chapters = {}
    for _, rawChapter in ipairs(raw.chapters or {}) do
        local chapter = normalizeChapter(rawChapter)
        story.chapters[#story.chapters + 1] = chapter
        story.chapterOrder[#story.chapterOrder + 1] = chapter.chapter
        story.chaptersById[chapter.chapter] = chapter
    end
    table.sort(story.chapters, function(left, right)
        if left.order ~= right.order then
            return left.order < right.order
        end
        return left.chapter < right.chapter
    end)
    story.chapterOrder = {}
    for _, chapter in ipairs(story.chapters) do
        story.chapterOrder[#story.chapterOrder + 1] = chapter.chapter
    end
    story.tasks = {}
    for _, rawTask in ipairs(raw.tasks or {}) do
        story.tasks[#story.tasks + 1] = normalizeTask(rawTask)
    end
    return story
end

local function validProjection(projection)
    if type(projection) ~= "table" or type(projection.meta) ~= "table" then
        return false, "missing_projection"
    end
    local meta = projection.meta
    if meta.projection_name ~= "core" then
        return false, "wrong_projection"
    end
    if tonumber(meta.schema_version) ~= 1 then
        return false, "unsupported_schema"
    end
    if tostring(meta.core_api_version or "") ~= Core.apiVersion then
        return false, "api_version_mismatch"
    end
    if not tonumber(meta.catalog_revision)
        or tonumber(meta.catalog_revision) <= 0 then
        return false, "invalid_catalog_revision"
    end
    if type(meta.projection_sha256) ~= "string"
        or not meta.projection_sha256:match("^[0-9a-f]+$")
        or #meta.projection_sha256 ~= 64 then
        return false, "invalid_projection_hash"
    end
    if type(projection.stories) ~= "table"
        or type(projection.story_order) ~= "table" then
        return false, "invalid_story_payload"
    end
    return true
end

function Repository:Initialize(projection)
    projection = projection or Core.GeneratedStoryIndex
    local valid, reason = validProjection(projection)
    if not valid then
        self.ready = false
        self.failure = reason
        self.storiesByKey = {}
        self.storiesByMapFile = {}
        self.storiesByMapId = {}
        self.orderedStories = {}
        self.identity = nil
        Core.Diagnostics:Record("error", "catalog_rejected", {reason = reason})
        return false, reason
    end

    local rawByKey = {}
    for _, rawStory in ipairs(projection.stories) do
        local key = rawStory.story_key
        if type(key) ~= "string" or key == "" or rawByKey[key] then
            self.ready = false
            self.failure = "invalid_story_key"
            Core.Diagnostics:Record("error", "catalog_rejected", {
                reason = self.failure,
            })
            return false, self.failure
        end
        rawByKey[key] = rawStory
    end

    local byKey = {}
    local byMapFile = {}
    local byMapId = {}
    local ordered = {}
    local seen = {}
    for _, key in ipairs(projection.story_order) do
        local rawStory = rawByKey[key]
        if not rawStory or seen[key] then
            self.ready = false
            self.failure = "invalid_story_order"
            Core.Diagnostics:Record("error", "catalog_rejected", {
                reason = self.failure,
            })
            return false, self.failure
        end
        seen[key] = true
        local story = normalizeStory(rawStory)
        byKey[key] = story
        ordered[#ordered + 1] = story
        addIndex(byMapFile, story.mapFile, story)
        addIndex(byMapId, story.mapId, story)
    end
    if #ordered ~= #projection.stories then
        self.ready = false
        self.failure = "incomplete_story_order"
        Core.Diagnostics:Record("error", "catalog_rejected", {
            reason = self.failure,
        })
        return false, self.failure
    end

    local meta = projection.meta
    self.storiesByKey = byKey
    self.storiesByMapFile = byMapFile
    self.storiesByMapId = byMapId
    self.orderedStories = ordered
    self.identity = {
        catalog_revision = tonumber(meta.catalog_revision),
        catalog_checksum = tostring(meta.catalog_checksum or ""),
        schema_version = tonumber(meta.schema_version),
        core_api_version = tostring(meta.core_api_version),
        projection_name = tostring(meta.projection_name),
        projection_sha256 = tostring(meta.projection_sha256),
        input_manifest_sha256 = tostring(meta.input_manifest_sha256 or ""),
        generator_version = tostring(meta.generator_version or ""),
    }
    self.ready = true
    self.failure = nil
    Core.EventBus:Publish("catalog:ready", self:GetCatalogIdentity())
    return true
end

function Repository:IsReady()
    return self.ready == true
end

function Repository:GetFailure()
    return self.failure
end

function Repository:GetStory(storyKey)
    if not self.ready then
        return nil
    end
    return self.storiesByKey[storyKey]
end

function Repository:GetStoriesByMap(map)
    if not self.ready then
        return {}
    end
    local source
    if type(map) == "number" then
        source = self.storiesByMapId[map]
    else
        source = self.storiesByMapFile[tostring(map or "")]
    end
    local result = {}
    for index, story in ipairs(source or {}) do
        result[index] = story
    end
    return result
end

function Repository:GetCatalogIdentity()
    if not self.identity then
        return nil
    end
    return Core.ShallowCopy(self.identity)
end

Repository:Initialize()
