local SMQ = _G.SoloMainQuest
local API = SMQ.CoreAPI

local ReadModel = {
    enabled = true,
    ready = false,
    failure = "not_initialized",
}
SMQ.RegisterModule("MapReadModel", ReadModel)

local EMPTY_AREAS = {}
local EMPTY_RECORDS = {}

local discoveryStates = {
    LOCKED = true,
    AVAILABLE = true,
    ACTIVE = true,
    COMPLETE = true,
}

local targetPoiStates = {
    ACTIVE = true,
    COMPLETE = true,
}

local function nowMilliseconds()
    if type(debugprofilestop) == "function" then
        return debugprofilestop()
    end
    if type(GetTime) == "function" then
        return (tonumber(GetTime()) or 0) * 1000
    end
    return 0
end

local function familyRecords(scope, family)
    if API.StateStore and API.StateStore.GetFamilyRecords then
        return API.StateStore:GetFamilyRecords(scope, family)
    end
    if not scope or type(scope.records) ~= "table" then
        return EMPTY_RECORDS
    end
    local result = {}
    for _, record in pairs(scope.records) do
        if record.family == family then
            result[#result + 1] = record
        end
    end
    return result
end

local function copyFields(source, target)
    target = target or {}
    for key, value in pairs(source or {}) do
        target[key] = value
    end
    return target
end

local function stateVisible(variantKey, state)
    if variantKey == "target_poi" then
        return targetPoiStates[state] == true
    end
    return discoveryStates[state] == true
end

local function addMapValue(bucket, mapFile, value)
    if type(mapFile) ~= "string" or mapFile == "" then
        return
    end
    local values = bucket[mapFile]
    if not values then
        values = {}
        bucket[mapFile] = values
    end
    values[#values + 1] = value
end

local function addMapFlag(bucket, key, mapFile)
    if type(key) ~= "string" or key == ""
        or type(mapFile) ~= "string" or mapFile == "" then
        return
    end
    bucket[key] = bucket[key] or {}
    bucket[key][mapFile] = true
end

local function normalizePolygon(raw)
    local asset = raw and raw.client_area_asset
    local questId = tonumber(raw and raw.quest_id) or 0
    if questId <= 0 or not asset
        or type(asset.map_file) ~= "string"
        or asset.map_file == ""
        or type(asset.texture) ~= "string"
        or asset.texture == ""
        or type(asset.map_bounds) ~= "table" then
        return nil
    end
    local points = {}
    for _, point in ipairs(asset.points or {}) do
        points[#points + 1] = {
            mapX = tonumber(point.map_x),
            mapY = tonumber(point.map_y),
        }
    end
    return {
        questId = questId,
        polygonId = tonumber(raw.polygon_id) or 0,
        mapFile = asset.map_file,
        texture = asset.texture,
        mapBounds = asset.map_bounds,
        points = points,
    }
end

function ReadModel:Initialize(projection)
    projection = projection or SMQ.generatedCatalog
        or SMQ.GeneratedCatalog
    if type(projection) ~= "table"
        or type(projection.stories) ~= "table" then
        self.ready = false
        self.failure = "catalog_unavailable"
        return false, self.failure
    end

    self.polygonsByQuest = {}
    self.polygonsByMapFile = {}
    self.polygonQuestIds = {}
    self.virtualDefinitionsByQuest = {}
    self.nonVirtualDefinitionsByMapFile = {}
    self.mapsByStoryKey = {}
    self.mapFiles = {}
    self.mapVersions = {}
    self.areaCache = {}
    self.virtualScope = nil
    self.virtualTasks = nil
    self.stats = {
        staticBuilds = 1,
        mapBuilds = 0,
        cacheHits = 0,
        cacheMisses = 0,
        invalidations = 0,
        failures = 0,
        polygons = 0,
        mapFiles = 0,
        lastBuildMs = 0,
        lastBuildMap = nil,
    }

    local nonVirtualByQuest = {}
    for _, story in ipairs(projection.stories) do
        for _, rawPolygon in ipairs(story.poi_polygons or {}) do
            local polygon = normalizePolygon(rawPolygon)
            if polygon then
                local questId = polygon.questId
                self.polygonsByQuest[questId] =
                    self.polygonsByQuest[questId] or {}
                self.polygonsByQuest[questId][
                    #self.polygonsByQuest[questId] + 1
                ] = polygon
                addMapValue(
                    self.polygonsByMapFile,
                    polygon.mapFile,
                    polygon
                )
                self.polygonQuestIds[questId] = true
                self.mapFiles[polygon.mapFile] = true
                self.stats.polygons = self.stats.polygons + 1
            end
        end
        for _, definition in ipairs(story.virtual_tasks or {}) do
            local questId = tonumber(definition.quest_id) or 0
            if questId > 0 then
                self.virtualDefinitionsByQuest[questId] = {
                    taskId = 0,
                    questId = questId,
                    typeKey = "area",
                    title = definition.title or "区域任务：额外目标",
                    objectiveText = definition.objective_text or "",
                    state = "HIDDEN",
                    visible = false,
                    current = 0,
                    required = tonumber(definition.required_count) or 1,
                }
            end
        end
    end

    for _, story in ipairs(projection.stories) do
        for _, task in ipairs(story.tasks or {}) do
            local questId = tonumber(task.quest_id) or 0
            local typeKey = task.type_key or ""
            if questId > 0 and self.polygonsByQuest[questId]
                and typeKey ~= "area" then
                nonVirtualByQuest[questId] = {
                    questId = questId,
                    storyKey = story.story_key,
                    typeKey = typeKey,
                    variantKey = task.variant_key or "default",
                    title = task.title or "",
                }
            end
        end
    end

    for questId, definition in pairs(nonVirtualByQuest) do
        local seenMaps = {}
        for _, polygon in ipairs(self.polygonsByQuest[questId] or {}) do
            local mapFile = polygon.mapFile
            if not seenMaps[mapFile] then
                seenMaps[mapFile] = true
                local item = copyFields(definition)
                item.polygons = {}
                for _, candidate in ipairs(
                    self.polygonsByQuest[questId] or {}
                ) do
                    if candidate.mapFile == mapFile then
                        item.polygons[#item.polygons + 1] = candidate
                    end
                end
                addMapValue(
                    self.nonVirtualDefinitionsByMapFile,
                    mapFile,
                    item
                )
                addMapFlag(
                    self.mapsByStoryKey,
                    definition.storyKey,
                    mapFile
                )
            end
        end
    end

    for mapFile in pairs(self.mapFiles) do
        self.mapVersions[mapFile] = 1
        self.stats.mapFiles = self.stats.mapFiles + 1
    end
    self.failure = nil
    self.ready = true
    return true
end

function ReadModel:IsReady()
    return self.enabled == true and self.ready == true
end

function ReadModel:SetEnabled(enabled)
    self.enabled = enabled == true
    if self.enabled and not self.ready then
        return self:Initialize()
    end
    return true
end

function ReadModel:InvalidateMap(mapFile)
    if not self.mapVersions or not self.mapVersions[mapFile] then
        return false
    end
    self.mapVersions[mapFile] = self.mapVersions[mapFile] + 1
    self.stats.invalidations = self.stats.invalidations + 1
    return true
end

function ReadModel:InvalidateAll()
    if not self.ready then
        return false
    end
    self.virtualScope = nil
    self.virtualTasks = nil
    for mapFile in pairs(self.mapFiles or {}) do
        self:InvalidateMap(mapFile)
    end
    return true
end

function ReadModel:InvalidateScope(scopeKey)
    if not self.ready or type(scopeKey) ~= "string" then
        return false
    end
    if scopeKey == "virtual_tasks" then
        self.virtualScope = nil
        self.virtualTasks = nil
        for mapFile in pairs(self.mapFiles or {}) do
            self:InvalidateMap(mapFile)
        end
        return true
    end
    local storyKey = scopeKey:match("^story:(.+)$")
    if not storyKey then
        return false
    end
    local invalidated = false
    for mapFile in pairs(
        self.mapsByStoryKey[storyKey] or {}
    ) do
        self:InvalidateMap(mapFile)
        invalidated = true
    end
    return invalidated
end

function ReadModel:GetVirtualTasks()
    local scope = API.StateStore:GetScope("virtual_tasks")
    if self.virtualTasks and scope == self.virtualScope then
        return self.virtualTasks
    end

    local tasks = {}
    for _, record in ipairs(familyRecords(scope, "VT")) do
        local fields = record.fields or {}
        local taskId = tonumber(fields[1]) or 0
        local questId = tonumber(fields[16]) or 0
        local definition = self.virtualDefinitionsByQuest[questId] or {}
        local task = {
            taskId = taskId,
            questId = questId,
            typeKey = fields[2] or definition.typeKey or "area",
            title = fields[3] ~= ""
                and fields[3] or definition.title or "",
            objectiveText = fields[4] ~= ""
                and fields[4] or definition.objectiveText or "",
            state = fields[5] or "HIDDEN",
            visible = tonumber(fields[6]) == 1,
            current = tonumber(fields[7]) or 0,
            required = tonumber(fields[8])
                or definition.required or 1,
            mapFile = fields[15] or "",
        }
        tasks[questId > 0
            and questId
            or ("task:" .. tostring(taskId))] = task
    end
    self.virtualScope = scope
    self.virtualTasks = tasks
    return tasks
end

local function taskRecordForDefinition(definition)
    local summary = API.ProgressProjection:GetTaskSummary({
        source_type = "main_quest_map",
        source_id = definition.storyKey,
        story_keys = {definition.storyKey},
    }, {state_store = API.StateStore})
    for _, task in ipairs(summary and summary.tasks or {}) do
        if tonumber(task.questId) == tonumber(definition.questId) then
            return {
                taskId = task.id,
                typeKey = task.typeKey,
                state = string.upper(task.protocolState or "HIDDEN"),
                displayOrder = tonumber(task.displayOrder) or 9999,
                title = task.title or "",
            }
        end
    end
    return nil
end

function ReadModel:BuildMapAreas(mapFile)
    local result = {}
    local virtualTasks = self:GetVirtualTasks()
    for _, polygon in ipairs(
        self.polygonsByMapFile[mapFile] or EMPTY_AREAS
    ) do
        local task = virtualTasks[polygon.questId]
        if task and task.state ~= "REWARDED" then
            local area = copyFields(task)
            area.polygonId = polygon.polygonId
            area.mapFile = polygon.mapFile
            area.texture = polygon.texture
            area.mapBounds = polygon.mapBounds
            area.points = polygon.points
            result[#result + 1] = area
        end
    end

    for _, definition in ipairs(
        self.nonVirtualDefinitionsByMapFile[mapFile] or EMPTY_AREAS
    ) do
        local task = taskRecordForDefinition(definition)
        if task and stateVisible(definition.variantKey, task.state) then
            for _, polygon in ipairs(definition.polygons or {}) do
                local area = copyFields(polygon)
                area.taskId = tonumber(task.taskId) or 0
                area.typeKey = task.typeKey or definition.typeKey
                area.title = task.title ~= ""
                    and task.title or definition.title
                area.state = task.state
                result[#result + 1] = area
            end
        end
    end
    return result
end

function ReadModel:GetAreasForMap(mapFile)
    if not self:IsReady()
        or type(mapFile) ~= "string" or mapFile == "" then
        return nil, self.failure or "read_model_unavailable"
    end
    local version = self.mapVersions[mapFile]
    if not version then
        return EMPTY_AREAS
    end
    local cached = self.areaCache[mapFile]
    if cached and cached.version == version then
        self.stats.cacheHits = self.stats.cacheHits + 1
        return cached.areas
    end

    self.stats.cacheMisses = self.stats.cacheMisses + 1
    local started = nowMilliseconds()
    local ok, areas = pcall(function()
        return self:BuildMapAreas(mapFile)
    end)
    if not ok then
        self.stats.failures = self.stats.failures + 1
        self.failure = tostring(areas)
        self.ready = false
        API.Diagnostics:Record(
            "error",
            "main_quest_map_read_model_failed",
            {map = mapFile, message = self.failure}
        )
        return nil, self.failure
    end
    self.stats.mapBuilds = self.stats.mapBuilds + 1
    self.stats.lastBuildMs = math.max(
        0, nowMilliseconds() - started
    )
    self.stats.lastBuildMap = mapFile
    self.areaCache[mapFile] = {
        version = version,
        areas = areas,
    }
    return areas
end

function ReadModel:GetVirtualOwnedTaskIds(storyKey)
    if not self:IsReady() then
        return nil, "read_model_unavailable"
    end
    local result = {}
    local virtualScope = API.StateStore:GetScope("virtual_tasks")
    for _, record in ipairs(familyRecords(virtualScope, "VT")) do
        local taskId = tonumber((record.fields or {})[1]) or 0
        if taskId > 0 then
            result[taskId] = true
        end
    end
    local storyScope = storyKey
        and API.StateStore:GetScope("story:" .. storyKey)
        or nil
    for _, record in ipairs(familyRecords(storyScope, "MP")) do
        local fields = record.fields or {}
        local taskId = tonumber(fields[2]) or 0
        local questId = tonumber(fields[3]) or 0
        if taskId > 0 and self.polygonQuestIds[questId] then
            result[taskId] = true
        end
    end
    return result
end

function ReadModel:GetDiagnostics()
    local stats = self.stats or {}
    return {
        enabled = self.enabled == true,
        ready = self.ready == true,
        failure = self.failure,
        staticBuilds = tonumber(stats.staticBuilds) or 0,
        mapBuilds = tonumber(stats.mapBuilds) or 0,
        cacheHits = tonumber(stats.cacheHits) or 0,
        cacheMisses = tonumber(stats.cacheMisses) or 0,
        invalidations = tonumber(stats.invalidations) or 0,
        failures = tonumber(stats.failures) or 0,
        polygons = tonumber(stats.polygons) or 0,
        mapFiles = tonumber(stats.mapFiles) or 0,
        lastBuildMs = tonumber(stats.lastBuildMs) or 0,
        lastBuildMap = stats.lastBuildMap,
    }
end

API.EventBus:Subscribe("main_quest:catalog_ready", function()
    ReadModel:Initialize()
end, "SoloMainQuest.MapReadModel")

ReadModel:Initialize()
