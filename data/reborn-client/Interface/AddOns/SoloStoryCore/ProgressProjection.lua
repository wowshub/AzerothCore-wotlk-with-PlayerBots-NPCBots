local Core = _G.SoloStoryCore

local Progress = {}
Core.ProgressProjection = Progress

local CHAPTER_STATE = {
    COMPLETE = "completed",
    COMPLETED = "completed",
    REWARDED = "completed",
    ACTIVE = "active",
    AVAILABLE = "available",
    LOCKED = "locked",
    HIDDEN = "locked",
}

local TASK_STATE = {
    COMPLETE = "completed",
    COMPLETED = "completed",
    REWARDED = "completed",
    ACTIVE = "active",
    AVAILABLE = "available",
    LOCKED = "locked",
    HIDDEN = "locked",
}

local function dependencies(options)
    options = options or {}
    return options.state_store or Core.StateStore,
        options.protocol or Core.Protocol,
        options.visibility or Core.Visibility
end

local function storyKeysFor(definition)
    if not definition then
        return {}
    end
    local source = definition.story_keys
        or definition.storyKeys
        or definition.stories
    if type(source) == "table" then
        return source
    end
    local single = definition.story_key or definition.storyKey
    return single and {single} or {}
end

local function requestMissing(protocol, scopeKey, freshness)
    if freshness and freshness.state == "hidden" then
        return false
    end
    if protocol and protocol.RequestScope then
        return protocol:RequestScope(scopeKey)
    elseif protocol and protocol.RequestResync then
        return protocol:RequestResync(scopeKey)
    end
    return false
end

local function getStoryScope(storyKey, stateStore, protocol)
    local scopeKey = "story:" .. tostring(storyKey)
    local freshness = stateStore and stateStore.GetFreshness
        and stateStore:GetFreshness(scopeKey)
        or nil
    local scope = stateStore and stateStore.GetScope
        and stateStore:GetScope(scopeKey)
        or nil
    if not scope then
        requestMissing(protocol, scopeKey, freshness)
    end
    return scope, freshness or {
        state = scope and "fresh" or "missing",
        reason = scope and nil or "scope_missing",
    }
end

local function visibleStory(story, visibility)
    if visibility and visibility.LocalStoryVisible then
        return visibility:LocalStoryVisible(story)
    end
    return true
end

local function visibleMask(mask, visibility)
    if visibility and visibility.TeamMaskVisible then
        return visibility:TeamMaskVisible(mask)
    end
    return true
end

local function recordsOfFamily(scope, family)
    if Core.StateStore and Core.StateStore.GetFamilyRecords then
        return Core.StateStore:GetFamilyRecords(scope, family)
    end
    local records = {}
    for _, record in pairs(scope and scope.records or {}) do
        if record.family == family then
            records[#records + 1] = record
        end
    end
    table.sort(records, function(left, right)
        local leftFields = left.fields or {}
        local rightFields = right.fields or {}
        local leftKey = table.concat({
            tostring(leftFields[1] or ""),
            tostring(leftFields[2] or ""),
            tostring(leftFields[3] or ""),
        }, "|")
        local rightKey = table.concat({
            tostring(rightFields[1] or ""),
            tostring(rightFields[2] or ""),
            tostring(rightFields[3] or ""),
        }, "|")
        return leftKey < rightKey
    end)
    return records
end

local function formalNodeTrees(nodes)
    local byKey = {}
    local roots = {}
    for _, source in ipairs(nodes or {}) do
        local node = Core.ShallowCopy(source)
        node.children = {}
        byKey[node.nodeKey] = node
    end
    for _, node in pairs(byKey) do
        local parent = byKey[node.parentNodeKey]
        if parent then
            parent.children[#parent.children + 1] = node
        else
            roots[#roots + 1] = node
        end
    end
    local function sortTree(items)
        table.sort(items, function(left, right)
            return tostring(left.nodeKey) < tostring(right.nodeKey)
        end)
        for _, item in ipairs(items) do
            sortTree(item.children)
        end
    end
    sortTree(roots)
    return roots
end

local function taskChapterIndex(story)
    local result = {}
    for _, task in ipairs(story and story.tasks or {}) do
        local questId = tonumber(task.quest_id or task.questId)
        local chapterNo = tonumber(task.chapter_no or task.chapterNo)
        if questId and chapterNo then
            result[questId] = chapterNo
        end
    end
    return result
end

local function staticChapter(story, chapterNo)
    return story
        and story.chaptersById
        and story.chaptersById[tonumber(chapterNo) or chapterNo]
        or nil
end

local function buildChapter(story, chapterNo, scope, freshness, visibility)
    local chapter = staticChapter(story, chapterNo)
    if not chapter then
        return nil
    end
    local teamMask = chapter.team_mask
    if teamMask == nil then
        teamMask = story.team_mask
    end
    if not visibleMask(teamMask, visibility) then
        return nil
    end

    local row = {
        sourceType = "chapter",
        sourceId = Core.StoryChapterKey(story.storyKey, chapterNo),
        story = story.storyKey,
        chapter = tonumber(chapterNo) or 0,
        order = tonumber(chapter.sort_order or chapter.order) or tonumber(chapterNo) or 0,
        title = chapter.title,
        minLevel = tonumber(chapter.min_level or chapter.minLevel) or 0,
        team_mask = tonumber(teamMask) or 0,
        summary = chapter.summary,
        story_text = chapter.story_text,
        completion = chapter.completion_text or chapter.completion,
        state = scope and "not_started" or "syncing",
        completed = scope and 0 or nil,
        total = scope and 0 or nil,
        currentQuest = 0,
        isFormal = false,
        formalNodes = {},
        formalTree = {},
        tasks = {},
        freshness = freshness and freshness.state
            or (scope and "fresh" or "missing"),
        freshnessReason = freshness and freshness.reason or nil,
    }

    for _, record in ipairs(recordsOfFamily(scope, "CP")) do
        local fields = record.fields or {}
        if fields[1] == story.storyKey
            and tonumber(fields[2]) == tonumber(chapterNo) then
            row.state = CHAPTER_STATE[string.upper(fields[3] or "")]
                or "not_started"
            row.completed = tonumber(fields[4]) or 0
            row.total = tonumber(fields[5]) or 0
            row.currentQuest = tonumber(fields[6]) or 0
            row.isFormal = fields[7] ~= nil and fields[7] ~= ""
            row.required = tonumber(fields[7])
            row.operator = fields[8] ~= "" and string.upper(fields[8] or "")
                or nil
            row.amount = tonumber(fields[9])
            row.formalVisibleTotal = tonumber(fields[10])
            break
        end
    end

    for _, record in ipairs(recordsOfFamily(scope, "FN")) do
        local fields = record.fields or {}
        local nodeTeamMask = tonumber(fields[8]) or 0
        if fields[1] == story.storyKey
            and tonumber(fields[3]) == tonumber(chapterNo)
            and visibleMask(nodeTeamMask, visibility) then
            row.formalNodes[#row.formalNodes + 1] = {
                story = fields[1],
                nodeKey = fields[2],
                chapter = tonumber(fields[3]) or 0,
                parentNodeKey = fields[4] ~= "" and fields[4] or nil,
                nodeKind = string.upper(fields[5] or ""),
                operator = string.upper(fields[6] or "ALL"),
                amount = tonumber(fields[7]) or 0,
                teamMask = nodeTeamMask,
                completed = tonumber(fields[9]) or 0,
                required = tonumber(fields[10]) or 0,
                total = tonumber(fields[11]) or 0,
                complete = tonumber(fields[12]) == 1,
                questId = tonumber(fields[13]) or 0,
            }
        end
    end
    row.formalTree = formalNodeTrees(row.formalNodes)

    local chapterByQuest = taskChapterIndex(story)
    local seenTasks = {}
    for _, record in ipairs(recordsOfFamily(scope, "TK")) do
        local fields = record.fields or {}
        local questId = tonumber(fields[2]) or 0
        if chapterByQuest[questId] == tonumber(chapterNo) then
            local taskId = tonumber(fields[1]) or fields[1]
            local identity = tostring(taskId)
            if not seenTasks[identity] then
                seenTasks[identity] = true
                local protocolState = string.upper(fields[5] or "HIDDEN")
                row.tasks[#row.tasks + 1] = {
                    id = taskId,
                    questId = questId,
                    typeKey = fields[3] or "chapter",
                    variantKey = fields[4] ~= "" and fields[4] or "default",
                    state = TASK_STATE[protocolState] or "locked",
                    protocolState = protocolState,
                    displayOrder = tonumber(fields[6]) or 9999,
                    trackerVisible = tonumber(fields[7]) == 1,
                    eventKey = fields[8] ~= "" and fields[8] or nil,
                    title = fields[9] ~= "" and fields[9]
                        or ("任务 " .. tostring(questId)),
                    current = questId > 0 and questId == row.currentQuest,
                }
            end
        end
    end
    table.sort(row.tasks, function(left, right)
        if left.displayOrder ~= right.displayOrder then
            return left.displayOrder < right.displayOrder
        end
        if left.questId ~= right.questId then
            return left.questId < right.questId
        end
        return tostring(left.title) < tostring(right.title)
    end)
    return row
end

function Progress:GetStorySummary(storyKey, options)
    local story = Core.StoryRepository:GetStory(storyKey)
    if not story then
        return nil, "unknown_story"
    end
    local stateStore, protocol, visibility = dependencies(options)
    if not visibleStory(story, visibility) then
        return nil, "story_not_visible"
    end
    local freshness = stateStore and stateStore.GetFreshness
        and stateStore:GetFreshness("stories")
        or nil
    local scope = stateStore and stateStore.GetScope
        and stateStore:GetScope("stories")
        or nil
    if not scope then
        requestMissing(protocol, "stories", freshness)
        if freshness and freshness.state == "hidden" then
            return {
                sourceType = "story",
                sourceId = storyKey,
                story = storyKey,
                state = "unavailable",
                reason = freshness.reason,
                completed = nil,
                total = nil,
                freshness = freshness.state,
            }
        end
        return {
            sourceType = "story",
            sourceId = storyKey,
            story = storyKey,
            state = "syncing",
            completed = nil,
            total = nil,
            freshness = freshness and freshness.state or "missing",
            freshnessReason = freshness and freshness.reason or "scope_missing",
        }
    end
    for _, record in ipairs(recordsOfFamily(scope, "YS")) do
        local fields = record.fields or {}
        if fields[1] == storyKey then
            local protocolState = string.upper(fields[2] or "HIDDEN")
            return {
                sourceType = "story",
                sourceId = storyKey,
                story = storyKey,
                state = CHAPTER_STATE[protocolState] or "locked",
                protocolState = protocolState,
                completed = tonumber(fields[3]) or 0,
                total = tonumber(fields[4]) or 0,
                contentVersion = fields[5] or "",
                freshness = freshness and freshness.state or "fresh",
            }
        end
    end
    return {
        sourceType = "story",
        sourceId = storyKey,
        story = storyKey,
        state = "locked",
        protocolState = "HIDDEN",
        completed = 0,
        total = 0,
        freshness = freshness and freshness.state or "fresh",
    }
end

function Progress:GetChapter(storyKey, chapterNo, options)
    local story = Core.StoryRepository:GetStory(storyKey)
    if not story then
        return nil, "unknown_story"
    end
    local stateStore, protocol, visibility = dependencies(options)
    if not visibleStory(story, visibility) then
        return nil, "story_not_visible"
    end
    local scope, freshness = getStoryScope(storyKey, stateStore, protocol)
    return buildChapter(story, chapterNo, scope, freshness, visibility)
end

local function progressState(chapters)
    local completed = 0
    local active
    local available
    for _, chapter in ipairs(chapters or {}) do
        if chapter.state == "completed" then
            completed = completed + 1
        elseif chapter.state == "active" and not active then
            active = chapter
        elseif chapter.state == "available" and not available then
            available = chapter
        end
    end
    local total = #chapters
    if active then
        return "active", completed, active
    elseif total > 0 and completed >= total then
        return "completed", completed, nil
    elseif available then
        return "available", completed, available
    elseif completed > 0 then
        return "active", completed, nil
    end
    return "locked", completed, nil
end

function Progress:GetJourney(definition, options)
    if not definition then
        return nil, "missing_definition"
    end
    local sourceId = definition.key or definition.source_id
        or definition.sourceId or ""
    if definition.unopened then
        return {
            sourceType = "journey",
            sourceId = sourceId,
            state = "unopened",
            completed = nil,
            total = 0,
            chapters = {},
        }
    end

    local stateStore, protocol, visibility = dependencies(options)
    local stories = {}
    local unresolved = {}
    for _, storyKey in ipairs(storyKeysFor(definition)) do
        local story = Core.StoryRepository:GetStory(storyKey)
        if story then
            if visibleStory(story, visibility) then
                stories[#stories + 1] = story
            end
        else
            unresolved[#unresolved + 1] = storyKey
            requestMissing(protocol, "story:" .. tostring(storyKey), nil)
        end
    end

    local chapters = {}
    local seen = {}
    local missing = #unresolved > 0
    local hiddenReason
    for _, story in ipairs(stories) do
        local scope, freshness = getStoryScope(
            story.storyKey, stateStore, protocol
        )
        if not scope then
            missing = true
            if freshness and freshness.state == "hidden" then
                hiddenReason = freshness.reason or "catalog_unavailable"
            end
        end
        for _, chapterNo in ipairs(story.chapterOrder or {}) do
            local row = buildChapter(
                story, chapterNo, scope, freshness, visibility
            )
            local identity = row
                and Core.StoryChapterKey(row.story, row.chapter)
                or nil
            if row and not seen[identity] then
                seen[identity] = true
                chapters[#chapters + 1] = row
            end
        end
    end
    table.sort(chapters, function(left, right)
        local leftStory = Core.StoryRepository:GetStory(left.story)
        local rightStory = Core.StoryRepository:GetStory(right.story)
        local leftOrder = tonumber(leftStory and leftStory.sortOrder) or 9999
        local rightOrder = tonumber(rightStory and rightStory.sortOrder) or 9999
        if leftOrder ~= rightOrder then
            return leftOrder < rightOrder
        end
        if left.order ~= right.order then
            return left.order < right.order
        end
        return left.sourceId < right.sourceId
    end)

    if hiddenReason then
        return {
            sourceType = "journey",
            sourceId = sourceId,
            state = "unavailable",
            reason = hiddenReason,
            completed = nil,
            total = #chapters,
            chapters = chapters,
        }
    end
    if missing then
        return {
            sourceType = "journey",
            sourceId = sourceId,
            state = "syncing",
            completed = nil,
            total = #chapters,
            chapters = chapters,
        }
    end

    local state, completed, current = progressState(chapters)
    return {
        sourceType = "journey",
        sourceId = sourceId,
        state = state,
        completed = completed,
        total = #chapters,
        current = current,
        chapters = chapters,
    }
end

local function acceptedTypesFor(definition)
    local source = definition.accepted_types
        or definition.acceptedTypes
        or definition.task_types
        or definition.taskTypes
    if type(source) ~= "table" then
        return nil
    end
    local result = {}
    for key, value in pairs(source) do
        if type(key) == "number" then
            result[tostring(value)] = true
        elseif value == true then
            result[tostring(key)] = true
        end
    end
    return result
end

local function aggregateState(completed, total, hasActive, hasAvailable)
    if total > 0 and completed >= total then
        return "completed"
    elseif hasActive then
        return "active"
    elseif hasAvailable then
        return "available"
    elseif completed > 0 then
        return "active"
    end
    return "locked"
end

function Progress:GetTaskSummary(definition, options)
    if not definition then
        return nil, "missing_definition"
    end
    local stateStore, protocol = dependencies(options)
    local acceptedTypes = acceptedTypesFor(definition)
    local completed = 0
    local hasActive = false
    local hasAvailable = false
    local tasks = {}
    local seen = {}
    local missing = false
    local hiddenReason

    for _, storyKey in ipairs(storyKeysFor(definition)) do
        local scope, freshness = getStoryScope(
            storyKey, stateStore, protocol
        )
        if not scope then
            missing = true
            if freshness and freshness.state == "hidden" then
                hiddenReason = freshness.reason or "catalog_unavailable"
            end
        else
            for _, record in ipairs(recordsOfFamily(scope, "TK")) do
                local fields = record.fields or {}
                local typeKey = fields[3] or ""
                local identity = tostring(storyKey) .. ":"
                    .. tostring(fields[1] or "")
                if (not acceptedTypes or acceptedTypes[typeKey])
                    and not seen[identity] then
                    seen[identity] = true
                    local protocolState = string.upper(
                        fields[5] or "HIDDEN"
                    )
                    local state = TASK_STATE[protocolState] or "locked"
                    tasks[#tasks + 1] = {
                        story = storyKey,
                        id = tonumber(fields[1]) or fields[1],
                        questId = tonumber(fields[2]) or 0,
                        typeKey = typeKey,
                        variantKey = fields[4] ~= "" and fields[4]
                            or "default",
                        state = state,
                        protocolState = protocolState,
                        displayOrder = tonumber(fields[6]) or 9999,
                        title = fields[9] ~= "" and fields[9]
                            or ("任务 " .. tostring(fields[2] or 0)),
                    }
                    if state == "completed" then
                        completed = completed + 1
                    elseif state == "active" then
                        hasActive = true
                    elseif state == "available" then
                        hasAvailable = true
                    end
                end
            end
        end
    end
    table.sort(tasks, function(left, right)
        if left.story ~= right.story then
            return left.story < right.story
        end
        if left.displayOrder ~= right.displayOrder then
            return left.displayOrder < right.displayOrder
        end
        return tostring(left.id) < tostring(right.id)
    end)

    local sourceId = definition.key or definition.source_id
        or definition.sourceId or ""
    if hiddenReason then
        return {
            sourceType = definition.source_type
                or definition.sourceType
                or "task_summary",
            sourceId = sourceId,
            state = "unavailable",
            reason = hiddenReason,
            completed = nil,
            total = #tasks,
            tasks = tasks,
        }
    elseif missing then
        return {
            sourceType = definition.source_type
                or definition.sourceType
                or "task_summary",
            sourceId = sourceId,
            state = "syncing",
            completed = nil,
            total = #tasks,
            tasks = tasks,
        }
    end
    return {
        sourceType = definition.source_type
            or definition.sourceType
            or "task_summary",
        sourceId = sourceId,
        state = aggregateState(
            completed, #tasks, hasActive, hasAvailable
        ),
        completed = completed,
        total = #tasks,
        tasks = tasks,
    }
end

local function questIdsFor(definition)
    return definition.quest_ids or definition.questIds or {}
end

function Progress:GetEpicLine(definition, options)
    if not definition then
        return nil, "missing_definition"
    end
    local questIds = questIdsFor(definition)
    if type(questIds) ~= "table" or #questIds == 0 then
        local journey = self:GetJourney(definition, options)
        if journey then
            journey.sourceType = "epic_line"
        end
        return journey
    end

    local stateStore, protocol = dependencies(options)
    local wanted = {}
    local uniqueQuestIds = {}
    for _, rawQuestId in ipairs(questIds) do
        local questId = tonumber(rawQuestId)
        if questId and not wanted[questId] then
            wanted[questId] = true
            uniqueQuestIds[#uniqueQuestIds + 1] = questId
        end
    end
    local completedByQuest = {}
    local activeByQuest = {}
    local availableByQuest = {}
    local missing = false
    local hiddenReason
    for _, storyKey in ipairs(storyKeysFor(definition)) do
        local scope, freshness = getStoryScope(
            storyKey, stateStore, protocol
        )
        if not scope then
            missing = true
            if freshness and freshness.state == "hidden" then
                hiddenReason = freshness.reason or "catalog_unavailable"
            end
        else
            for _, record in ipairs(recordsOfFamily(scope, "TK")) do
                local fields = record.fields or {}
                local questId = tonumber(fields[2])
                if wanted[questId] then
                    local state = TASK_STATE[
                        string.upper(fields[5] or "HIDDEN")
                    ] or "locked"
                    if state == "completed" then
                        completedByQuest[questId] = true
                    elseif state == "active" then
                        activeByQuest[questId] = true
                    elseif state == "available" then
                        availableByQuest[questId] = true
                    end
                end
            end
        end
    end
    local completed = 0
    local hasActive = false
    local hasAvailable = false
    for _, questId in ipairs(uniqueQuestIds) do
        if completedByQuest[questId] then
            completed = completed + 1
        elseif activeByQuest[questId] then
            hasActive = true
        elseif availableByQuest[questId] then
            hasAvailable = true
        end
    end

    local mode = string.upper(
        definition.completion_mode or definition.completionMode or "ALL"
    )
    local total = mode == "ANY" and 1 or #uniqueQuestIds
    local effectiveCompleted = mode == "ANY"
        and math.min(completed, 1)
        or completed
    local sourceId = definition.key or definition.source_id
        or definition.sourceId or ""
    if hiddenReason then
        return {
            sourceType = "epic_line",
            sourceId = sourceId,
            state = "unavailable",
            reason = hiddenReason,
            completed = nil,
            total = total,
        }
    end
    if missing and not (mode == "ANY" and effectiveCompleted > 0) then
        return {
            sourceType = "epic_line",
            sourceId = sourceId,
            state = "syncing",
            completed = nil,
            total = total,
        }
    end
    local state = aggregateState(
        effectiveCompleted, total, hasActive, hasAvailable
    )
    return {
        sourceType = "epic_line",
        sourceId = sourceId,
        state = state,
        completed = effectiveCompleted,
        total = total,
        background_sync = missing == true,
    }
end
