-- SMQ2 immutable catalog loader.
-- Every reload is built off to the side and becomes visible only after validation.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 10_catalog.lua")
end

local QUEST_FLAGS_DAILY = 0x00001000
local QUEST_FLAGS_WEEKLY = 0x00008000
local QUEST_SPECIAL_FLAGS_REPEATABLE = 0x0001

local function addIndex(index, key, value)
    if key == nil or key == 0 or key == "" then
        return
    end
    local bucket = index[key]
    if not bucket then
        bucket = {}
        index[key] = bucket
    end
    bucket[#bucket + 1] = value
end

local function asUInt(result, column)
    return result:GetUInt32(column)
end

local function asNumber(result, column)
    return tonumber(result:GetString(column)) or 0
end

local function asString(result, column)
    return result:GetString(column) or ""
end

local function queryRows(sql, fields)
    local result = WorldDBQuery(sql)
    local rows = {}
    if not result then
        return rows
    end

    repeat
        local row = {}
        for name, field in pairs(fields) do
            local column = field[1]
            local kind = field[2]
            if kind == "string" then
                row[name] = asString(result, column)
            elseif kind == "number" then
                row[name] = asNumber(result, column)
            else
                row[name] = asUInt(result, column)
            end
        end
        rows[#rows + 1] = row
    until not result:NextRow()
    return rows
end

local function newCatalog()
    return {
        meta = nil,
        typeByKey = {},
        stories = {},
        storyByKey = {},
        chapters = {},
        texts = {},
        dependencies = {},
        tasks = {},
        taskObjects = {},
        taskPoints = {},
        areaTriggers = {},
        schedules = {},
        events = {},
        eventRuntime = {},
        eventByTask = {},
        routes = {},
        epicUnlocks = {},
        recruitmentTasks = {},
        recruitmentByBot = {},
        virtualTasks = {},
        formalAvailable = false,
        formalSources = {},
        formalRoots = {},
        completionNodes = {},
        questIdentities = {},
        completionAliases = {},
        historyQuestIds = {},
        formalTaskLeaks = {},
        Index = {
            quest = {},
            formalQuest = {},
            npc = {},
            item = {},
            objectiveKill = {},
            objectiveItem = {},
            story = {},
            map = {},
            zone = {},
            area = {},
            event = {},
            virtualByObjectiveEntry = {},
            virtualKillByObjectiveEntry = {},
            virtualLootByObjectiveEntry = {},
        },
        errors = {},
        warnings = {},
    }
end

local function loadVirtualTasks(catalog)
    local rows = queryRows([[
        SELECT task_id, objective_type, title, objective_text, objective_entry, required_count,
               reward_xp, reward_money, reward_item_id, reward_item_count, repeat_policy
        FROM mod_smq_virtual_task WHERE enabled = 1 ORDER BY task_id
    ]], {
        taskId = {0, "number"}, objectiveType = {1, "string"}, title = {2, "string"},
        objectiveText = {3, "string"}, objectiveEntry = {4, "uint"}, requiredCount = {5, "uint"},
        rewardXp = {6, "uint"}, rewardMoney = {7, "uint"}, rewardItemId = {8, "uint"},
        rewardItemCount = {9, "uint"}, repeatPolicy = {10, "string"},
    })
    for _, definition in ipairs(rows) do
        local task = catalog.tasks[definition.taskId]
        if not task then
            catalog.errors[#catalog.errors + 1] = "virtual task references missing task: " .. definition.taskId
        elseif definition.objectiveType ~= "KILL_CREATURE"
            and definition.objectiveType ~= "LOOT_ITEM" then
            catalog.errors[#catalog.errors + 1] = "unsupported virtual objective type: " .. definition.objectiveType
        elseif definition.repeatPolicy ~= "ONCE" and definition.repeatPolicy ~= "OCCURRENCE" then
            catalog.errors[#catalog.errors + 1] = "unsupported virtual repeat policy: " .. definition.repeatPolicy
        elseif definition.objectiveEntry == 0 or definition.requiredCount == 0 then
            catalog.errors[#catalog.errors + 1] = "virtual task objective must be positive: " .. definition.taskId
        elseif (definition.rewardItemId == 0) ~= (definition.rewardItemCount == 0) then
            catalog.errors[#catalog.errors + 1] = "virtual task item reward id/count mismatch: " .. definition.taskId
        else
            definition.task = task
            task.questTitle = definition.title ~= "" and definition.title or task.questTitle
            task.objectiveText = definition.objectiveText ~= "" and definition.objectiveText or task.objectiveText
            task.virtualDefinition = definition
            catalog.virtualTasks[definition.taskId] = definition
            addIndex(catalog.Index.virtualByObjectiveEntry, definition.objectiveEntry, definition)
            if definition.objectiveType == "KILL_CREATURE" then
                addIndex(catalog.Index.virtualKillByObjectiveEntry, definition.objectiveEntry, definition)
            elseif definition.objectiveType == "LOOT_ITEM" then
                addIndex(catalog.Index.virtualLootByObjectiveEntry, definition.objectiveEntry, definition)
            end
        end
    end
end

local function loadMeta(catalog)
    local rows = queryRows([[
        SELECT schema_version, catalog_version, catalog_checksum
        FROM mod_smq_catalog_meta WHERE id = 1
    ]], {
        schemaVersion = {0, "uint"},
        catalogVersion = {1, "number"},
        catalogChecksum = {2, "string"},
    })
    catalog.meta = rows[1]
    if not catalog.meta then
        catalog.errors[#catalog.errors + 1] = "mod_smq_catalog_meta singleton row is missing"
    end
end

local function loadTypes(catalog)
    local rows = queryRows([[
        SELECT type_key, display_order, behavior_flags, npc_priority, adapter_key,
               icon_available, icon_active, icon_complete, map_icon
        FROM mod_smq_task_type WHERE enabled = 1 ORDER BY display_order, type_key
    ]], {
        typeKey = {0, "string"}, displayOrder = {1, "uint"}, behaviorFlags = {2, "uint"},
        npcPriority = {3, "uint"}, adapterKey = {4, "string"}, iconAvailable = {5, "string"},
        iconActive = {6, "string"}, iconComplete = {7, "string"}, mapIcon = {8, "string"},
    })
    for _, taskType in ipairs(rows) do
        if catalog.typeByKey[taskType.typeKey] then
            catalog.errors[#catalog.errors + 1] = "duplicate task type: " .. taskType.typeKey
        else
            catalog.typeByKey[taskType.typeKey] = taskType
        end
    end
    if #rows == 0 then
        catalog.errors[#catalog.errors + 1] = "no enabled task types in mod_smq_task_type"
    end
end

local function loadStories(catalog)
    local rows = queryRows([[
        SELECT story_id, story_key, title_key, title_fallback, default_map_id, default_zone_id,
               team_mask, race_mask, class_mask, min_level, max_level, sort_order, content_version
        FROM mod_smq_story WHERE enabled = 1 ORDER BY sort_order, story_id
    ]], {
        storyId = {0, "number"}, storyKey = {1, "string"}, titleKey = {2, "string"},
        titleFallback = {3, "string"}, defaultMapId = {4, "uint"}, defaultZoneId = {5, "uint"},
        teamMask = {6, "uint"}, raceMask = {7, "number"}, classMask = {8, "number"},
        minLevel = {9, "uint"}, maxLevel = {10, "uint"}, sortOrder = {11, "uint"},
        contentVersion = {12, "string"},
    })
    for _, story in ipairs(rows) do
        if catalog.stories[story.storyId] or catalog.storyByKey[story.storyKey] then
            catalog.errors[#catalog.errors + 1] = "duplicate story id/key: " .. story.storyKey
        else
            story.chapters = {}
            story.tasks = {}
            catalog.stories[story.storyId] = story
            catalog.storyByKey[story.storyKey] = story
            addIndex(catalog.Index.map, story.defaultMapId, story)
            addIndex(catalog.Index.zone, story.defaultZoneId, story)
        end
    end
end

local function loadChapters(catalog)
    local sql
    if catalog.formalAvailable then
        sql = [[
        SELECT chapter_id, story_id, chapter_no, title_key, title_fallback, summary_key,
               summary_fallback, sort_order, COALESCE(start_quest_id, 0),
               COALESCE(end_quest_id, 0), completion_rule, team_mask,
               completion_operator, completion_amount
        FROM mod_smq_chapter WHERE enabled = 1 ORDER BY story_id, sort_order, chapter_id
        ]]
    else
        sql = [[
        SELECT chapter_id, story_id, chapter_no, title_key, title_fallback, summary_key,
               summary_fallback, sort_order, COALESCE(start_quest_id, 0),
               COALESCE(end_quest_id, 0), completion_rule
        FROM mod_smq_chapter WHERE enabled = 1 ORDER BY story_id, sort_order, chapter_id
        ]]
    end
    local fields = {
        chapterId = {0, "number"}, storyId = {1, "number"}, chapterNo = {2, "uint"},
        titleKey = {3, "string"}, titleFallback = {4, "string"}, summaryKey = {5, "string"},
        summaryFallback = {6, "string"}, sortOrder = {7, "uint"}, startQuestId = {8, "uint"},
        endQuestId = {9, "uint"}, completionRule = {10, "string"},
    }
    if catalog.formalAvailable then
        fields.teamMask = {11, "uint"}
        fields.completionOperator = {12, "string"}
        fields.completionAmount = {13, "uint"}
    end
    local rows = queryRows(sql, fields)
    for _, chapter in ipairs(rows) do
        local story = catalog.stories[chapter.storyId]
        if not story then
            catalog.errors[#catalog.errors + 1] = "chapter references disabled/missing story: " .. chapter.chapterId
        elseif catalog.chapters[chapter.chapterId] then
            catalog.errors[#catalog.errors + 1] = "duplicate chapter id: " .. chapter.chapterId
        else
            chapter.tasks = {}
            catalog.chapters[chapter.chapterId] = chapter
            story.chapters[#story.chapters + 1] = chapter
        end
    end
end

local function probeFormalCapability(catalog)
    local health = WorldDBQuery("SELECT 1 AS smq_world_db_health")
    if not health then
        catalog.formalAvailable = false
        catalog.formalDeclared = true
        catalog.errors[#catalog.errors + 1] = "formal capability probe failed: world DB query unavailable"
        return false
    end
    local result = WorldDBQuery([[
        SELECT
          (SELECT COUNT(*) FROM information_schema.TABLES
           WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME IN
             ('mod_smq_story_formal_source', 'mod_smq_story_formal_root',
              'mod_smq_completion_node', 'mod_smq_quest_identity')),
          (SELECT COUNT(*) FROM information_schema.COLUMNS
           WHERE TABLE_SCHEMA = DATABASE() AND CONCAT(TABLE_NAME, '.', COLUMN_NAME) IN (
             'mod_smq_story_formal_source.story_id',
             'mod_smq_story_formal_source.source_key',
             'mod_smq_story_formal_source.source_schema_version',
             'mod_smq_story_formal_source.source_build',
             'mod_smq_story_formal_source.source_sha256',
             'mod_smq_story_formal_root.story_id',
             'mod_smq_story_formal_root.root_id',
             'mod_smq_story_formal_root.root_operator',
             'mod_smq_story_formal_root.root_amount',
             'mod_smq_story_formal_root.root_team_mask',
             'mod_smq_story_formal_root.root_faction',
             'mod_smq_story_formal_root.zone_story_id',
             'mod_smq_story_formal_root.achievement_id',
             'mod_smq_story_formal_root.criteria_tree_root_id',
             'mod_smq_completion_node.story_id',
             'mod_smq_completion_node.node_key',
             'mod_smq_completion_node.parent_node_key',
             'mod_smq_completion_node.chapter_no',
             'mod_smq_completion_node.node_kind',
             'mod_smq_completion_node.node_depth',
             'mod_smq_completion_node.completion_operator',
             'mod_smq_completion_node.completion_amount',
             'mod_smq_completion_node.team_mask',
             'mod_smq_completion_node.quest_id',
             'mod_smq_completion_node.completion_source',
             'mod_smq_quest_identity.quest_id',
             'mod_smq_quest_identity.story_id',
             'mod_smq_quest_identity.source_quest_sort_id',
             'mod_smq_quest_identity.source_wma_id',
             'mod_smq_quest_identity.identity_state',
             'mod_smq_quest_identity.lifecycle_state',
             'mod_smq_quest_identity.team_mask',
             'mod_smq_quest_identity.alias_target_quest_id'
           )),
          (SELECT COUNT(*) FROM information_schema.COLUMNS
           WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'mod_smq_chapter'
             AND COLUMN_NAME IN ('team_mask', 'completion_operator', 'completion_amount')),
          (SELECT COUNT(*) FROM information_schema.COLUMNS
           WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'mod_smq_task_point'
             AND COLUMN_NAME IN ('point_key', 'client_map_scope', 'client_map_file'))
    ]])
    if not result then
        catalog.formalAvailable = false
        catalog.formalDeclared = true
        catalog.errors[#catalog.errors + 1] = "formal capability probe failed: schema query unavailable"
        return false
    end
    local tableCount = asUInt(result, 0)
    local formalColumnCount = asUInt(result, 1)
    local chapterColumnCount = asUInt(result, 2)
    local pointColumnCount = asUInt(result, 3)
    catalog.formalDeclared = tableCount > 0 or formalColumnCount > 0
        or chapterColumnCount > 0 or pointColumnCount > 0
    catalog.formalAvailable = tableCount == 4 and formalColumnCount == 33
        and chapterColumnCount == 3 and pointColumnCount == 3
    if catalog.formalDeclared and not catalog.formalAvailable then
        catalog.errors[#catalog.errors + 1] = string.format(
            "formal schema is partially migrated: tables=%u/4 formal_columns=%u/33 chapter_columns=%u/3 point_columns=%u/3",
            tableCount, formalColumnCount, chapterColumnCount, pointColumnCount
        )
    end
    return catalog.formalAvailable
end

local function queryFormalRows(catalog, label, tableName, sql, fields)
    local countResult = WorldDBQuery("SELECT COUNT(*) FROM " .. tableName)
    if not countResult then
        catalog.errors[#catalog.errors + 1] = "formal query failed: " .. label .. " count"
        return nil, false
    end
    local count = asNumber(countResult, 0)
    if count == 0 then return {}, true end
    local rows = queryRows(sql, fields)
    if #rows == 0 then
        catalog.errors[#catalog.errors + 1] = "formal query failed: " .. label .. " rows"
        return nil, false
    end
    return rows, true
end

local function formalError(story, message)
    story.formalValid = false
    story.formalErrors = story.formalErrors or {}
    story.formalErrors[#story.formalErrors + 1] = message
end

local function validateFormalStory(catalog, story)
    story.formalErrors = story.formalErrors or {}
    story.formalValid = #story.formalErrors == 0
    local nodes = story.completionNodes or {}
    local identities = story.questIdentities or {}
    local roots = story.formalRoots or {}
    for _, message in ipairs(catalog.formalTaskLeaks[story.storyId] or {}) do
        formalError(story, message)
    end
    if not story.formalSource or #roots == 0 or next(nodes) == nil or next(identities) == nil then
        formalError(story, "formal source/root/node/identity set is incomplete")
        return
    end
    local source = story.formalSource
    local sourceSha = tostring(source.sourceSha256 or "")
    if tostring(source.sourceKey or "") == ""
        or (tonumber(source.sourceSchemaVersion) or 0) <= 0
        or (tonumber(source.sourceBuild) or 0) <= 0
        or #sourceSha ~= 64
        or not sourceSha:match("^[0-9a-fA-F]+$") then
        formalError(story, "formal source provenance is invalid")
    end

    local validKinds = {ROOT = true, GROUP = true, BRANCH = true, LEAF = true}
    local validOperators = {ALL = true, ANY = true}
    local validSources = {
        QUEST_REWARDED = true,
        QUEST_COMPLETE = true,
        QUEST_COMPLETION_HISTORY = true,
    }
    local validIdentityStates = {
        PLAYABLE = true, COMPLETION_ALIAS = true, AUDIT_ONLY = true, CONTENT_BLOCKED = true,
    }
    local validLifecycleStates = {ACTIVE = true, PERMANENT_HIDE = true, RECOVERABLE = true}
    local function validTeam(mask) return mask == 1 or mask == 2 or mask == 3 end
    local function allows(mask, bit) return math.floor((tonumber(mask) or 0) / bit) % 2 == 1 end
    local function subset(child, parent)
        return (not allows(child, 1) or allows(parent, 1))
            and (not allows(child, 2) or allows(parent, 2))
    end

    local storyMask = tonumber(story.teamMask) or 3
    local chapterByNo = {}
    for _, chapter in ipairs(story.chapters or {}) do
        local chapterMask = tonumber(chapter.teamMask) or storyMask
        chapter.teamMask = chapterMask
        chapterByNo[chapter.chapterNo] = chapter
        if not validTeam(chapterMask) or not subset(chapterMask, storyMask) then
            formalError(story, "chapter team_mask is invalid: " .. tostring(chapter.chapterNo))
        end
        local operator = chapter.completionOperator or "ALL"
        local amount = tonumber(chapter.completionAmount) or 0
        if not validOperators[operator] or (operator == "ANY" and amount <= 0) then
            formalError(story, "chapter completion operator/amount is invalid: " .. tostring(chapter.chapterNo))
        end
    end

    local taskByQuest = {}
    for _, task in ipairs(story.tasks or {}) do
        taskByQuest[task.questId] = task
        local taskMask = tonumber(task.teamMask)
        if not validTeam(taskMask) then
            formalError(story, "task team_mask is invalid: " .. tostring(task.questId))
        end
        local identity = identities[task.questId]
        if not identity then
            formalError(story, "task has no formal identity: " .. tostring(task.questId))
        elseif identity.identityState ~= "PLAYABLE" or identity.lifecycleState ~= "ACTIVE" then
            formalError(story, "non-playable identity leaked into tasks: " .. tostring(task.questId))
        elseif not subset(taskMask, identity.teamMask) then
            formalError(story, "task team_mask exceeds identity: " .. tostring(task.questId))
        end
        local chapterId = tonumber(task.chapterId) or 0
        local chapter = chapterId ~= 0 and catalog.chapters[chapterId] or nil
        if chapterId ~= 0 and (not chapter or chapter.storyId ~= story.storyId) then
            formalError(story, "task primary chapter is missing or cross-story: " .. tostring(task.questId))
        end
    end
    for questId, identity in pairs(identities) do
        if not validIdentityStates[identity.identityState]
            or not validLifecycleStates[identity.lifecycleState]
            or not validTeam(identity.teamMask) then
            formalError(story, "quest identity fields are invalid: " .. tostring(questId))
        end
        if identity.identityState == "COMPLETION_ALIAS" and not identity.aliasTargetQuestId then
            formalError(story, "completion alias target is missing: " .. tostring(questId))
        elseif identity.identityState ~= "COMPLETION_ALIAS" and identity.aliasTargetQuestId then
            formalError(story, "non-alias identity has alias target: " .. tostring(questId))
        end
        if identity.identityState == "PLAYABLE" and identity.lifecycleState == "ACTIVE"
            and not taskByQuest[questId] then
            formalError(story, "playable identity has no task: " .. tostring(questId))
        end
    end

    for _, node in pairs(nodes) do node.children = {} end
    for key, node in pairs(nodes) do
        if not validKinds[node.nodeKind] or not validOperators[node.completionOperator]
            or not validTeam(node.teamMask) then
            formalError(story, "completion node fields are invalid: " .. key)
        end
        if node.completionOperator == "ANY" and (tonumber(node.completionAmount) or 0) <= 0 then
            formalError(story, "ANY completion amount must be positive: " .. key)
        end
        if node.parentNodeKey then
            local parent = nodes[node.parentNodeKey]
            if not parent then
                formalError(story, "orphan completion node: " .. key)
            else
                parent.children[#parent.children + 1] = key
                if not subset(node.teamMask, parent.teamMask) then
                    formalError(story, "completion subtree team_mask exceeds parent: " .. key)
                end
                if parent.nodeKind ~= "ROOT" and parent.chapterNo ~= node.chapterNo then
                    formalError(story, "completion subtree crosses chapters: " .. key)
                end
            end
        elseif node.nodeKind ~= "ROOT" then
            formalError(story, "non-root node has no parent: " .. key)
        end
        if node.nodeKind == "ROOT" then
            if node.parentNodeKey or node.chapterNo then
                formalError(story, "ROOT ancestry is invalid: " .. key)
            end
        elseif not node.chapterNo or not chapterByNo[node.chapterNo] then
            formalError(story, "completion node chapter is invalid: " .. key)
        end
        if node.nodeKind == "LEAF" then
            local identity = identities[node.questId]
            if not node.questId or not validSources[node.completionSource] then
                formalError(story, "leaf quest/source is invalid: " .. key)
            elseif not identity then
                formalError(story, "leaf references missing identity: " .. key)
            elseif identity.identityState == "AUDIT_ONLY"
                or identity.identityState == "CONTENT_BLOCKED"
                or identity.lifecycleState ~= "ACTIVE" then
                formalError(story, "leaf references non-completable identity: " .. key)
            elseif not subset(node.teamMask, identity.teamMask) then
                formalError(story, "leaf team_mask exceeds identity: " .. key)
            else
                local task = taskByQuest[node.questId]
                if task then
                    if not subset(node.teamMask, tonumber(task.teamMask) or storyMask) then
                        formalError(story, "leaf team_mask exceeds task: " .. key)
                    end
                end
                local chapter = chapterByNo[node.chapterNo]
                if chapter and not subset(node.teamMask, chapter.teamMask) then
                    formalError(story, "leaf team_mask exceeds chapter: " .. key)
                end
            end
        elseif node.questId or node.completionSource then
            formalError(story, "non-leaf contains quest completion fields: " .. key)
        end
    end
    for _, node in pairs(nodes) do table.sort(node.children) end
    for key, node in pairs(nodes) do
        if node.nodeKind == "LEAF" and #node.children > 0 then
            formalError(story, "LEAF completion node has children: " .. key)
        end
    end

    local rootKeys = {}
    for _, root in ipairs(roots) do
        if rootKeys[root.rootId] then
            formalError(story, "duplicate formal root: " .. tostring(root.rootId))
        end
        rootKeys[root.rootId] = true
        if (tonumber(root.zoneStoryId) or 0) <= 0
            or (tonumber(root.achievementId) or 0) <= 0
            or (tonumber(root.criteriaTreeRootId) or 0) <= 0 then
            formalError(story, "formal root provenance is invalid: " .. tostring(root.rootId))
        end
        local expectedMask = root.rootFaction == "ALLIANCE" and 1
            or (root.rootFaction == "HORDE" and 2 or (root.rootFaction == "BOTH" and 3 or 0))
        if expectedMask == 0 or root.rootTeamMask ~= expectedMask
            or not subset(root.rootTeamMask, storyMask) then
            formalError(story, "formal root faction/team is invalid: " .. tostring(root.rootId))
        end
        local node = nodes[root.rootId]
        if not node or node.nodeKind ~= "ROOT" then
            formalError(story, "formal root node is missing: " .. tostring(root.rootId))
        elseif node.completionOperator ~= root.rootOperator
            or node.completionAmount ~= root.rootAmount
            or node.teamMask ~= root.rootTeamMask then
            formalError(story, "formal root metadata disagrees: " .. root.rootId)
        end
    end
    for key, node in pairs(nodes) do
        if node.nodeKind == "ROOT" and not rootKeys[key] then
            formalError(story, "unregistered ROOT node: " .. key)
        end
    end

    local aliasState = {}
    local function visitAlias(questId)
        if aliasState[questId] == 1 then
            formalError(story, "quest identity alias cycle: " .. tostring(questId))
            return
        elseif aliasState[questId] == 2 then
            return
        end
        aliasState[questId] = 1
        local identity = identities[questId]
        local target = identity and identity.aliasTargetQuestId
        if target then
            if not identities[target] then
                formalError(story, "quest identity alias target is missing: " .. tostring(questId))
            else
                visitAlias(target)
            end
        end
        aliasState[questId] = 2
    end
    for questId in pairs(identities) do visitAlias(questId) end

    local reachable = {}
    local visiting = {}
    local function visitNode(key)
        if visiting[key] then
            formalError(story, "completion node cycle: " .. key)
            return
        elseif reachable[key] then
            return
        end
        local node = nodes[key]
        if not node then return end
        visiting[key] = true
        reachable[key] = true
        for _, childKey in ipairs(node.children) do visitNode(childKey) end
        visiting[key] = nil
    end
    for _, root in ipairs(roots) do visitNode(root.rootId) end
    for key in pairs(nodes) do
        if not reachable[key] then formalError(story, "unreachable completion node: " .. key) end
    end

    local function descendantLeaf(nodeKey, bit, coveredChapters, visited)
        if visited[nodeKey] then return false end
        visited[nodeKey] = true
        local node = nodes[nodeKey]
        if not node or not allows(node.teamMask, bit) then return false end
        if node.nodeKind == "LEAF" then
            if coveredChapters and node.chapterNo then coveredChapters[node.chapterNo] = true end
            return true
        end
        local found = false
        local visibleChildren = 0
        for _, childKey in ipairs(node.children) do
            local child = nodes[childKey]
            if child and allows(child.teamMask, bit) then
                visibleChildren = visibleChildren + 1
                if descendantLeaf(childKey, bit, coveredChapters, visited) then found = true end
            end
        end
        if node.completionOperator == "ANY"
            and (tonumber(node.completionAmount) or 0) > visibleChildren then
            formalError(story, "ANY completion amount exceeds visible children: " .. nodeKey)
        end
        if visibleChildren == 0 or not found then
            formalError(story, "visible completion node has no visible leaf: " .. nodeKey)
        end
        return found
    end

    for _, bit in ipairs({1, 2}) do
        if allows(storyMask, bit) then
            local visibleRoots = {}
            for _, root in ipairs(roots) do
                if allows(root.rootTeamMask, bit) then visibleRoots[#visibleRoots + 1] = root end
            end
            if #visibleRoots ~= 1 then
                formalError(story, "faction must have exactly one visible root: " .. tostring(bit))
            else
                local coveredChapters = {}
                descendantLeaf(visibleRoots[1].rootId, bit, coveredChapters, {})
                for _, chapter in ipairs(story.chapters or {}) do
                    if allows(chapter.teamMask, bit) and not coveredChapters[chapter.chapterNo] then
                        formalError(story, "formal root misses visible chapter: "
                            .. tostring(bit) .. "/" .. tostring(chapter.chapterNo))
                    end
                end
            end
        end
    end

    story.chapterCompletionRoots = {}
    for key, node in pairs(nodes) do
        if node.chapterNo then
            local parent = node.parentNodeKey and nodes[node.parentNodeKey] or nil
            if not parent or parent.chapterNo ~= node.chapterNo then
                local bucket = story.chapterCompletionRoots[node.chapterNo] or {}
                story.chapterCompletionRoots[node.chapterNo] = bucket
                bucket[#bucket + 1] = key
            end
        end
    end
    for _, chapter in ipairs(story.chapters or {}) do
        if not story.chapterCompletionRoots[chapter.chapterNo] then
            formalError(story, "formal chapter has no completion subtree: " .. tostring(chapter.chapterNo))
        elseif chapter.completionOperator == "ANY" then
            for _, bit in ipairs({1, 2}) do
                if allows(chapter.teamMask, bit) then
                    local visible = 0
                    for _, nodeKey in ipairs(story.chapterCompletionRoots[chapter.chapterNo]) do
                        if allows(nodes[nodeKey].teamMask, bit) then visible = visible + 1 end
                    end
                    if (tonumber(chapter.completionAmount) or 0) > visible then
                        formalError(story, "chapter ANY amount exceeds visible children: "
                            .. tostring(chapter.chapterNo) .. "/" .. tostring(bit))
                    end
                end
            end
        end
    end
    for _, nodeKeys in pairs(story.chapterCompletionRoots) do table.sort(nodeKeys) end
end

SMQ.ValidateFormalStory = validateFormalStory

local function loadFormalCatalogData(catalog, capabilityKnown)
    catalog.formalSources = catalog.formalSources or {}
    catalog.formalRoots = catalog.formalRoots or {}
    catalog.completionNodes = catalog.completionNodes or {}
    catalog.questIdentities = catalog.questIdentities or {}
    catalog.completionAliases = catalog.completionAliases or {}
    catalog.historyQuestIds = catalog.historyQuestIds or {}
    catalog.formalTaskLeaks = catalog.formalTaskLeaks or {}
    catalog.Index = catalog.Index or {}
    catalog.Index.formalQuest = catalog.Index.formalQuest or {}
    if not capabilityKnown and not probeFormalCapability(catalog) then
        return false
    elseif capabilityKnown and not catalog.formalAvailable then
        return false
    end

    local sources, sourcesOk = queryFormalRows(catalog, "sources", "mod_smq_story_formal_source", [[
        SELECT story_id, source_key, source_schema_version, source_build, source_sha256
        FROM mod_smq_story_formal_source ORDER BY story_id
    ]], {
        storyId = {0, "number"}, sourceKey = {1, "string"}, sourceSchemaVersion = {2, "uint"},
        sourceBuild = {3, "uint"}, sourceSha256 = {4, "string"},
    })
    if not sourcesOk then return false end
    for _, source in ipairs(sources) do
        catalog.formalSources[source.storyId] = source
        local story = catalog.stories[source.storyId]
        if story then
            story.formalDataPresent = true
            story.formalSource = source
        end
    end

    local roots, rootsOk = queryFormalRows(catalog, "roots", "mod_smq_story_formal_root", [[
        SELECT story_id, root_id, root_operator, root_amount, root_team_mask, root_faction,
               zone_story_id, achievement_id, criteria_tree_root_id
        FROM mod_smq_story_formal_root ORDER BY story_id, root_id
    ]], {
        storyId = {0, "number"}, rootId = {1, "string"}, rootOperator = {2, "string"},
        rootAmount = {3, "uint"}, rootTeamMask = {4, "uint"}, rootFaction = {5, "string"},
        zoneStoryId = {6, "uint"}, achievementId = {7, "uint"}, criteriaTreeRootId = {8, "uint"},
    })
    if not rootsOk then return false end
    for _, root in ipairs(roots) do
        local story = catalog.stories[root.storyId]
        if story then
            story.formalDataPresent = true
            story.formalRoots = story.formalRoots or {}
            story.formalRoots[#story.formalRoots + 1] = root
            catalog.formalRoots[root.storyId] = story.formalRoots
        end
    end

    local nodes, nodesOk = queryFormalRows(catalog, "nodes", "mod_smq_completion_node", [[
        SELECT story_id, node_key, COALESCE(parent_node_key, ''), COALESCE(chapter_no, 0),
               node_kind, node_depth, completion_operator, completion_amount, team_mask,
               COALESCE(quest_id, 0), COALESCE(completion_source, '')
        FROM mod_smq_completion_node ORDER BY story_id, node_depth, node_key
    ]], {
        storyId = {0, "number"}, nodeKey = {1, "string"}, parentNodeKey = {2, "string"},
        chapterNo = {3, "uint"}, nodeKind = {4, "string"}, nodeDepth = {5, "uint"},
        completionOperator = {6, "string"}, completionAmount = {7, "uint"}, teamMask = {8, "uint"},
        questId = {9, "uint"}, completionSource = {10, "string"},
    })
    if not nodesOk then return false end
    for _, node in ipairs(nodes) do
        node.parentNodeKey = node.parentNodeKey ~= "" and node.parentNodeKey or nil
        node.chapterNo = node.chapterNo ~= 0 and node.chapterNo or nil
        node.questId = node.questId ~= 0 and node.questId or nil
        node.completionSource = node.completionSource ~= "" and node.completionSource or nil
        node.children = {}
        local story = catalog.stories[node.storyId]
        if story then
            story.formalDataPresent = true
            story.completionNodes = story.completionNodes or {}
            if story.completionNodes[node.nodeKey] then
                formalError(story, "duplicate completion node: " .. node.nodeKey)
            end
            story.completionNodes[node.nodeKey] = node
            catalog.completionNodes[node.storyId] = story.completionNodes
        end
    end

    local identities, identitiesOk = queryFormalRows(catalog, "identities", "mod_smq_quest_identity", [[
        SELECT quest_id, story_id, source_quest_sort_id, source_wma_id, identity_state,
               lifecycle_state, team_mask, COALESCE(alias_target_quest_id, 0)
        FROM mod_smq_quest_identity ORDER BY story_id, quest_id
    ]], {
        questId = {0, "uint"}, storyId = {1, "number"}, sourceQuestSortId = {2, "number"},
        sourceWmaId = {3, "uint"}, identityState = {4, "string"}, lifecycleState = {5, "string"},
        teamMask = {6, "uint"}, aliasTargetQuestId = {7, "uint"},
    })
    if not identitiesOk then return false end
    for _, identity in ipairs(identities) do
        identity.aliasTargetQuestId = identity.aliasTargetQuestId ~= 0 and identity.aliasTargetQuestId or nil
        catalog.questIdentities[identity.questId] = identity
        local story = catalog.stories[identity.storyId]
        if story then
            story.formalDataPresent = true
            story.questIdentities = story.questIdentities or {}
            story.questIdentities[identity.questId] = identity
        end
        if identity.identityState == "COMPLETION_ALIAS" and identity.aliasTargetQuestId then
            addIndex(catalog.completionAliases, identity.aliasTargetQuestId, identity.questId)
        end
    end

    local function removeFromArray(items, target)
        for index = #(items or {}), 1, -1 do
            if items[index] == target then table.remove(items, index) end
        end
    end
    for taskId, task in pairs(catalog.tasks) do
        local identity = catalog.questIdentities[task.questId]
        if identity and (identity.identityState ~= "PLAYABLE" or identity.lifecycleState ~= "ACTIVE") then
            local leaks = catalog.formalTaskLeaks[task.storyId] or {}
            catalog.formalTaskLeaks[task.storyId] = leaks
            leaks[#leaks + 1] = "non-playable identity leaked into tasks: " .. tostring(task.questId)
            catalog.tasks[taskId] = nil
            local story = catalog.stories[task.storyId]
            removeFromArray(story and story.tasks, task)
            local chapterId = tonumber(task.chapterId) or 0
            local chapter = chapterId ~= 0 and catalog.chapters[chapterId] or nil
            removeFromArray(chapter and chapter.tasks, task)
            local index = catalog.Index or {}
            removeFromArray(index.quest and index.quest[task.questId], task)
            removeFromArray(index.story and index.story[task.storyId], task)
        end
    end

    for _, story in pairs(catalog.stories) do
        if story.formalDataPresent then validateFormalStory(catalog, story) end
    end
    local historySeen = {}
    local formalStorySeen = {}
    local function indexFormalQuest(story, questId, seen)
        if seen[questId] then return end
        seen[questId] = true
        local key = tostring(questId) .. ":" .. tostring(story.storyId)
        if not formalStorySeen[key] then
            formalStorySeen[key] = true
            addIndex(catalog.Index.formalQuest, questId, story)
        end
        local identity = catalog.questIdentities[questId]
        if identity and identity.aliasTargetQuestId then
            indexFormalQuest(story, identity.aliasTargetQuestId, seen)
        end
        for _, aliasQuestId in ipairs(catalog.completionAliases[questId] or {}) do
            indexFormalQuest(story, aliasQuestId, seen)
        end
    end
    local function addHistoryQuestAndAliases(questId)
        if historySeen[questId] then return end
        historySeen[questId] = true
        catalog.historyQuestIds[#catalog.historyQuestIds + 1] = questId
        local identity = catalog.questIdentities[questId]
        if identity and identity.aliasTargetQuestId then
            addHistoryQuestAndAliases(identity.aliasTargetQuestId)
        end
        for _, aliasQuestId in ipairs(catalog.completionAliases[questId] or {}) do
            addHistoryQuestAndAliases(aliasQuestId)
        end
    end
    for _, story in pairs(catalog.stories) do
        if story.formalValid then
            for _, node in pairs(story.completionNodes or {}) do
                if node.nodeKind == "LEAF" and node.completionSource == "QUEST_COMPLETION_HISTORY" then
                    addHistoryQuestAndAliases(node.questId)
                end
                if node.nodeKind == "LEAF" then
                    indexFormalQuest(story, node.questId, {})
                end
            end
        end
    end
    table.sort(catalog.historyQuestIds)
    return true
end

SMQ.LoadFormalCatalogData = loadFormalCatalogData

local function loadStoryTexts(catalog)
    local rows = queryRows([[
        SELECT story_text_id, story_id, COALESCE(chapter_id, 0), text_key, locale,
               body_text, content_hash, sort_order
        FROM mod_smq_story_text WHERE enabled = 1 ORDER BY story_id, sort_order, story_text_id
    ]], {
        storyTextId = {0, "number"}, storyId = {1, "number"}, chapterId = {2, "number"},
        textKey = {3, "string"}, locale = {4, "string"}, bodyText = {5, "string"},
        contentHash = {6, "string"}, sortOrder = {7, "uint"},
    })
    for _, item in ipairs(rows) do
        if not catalog.stories[item.storyId] then
            catalog.errors[#catalog.errors + 1] = "story text references disabled/missing story: " .. item.storyTextId
        elseif item.chapterId ~= 0 and not catalog.chapters[item.chapterId] then
            catalog.errors[#catalog.errors + 1] = "story text references disabled/missing chapter: " .. item.storyTextId
        else
            catalog.texts[item.storyTextId] = item
        end
    end
end

local function loadDependencies(catalog)
    local rows = queryRows([[
        SELECT chapter_id, required_chapter_id, dependency_type
        FROM mod_smq_chapter_dependency ORDER BY chapter_id, required_chapter_id
    ]], {
        chapterId = {0, "number"}, requiredChapterId = {1, "number"}, dependencyType = {2, "string"},
    })
    for _, dependency in ipairs(rows) do
        if not catalog.chapters[dependency.chapterId] or not catalog.chapters[dependency.requiredChapterId] then
            catalog.errors[#catalog.errors + 1] = "chapter dependency references disabled/missing chapter"
        else
            addIndex(catalog.dependencies, dependency.chapterId, dependency)
        end
    end
end

local function loadTasks(catalog)
    local rows = queryRows([[
        SELECT task_row.task_id, task_row.quest_id, task_row.story_id,
               COALESCE(task_row.chapter_id, 0), task_row.type_key, task_row.variant_key,
               task_row.display_order, task_row.team_mask, task_row.race_mask,
               task_row.class_mask, task_row.task_flags,
               CASE WHEN quest.ID IS NULL THEN 0 ELSE 1 END,
               (COALESCE(quest.RewardChoiceItemID1, 0) > 0)
                 + (COALESCE(quest.RewardChoiceItemID2, 0) > 0)
                 + (COALESCE(quest.RewardChoiceItemID3, 0) > 0)
                 + (COALESCE(quest.RewardChoiceItemID4, 0) > 0)
                 + (COALESCE(quest.RewardChoiceItemID5, 0) > 0)
                 + (COALESCE(quest.RewardChoiceItemID6, 0) > 0),
               COALESCE(quest.Flags, 0), COALESCE(quest_addon.SpecialFlags, 0),
               COALESCE(quest.LogTitle, ''), COALESCE(quest.AreaDescription, ''),
               EXISTS(SELECT 1 FROM mod_smq_virtual_task virtual_task
                      WHERE virtual_task.task_id = task_row.task_id AND virtual_task.enabled = 1)
        FROM mod_smq_task task_row
        LEFT JOIN quest_template quest ON quest.ID = task_row.quest_id
        LEFT JOIN quest_template_addon quest_addon ON quest_addon.ID = task_row.quest_id
        WHERE task_row.enabled = 1
        ORDER BY task_row.story_id, task_row.display_order, task_row.task_id
    ]], {
        taskId = {0, "number"}, questId = {1, "uint"}, storyId = {2, "number"},
        chapterId = {3, "number"}, typeKey = {4, "string"}, variantKey = {5, "string"},
        displayOrder = {6, "uint"}, teamMask = {7, "uint"}, raceMask = {8, "number"},
        classMask = {9, "number"}, taskFlags = {10, "uint"},
        questTemplateExists = {11, "bool"}, rewardChoiceCount = {12, "uint"},
        questFlags = {13, "uint"}, questSpecialFlags = {14, "uint"},
        questTitle = {15, "string"}, objectiveText = {16, "string"},
        virtualDefinitionExists = {17, "bool"},
    })
    for _, task in ipairs(rows) do
        local story = catalog.stories[task.storyId]
        local chapter = task.chapterId ~= 0 and catalog.chapters[task.chapterId] or nil
        local taskType = catalog.typeByKey[task.typeKey]
        task.enabled = true
        if not task.questTemplateExists and not task.virtualDefinitionExists then
            catalog.errors[#catalog.errors + 1] = "task references missing quest template: " .. task.taskId
        elseif not story then
            catalog.errors[#catalog.errors + 1] = "task references disabled/missing story: " .. task.taskId
        elseif task.chapterId ~= 0 and (not chapter or chapter.storyId ~= task.storyId) then
            catalog.errors[#catalog.errors + 1] = "task references invalid chapter: " .. task.taskId
        elseif not taskType then
            catalog.errors[#catalog.errors + 1] = "task references disabled/missing type: " .. task.taskId
        elseif not SMQ.Adapters[taskType.adapterKey] then
            task.disabledReason = "unknown adapter: " .. taskType.adapterKey
            catalog.warnings[#catalog.warnings + 1] = "task " .. task.taskId .. " disabled; " .. task.disabledReason
        else
            task.taskType = taskType
            task.objects = {}
            task.points = {}
            task.triggers = {}
            task.poiPolygons = {}
            catalog.tasks[task.taskId] = task
            story.tasks[#story.tasks + 1] = task
            if chapter then
                chapter.tasks[#chapter.tasks + 1] = task
            end
            addIndex(catalog.Index.quest, task.questId, task)
            addIndex(catalog.Index.story, task.storyId, task)
        end
    end
end

local function loadQuestPoiPolygons(catalog)
    local rows = queryRows([[
        SELECT task_row.task_id, poi.id, poi.MapID, points.Idx2, points.X, points.Y,
               COALESCE(map_area.LocLeft, 0), COALESCE(map_area.LocRight, 0),
               COALESCE(map_area.LocTop, 0), COALESCE(map_area.LocBottom, 0),
               COALESCE(map_area.AreaName, '')
        FROM mod_smq_task task_row
        JOIN quest_poi poi ON poi.QuestID = task_row.quest_id
        JOIN quest_poi_points points
          ON points.QuestID = poi.QuestID AND points.Idx1 = poi.id
        LEFT JOIN worldmaparea_dbc map_area ON map_area.ID = poi.WorldMapAreaId
        WHERE task_row.enabled = 1
          AND ((task_row.type_key = 'area' OR task_row.variant_key = 'item_discovery')
               OR task_row.variant_key = 'target_poi')
          AND poi.ObjectiveIndex >= 0
          AND (poi.Flags & 2) <> 0
        ORDER BY task_row.task_id, poi.id, points.Idx2
    ]], {
        taskId = {0, "number"}, polygonId = {1, "uint"}, mapId = {2, "uint"},
        pointOrder = {3, "uint"}, x = {4, "number"}, y = {5, "number"},
        locLeft = {6, "number"}, locRight = {7, "number"},
        locTop = {8, "number"}, locBottom = {9, "number"},
        mapFile = {10, "string"},
    })
    for _, row in ipairs(rows) do
        local task = catalog.tasks[row.taskId]
        if task then
            local polygon = task.poiPolygons[row.polygonId]
            if not polygon then
                polygon = {
                    polygonId = row.polygonId,
                    mapId = row.mapId,
                    mapFile = row.mapFile,
                    points = {},
                }
                task.poiPolygons[row.polygonId] = polygon
            end
            local mapX, mapY
            if row.locRight ~= row.locLeft and row.locBottom ~= row.locTop then
                mapX = (row.y - row.locLeft) / (row.locRight - row.locLeft)
                mapY = (row.x - row.locTop) / (row.locBottom - row.locTop)
            end
            polygon.points[#polygon.points + 1] = {
                order = row.pointOrder,
                x = row.x,
                y = row.y,
                mapX = mapX,
                mapY = mapY,
            }
        end
    end
end

local function loadQuestObjectives(catalog)
    local rows = queryRows([[
        SELECT task_row.task_id,
               COALESCE(quest.RequiredNpcOrGo1, 0), COALESCE(quest.RequiredNpcOrGo2, 0),
               COALESCE(quest.RequiredNpcOrGo3, 0), COALESCE(quest.RequiredNpcOrGo4, 0),
               COALESCE(quest.RequiredItemId1, 0), COALESCE(quest.RequiredItemId2, 0),
               COALESCE(quest.RequiredItemId3, 0), COALESCE(quest.RequiredItemId4, 0),
               COALESCE(quest.RequiredItemId5, 0), COALESCE(quest.RequiredItemId6, 0)
        FROM mod_smq_task task_row
        JOIN quest_template quest ON quest.ID = task_row.quest_id
        WHERE task_row.enabled = 1
        ORDER BY task_row.task_id
    ]], {
        taskId = {0, "number"},
        requiredNpcOrGo1 = {1, "number"}, requiredNpcOrGo2 = {2, "number"},
        requiredNpcOrGo3 = {3, "number"}, requiredNpcOrGo4 = {4, "number"},
        requiredItemId1 = {5, "uint"}, requiredItemId2 = {6, "uint"},
        requiredItemId3 = {7, "uint"}, requiredItemId4 = {8, "uint"},
        requiredItemId5 = {9, "uint"}, requiredItemId6 = {10, "uint"},
    })
    for _, objective in ipairs(rows) do
        local task = catalog.tasks[objective.taskId]
        if task then
            for slot = 1, 4 do
                local entry = tonumber(objective["requiredNpcOrGo" .. slot]) or 0
                if entry > 0 then
                    addIndex(catalog.Index.objectiveKill, entry, task)
                end
            end
            for slot = 1, 6 do
                local entry = tonumber(objective["requiredItemId" .. slot]) or 0
                if entry > 0 then
                    addIndex(catalog.Index.objectiveItem, entry, task)
                end
            end
        end
    end
end

local function loadTaskObjects(catalog)
    local rows = queryRows([[
        SELECT object_row.task_object_id, object_row.task_id, object_row.object_type,
               object_row.object_entry, object_row.object_role, object_row.map_id,
               object_row.zone_id, object_row.area_id, object_row.priority,
               COALESCE(creature.name, '')
        FROM mod_smq_task_object object_row
        LEFT JOIN creature_template creature
          ON object_row.object_type = 'C' AND creature.entry = object_row.object_entry
        WHERE object_row.enabled = 1
        ORDER BY object_row.task_id, object_row.priority DESC, object_row.task_object_id
    ]], {
        taskObjectId = {0, "number"}, taskId = {1, "number"}, objectType = {2, "string"},
        objectEntry = {3, "uint"}, objectRole = {4, "string"}, mapId = {5, "uint"},
        zoneId = {6, "uint"}, areaId = {7, "uint"}, priority = {8, "uint"},
        objectName = {9, "string"},
    })
    for _, object in ipairs(rows) do
        local task = catalog.tasks[object.taskId]
        if task then
            catalog.taskObjects[object.taskObjectId] = object
            task.objects[#task.objects + 1] = object
            if object.objectType == "C" then
                addIndex(catalog.Index.npc, object.objectEntry, task)
            elseif object.objectType == "I" then
                addIndex(catalog.Index.item, object.objectEntry, task)
            end
            addIndex(catalog.Index.map, object.mapId, task)
            addIndex(catalog.Index.zone, object.zoneId, task)
            addIndex(catalog.Index.area, object.areaId, task)
        end
    end
end

local function loadTaskPoints(catalog)
    local sql
    local fields
    if catalog.formalAvailable then
        sql = [[
            SELECT task_point_id, task_id, COALESCE(point_key, ''), map_id, zone_id,
                   area_id, map_x, map_y, display_radius, icon_key,
                   client_map_scope, client_map_file, sort_order
            FROM mod_smq_task_point WHERE enabled = 1
            ORDER BY task_id, sort_order, task_point_id
        ]]
        fields = {
            taskPointId = {0, "number"}, taskId = {1, "number"}, pointKey = {2, "string"},
            mapId = {3, "uint"}, zoneId = {4, "uint"}, areaId = {5, "uint"},
            mapX = {6, "number"}, mapY = {7, "number"}, displayRadius = {8, "number"},
            iconKey = {9, "string"}, clientMapScope = {10, "string"},
            clientMapFile = {11, "string"}, sortOrder = {12, "uint"},
        }
    else
        sql = [[
            SELECT task_point_id, task_id, map_id, zone_id, area_id, map_x, map_y,
                   display_radius, icon_key, sort_order
            FROM mod_smq_task_point WHERE enabled = 1
            ORDER BY task_id, sort_order, task_point_id
        ]]
        fields = {
            taskPointId = {0, "number"}, taskId = {1, "number"}, mapId = {2, "uint"},
            zoneId = {3, "uint"}, areaId = {4, "uint"}, mapX = {5, "number"}, mapY = {6, "number"},
            displayRadius = {7, "number"}, iconKey = {8, "string"}, sortOrder = {9, "uint"},
        }
    end
    local rows = queryRows(sql, fields)
    local validScopes = {WORLD_MAP = true, ZONE_MAP = true, INSTANCE_MAP = true}
    for _, point in ipairs(rows) do
        local task = catalog.tasks[point.taskId]
        if task then
            local valid = true
            if catalog.formalAvailable then
                point.clientMapScope = string.upper(point.clientMapScope or "")
                local pointKey = tostring(point.pointKey or "")
                local mapFile = tostring(point.clientMapFile or "")
                if pointKey == "" or #pointKey > 96 or not pointKey:match("^[%w_%.:%-]+$") then
                    catalog.errors[#catalog.errors + 1] = "invalid formal task point key: "
                        .. tostring(point.taskPointId)
                    valid = false
                elseif not validScopes[point.clientMapScope] then
                    catalog.errors[#catalog.errors + 1] = "invalid formal task point scope: "
                        .. tostring(point.taskPointId)
                    valid = false
                elseif #mapFile > 64 or not mapFile:match("^[%w_%-]*$") then
                    catalog.errors[#catalog.errors + 1] = "invalid formal task point map file: "
                        .. tostring(point.taskPointId)
                    valid = false
                elseif point.clientMapScope == "INSTANCE_MAP"
                    and ((tonumber(point.mapId) or 0) <= 0 or mapFile == "") then
                    catalog.errors[#catalog.errors + 1] = "incomplete instance task point routing: "
                        .. tostring(point.taskPointId)
                    valid = false
                end
            else
                point.pointKey = "legacy_" .. tostring(point.taskPointId)
                point.clientMapScope = "WORLD_MAP"
                point.clientMapFile = ""
            end
            if valid then
                catalog.taskPoints[point.taskPointId] = point
                task.points[#task.points + 1] = point
                addIndex(catalog.Index.map, point.mapId, task)
                addIndex(catalog.Index.zone, point.zoneId, task)
                addIndex(catalog.Index.area, point.areaId, task)
            end
        end
    end
end

SMQ.LoadTaskPoints = loadTaskPoints

local function loadAreaTriggers(catalog)
    local rows = queryRows([[
        SELECT area_trigger_id, task_id, map_id, zone_id, area_id, match_mode, priority
        FROM mod_smq_area_trigger WHERE enabled = 1 ORDER BY priority DESC, area_trigger_id
    ]], {
        areaTriggerId = {0, "number"}, taskId = {1, "number"}, mapId = {2, "uint"},
        zoneId = {3, "uint"}, areaId = {4, "uint"}, matchMode = {5, "string"}, priority = {6, "uint"},
    })
    for _, trigger in ipairs(rows) do
        local task = catalog.tasks[trigger.taskId]
        if task then
            catalog.areaTriggers[trigger.areaTriggerId] = trigger
            task.triggers[#task.triggers + 1] = trigger
            addIndex(catalog.Index.map, trigger.mapId, trigger)
            addIndex(catalog.Index.zone, trigger.zoneId, trigger)
            addIndex(catalog.Index.area, trigger.areaId, trigger)
        end
    end
end

local function flagSet(value, flag)
    return math.floor((tonumber(value) or 0) / flag) % 2 == 1
end

local function validateWorldEventQuestFlags(task, schedule)
    if task.typeKey ~= "world_event" then
        return "world event task must use world_event type"
    end
    if tonumber(task.rewardChoiceCount) ~= 0 then
        return "world event task cannot use reward choices"
    end
    local daily = flagSet(task.questFlags, QUEST_FLAGS_DAILY)
    local weekly = flagSet(task.questFlags, QUEST_FLAGS_WEEKLY)
    local repeatable = flagSet(task.questSpecialFlags, QUEST_SPECIAL_FLAGS_REPEATABLE)
    if schedule.scheduleType == "DAILY" and (not daily or weekly or not repeatable) then
        return "DAILY event quest must be daily, repeatable, and not weekly"
    elseif schedule.scheduleType == "WEEKLY" and (daily or not weekly or not repeatable) then
        return "WEEKLY event quest must be weekly, repeatable, and not daily"
    elseif schedule.scheduleType == "INTERVAL" and (daily or weekly or not repeatable) then
        return "INTERVAL event quest must be repeatable and not daily/weekly"
    elseif schedule.scheduleType == "ONCE" and (daily or weekly) then
        return "ONCE event quest cannot be daily or weekly"
    end
    return nil
end

local function loadSchedulesAndEvents(catalog)
    local schedules = queryRows([[
        SELECT schedule_id, schedule_key, schedule_type, CAST(anchor_time AS CHAR),
               TIMESTAMPDIFF(SECOND, '1970-01-01 00:00:00', anchor_time), duration_seconds,
               COALESCE(interval_seconds, 0), COALESCE(weekday, 255), reset_hour, grace_seconds
        FROM mod_smq_schedule WHERE enabled = 1 ORDER BY schedule_id
    ]], {
        scheduleId = {0, "uint"}, scheduleKey = {1, "string"}, scheduleType = {2, "string"},
        anchorTime = {3, "string"}, anchorEpoch = {4, "number"}, durationSeconds = {5, "uint"},
        intervalSeconds = {6, "uint"}, weekday = {7, "uint"}, resetHour = {8, "uint"},
        graceSeconds = {9, "uint"},
    })
    for _, schedule in ipairs(schedules) do
        catalog.schedules[schedule.scheduleId] = schedule
    end

    local events = queryRows([[
        SELECT event_id, event_key, task_id, schedule_id, COALESCE(task_point_id, 0),
               scope_map_id, scope_zone_id, scope_area_id, expiry_policy
        FROM mod_smq_world_event WHERE enabled = 1 ORDER BY event_id
    ]], {
        eventId = {0, "uint"}, eventKey = {1, "string"}, taskId = {2, "number"},
        scheduleId = {3, "uint"}, taskPointId = {4, "number"}, scopeMapId = {5, "uint"},
        scopeZoneId = {6, "uint"}, scopeAreaId = {7, "uint"}, expiryPolicy = {8, "string"},
    })
    for _, event in ipairs(events) do
        local task = catalog.tasks[event.taskId]
        local schedule = catalog.schedules[event.scheduleId]
        local flagError = task and schedule and validateWorldEventQuestFlags(task, schedule) or nil
        if not task or not schedule then
            catalog.errors[#catalog.errors + 1] = "world event references disabled/missing task or schedule: " .. event.eventKey
        elseif flagError then
            catalog.errors[#catalog.errors + 1] = "world event quest flag mismatch " .. event.eventKey .. ": " .. flagError
        elseif event.taskPointId ~= 0 and not catalog.taskPoints[event.taskPointId] then
            catalog.errors[#catalog.errors + 1] = "world event references disabled/missing point: " .. event.eventKey
        else
            catalog.events[event.eventId] = event
            catalog.eventByTask[event.taskId] = event
            catalog.Index.event[event.eventKey] = event
            addIndex(catalog.Index.map, event.scopeMapId, event)
            addIndex(catalog.Index.zone, event.scopeZoneId, event)
            addIndex(catalog.Index.area, event.scopeAreaId, event)
        end
    end

    local runtimeRows = queryRows([[
        SELECT event_id, occurrence_id, CAST(scheduled_start AS CHAR), CAST(scheduled_end AS CHAR),
               CAST(grace_end AS CHAR), actual_state, catalog_version,
               TIMESTAMPDIFF(SECOND, '1970-01-01 00:00:00', scheduled_start),
               TIMESTAMPDIFF(SECOND, '1970-01-01 00:00:00', scheduled_end),
               TIMESTAMPDIFF(SECOND, '1970-01-01 00:00:00', grace_end)
        FROM mod_smq_event_runtime ORDER BY event_id
    ]], {
        eventId = {0, "uint"}, occurrenceId = {1, "string"}, scheduledStart = {2, "string"},
        scheduledEnd = {3, "string"}, graceEnd = {4, "string"}, actualState = {5, "string"},
        catalogVersion = {6, "number"}, scheduledStartEpoch = {7, "number"},
        scheduledEndEpoch = {8, "number"}, graceEndEpoch = {9, "number"},
    })
    for _, runtime in ipairs(runtimeRows) do
        if catalog.events[runtime.eventId] then
            catalog.eventRuntime[runtime.eventId] = runtime
        end
    end
end

local function loadSpecializations(catalog)
    local routes = queryRows([[
        SELECT task_id, source_map_id, source_zone_id, source_area_id, destination_map_id,
               destination_zone_id, destination_area_id, COALESCE(destination_point_id, 0), arrival_condition
        FROM mod_smq_route_task WHERE enabled = 1 ORDER BY task_id
    ]], {
        taskId = {0, "number"}, sourceMapId = {1, "uint"}, sourceZoneId = {2, "uint"},
        sourceAreaId = {3, "uint"}, destinationMapId = {4, "uint"}, destinationZoneId = {5, "uint"},
        destinationAreaId = {6, "uint"}, destinationPointId = {7, "number"}, arrivalCondition = {8, "string"},
    })
    for _, route in ipairs(routes) do
        if catalog.tasks[route.taskId] then
            catalog.routes[route.taskId] = route
            addIndex(catalog.Index.map, route.destinationMapId, catalog.tasks[route.taskId])
            addIndex(catalog.Index.zone, route.destinationZoneId, catalog.tasks[route.taskId])
            addIndex(catalog.Index.area, route.destinationAreaId, catalog.tasks[route.taskId])
        end
    end

    local epicRows = queryRows([[
        SELECT task_id, action_key, target_parameter, idempotency_key
        FROM mod_smq_epic_unlock WHERE enabled = 1 ORDER BY task_id
    ]], {
        taskId = {0, "number"}, actionKey = {1, "string"}, targetParameter = {2, "string"},
        idempotencyKey = {3, "string"},
    })
    for _, epic in ipairs(epicRows) do
        if catalog.tasks[epic.taskId] then
            if not SMQ.EpicActions or not SMQ.EpicActions[epic.actionKey] then
                catalog.errors[#catalog.errors + 1] = "epic action is not allowlisted: " .. epic.actionKey
            else
                catalog.epicUnlocks[epic.taskId] = epic
            end
        end
    end

    local recruitmentRows = queryRows([[
        SELECT task_id, bot_entry, COALESCE(prerequisite_quest_id, 0), completion_quest_id, gate_prompt_key
        FROM mod_smq_recruitment_task WHERE enabled = 1 ORDER BY task_id
    ]], {
        taskId = {0, "number"}, botEntry = {1, "uint"}, prerequisiteQuestId = {2, "uint"},
        completionQuestId = {3, "uint"}, gatePromptKey = {4, "string"},
    })
    for _, recruitment in ipairs(recruitmentRows) do
        if catalog.tasks[recruitment.taskId] then
            if catalog.recruitmentByBot[recruitment.botEntry] then
                catalog.errors[#catalog.errors + 1] = "duplicate recruitment bot entry: " .. recruitment.botEntry
            else
                catalog.recruitmentTasks[recruitment.taskId] = recruitment
                catalog.recruitmentByBot[recruitment.botEntry] = recruitment
            end
        end
    end
end

local function taskLess(left, right)
    if left.displayOrder ~= right.displayOrder then
        return left.displayOrder < right.displayOrder
    end
    return left.taskId < right.taskId
end

local function sortTaskIndexes(catalog)
    for _, index in pairs({
        catalog.Index.quest,
        catalog.Index.npc,
        catalog.Index.objectiveKill,
        catalog.Index.objectiveItem,
        catalog.Index.story,
        catalog.Index.virtualByObjectiveEntry,
        catalog.Index.virtualKillByObjectiveEntry,
        catalog.Index.virtualLootByObjectiveEntry,
    }) do
        for _, bucket in pairs(index) do
            table.sort(bucket, taskLess)
        end
    end
    for _, story in pairs(catalog.stories) do
        table.sort(story.tasks, taskLess)
    end
    for _, chapter in pairs(catalog.chapters) do
        table.sort(chapter.tasks, taskLess)
    end
end

function SMQ.LoadCatalog()
    local temporary = newCatalog()
    loadMeta(temporary)
    loadTypes(temporary)
    loadStories(temporary)
    probeFormalCapability(temporary)
    loadChapters(temporary)
    loadStoryTexts(temporary)
    loadDependencies(temporary)
    loadTasks(temporary)
    loadFormalCatalogData(temporary, true)
    loadVirtualTasks(temporary)
    loadQuestObjectives(temporary)
    loadQuestPoiPolygons(temporary)
    loadTaskObjects(temporary)
    loadTaskPoints(temporary)
    loadAreaTriggers(temporary)
    loadSchedulesAndEvents(temporary)
    loadSpecializations(temporary)
    sortTaskIndexes(temporary)

    local errors = temporary.errors
    if #errors > 0 then
        if SMQ.Diagnostics and SMQ.Diagnostics.RecordError then
            for _, message in ipairs(errors) do
                SMQ.Diagnostics.RecordError("catalog", message)
            end
        end
        return false, errors
    end

    SMQ.Catalog = temporary
    SMQ.Diagnostics.catalogLoads = (SMQ.Diagnostics.catalogLoads or 0) + 1
    return true, temporary
end

SMQ.Modules.catalog = {
    loaded = true,
    atomic = true,
}
