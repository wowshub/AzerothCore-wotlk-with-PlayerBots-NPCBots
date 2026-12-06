local SMQ = _G.SoloMainQuest

local Map = {}
SMQ.RegisterModule("Map", Map)

local MAP_PIN_SIZE = 30
local MAP_PANEL_WIDTH = 360
local MAP_PANEL_CONTENT_WIDTH = 320
local MAP_PANEL_MIN_HEIGHT = 220
local MAP_PANEL_MAX_HEIGHT = 460
local MAP_PANEL_MARGIN_TOP = 36
local MAP_PANEL_GAP = 8
local MAP_PANEL_BG_ALPHA = 0.78
local MAP_PANEL_ROW_HEIGHT = 48
local MINIMAP_NEARBY_DISTANCE = 0.045
local MINIMAP_MARKER_RADIUS = 66
local MINIMAP_SAMPLE_INTERVAL = 0.05
local MINIMAP_SMOOTHING = 14
local MINIMAP_MASK_STRIPS = 48
local MINIMAP_MASK_PADDING = 4
local BONUS_AREA_GOLD = {0.95, 0.72, 0.12}

local mapLayer
local mapPins = {}
local mapAreas = {}
local worldMapBlobs = {}
local minimapBlobFrames = {}
local minimapUpdater
local mapPanel
local worldMapFilterButton
local worldMapFilterPanel
local worldMapFilterChecks = {}
local mapHooked = false
local hoveredVirtualQuestId

local worldMapTaskTypeOrder = {
    {key = "chapter", label = "章节"},
    {key = "route", label = "跑腿"},
    {key = "area", label = "区域"},
    {key = "challenge", label = "挑战"},
    {key = "epic", label = "史诗"},
    {key = "recruitment", label = "招募"},
    {key = "world_event", label = "世界事件"},
}

local function worldMapTypeVisible(typeKey)
    return not SMQ.IsWorldMapTaskTypeVisible or SMQ.IsWorldMapTaskTypeVisible(typeKey)
end

local function getCurrentMapFile()
    if not GetMapInfo then
        return nil
    end
    local mapFile = GetMapInfo()
    if mapFile == "" then
        return nil
    end
    return mapFile
end

local function getCurrentClientMapId()
    if type(GetInstanceInfo) ~= "function" then return nil end
    local _, instanceType, _, _, _, _, _, instanceMapId = GetInstanceInfo()
    instanceMapId = tonumber(instanceMapId)
    if instanceType and instanceType ~= "none" and instanceMapId and instanceMapId > 0 then
        return instanceMapId
    end
    return nil
end

function Map:GetCurrentClientMapId()
    return getCurrentClientMapId()
end

local function getCurrentMapStories()
    local mapFile = getCurrentMapFile()
    local mapFileToStories = SMQ.mapFileToStories or {}
    if mapFile and mapFileToStories[mapFile] and SMQ.GetStoriesByMapFile then
        return SMQ.GetStoriesByMapFile(mapFile)
    end
    return {}
end

local function chapterProgressForStories(stories, stateStore)
    local chapters = {}
    stateStore = stateStore or SMQ.StateStore
    for _, story in ipairs(stories or {}) do
        local storyKey = story and story.storyKey
        for _, rawChapterNo in ipairs(story.chapterOrder or {}) do
            local chapterNo = tonumber(rawChapterNo) or 0
            if storyKey and chapterNo > 0 then
                local chapter = SMQ.ProgressProjection:GetChapter(
                    storyKey,
                    chapterNo,
                    {state_store = stateStore}
                )
                if chapter then
                    chapters[#chapters + 1] = chapter
                end
            end
        end
    end
    table.sort(chapters, function(left, right)
        local leftStory = SMQ.GetStory(left.story)
        local rightStory = SMQ.GetStory(right.story)
        local leftStoryOrder = tonumber(leftStory and leftStory.sortOrder) or 9999
        local rightStoryOrder = tonumber(rightStory and rightStory.sortOrder) or 9999
        if leftStoryOrder ~= rightStoryOrder then
            return leftStoryOrder < rightStoryOrder
        end
        local leftOrder = tonumber(left.order) or tonumber(left.chapter) or 0
        local rightOrder = tonumber(right.order) or tonumber(right.chapter) or 0
        if leftOrder ~= rightOrder then
            return leftOrder < rightOrder
        end
        local leftChapter = tonumber(left.chapter) or 0
        local rightChapter = tonumber(right.chapter) or 0
        if leftChapter ~= rightChapter then
            return leftChapter < rightChapter
        end
        local leftKey = SMQ.StoryChapterKey(left.story, left.chapter)
        local rightKey = SMQ.StoryChapterKey(right.story, right.chapter)
        return leftKey < rightKey
    end)
    return chapters
end

function Map:CollectPanelChapters(stories, stateStore)
    return chapterProgressForStories(stories, stateStore)
end

local CHAPTER_VIEW_STYLES = {
    completed = {
        name = "completed",
        icon = "Interface\\RaidFrame\\ReadyCheck-Ready",
        textColor = {0.44, 0.88, 0.44},
        backgroundColor = {0.08, 0.24, 0.10, 0.42},
        borderColor = {0.34, 0.72, 0.34, 0.65},
    },
    active = {
        name = "active",
        icon = SMQ.textures.active,
        textColor = {1.00, 0.82, 0.20},
        backgroundColor = {0.25, 0.18, 0.04, 0.48},
        borderColor = {0.95, 0.72, 0.12, 0.95},
    },
    available = {
        name = "available",
        icon = SMQ.textures.available,
        textColor = {1.00, 0.82, 0.00},
        backgroundColor = {0.20, 0.15, 0.03, 0.34},
        borderColor = {0.72, 0.54, 0.12, 0.60},
    },
    locked = {
        name = "locked",
        icon = SMQ.textures.locked,
        textColor = {0.48, 0.48, 0.48},
        backgroundColor = {0.06, 0.06, 0.06, 0.48},
        borderColor = {0.30, 0.30, 0.30, 0.48},
    },
}
CHAPTER_VIEW_STYLES.not_started = CHAPTER_VIEW_STYLES.locked
CHAPTER_VIEW_STYLES.syncing = CHAPTER_VIEW_STYLES.locked
CHAPTER_VIEW_STYLES.unavailable = CHAPTER_VIEW_STYLES.locked

local function formalOperatorLabel(operator, amount, required)
    operator = string.upper(operator or "ALL")
    if operator == "ANY" then
        return "ANY（任选 " .. tostring((tonumber(amount) or 0) > 0 and amount or required) .. " 项）"
    end
    return "ALL（全部完成）"
end

local function formalTreeLines(roots)
    local lines = {}
    local function append(nodes, depth)
        for _, node in ipairs(nodes or {}) do
            local prefix = string.rep("  ", depth)
            local label
            if node.nodeKind == "BRANCH" then
                label = node.teamMask == 1 and "联盟分支"
                    or (node.teamMask == 2 and "部落分支" or "共同分支")
            elseif node.nodeKind == "LEAF" then
                label = "任务 " .. tostring(node.questId)
                lines[#lines + 1] = prefix .. label .. "：" .. (node.complete and "已完成" or "未完成")
            else
                label = "条件组合"
            end
            if node.nodeKind ~= "LEAF" then
                lines[#lines + 1] = prefix .. label .. "："
                    .. formalOperatorLabel(node.operator, node.amount, node.required)
                    .. " · 完成 " .. tostring(node.completed) .. "/需要 " .. tostring(node.required)
            end
            append(node.children, depth + 1)
        end
    end
    append(roots, 0)
    return lines
end

function Map:BuildChapterViewModel(chapter)
    chapter = chapter or {}
    local status = chapter.state or "not_started"
    local style = CHAPTER_VIEW_STYLES[status] or CHAPTER_VIEW_STYLES.locked
    local summary = chapter.story_text or chapter.summary
    if not summary or summary == "" then
        summary = "暂无章节记录。"
    end
    local completed = tonumber(chapter.completed) or 0
    local total = tonumber(chapter.total) or 0
    local isFormal = chapter.isFormal == true
    local required = tonumber(chapter.required) or total
    local operator = isFormal and string.upper(chapter.operator or "ALL") or nil
    local operatorLabel = operator and formalOperatorLabel(operator, chapter.amount, required) or nil
    local branchLabels = {}
    for _, node in ipairs(chapter.formalNodes or {}) do
        if node.nodeKind == "BRANCH" then
            local faction = node.teamMask == 1 and "联盟分支"
                or (node.teamMask == 2 and "部落分支" or "共同分支")
            local label = formalOperatorLabel(node.operator, node.amount, node.required)
            branchLabels[#branchLabels + 1] = faction .. "：" .. label
        end
    end
    table.sort(branchLabels)
    return {
        chapter = chapter,
        title = chapter.title or ("章节 " .. tostring(chapter.chapter or "")),
        summary = summary,
        status = status,
        statusLabel = SMQ.chapterStateLabel[status] or status,
        minLevel = tonumber(chapter.minLevel) or 0,
        completed = completed,
        total = total,
        required = required,
        isFormal = isFormal,
        operator = operator,
        operatorLabel = operatorLabel,
        branchSummary = #branchLabels > 0 and table.concat(branchLabels, "；") or nil,
        formalTree = chapter.formalTree or {},
        formalTreeLines = formalTreeLines(chapter.formalTree),
        progress = isFormal and ("完成 " .. tostring(completed) .. " / 需要 " .. tostring(required))
            or (tostring(completed) .. "/" .. tostring(total)),
        currentQuest = tonumber(chapter.currentQuest) or 0,
        tasks = chapter.tasks or {},
        icon = style.icon,
        style = style.name,
        textColor = style.textColor,
        backgroundColor = style.backgroundColor,
        borderColor = style.borderColor,
    }
end

function Map:ApplyChapterStatusIcon(texture, view)
    if not texture then
        return false
    end
    texture:SetTexture(nil)
    local icon = view and view.icon or SMQ.textures.locked
    if icon and icon ~= "" then
        texture:SetTexture(icon)
    end
    local color = view and view.textColor or {1, 1, 1}
    if texture.SetVertexColor then
        texture:SetVertexColor(color[1], color[2], color[3])
    end
    if texture.SetAlpha then
        local status = view and view.status
        texture:SetAlpha((status == "locked" or status == "not_started") and 0.58 or 1)
    end
    return true
end

function Map:BuildPanelModel(story, chapters)
    chapters = chapters or {}
    local title = story and story.title
    if not title or title == "" then
        title = "地区故事"
    end
    local summary
    if story then
        if story.summary and story.summary ~= "" then
            summary = story.summary
        elseif story.story_text and story.story_text ~= "" then
            summary = story.story_text
        elseif story.story and story.story ~= "" then
            summary = story.story
        end
    end
    if not summary then
        summary = "暂无地区故事简介。"
    end
    local model = {
        visible = #chapters > 0,
        heading = "地区故事",
        title = title,
        summary = summary,
        completed = 0,
        total = #chapters,
        chapters = {},
    }
    for i = 1, #chapters do
        local chapterModel = self:BuildChapterViewModel(chapters[i])
        model.chapters[#model.chapters + 1] = chapterModel
        if chapterModel.status == "completed" then
            model.completed = model.completed + 1
        end
    end
    return model
end

local function worldEventState(eventKey)
    local scope = SMQ.StateStore:GetScope("events")
    for _, record in pairs(scope and scope.records or {}) do
        if record.family == "EV" and record.fields[1] == eventKey then
            return {
                eventKey = eventKey,
                state = record.fields[2],
                occurrence = record.fields[3],
                scheduledEnd = tonumber(record.fields[4]) or 0,
                scheduleType = record.fields[5],
                characterState = record.fields[6],
            }
        end
    end
    return nil
end

local function openWorldEventPoints(mapFile)
    local points = {}
    if not worldMapTypeVisible("world_event") then return points end
    for _, point in ipairs(SMQ.GetWorldEventPoints and SMQ.GetWorldEventPoints(mapFile) or {}) do
        local event = worldEventState(point.eventKey)
        if point.typeKey == "world_event" and event and event.state == "OPEN" then
            local visiblePoint = {}
            for key, value in pairs(point) do
                visiblePoint[key] = value
            end
            visiblePoint.event = event
            points[#points + 1] = visiblePoint
        end
    end
    return points
end

local function storyMatchesMapFile(storyKey, mapFile)
    if not mapFile or mapFile == "" then
        return true
    end
    local story = SMQ.GetStory(storyKey)
    return not story or not story.mapFile or story.mapFile == mapFile
end

local function pointMatchesClientMap(story, pointMap, scope, clientMapFile, mapFile, mapId)
    if not mapFile or mapFile == "" then return true end
    scope = string.upper(scope or "WORLD_MAP")
    clientMapFile = clientMapFile ~= "" and clientMapFile or (story and story.mapFile or "")
    if clientMapFile ~= "" and clientMapFile ~= mapFile then return false end
    if scope == "INSTANCE_MAP" and tonumber(mapId) and tonumber(mapId) > 0
        and tonumber(pointMap) and tonumber(pointMap) > 0 then
        return tonumber(pointMap) == tonumber(mapId)
    end
    return scope == "WORLD_MAP" or scope == "ZONE_MAP" or scope == "INSTANCE_MAP"
end

local function areaObjectivePoints(storyKey, mapFile, mapId)
    local points = {}
    if not worldMapTypeVisible("area") then return points end
    local story = SMQ.GetStory(storyKey)
    local scope = storyKey and SMQ.StateStore:GetScope("story:" .. storyKey)
    for _, record in pairs(scope and scope.records or {}) do
        local fields = record.fields or {}
        local pointMap = tonumber(fields[6]) or 0
        local clientMapScope = fields[14] ~= "" and fields[14] or "WORLD_MAP"
        local clientMapFile = fields[15] ~= "" and fields[15] or (story and story.mapFile or "")
        if record.family == "MP" and fields[5] == "area"
            and pointMatchesClientMap(story, pointMap, clientMapScope, clientMapFile, mapFile, mapId) then
            points[#points + 1] = {
                pointId = tonumber(fields[1]) or 0,
                taskId = tonumber(fields[2]) or 0,
                quest = tonumber(fields[3]) or 0,
                story = fields[4],
                typeKey = fields[5],
                map = pointMap,
                zone = tonumber(fields[7]) or 0,
                area = tonumber(fields[8]) or 0,
                mapX = tonumber(fields[9]),
                mapY = tonumber(fields[10]),
                displayRadius = tonumber(fields[11]) or 0,
                iconKey = fields[12],
                state = fields[13],
                clientMapScope = clientMapScope,
                clientMapFile = clientMapFile,
                pointKey = fields[16] ~= "" and fields[16] or nil,
                questTitle = "区域任务：额外目标",
            }
        end
    end
    table.sort(points, function(left, right)
        return left.pointId < right.pointId
    end)
    return points
end

local visibleMapPointStates = {
    AVAILABLE = true,
}

local discoveryMapPointStates = {
    LOCKED = true,
    AVAILABLE = true,
    ACTIVE = true,
    COMPLETE = true,
}

local targetPoiMapPointStates = {
    ACTIVE = true,
    COMPLETE = true,
}

local nonVirtualPoiStates = discoveryMapPointStates
local function nonVirtualPoiStateVisible(variantKey, state)
    if variantKey == "target_poi" then
        return targetPoiMapPointStates[state]
    end
    return nonVirtualPoiStates[state]
end

local function staticQuestPoint(storyKey, questId, mapX, mapY, pointKey)
    local best
    local bestDistance
    for _, point in ipairs(SMQ.GetQuestPoints(storyKey, questId) or {}) do
        if pointKey and point.pointKey == pointKey then return point end
        local dx = (tonumber(point.mapX) or mapX or 0) - (mapX or 0)
        local dy = (tonumber(point.mapY) or mapY or 0) - (mapY or 0)
        local distance = dx * dx + dy * dy
        if not bestDistance or distance < bestDistance then
            best = point
            bestDistance = distance
        end
    end
    return best
end

local function smq2MapPointsForStory(storyKey, mapFile, mapId)
    local points = {}
    local scope = storyKey and SMQ.StateStore:GetScope("story:" .. storyKey)
    local tasks = {}
    local chapterProgress = {}
    local story = SMQ.GetStory(storyKey)
    for _, chapterNo in ipairs(story and story.chapterOrder or {}) do
        local chapter = SMQ.ProgressProjection:GetChapter(
            storyKey,
            chapterNo,
            {state_store = SMQ.StateStore}
        )
        if chapter then
            chapterProgress[tonumber(chapterNo) or 0] = {
                completed = tonumber(chapter.completed) or 0,
                total = tonumber(chapter.total) or 0,
            }
            for _, task in ipairs(chapter.tasks or {}) do
                tasks[tonumber(task.id) or 0] = {
                    questTitle = task.title or "",
                    state = task.protocolState or "HIDDEN",
                    variantKey = task.variantKey or "default",
                }
            end
        end
    end
    for _, record in pairs(scope and scope.records or {}) do
        if record.family == "MP" then
            local fields = record.fields or {}
            local taskId = tonumber(fields[2]) or 0
            local questId = tonumber(fields[3]) or 0
            local typeKey = fields[5] or "chapter"
            local state = string.upper(fields[13] or (tasks[taskId] and tasks[taskId].state) or "HIDDEN")
            local pointMap = tonumber(fields[6]) or 0
            local clientMapScope = fields[14] ~= "" and fields[14] or "WORLD_MAP"
            local clientMapFile = fields[15] ~= "" and fields[15] or (story and story.mapFile or "")
            local pointKey = fields[16] ~= "" and fields[16] or nil
            local pointZone = tonumber(fields[7]) or 0
            local storyZone = tonumber(story and story.zoneId) or 0
            local belongsToStoryZone = pointZone == 0 or storyZone == 0 or pointZone == storyZone
            local variantKey = tasks[taskId] and tasks[taskId].variantKey or "default"
            local nonVirtualPoiPoint = variantKey == "item_discovery" or variantKey == "target_poi"
            local stateVisible
            if nonVirtualPoiPoint then
                stateVisible = nonVirtualPoiStateVisible(variantKey, state)
            else
                stateVisible = visibleMapPointStates[state]
            end
            if belongsToStoryZone and stateVisible and worldMapTypeVisible(typeKey)
                and pointMatchesClientMap(story, pointMap, clientMapScope, clientMapFile, mapFile, mapId)
                and typeKey ~= "area" and typeKey ~= "world_event" then
                local mapX = tonumber(fields[9])
                local mapY = tonumber(fields[10])
                local staticPoint = staticQuestPoint(storyKey, questId, mapX, mapY, pointKey) or {}
                local chapterNo = typeKey == "chapter" and (tonumber(staticPoint.chapter) or 0) or 0
                local chapter = story and story.chaptersById and story.chaptersById[chapterNo]
                local progress = chapterProgress[chapterNo] or {}
                points[#points + 1] = {
                    pointId = tonumber(fields[1]) or 0,
                    taskId = taskId,
                    quest = questId,
                    story = storyKey,
                    typeKey = typeKey,
                    state = state,
                    map = pointMap,
                    zone = tonumber(fields[7]) or 0,
                    area = tonumber(fields[8]) or 0,
                    mapX = mapX,
                    mapY = mapY,
                    displayRadius = tonumber(fields[11]) or 0,
                    iconKey = fields[12] or "",
                    clientMapScope = clientMapScope,
                    clientMapFile = clientMapFile,
                    pointKey = pointKey,
                    chapter = chapterNo,
                    step = tonumber(staticPoint.step) or 0,
                    marker = tonumber(staticPoint.marker) or 1,
                    objectName = staticPoint.objectName or "",
                    questTitle = (tasks[taskId] and tasks[taskId].questTitle) or staticPoint.questTitle or "",
                    chapterTitle = chapter and chapter.title or "",
                    completed = progress.completed or 0,
                    total = progress.total or 0,
                }
            end
        end
    end
    table.sort(points, function(left, right)
        if left.chapter ~= right.chapter then return left.chapter < right.chapter end
        if left.step ~= right.step then return left.step < right.step end
        return left.pointId < right.pointId
    end)
    return points
end

function Map:CollectStoryMapPoints(storyKey, mapFile, mapId)
    return smq2MapPointsForStory(storyKey, mapFile, mapId)
end

local function generatedAreaPolygonsByQuest()
    local result = {}
    for _, story in ipairs(SMQ.generatedCatalog and SMQ.generatedCatalog.stories or {}) do
        for _, polygon in ipairs(story.poi_polygons or {}) do
            local questId = tonumber(polygon.quest_id) or 0
            local asset = polygon.client_area_asset
            if questId > 0 and asset and asset.map_file and asset.texture and asset.map_bounds then
                local points = {}
                for _, point in ipairs(asset.points or {}) do
                    points[#points + 1] = {
                        mapX = tonumber(point.map_x),
                        mapY = tonumber(point.map_y),
                    }
                end
                result[questId] = result[questId] or {}
                result[questId][#result[questId] + 1] = {
                    questId = questId,
                    polygonId = tonumber(polygon.polygon_id) or 0,
                    mapFile = asset.map_file,
                    texture = asset.texture,
                    mapBounds = asset.map_bounds,
                    points = points,
                }
            end
        end
    end
    return result
end

local function generatedVirtualTasksByQuest()
    local result = {}
    for _, story in ipairs(SMQ.generatedCatalog and SMQ.generatedCatalog.stories or {}) do
        for _, definition in ipairs(story.virtual_tasks or {}) do
            local questId = tonumber(definition.quest_id) or 0
            if questId > 0 then
                result[questId] = {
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
    return result
end

local function virtualAreas()
    local polygonsByQuest = generatedAreaPolygonsByQuest()
    local generatedTasks = generatedVirtualTasksByQuest()
    local tasks = {}
    local scope = SMQ.StateStore and SMQ.StateStore:GetScope("virtual_tasks")
    for _, record in pairs(scope and scope.records or {}) do
        local fields = record.fields or {}
        if record.family == "VT" then
            local taskId = tonumber(fields[1]) or 0
            local questId = tonumber(fields[16]) or 0
            local task = generatedTasks[questId] or {}
            task.taskId = taskId
            task.questId = questId
            task.typeKey = fields[2] or task.typeKey or "area"
            task.title = fields[3] ~= "" and fields[3] or task.title or ""
            task.objectiveText = fields[4] ~= "" and fields[4] or task.objectiveText or ""
            task.state = fields[5] or "HIDDEN"
            task.visible = tonumber(fields[6]) == 1
            task.current = tonumber(fields[7]) or 0
            task.required = tonumber(fields[8]) or task.required or 1
            task.mapFile = fields[15] or ""
            tasks[questId > 0 and questId or ("task:" .. tostring(taskId))] = task
        end
    end
    local result = {}
    for _, task in pairs(tasks) do
        if task.state ~= "REWARDED" then
            for _, polygon in ipairs(polygonsByQuest[task.questId] or {}) do
                local area = {}
                for key, value in pairs(task) do area[key] = value end
                area.polygonId = polygon.polygonId
                area.mapFile = polygon.mapFile
                area.texture = polygon.texture
                area.mapBounds = polygon.mapBounds
                area.points = polygon.points
                result[#result + 1] = area
            end
        end
    end
    return result
end

local function generatedNonVirtualPoiTasksByQuest()
    local polygonsByQuest = generatedAreaPolygonsByQuest()
    local result = {}
    for _, story in ipairs(SMQ.generatedCatalog and SMQ.generatedCatalog.stories or {}) do
        for _, task in ipairs(story.tasks or {}) do
            local questId = tonumber(task.quest_id) or 0
            local typeKey = task.type_key or ""
            if questId > 0 and polygonsByQuest[questId] and typeKey ~= "area" then
                result[questId] = {
                    questId = questId,
                    storyKey = story.story_key,
                    typeKey = typeKey,
                    variantKey = task.variant_key or "default",
                    title = task.title or "",
                }
            end
        end
    end
    return result
end

local function nonVirtualPoiAreas()
    local polygonsByQuest = generatedAreaPolygonsByQuest()
    local result = {}
    for questId, definition in pairs(generatedNonVirtualPoiTasksByQuest()) do
        local summary = SMQ.ProgressProjection:GetTaskSummary({
            source_type = "main_quest_map",
            source_id = definition.storyKey,
            story_keys = {definition.storyKey},
        }, {state_store = SMQ.StateStore})
        for _, task in ipairs(summary and summary.tasks or {}) do
            if tonumber(task.questId) == questId then
                local state = string.upper(task.protocolState or "HIDDEN")
                if nonVirtualPoiStateVisible(
                    definition.variantKey, state
                ) then
                    for _, polygon in ipairs(polygonsByQuest[questId] or {}) do
                        local area = {}
                        for key, value in pairs(polygon) do area[key] = value end
                        area.taskId = tonumber(task.id) or 0
                        area.typeKey = task.typeKey or definition.typeKey
                        area.title = task.title ~= ""
                            and task.title or definition.title
                        area.state = state
                        result[#result + 1] = area
                    end
                end
                break
            end
        end
    end
    return result
end

local function generatedVirtualAreaQuestIds()
    local result = {}
    for questId in pairs(generatedAreaPolygonsByQuest()) do
        result[questId] = true
    end
    return result
end

local function legacyVirtualOwnedTaskIds(storyKey)
    local result = {}
    local scope = SMQ.StateStore and SMQ.StateStore:GetScope("virtual_tasks")
    for _, record in pairs(scope and scope.records or {}) do
        if record.family == "VT" then
            local taskId = tonumber((record.fields or {})[1]) or 0
            if taskId > 0 then
                result[taskId] = true
            end
        end
    end
    local generatedQuestIds = generatedVirtualAreaQuestIds()
    local storyScope = storyKey and SMQ.StateStore and SMQ.StateStore:GetScope("story:" .. storyKey)
    for _, record in pairs(storyScope and storyScope.records or {}) do
        if record.family == "MP" then
            local fields = record.fields or {}
            local taskId = tonumber(fields[2]) or 0
            local questId = tonumber(fields[3]) or 0
            if taskId > 0 and generatedQuestIds[questId] then
                result[taskId] = true
            end
        end
    end
    return result
end

local function virtualOwnedTaskIds(storyKey)
    local readModel = SMQ.MapReadModel
    if readModel and readModel.IsReady and readModel:IsReady()
        and readModel.GetVirtualOwnedTaskIds then
        local result = readModel:GetVirtualOwnedTaskIds(storyKey)
        if type(result) == "table" then
            return result
        end
    end
    return legacyVirtualOwnedTaskIds(storyKey)
end

local function legacyVirtualAreasForMap(mapFile)
    local result = {}
    if not mapFile or mapFile == "" then return result end
    for _, area in ipairs(virtualAreas()) do
        if area.mapFile == mapFile then
            result[#result + 1] = area
        end
    end
    for _, area in ipairs(nonVirtualPoiAreas()) do
        if area.mapFile == mapFile then
            result[#result + 1] = area
        end
    end
    return result
end

local function virtualAreasForMap(mapFile)
    local readModel = SMQ.MapReadModel
    if readModel and readModel.IsReady and readModel:IsReady()
        and readModel.GetAreasForMap then
        local result = readModel:GetAreasForMap(mapFile)
        if type(result) == "table" then
            return result
        end
    end
    return legacyVirtualAreasForMap(mapFile)
end

function Map:CollectVirtualAreasForMap(mapFile)
    return virtualAreasForMap(mapFile)
end

function Map:CollectAreaObjectivePoints(storyKey, mapFile, mapId)
    local result = {}
    local virtualTaskIds = virtualOwnedTaskIds(storyKey)
    for _, point in ipairs(areaObjectivePoints(storyKey, mapFile, mapId)) do
        if not virtualTaskIds[point.taskId] then
            result[#result + 1] = point
        end
    end
    return result
end

local function pointInPolygon(x, y, points)
    local inside = false
    local previous = points[#points]
    for _, current in ipairs(points) do
        if ((current.mapY > y) ~= (previous.mapY > y)) and
           (x < (previous.mapX - current.mapX) * (y - current.mapY) /
                ((previous.mapY - current.mapY) ~= 0 and (previous.mapY - current.mapY) or 0.000001) + current.mapX) then
            inside = not inside
        end
        previous = current
    end
    return inside
end

local function distanceToSegment(px, py, ax, ay, bx, by)
    local dx, dy = bx - ax, by - ay
    local lengthSquared = dx * dx + dy * dy
    if lengthSquared == 0 then
        local ox, oy = px - ax, py - ay
        return math.sqrt(ox * ox + oy * oy)
    end
    local t = ((px - ax) * dx + (py - ay) * dy) / lengthSquared
    t = math.max(0, math.min(1, t))
    local ox, oy = px - (ax + t * dx), py - (ay + t * dy)
    return math.sqrt(ox * ox + oy * oy)
end

local function distanceToPolygon(x, y, points)
    if pointInPolygon(x, y, points) then return 0 end
    local distance
    for index, current in ipairs(points) do
        local nextPoint = points[index % #points + 1]
        local value = distanceToSegment(x, y, current.mapX, current.mapY, nextPoint.mapX, nextPoint.mapY)
        distance = not distance and value or math.min(distance, value)
    end
    return distance or 1
end

local function serverStoryState(storyKey)
    local summary = SMQ.ProgressProjection:GetStorySummary(
        storyKey, {state_store = SMQ.StateStore}
    )
    return summary and summary.protocolState or "HIDDEN"
end

local function applyTrackingAck()
    local character = SMQ.StateStore:GetCharacter()
    local scope = SMQ.StateStore:GetScope("tracking")
    for _, record in pairs(scope and scope.records or {}) do
        if record.family == "TR" then
            local fields = record.fields or {}
            character.manualTrackedStory = fields[2] == "TRACKED" and fields[1] or nil
            character.pendingTrackedStory = nil
        end
    end
end

function Map:TrackStory(storyKey)
    local character = SMQ.StateStore:GetCharacter()
    character.pendingTrackedStory = storyKey
    return SMQ.Protocol:SendCommand("TRACK", storyKey or "")
end

function Map:ClearManualTracking()
    local character = SMQ.StateStore:GetCharacter()
    character.pendingTrackedStory = ""
    return SMQ.Protocol:SendCommand("TRACK", "")
end

function Map:SelectPanelStory(stories)
    applyTrackingAck()
    local orderedStories = {}
    for _, story in ipairs(stories or {}) do
        orderedStories[#orderedStories + 1] = story
    end
    table.sort(orderedStories, function(left, right)
        local leftOrder = tonumber(left and left.sortOrder) or 9999
        local rightOrder = tonumber(right and right.sortOrder) or 9999
        if leftOrder ~= rightOrder then
            return leftOrder < rightOrder
        end
        return tostring(left and left.storyKey or "") < tostring(right and right.storyKey or "")
    end)
    for _, story in ipairs(orderedStories) do
        if serverStoryState(story.storyKey) == "ACTIVE" then
            return story.storyKey
        end
    end
    local first = orderedStories[1]
    if first then
        return first.storyKey
    end
    return nil
end

function Map:RequestMissingStoryScopes(stories)
    local requested = 0
    for _, story in ipairs(stories or {}) do
        local storyKey = story and story.storyKey
        local visible = story and SMQ.Visibility and SMQ.Visibility:StoryVisible(story)
        if visible and storyKey and not SMQ.StateStore:GetScope("story:" .. storyKey)
            and SMQ.Protocol and SMQ.Protocol:RequestResync("story:" .. storyKey) then
            requested = requested + 1
        end
    end
    return requested
end

function Map:BuildMapStoryContext(stories)
    local visibleStories = {}
    for _, story in ipairs(stories or {}) do
        if SMQ.Visibility and SMQ.Visibility:StoryVisible(story) then
            visibleStories[#visibleStories + 1] = story
        end
    end

    local pinStoryKey = self:SelectPanelStory(visibleStories)
    local chapters = self:CollectPanelChapters(stories)
    local panelStoryKey = pinStoryKey
    if not panelStoryKey and chapters[1] then
        panelStoryKey = chapters[1].story
    end
    return {
        visibleStories = visibleStories,
        pinStoryKey = pinStoryKey,
        panelStoryKey = panelStoryKey,
        chapters = chapters,
    }
end

local function hideMapPins()
    for i = 1, #mapPins do
        mapPins[i]:Hide()
    end
end

local function hideMapAreas()
    for i = 1, #mapAreas do
        mapAreas[i]:Hide()
    end
end

local function hideVirtualPolygons()
    for _, blob in ipairs(worldMapBlobs) do
        blob.texture:Hide()
    end
end

local function showHoveredVirtualArea(questId)
    hoveredVirtualQuestId = tonumber(questId)
    for _, blob in ipairs(worldMapBlobs) do
        if blob.questId == hoveredVirtualQuestId then
            blob.texture:Show()
        else
            blob.texture:Hide()
        end
    end
end

local function hideHoveredVirtualArea()
    hoveredVirtualQuestId = nil
    hideVirtualPolygons()
end

local function getMapCanvasFrame()
    return WorldMapButton or WorldMapDetailFrame
end

local function mapFrameLevel(frame)
    if frame and frame.GetFrameLevel then
        return frame:GetFrameLevel() or 0
    end
    return 0
end

local function updateMapLayerDepth()
    if not mapLayer then
        return
    end

    local level = mapFrameLevel(WorldMapFrame)
    level = math.max(level, mapFrameLevel(WorldMapButton))
    level = math.max(level, mapFrameLevel(WorldMapDetailFrame))
    level = math.max(level, mapFrameLevel(WorldMapPOIFrame))
    level = math.max(level, mapFrameLevel(WorldMapBlobFrame))

    mapLayer:SetFrameStrata("FULLSCREEN_DIALOG")
    mapLayer:SetFrameLevel(level + 100)
end

local function ensureMapLayer()
    local canvas = getMapCanvasFrame()
    if mapLayer then
        if canvas and mapLayer.GetParent and mapLayer:GetParent() ~= canvas then
            mapLayer:SetParent(canvas)
        end
        updateMapLayerDepth()
        return mapLayer
    end
    if not canvas then
        return nil
    end

    mapLayer = CreateFrame("Frame", "SoloMainQuestWorldMapLayer", canvas)
    updateMapLayerDepth()
    if mapLayer.SetClipsChildren then
        mapLayer:SetClipsChildren(false)
    end
    mapLayer:Hide()
    return mapLayer
end

local function positionMapLayer()
    local layer = ensureMapLayer()
    local canvas = getMapCanvasFrame()
    if not layer or not canvas then
        return nil
    end
    updateMapLayerDepth()
    layer:ClearAllPoints()
    layer:SetAllPoints(canvas)
    return layer
end

local function mapTexture(point)
    if point and point.typeKey then
        return SMQ.TaskTypes:GetTexture(point.typeKey, "map")
    end
    return point and point.marker == 4 and SMQ.textures.important or SMQ.textures.available
end

local AREA_TEXTURE_ROOT =
    "Interface\\AddOns\\SoloMainQuest\\Textures\\"
local ADDON_TEXTURE_ROOT =
    "Interface\\AddOns\\SoloMainQuest\\"

local function resolveAreaTexturePath(path)
    local normalized = tostring(path or ""):gsub("/", "\\")
    normalized = normalized:gsub("%.[tT][gG][aA]$", "")
    if normalized == "" then
        return nil
    end
    if normalized:find("Interface\\", 1, true) == 1 then
        return normalized
    end
    if normalized:find("Textures\\", 1, true) == 1 then
        return ADDON_TEXTURE_ROOT .. normalized
    end
    return AREA_TEXTURE_ROOT .. normalized
end

function Map:ResolveAreaTexturePath(path)
    return resolveAreaTexturePath(path)
end

local function formatRemaining(seconds)
    seconds = math.max(0, math.floor(tonumber(seconds) or 0))
    local hours = math.floor(seconds / 3600)
    local minutes = math.floor((seconds % 3600) / 60)
    if hours > 0 then
        return tostring(hours) .. "小时" .. tostring(minutes) .. "分"
    end
    return tostring(minutes) .. "分"
end

local scheduleLabels = {
    DAILY = "每日",
    WEEKLY = "每周",
    ONCE = "一次性",
    INTERVAL = "周期",
}

local eventStateLabels = {
    HIDDEN = "不可见",
    LOCKED = "未开放",
    AVAILABLE = "可接取",
    ACTIVE = "进行中",
    COMPLETE = "可交付",
    REWARDED = "已完成",
}

local taskTypeLabels = {
    chapter = "章节",
    route = "跑腿",
    area = "区域",
    challenge = "挑战",
    epic = "史诗",
    recruitment = "招募",
    world_event = "世界事件",
}

local compactTooltipTypes = {
    route = true,
    challenge = true,
}

function Map:BuildMapPinTooltipLines(point)
    point = point or {}
    local lines = {
        {text = point.questTitle or point.title or "主线任务", r = 1, g = 0.82, b = 0},
    }
    if compactTooltipTypes[point.typeKey] then
        lines[#lines + 1] = {
            text = "任务类型: " .. (taskTypeLabels[point.typeKey] or point.typeKey),
            r = 0.7, g = 0.9, b = 1,
        }
        return lines
    end
    if point.chapterTitle and point.chapterTitle ~= "" then
        lines[#lines + 1] = {text = "任务线: " .. point.chapterTitle, r = 0.85, g = 0.85, b = 0.85, wrap = true}
    end
    if point.objectName and point.objectName ~= "" then
        lines[#lines + 1] = {text = "接任务: " .. point.objectName, r = 0.7, g = 0.9, b = 1, wrap = true}
    end
    if point.objectiveText and point.objectiveText ~= "" then
        lines[#lines + 1] = {
            text = point.objectiveText .. "：" .. tostring(point.current or 0) .. "/" .. tostring(point.required or 1),
            r = 1, g = 1, b = 1, wrap = true,
        }
    end
    if point.event then
        lines[#lines + 1] = {text = "世界事件已开放", r = 0.7, g = 1, b = 0.7, wrap = true}
        if point.event.scheduleType and point.event.scheduleType ~= "" then
            lines[#lines + 1] = {
                text = "周期: " .. (scheduleLabels[point.event.scheduleType] or point.event.scheduleType),
                r = 0.75, g = 0.85, b = 1, wrap = true,
            }
        end
        if point.event.scheduledEnd and point.event.scheduledEnd > 0 then
            local remaining = point.event.scheduledEnd - (time and time() or 0)
            lines[#lines + 1] = {text = "剩余: " .. formatRemaining(remaining), r = 0.75, g = 0.75, b = 0.75, wrap = true}
        end
        if point.event.characterState then
            lines[#lines + 1] = {
                text = "角色状态: " .. (eventStateLabels[point.event.characterState] or point.event.characterState),
                r = 0.7, g = 1, b = 0.7, wrap = true,
            }
        end
    elseif not point.objectiveText then
        lines[#lines + 1] = {
            text = "进度: " .. tostring(point.completed or 0) .. "/" .. tostring(point.total or 0),
            r = 0.7, g = 1, b = 0.7, wrap = true,
        }
    end
    return lines
end

local function showMapPinTooltip(self)
    local point = self.SoloMainQuestPoint
    if not point then
        return false
    end

    local tip = GameTooltip
    if not tip then
        return false
    end
    tip:SetOwner(self, "ANCHOR_CURSOR")
    if tip.SetFrameStrata then
        tip:SetFrameStrata("TOOLTIP")
    end
    tip:ClearLines()
    for index, line in ipairs(Map:BuildMapPinTooltipLines(point)) do
        local text = line.text
        if index == 1 then
            text = "|T" .. mapTexture(point) .. ":18:18|t " .. text
        end
        tip:AddLine(text, line.r or 1, line.g or 1, line.b or 1, line.wrap and 1 or nil)
    end
    tip:Show()
    return true
end

local function mapPinOnEnter(self)
    self.SoloMainQuestTooltipActive = true
    self.SoloMainQuestTooltipElapsed = 0
    local point = self.SoloMainQuestPoint
    if point and point.virtualArea then
        showHoveredVirtualArea(point.virtualQuestId)
    end
    showMapPinTooltip(self)
end

local function mapPinOnLeave(self)
    self.SoloMainQuestTooltipActive = nil
    local point = self.SoloMainQuestPoint
    if point and point.virtualArea then
        hideHoveredVirtualArea()
    end
    if GameTooltip and (not GameTooltip.IsOwned or GameTooltip:IsOwned(self)) then
        GameTooltip:Hide()
    end
end

local function mapPinOnUpdate(self, elapsed)
    if not self.SoloMainQuestTooltipActive then
        return
    end
    self.SoloMainQuestTooltipElapsed = (self.SoloMainQuestTooltipElapsed or 0) + (elapsed or 0)
    if self.SoloMainQuestTooltipElapsed < 0.15 then
        return
    end
    self.SoloMainQuestTooltipElapsed = 0
    showMapPinTooltip(self)
end

local function ensureMapPin(index)
    if mapPins[index] then
        return mapPins[index]
    end

    local layer = ensureMapLayer()
    if not layer then
        return nil
    end

    local button = CreateFrame("Button", "SoloMainQuestMapPin" .. tostring(index), layer)
    button:SetWidth(MAP_PIN_SIZE)
    button:SetHeight(MAP_PIN_SIZE)
    button:EnableMouse(true)
    button:SetFrameLevel(layer:GetFrameLevel() + 2)
    button.icon = button:CreateTexture(nil, "OVERLAY")
    button.icon:SetAllPoints(button)
    button.icon:SetTexture(SMQ.textures.available)
    button:SetScript("OnEnter", mapPinOnEnter)
    button:SetScript("OnLeave", mapPinOnLeave)
    button:SetScript("OnUpdate", mapPinOnUpdate)
    button:Hide()
    mapPins[index] = button
    return button
end

local function ensureMapArea(index)
    if mapAreas[index] then
        return mapAreas[index]
    end
    local layer = ensureMapLayer()
    if not layer then
        return nil
    end
    local area = CreateFrame("Frame", "SoloMainQuestMapArea" .. tostring(index), layer)
    area:SetFrameLevel(layer:GetFrameLevel() + 1)
    area.texture = area:CreateTexture(nil, "ARTWORK")
    area.texture:SetAllPoints(area)
    area.texture:SetTexture("Interface\\WorldMap\\UI-QuestBlob-Inside")
    area.texture:SetVertexColor(BONUS_AREA_GOLD[1], BONUS_AREA_GOLD[2], BONUS_AREA_GOLD[3], 0.34)
    area:Hide()
    mapAreas[index] = area
    return area
end

local function ensureWorldMapBlob(index)
    if worldMapBlobs[index] then return worldMapBlobs[index] end
    local layer = ensureMapLayer()
    if not layer then return nil end
    -- WoW 3.3.5 can suppress textures nested inside an intermediate child
    -- Frame on WorldMapButton even while that Frame reports IsShown().  Keep
    -- the polygon as a texture region owned directly by our map layer.
    local blob = {
        texture = layer:CreateTexture(nil, "OVERLAY"),
    }
    blob.texture:Hide()
    worldMapBlobs[index] = blob
    return blob
end

local function attachPolygonHoverToMapPoint(visiblePoints, polygon)
    local matched = false
    for _, point in ipairs(visiblePoints) do
        if tonumber(point.quest) == tonumber(polygon.questId) then
            point.virtualQuestId = polygon.questId
            point.virtualArea = true
            matched = true
        end
    end
    return matched
end

local function renderVirtualPolygons(layer, width, height, visiblePoints, mapFile)
    hideVirtualPolygons()
    local areas = virtualAreasForMap(mapFile)
    local iconAdded = {}
    for index, polygon in ipairs(areas) do
        local bounds = polygon.mapBounds
        local typeKey = polygon.typeKey or "area"
        local typeVisible = typeKey == "area"
            and worldMapTypeVisible("area")
            or worldMapTypeVisible(typeKey)
        if typeVisible and bounds and #bounds >= 4 then
            local minX, maxX, minY, maxY = bounds[1], bounds[2], bounds[3], bounds[4]
            local blob = ensureWorldMapBlob(index)
            if blob then
                blob.questId = polygon.questId
                blob.texture:ClearAllPoints()
                blob.texture:SetPoint(
                    "TOPLEFT",
                    layer,
                    "TOPLEFT",
                    minX * width,
                    -minY * height
                )
                blob.texture:SetWidth((maxX - minX) * width)
                blob.texture:SetHeight((maxY - minY) * height)
                blob.texture:SetTexture(
                    resolveAreaTexturePath(polygon.texture)
                )
                if blob.questId == hoveredVirtualQuestId then
                    blob.texture:Show()
                else
                    blob.texture:Hide()
                end
            end
            if typeKey ~= "area" then
                -- Discovery POIs keep the authoritative MP source pin.  The
                -- polygon is hover metadata only, never a second center pin.
                attachPolygonHoverToMapPoint(visiblePoints, polygon)
            elseif not iconAdded[polygon.questId] then
                visiblePoints[#visiblePoints + 1] = {
                    quest = polygon.taskId,
                    virtualQuestId = polygon.questId,
                    typeKey = typeKey,
                    mapX = (minX + maxX) / 2,
                    mapY = (minY + maxY) / 2,
                    questTitle = polygon.title,
                    objectiveText = polygon.objectiveText,
                    current = polygon.current,
                    required = polygon.required,
                    virtualArea = true,
                }
                iconAdded[polygon.questId] = true
            end
        end
    end
end

local function refreshWorldMapFilterChecks()
    for _, item in ipairs(worldMapTaskTypeOrder) do
        local check = worldMapFilterChecks[item.key]
        if check then
            check:SetChecked(SMQ.IsWorldMapTaskTypeVisible(item.key) and 1 or nil)
        end
    end
end

local function ensureWorldMapTaskFilter()
    local canvas = getMapCanvasFrame()
    if worldMapFilterButton or not canvas then return end

    worldMapFilterButton = CreateFrame("Button", "SoloMainQuestWorldMapFilterButton", canvas, "UIPanelButtonTemplate")
    worldMapFilterButton:SetWidth(92)
    worldMapFilterButton:SetHeight(22)
    worldMapFilterButton:SetPoint("TOPRIGHT", canvas, "TOPRIGHT", -46, -36)
    worldMapFilterButton:SetFrameStrata("FULLSCREEN_DIALOG")
    worldMapFilterButton:SetFrameLevel(mapFrameLevel(canvas) + 150)
    worldMapFilterButton:SetText("任务筛选")

    worldMapFilterPanel = CreateFrame("Frame", "SoloMainQuestWorldMapFilterPanel", canvas)
    worldMapFilterPanel:SetWidth(172)
    worldMapFilterPanel:SetHeight(188)
    worldMapFilterPanel:SetPoint("TOPRIGHT", worldMapFilterButton, "BOTTOMRIGHT", 0, -4)
    worldMapFilterPanel:SetFrameStrata("FULLSCREEN_DIALOG")
    worldMapFilterPanel:SetFrameLevel(worldMapFilterButton:GetFrameLevel() + 1)
    worldMapFilterPanel:SetBackdrop({
        bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
        edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
        tile = true,
        tileSize = 16,
        edgeSize = 12,
        insets = {left = 3, right = 3, top = 3, bottom = 3},
    })
    worldMapFilterPanel:SetBackdropColor(0.02, 0.02, 0.02, 0.94)
    worldMapFilterPanel:SetBackdropBorderColor(0.65, 0.52, 0.25, 1)
    worldMapFilterPanel:Hide()

    for index, item in ipairs(worldMapTaskTypeOrder) do
        local check = CreateFrame("CheckButton", "SoloMainQuestWorldMapFilter" .. item.key, worldMapFilterPanel, "UICheckButtonTemplate")
        check:SetWidth(22)
        check:SetHeight(22)
        check:SetFrameLevel(worldMapFilterPanel:GetFrameLevel() + 2)
        check:SetPoint("TOPLEFT", worldMapFilterPanel, "TOPLEFT", 12, -10 - (index - 1) * 24)
        if check.SetHitRectInsets then
            check:SetHitRectInsets(0, -112, 0, 0)
        end
        check.typeKey = item.key
        check.text = check:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
        check.text:SetPoint("LEFT", check, "RIGHT", 3, 1)
        check.text:SetWidth(106)
        check.text:SetJustifyH("LEFT")
        check.text:SetTextColor(1, 0.86, 0.48, 1)
        check.text:SetText(item.label)
        check:SetScript("OnClick", function(self)
            SMQ.SetWorldMapTaskTypeVisible(self.typeKey, self:GetChecked() and true or false)
        end)
        worldMapFilterChecks[item.key] = check
    end

    worldMapFilterButton:SetScript("OnClick", function()
        if worldMapFilterPanel:IsShown() then
            worldMapFilterPanel:Hide()
        else
            refreshWorldMapFilterChecks()
            worldMapFilterPanel:Show()
        end
    end)
    refreshWorldMapFilterChecks()
end
local function ensureMinimapBlob(index)
    if minimapBlobFrames[index] then return minimapBlobFrames[index] end
    if not Minimap then return nil end
    local blob = CreateFrame("Frame", "SoloMainQuestBonusObjectiveMinimapBlob" .. tostring(index), Minimap)
    blob:SetAllPoints(Minimap)
    blob:SetFrameStrata("MEDIUM")
    blob:SetFrameLevel((Minimap:GetFrameLevel() or 0) + 7)
    blob.strips = {}
    for stripIndex = 1, MINIMAP_MASK_STRIPS do
        local strip = blob:CreateTexture(nil, "ARTWORK")
        strip:Hide()
        blob.strips[stripIndex] = strip
    end
    blob:Hide()
    minimapBlobFrames[index] = blob
    return blob
end

local function layoutMinimapBlob(blob)
    if not blob or not blob.active or not blob.currentX or not blob.currentY then return end
    local width = blob.targetWidth or 0
    local height = blob.targetHeight or 0
    local minimapRadius = math.min(Minimap:GetWidth() or 0, Minimap:GetHeight() or 0) * 0.5 - MINIMAP_MASK_PADDING
    if width <= 0 or height <= 0 or minimapRadius <= 0 then return end

    local left = blob.currentX - width * 0.5
    local bottom = blob.currentY - height * 0.5
    local top = bottom + height
    for stripIndex, strip in ipairs(blob.strips) do
        local uLeft = (stripIndex - 1) / MINIMAP_MASK_STRIPS
        local uRight = stripIndex / MINIMAP_MASK_STRIPS
        local xLeft = left + uLeft * width
        local xRight = left + uRight * width
        local outsideX = math.max(math.abs(xLeft), math.abs(xRight))
        if outsideX < minimapRadius then
            local yLimit = math.sqrt(minimapRadius * minimapRadius - outsideX * outsideX)
            local clippedBottom = math.max(bottom, -yLimit)
            local clippedTop = math.min(top, yLimit)
            if clippedTop > clippedBottom then
                local vTop = (top - clippedTop) / height
                local vBottom = (top - clippedBottom) / height
                strip:ClearAllPoints()
                strip:SetPoint("BOTTOMLEFT", Minimap, "CENTER", xLeft, clippedBottom)
                strip:SetWidth(math.max(0.01, xRight - xLeft))
                strip:SetHeight(clippedTop - clippedBottom)
                strip:SetTexCoord(uLeft, uRight, vTop, vBottom)
                strip:Show()
            else
                strip:Hide()
            end
        else
            strip:Hide()
        end
    end
end

local function hideMinimapBlobs()
    for _, blob in ipairs(minimapBlobFrames) do
        blob.active = nil
        blob:Hide()
    end
end

local function UpdateMinimapBlob(blob, area, playerX, playerY, scale, facing)
    local bounds = area and area.mapBounds
    if not bounds or #bounds < 4 then return end
    local minX, maxX, minY, maxY = bounds[1], bounds[2], bounds[3], bounds[4]
    local centerX = (minX + maxX) * 0.5
    local centerY = (minY + maxY) * 0.5
    local offsetX = (centerX - playerX) * scale
    local offsetY = -(centerY - playerY) * scale
    if facing then
        local cosine, sine = math.cos(facing), math.sin(facing)
        offsetX, offsetY = offsetX * cosine - offsetY * sine, offsetX * sine + offsetY * cosine
    end
    blob.targetX, blob.targetY = offsetX, offsetY
    blob.targetWidth = (maxX - minX) * scale
    blob.targetHeight = (maxY - minY) * scale
    if blob.textureSource ~= area.texture then
        local texturePath = resolveAreaTexturePath(area.texture)
        for _, strip in ipairs(blob.strips) do
            strip:SetTexture(texturePath)
        end
        blob.textureSource = area.texture
    end
    if not blob.active then
        blob.currentX, blob.currentY = offsetX, offsetY
    end
    blob.active = true
    blob:Show()
    layoutMinimapBlob(blob)
end

function Map:UpdateMinimap()
    if not Minimap or not GetPlayerMapPosition or not SMQ.GetOption("enableMapMarkers") then
        hideMinimapBlobs()
        return
    end
    if SetMapToCurrentZone and (not WorldMapFrame or not WorldMapFrame:IsShown()) then
        SetMapToCurrentZone()
    end
    local mapFile = getCurrentMapFile()
    local playerX, playerY = GetPlayerMapPosition("player")
    if not playerX or not playerY or (playerX == 0 and playerY == 0) then
        hideMinimapBlobs()
        return
    end
    local scale = MINIMAP_MARKER_RADIUS / MINIMAP_NEARBY_DISTANCE
    local facing
    if GetCVar and GetCVar("rotateMinimap") == "1" and GetPlayerFacing then facing = GetPlayerFacing() or 0 end
    local shown = 0
    for _, area in ipairs(virtualAreasForMap(mapFile)) do
        area.typeKey = area.typeKey or "area"
        if #area.points >= 3 and distanceToPolygon(playerX, playerY, area.points) <= MINIMAP_NEARBY_DISTANCE then
            shown = shown + 1
            local blob = ensureMinimapBlob(shown)
            if blob then UpdateMinimapBlob(blob, area, playerX, playerY, scale, facing) end
        end
    end
    for index = shown + 1, #minimapBlobFrames do
        minimapBlobFrames[index].active = nil
        minimapBlobFrames[index]:Hide()
    end
end

local function SmoothMinimapBlobs(elapsed)
    local blend = math.min(1, (elapsed or 0) * MINIMAP_SMOOTHING)
    for _, blob in ipairs(minimapBlobFrames) do
        if blob.active and blob.targetX and blob.targetY then
            blob.currentX = (blob.currentX or blob.targetX) + (blob.targetX - (blob.currentX or blob.targetX)) * blend
            blob.currentY = (blob.currentY or blob.targetY) + (blob.targetY - (blob.currentY or blob.targetY)) * blend
            layoutMinimapBlob(blob)
        end
    end
end

local function ensureMinimapUpdater()
    if minimapUpdater then return end
    minimapUpdater = CreateFrame("Frame")
    minimapUpdater.elapsed = 0
    minimapUpdater:SetScript("OnUpdate", function(self, elapsed)
        self.elapsed = self.elapsed + (elapsed or 0)
        if self.elapsed >= MINIMAP_SAMPLE_INTERVAL then
            self.elapsed = 0
            Map:UpdateMinimap()
        end
        SmoothMinimapBlobs(elapsed)
    end)
end

local function refreshMapPins(storyKey, mapFile, mapId)
    local layer = positionMapLayer()
    hideMapPins()
    hideMapAreas()
    hideVirtualPolygons()
    if not layer or not SMQ.GetOption("enableMapMarkers") then
        if layer then
            layer:Hide()
        end
        return 0
    end

    local shown = 0
    local canvas = getMapCanvasFrame()
    local width = (canvas and canvas:GetWidth()) or layer:GetWidth()
    local height = (canvas and canvas:GetHeight()) or layer:GetHeight()
    local visiblePoints = {}
    if storyKey then
        for _, point in ipairs(smq2MapPointsForStory(storyKey, mapFile, mapId)) do
            visiblePoints[#visiblePoints + 1] = point
        end
        for _, point in ipairs(Map:CollectAreaObjectivePoints(storyKey, mapFile, mapId)) do
            visiblePoints[#visiblePoints + 1] = point
        end
    end
    for _, point in ipairs(openWorldEventPoints(mapFile)) do
        visiblePoints[#visiblePoints + 1] = point
    end
    -- Real MP records must exist before discovery polygons attach their hover
    -- metadata; virtual areas still append their generated center pin here.
    renderVirtualPolygons(layer, width, height, visiblePoints, mapFile)
    for i = 1, #visiblePoints do
        local point = visiblePoints[i]
        if point.mapX and point.mapY and point.mapX >= 0 and point.mapX <= 1 and point.mapY >= 0 and point.mapY <= 1 then
            shown = shown + 1
            local radius = tonumber(point.displayRadius) or 0
            if point.typeKey == "area" and radius > 0 then
                local area = ensureMapArea(shown)
                if area then
                    area:ClearAllPoints()
                    area:SetPoint("CENTER", layer, "TOPLEFT", point.mapX * width, -point.mapY * height)
                    area:SetWidth(radius * 2 * width)
                    area:SetHeight(radius * 2 * height)
                    area:Show()
                end
            end
            local pin = ensureMapPin(shown)
            if pin then
                pin.SoloMainQuestPoint = point
                pin.icon:SetTexture(mapTexture(point))
                pin:ClearAllPoints()
                pin:SetPoint("CENTER", layer, "TOPLEFT", point.mapX * width, -point.mapY * height)
                pin:SetFrameLevel(layer:GetFrameLevel() + 2 + shown)
                if pin.Raise then
                    pin:Raise()
                end
                pin:Show()
            end
        end
    end

    if shown > 0 then
        layer:Show()
    else
        layer:Hide()
    end
    return shown
end


function Map:RefreshPinsForMap(storyKey, mapFile, mapId)
    return refreshMapPins(storyKey, mapFile, mapId)
end

local function objectiveTrackerLeft()
    local frames = { _G.WatchFrame, _G.QuestWatchFrame, _G.ObjectiveTrackerFrame }
    local left
    for i = 1, #frames do
        local frame = frames[i]
        if frame and frame.IsShown and frame:IsShown() and frame.GetLeft then
            local value = frame:GetLeft()
            if value and (not left or value < left) then
                left = value
            end
        end
    end
    return left
end

local function cursorPosition()
    if not GetCursorPosition then
        return 0, 0
    end
    local x, y = GetCursorPosition()
    local scale = (UIParent and UIParent.GetEffectiveScale and UIParent:GetEffectiveScale()) or 1
    if scale == 0 then
        scale = 1
    end
    return (x or 0) / scale, (y or 0) / scale
end

local function positionMapPanel()
    if not mapPanel or not WorldMapFrame then
        return
    end
    local maxHeight = (WorldMapFrame:GetHeight() or 520) - MAP_PANEL_MARGIN_TOP - 20
    if maxHeight < MAP_PANEL_MIN_HEIGHT then
        maxHeight = MAP_PANEL_MIN_HEIGHT
    elseif maxHeight > MAP_PANEL_MAX_HEIGHT then
        maxHeight = MAP_PANEL_MAX_HEIGHT
    end
    local height = maxHeight
    if mapPanel.contentHeight then
        height = math.max(MAP_PANEL_MIN_HEIGHT, math.min(maxHeight, mapPanel.contentHeight + 24))
    end

    mapPanel:SetWidth(MAP_PANEL_WIDTH)
    mapPanel:SetHeight(height)
    mapPanel:ClearAllPoints()

    local parentWidth = (UIParent and UIParent:GetWidth()) or 1024
    local rightLimit = parentWidth - 8
    local trackerLeft = objectiveTrackerLeft()
    if trackerLeft then
        rightLimit = math.min(rightLimit, trackerLeft - 10)
    end

    local mapLeft = WorldMapFrame:GetLeft() or 0
    local mapRight = WorldMapFrame:GetRight() or (mapLeft + (WorldMapFrame:GetWidth() or 0))
    local desiredRight = mapRight + MAP_PANEL_GAP + MAP_PANEL_WIDTH
    local offsetX = mapPanel.userOffsetX or 0
    local offsetY = mapPanel.userOffsetY or 0
    if desiredRight <= rightLimit then
        mapPanel:SetPoint("TOPLEFT", WorldMapFrame, "TOPRIGHT", MAP_PANEL_GAP + offsetX, -MAP_PANEL_MARGIN_TOP + offsetY)
    elseif mapLeft - MAP_PANEL_GAP - MAP_PANEL_WIDTH >= 8 then
        mapPanel:SetPoint("TOPRIGHT", WorldMapFrame, "TOPLEFT", -MAP_PANEL_GAP + offsetX, -MAP_PANEL_MARGIN_TOP + offsetY)
    else
        mapPanel:SetPoint("TOPRIGHT", WorldMapFrame, "TOPRIGHT", -12 + offsetX, -MAP_PANEL_MARGIN_TOP + offsetY)
    end
end

local function panelDragStop(panel)
    panel = panel and panel.SoloMainQuestPanel or panel or mapPanel
    if not panel then
        return
    end
    panel.dragging = nil
    panel:SetScript("OnUpdate", nil)
    positionMapPanel()
end

local function panelDragOnUpdate(panel)
    if IsMouseButtonDown and not IsMouseButtonDown("LeftButton") then
        panelDragStop(panel)
        return
    end
    if not panel.dragging then
        return
    end
    local x, y = cursorPosition()
    panel.userOffsetX = (panel.dragBaseOffsetX or 0) + x - (panel.dragStartX or x)
    panel.userOffsetY = (panel.dragBaseOffsetY or 0) + y - (panel.dragStartY or y)
    positionMapPanel()
end

local function panelDragStart(frame, button)
    if button and button ~= "LeftButton" then
        return
    end
    local panel = frame and frame.SoloMainQuestPanel or mapPanel
    if not panel then
        return
    end
    local x, y = cursorPosition()
    panel.dragging = true
    panel.dragStartX = x
    panel.dragStartY = y
    panel.dragBaseOffsetX = panel.userOffsetX or 0
    panel.dragBaseOffsetY = panel.userOffsetY or 0
    panel:SetScript("OnUpdate", panelDragOnUpdate)
end

local function enablePanelDrag(frame)
    if not frame then
        return
    end
    frame.SoloMainQuestPanel = mapPanel
    frame:EnableMouse(true)
    frame:SetScript("OnMouseDown", panelDragStart)
    frame:SetScript("OnMouseUp", panelDragStop)
end

local function ensureMapPanel()
    if mapPanel or not WorldMapFrame then
        return mapPanel
    end

    mapPanel = CreateFrame("Frame", "SoloMainQuestMapStoryPanel", UIParent or WorldMapFrame)
    mapPanel:SetFrameStrata("FULLSCREEN_DIALOG")
    mapPanel:SetFrameLevel((WorldMapFrame:GetFrameLevel() or 0) + 80)
    mapPanel:SetAlpha(1)
    if mapPanel.SetClampedToScreen then
        mapPanel:SetClampedToScreen(true)
    end
    mapPanel:SetBackdrop({
        bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
        edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
        tile = true,
        tileSize = 16,
        edgeSize = 12,
        insets = { left = 3, right = 3, top = 3, bottom = 3 },
    })
    mapPanel:SetBackdropColor(0.015, 0.018, 0.02, MAP_PANEL_BG_ALPHA)
    mapPanel:SetBackdropBorderColor(0.68, 0.53, 0.23, 1)
    enablePanelDrag(mapPanel)

    mapPanel.opaqueBg = mapPanel:CreateTexture(nil, "BACKGROUND")
    mapPanel.opaqueBg:SetPoint("TOPLEFT", mapPanel, "TOPLEFT", 4, -4)
    mapPanel.opaqueBg:SetPoint("BOTTOMRIGHT", mapPanel, "BOTTOMRIGHT", -4, 4)
    mapPanel.opaqueBg:SetTexture(0.015, 0.018, 0.02, 1)
    mapPanel.opaqueBg:SetAlpha(MAP_PANEL_BG_ALPHA)

    mapPanel.scroll = CreateFrame("ScrollFrame", "SoloMainQuestMapStoryPanelScroll", mapPanel, "UIPanelScrollFrameTemplate")
    mapPanel.scroll:SetFrameLevel(mapPanel:GetFrameLevel() + 4)
    mapPanel.scroll:SetPoint("TOPLEFT", mapPanel, "TOPLEFT", 12, -12)
    mapPanel.scroll:SetPoint("BOTTOMRIGHT", mapPanel, "BOTTOMRIGHT", -28, 12)
    enablePanelDrag(mapPanel.scroll)

    mapPanel.child = CreateFrame("Frame", "SoloMainQuestMapStoryPanelContent", mapPanel.scroll)
    mapPanel.child:SetFrameLevel(mapPanel.scroll:GetFrameLevel() + 1)
    mapPanel.child:SetWidth(MAP_PANEL_CONTENT_WIDTH)
    mapPanel.child:SetHeight(1)
    enablePanelDrag(mapPanel.child)
    mapPanel.scroll:SetScrollChild(mapPanel.child)
    mapPanel.lines = {}
    mapPanel.chapterRows = {}

    mapPanel.progressBar = CreateFrame("StatusBar", "SoloMainQuestMapStoryProgressBar", mapPanel.child)
    mapPanel.progressBar:SetWidth(MAP_PANEL_CONTENT_WIDTH)
    mapPanel.progressBar:SetHeight(8)
    mapPanel.progressBar:SetMinMaxValues(0, 1)
    mapPanel.progressBar:SetValue(0)
    mapPanel.progressBar:SetStatusBarTexture(SMQ.textures.statusBar or "Interface\\TargetingFrame\\UI-StatusBar")
    local progressTexture = mapPanel.progressBar:GetStatusBarTexture()
    if progressTexture and progressTexture.SetVertexColor then
        progressTexture:SetVertexColor(0.88, 0.66, 0.12, 1)
    end
    mapPanel.progressBar.background = mapPanel.progressBar:CreateTexture(nil, "BACKGROUND")
    mapPanel.progressBar.background:SetAllPoints(mapPanel.progressBar)
    mapPanel.progressBar.background:SetTexture(0.10, 0.10, 0.10, 0.92)
    mapPanel.progressBar.border = CreateFrame("Frame", nil, mapPanel.progressBar)
    mapPanel.progressBar.border:SetAllPoints(mapPanel.progressBar)
    mapPanel.progressBar.border:SetBackdrop({
        edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
        edgeSize = 6,
        insets = {left = 1, right = 1, top = 1, bottom = 1},
    })
    mapPanel.progressBar.border:SetBackdropBorderColor(0.58, 0.45, 0.20, 0.82)
    mapPanel.progressBar:Hide()
    positionMapPanel()
    mapPanel:Hide()
    return mapPanel
end

local function acquirePanelLine(index, fontObject)
    local panel = ensureMapPanel()
    if not panel then
        return nil
    end

    local line = panel.lines[index]
    if not line then
        line = panel.child:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
        line:SetJustifyH("LEFT")
        line:SetJustifyV("TOP")
        line:SetWidth(MAP_PANEL_CONTENT_WIDTH)
        if line.SetNonSpaceWrap then
            line:SetNonSpaceWrap(true)
        end
        panel.lines[index] = line
    end
    if fontObject and line.SetFontObject then
        line:SetFontObject(fontObject)
    end
    line:SetWidth(MAP_PANEL_CONTENT_WIDTH)
    line:SetText("")
    line:Show()
    return line
end

local function hideUnusedPanelLines(startIndex)
    if not mapPanel or not mapPanel.lines then
        return
    end
    for i = startIndex, #mapPanel.lines do
        mapPanel.lines[i]:Hide()
    end
end

local function hideUnusedChapterRows(startIndex)
    if not mapPanel or not mapPanel.chapterRows then
        return
    end
    for i = startIndex, #mapPanel.chapterRows do
        mapPanel.chapterRows[i]:Hide()
        mapPanel.chapterRows[i].SoloMainQuestChapter = nil
        mapPanel.chapterRows[i].SoloMainQuestChapterView = nil
        if mapPanel.chapterRows[i].highlight then
            mapPanel.chapterRows[i].highlight:Hide()
        end
    end
end

local function addPanelLine(index, y, text, fontObject, gap)
    local line = acquirePanelLine(index, fontObject)
    if not line then
        return index, y
    end
    line:ClearAllPoints()
    line:SetPoint("TOPLEFT", mapPanel.child, "TOPLEFT", 0, y)
    line:SetText(text or "")
    local height = line:GetStringHeight() or 14
    if height < 14 then
        height = 14
    end
    line:SetHeight(height + 2)
    return index + 1, y - height - (gap or 6)
end

local function chapterStoryText(chapter)
    if not chapter then
        return "暂无章节记录。"
    end
    local body = chapter.story_text or chapter.summary
    if not body or body == "" then
        return "暂无章节记录。"
    end
    return body
end

local function chapterRowOnEnter(self)
    if self.highlight then
        self.highlight:Show()
    end
    local chapter = self.SoloMainQuestChapter
    local view = self.SoloMainQuestChapterView
    if not chapter or not GameTooltip then
        return
    end
    GameTooltip:SetOwner(self, "ANCHOR_CURSOR")
    if GameTooltip.SetFrameStrata then
        GameTooltip:SetFrameStrata("TOOLTIP")
    end
    GameTooltip:ClearLines()
    GameTooltip:AddLine((view and view.title) or chapter.title or ("章节 " .. tostring(chapter.chapter or "")), 1, 0.82, 0)
    local statusLabel = (view and view.statusLabel) or SMQ.chapterStateLabel[chapter.state or "not_started"] or "未开始"
    local minLevel = (view and view.minLevel) or tonumber(chapter.minLevel) or 0
    if minLevel > 0 then
        GameTooltip:AddLine(statusLabel .. "  ·  最低等级 Lv." .. tostring(minLevel), 0.72, 0.80, 0.92, true)
    else
        GameTooltip:AddLine(statusLabel, 0.72, 0.80, 0.92, true)
    end
    local progress = view and view.progress or (tostring(chapter.completed or 0) .. "/" .. tostring(chapter.total or 0))
    if view and view.isFormal then
        GameTooltip:AddLine(progress .. (view.operatorLabel and ("  ·  " .. view.operatorLabel) or ""), 0.78, 0.78, 0.78, true)
        for _, line in ipairs(view.formalTreeLines or {}) do
            GameTooltip:AddLine(line, 0.68, 0.78, 0.92, true)
        end
    else
        GameTooltip:AddLine("任务完成 " .. progress, 0.78, 0.78, 0.78, true)
    end
    GameTooltip:AddLine(" ")
    GameTooltip:AddLine((view and view.summary) or chapterStoryText(chapter), 1, 1, 1, true)
    GameTooltip:Show()
end

local function chapterRowOnLeave(self)
    if self.highlight then
        self.highlight:Hide()
    end
    if GameTooltip and (not GameTooltip.IsOwned or GameTooltip:IsOwned(self)) then
        GameTooltip:Hide()
    end
end

local function acquireChapterRow(index)
    local panel = ensureMapPanel()
    if not panel then
        return nil
    end
    local row = panel.chapterRows[index]
    if not row then
        row = CreateFrame("Button", "SoloMainQuestMapChapterRow" .. tostring(index), panel.child)
        row:SetFrameLevel(panel.child:GetFrameLevel() + 2)
        row:SetWidth(MAP_PANEL_CONTENT_WIDTH)
        row:SetHeight(MAP_PANEL_ROW_HEIGHT)
        row:EnableMouse(true)
        row:SetBackdrop({
            bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
            edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
            tile = true,
            tileSize = 12,
            edgeSize = 8,
            insets = {left = 2, right = 2, top = 2, bottom = 2},
        })
        row.highlight = row:CreateTexture(nil, "BACKGROUND")
        row.highlight:SetPoint("TOPLEFT", row, "TOPLEFT", 3, -3)
        row.highlight:SetPoint("BOTTOMRIGHT", row, "BOTTOMRIGHT", -3, 3)
        row.highlight:SetTexture(1, 0.80, 0.16, 0.16)
        row.highlight:Hide()

        row.statusIcon = row:CreateTexture(nil, "ARTWORK")
        row.statusIcon:SetWidth(22)
        row.statusIcon:SetHeight(22)
        row.statusIcon:SetPoint("TOPLEFT", row, "TOPLEFT", 8, -8)

        row.title = row:CreateFontString(nil, "ARTWORK", "GameFontNormal")
        row.title:SetJustifyH("LEFT")
        row.title:SetJustifyV("TOP")
        row.title:SetPoint("TOPLEFT", row, "TOPLEFT", 36, -8)
        row.title:SetWidth(MAP_PANEL_CONTENT_WIDTH - 156)
        if row.title.SetNonSpaceWrap then
            row.title:SetNonSpaceWrap(true)
        end

        row.progress = row:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
        row.progress:SetJustifyH("RIGHT")
        row.progress:SetPoint("TOPRIGHT", row, "TOPRIGHT", -8, -9)
        row.progress:SetWidth(110)

        row.meta = row:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
        row.meta:SetJustifyH("LEFT")
        row.meta:SetJustifyV("TOP")
        row.meta:SetWidth(MAP_PANEL_CONTENT_WIDTH - 46)
        row:SetScript("OnEnter", chapterRowOnEnter)
        row:SetScript("OnLeave", chapterRowOnLeave)
        row:SetScript("OnMouseDown", panelDragStart)
        row:SetScript("OnMouseUp", panelDragStop)
        row.SoloMainQuestPanel = panel
        panel.chapterRows[index] = row
    end
    row:SetWidth(MAP_PANEL_CONTENT_WIDTH)
    row.title:SetWidth(MAP_PANEL_CONTENT_WIDTH - 156)
    row.meta:SetWidth(MAP_PANEL_CONTENT_WIDTH - 46)
    row:Show()
    return row
end

local function addChapterRow(index, y, view, gap)
    local row = acquireChapterRow(index)
    if not row then
        return index, y
    end
    local chapter = view.chapter
    row.SoloMainQuestChapter = chapter
    row.SoloMainQuestChapterView = view
    row:ClearAllPoints()
    row:SetPoint("TOPLEFT", mapPanel.child, "TOPLEFT", 0, y)

    Map:ApplyChapterStatusIcon(row.statusIcon, view)
    row.title:SetText(tostring(chapter.order or chapter.chapter or "?") .. ". " .. view.title)
    row.title:SetTextColor(view.textColor[1], view.textColor[2], view.textColor[3])
    row.progress:SetText(view.progress)
    row.progress:SetTextColor(0.72, 0.72, 0.72)

    local titleHeight = row.title:GetStringHeight() or 14
    if titleHeight < 14 then
        titleHeight = 14
    end
    row.meta:ClearAllPoints()
    row.meta:SetPoint("TOPLEFT", row, "TOPLEFT", 36, -(10 + titleHeight + 3))
    local meta = view.statusLabel
    if view.minLevel > 0 then
        meta = meta .. "  ·  Lv." .. tostring(view.minLevel)
    end
    if view.operatorLabel then
        meta = meta .. "  ·  " .. view.operatorLabel
    end
    row.meta:SetText(meta)
    row.meta:SetTextColor(0.62, 0.68, 0.74)

    row:SetBackdropColor(view.backgroundColor[1], view.backgroundColor[2], view.backgroundColor[3], view.backgroundColor[4])
    row:SetBackdropBorderColor(view.borderColor[1], view.borderColor[2], view.borderColor[3], view.borderColor[4])
    row:SetAlpha((view.status == "locked" or view.status == "not_started") and 0.82 or 1)
    local height = math.max(MAP_PANEL_ROW_HEIGHT, titleHeight + 32)
    row:SetHeight(height)
    return index + 1, y - height - (gap or 2)
end

local function refreshMapPanel(storyKey, chapters, mapFile)
    local panel = ensureMapPanel()
    if not panel or not storyKey or not SMQ.GetOption("showMapPanel") then
        if panel then
            if panel.progressBar then
                panel.progressBar:Hide()
            end
            panel:Hide()
        end
        return
    end

    local story = SMQ.GetStory(storyKey)
    if not story then
        panel.progressBar:Hide()
        panel:Hide()
        return
    end

    local model = Map:BuildPanelModel(story, chapters)
    if not model.visible then
        panel.progressBar:Hide()
        panel:Hide()
        return
    end

    positionMapPanel()
    local contextKey = tostring(mapFile or "") .. ":" .. tostring(storyKey)
    if panel.currentContext ~= contextKey then
        panel.currentContext = contextKey
        if panel.scroll and panel.scroll.SetVerticalScroll then
            panel.scroll:SetVerticalScroll(0)
        end
    end

    local index = 1
    local rowIndex = 1
    local y = -2
    index, y = addPanelLine(index, y, "|cffffd36a地区故事|r", GameFontNormalSmall, 4)
    index, y = addPanelLine(index, y, model.title, GameFontNormalLarge, 8)
    if model.summary and model.summary ~= "" then
        index, y = addPanelLine(index, y, model.summary, GameFontHighlightSmall, 10)
    end
    index, y = addPanelLine(index, y, "章节完成 " .. tostring(model.completed) .. "/" .. tostring(model.total), GameFontNormal, 3)

    panel.progressBar:ClearAllPoints()
    panel.progressBar:SetPoint("TOPLEFT", panel.child, "TOPLEFT", 0, y)
    panel.progressBar:SetMinMaxValues(0, math.max(1, model.total))
    panel.progressBar:SetValue(model.completed)
    panel.progressBar:Show()
    y = y - 16

    for i = 1, #model.chapters do
        rowIndex, y = addChapterRow(rowIndex, y, model.chapters[i], 3)
    end

    hideUnusedPanelLines(index)
    hideUnusedChapterRows(rowIndex)
    mapPanel.contentHeight = math.max(1, -y + 16)
    mapPanel.child:SetHeight(mapPanel.contentHeight)
    positionMapPanel()
    panel:Show()
end

function Map:RefreshWorldMapDisplay()
    if not WorldMapFrame or not WorldMapFrame:IsShown() then
        return
    end
    local stories = getCurrentMapStories()
    local context = self:BuildMapStoryContext(stories)
    local mapFile = getCurrentMapFile()
    self:RefreshPinsForMap(context.pinStoryKey, mapFile, getCurrentClientMapId())
end

function Map:Update()
    if not WorldMapFrame or not WorldMapFrame:IsShown() then
        return
    end
    ensureWorldMapTaskFilter()
    local stories = getCurrentMapStories()
    self:RequestMissingStoryScopes(stories)
    local context = self:BuildMapStoryContext(stories)
    local mapFile = getCurrentMapFile()
    self:RefreshPinsForMap(context.pinStoryKey, mapFile, getCurrentClientMapId())
    refreshMapPanel(context.panelStoryKey, context.chapters, mapFile)
end

function Map:Hide()
    hideMapPins()
    hideMapAreas()
    hideHoveredVirtualArea()
    if mapLayer then
        mapLayer:Hide()
    end
    if mapPanel then
        mapPanel:Hide()
    end
    if worldMapFilterPanel then
        worldMapFilterPanel:Hide()
    end
    requestedOnThisOpen = false
end

local function onWorldMapShown()
    Map:Update()
end

local function hookWorldMap()
    if mapHooked or not WorldMapFrame then
        return
    end
    mapHooked = true
    WorldMapFrame:HookScript("OnShow", onWorldMapShown)
    WorldMapFrame:HookScript("OnHide", function()
        Map:Hide()
    end)
    if type(hooksecurefunc) == "function" and type(WorldMapFrame_Update) == "function" then
        hooksecurefunc("WorldMapFrame_Update", function()
            Map:Update()
        end)
    end
end

function Map:Initialize()
    hookWorldMap()
    ensureMinimapUpdater()
    self:Update()
    self:UpdateMinimap()
end

SMQ.RegisterListener("STATUS_UPDATED", function()
    Map:Update()
end)

SMQ.RegisterListener("SMQ_STATE_COMMITTED", function(scopeKey)
    if SMQ.MapReadModel and SMQ.MapReadModel.InvalidateScope then
        SMQ.MapReadModel:InvalidateScope(scopeKey)
    end
    Map:Update()
    Map:UpdateMinimap()
end)

SMQ.RegisterListener("WORLD_MAP_UPDATE", function()
    Map:Update()
end)

SMQ.RegisterListener("QUEST_LOG_UPDATE", function()
    Map:Update()
end)

SMQ.RegisterListener("OPTIONS_CHANGED", function()
    Map:Update()
    Map:UpdateMinimap()
end)

SMQ.RegisterListener("WORLD_MAP_FILTER_CHANGED", function()
    refreshWorldMapFilterChecks()
    Map:RefreshWorldMapDisplay()
end)

SMQ.RegisterListener("PLAYER_ENTERING_WORLD", function()
    if SMQ.MapReadModel and SMQ.MapReadModel.InvalidateAll then
        SMQ.MapReadModel:InvalidateAll()
    end
    Map:UpdateMinimap()
end)
SMQ.RegisterListener("ZONE_CHANGED", function() Map:UpdateMinimap() end)
SMQ.RegisterListener("ZONE_CHANGED_NEW_AREA", function() Map:UpdateMinimap() end)

SLASH_SOLOMAINQUESTMAP1 = "/smqmap"
SlashCmdList.SOLOMAINQUESTMAP = function()
    hookWorldMap()
    Map:Update()
    local context = Map:BuildMapStoryContext(getCurrentMapStories())
    local diagnostics = SMQ.StateStore:Diagnostics()
    SMQ.Print("map=" .. tostring(getCurrentMapFile()) .. " story=" .. tostring(context.pinStoryKey) .. " points=" .. tostring(diagnostics.mapPoints) .. " chapters=" .. tostring(diagnostics.chapters))
end
