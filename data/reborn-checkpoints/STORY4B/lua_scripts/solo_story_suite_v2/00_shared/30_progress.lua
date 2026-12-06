-- SMQ2 core quest projection and stable reverse-index queries.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 30_progress.lua")
end

local QUEST_STATUS_NONE = 0
local QUEST_STATUS_COMPLETE = 1
local QUEST_STATUS_INCOMPLETE = 3
local QUEST_STATUS_FAILED = 5
local QUEST_STATUS_REWARDED = 6
local TASK_FLAG_OPTIONAL_CHAPTER = 1

SMQ.TaskState = {
    HIDDEN = "HIDDEN",
    LOCKED = "LOCKED",
    AVAILABLE = "AVAILABLE",
    ACTIVE = "ACTIVE",
    COMPLETE = "COMPLETE",
    REWARDED = "REWARDED",
}

local function isQuestRewarded(player, questId)
    return player:GetQuestRewardStatus(questId) or player:GetQuestStatus(questId) == QUEST_STATUS_REWARDED
end

local function formalStoryForChapter(catalog, chapter)
    local story = chapter and catalog and catalog.stories and catalog.stories[chapter.storyId] or nil
    return story and (story.formalSource or story.formalDataPresent) and story or nil
end

local function formalNodeVisible(player, node)
    return node ~= nil and SMQ.MaskAllows(node.teamMask, SMQ.TeamBit(player))
end

local function completionQuestIds(catalog, questId, target, seen)
    questId = tonumber(questId) or 0
    if questId <= 0 or seen[questId] then return end
    seen[questId] = true
    target[#target + 1] = questId
    local identity = catalog.questIdentities and catalog.questIdentities[questId]
    if identity and identity.aliasTargetQuestId then
        completionQuestIds(catalog, identity.aliasTargetQuestId, target, seen)
    end
    for _, aliasQuestId in ipairs(catalog.completionAliases[questId] or {}) do
        completionQuestIds(catalog, aliasQuestId, target, seen)
    end
end

local function questSourceSatisfied(player, catalog, questId, source)
    local questIds = {}
    completionQuestIds(catalog, questId, questIds, {})
    for _, candidateId in ipairs(questIds) do
        if source == "QUEST_REWARDED" and isQuestRewarded(player, candidateId) then
            return true
        elseif source == "QUEST_COMPLETE" then
            local status = player:GetQuestStatus(candidateId)
            if status == QUEST_STATUS_COMPLETE or status == QUEST_STATUS_REWARDED
                or player:CanRewardQuest(candidateId) then
                return true
            end
        elseif source == "QUEST_COMPLETION_HISTORY" and SMQ.HadQuestCompletion
            and SMQ.HadQuestCompletion(player, candidateId) then
            return true
        end
    end
    return false
end

local function requiredAmount(operator, amount, total)
    if operator == "ANY" then
        amount = tonumber(amount) or 0
        if amount <= 0 then amount = 1 end
        return amount
    end
    return total
end

local function evaluateFormalNode(player, story, nodeKey, visiting)
    local node = story and story.completionNodes and story.completionNodes[nodeKey] or nil
    if not node or not formalNodeVisible(player, node) then
        return {visible = false, complete = false, completed = 0, total = 0, required = 0, valid = node ~= nil}
    end
    visiting = visiting or {}
    if visiting[nodeKey] then
        return {visible = true, complete = false, completed = 0, total = 0, required = 0, valid = false}
    end
    if node.nodeKind == "LEAF" then
        local complete = questSourceSatisfied(player, SMQ.Catalog, node.questId, node.completionSource)
        return {
            visible = true, complete = complete, completed = complete and 1 or 0,
            total = 1, required = 1, operator = "ALL", amount = 0, valid = true,
        }
    end
    visiting[nodeKey] = true
    local completed = 0
    local total = 0
    local valid = true
    for _, childKey in ipairs(node.children or {}) do
        local child = evaluateFormalNode(player, story, childKey, visiting)
        if child.visible then
            total = total + 1
            if child.complete then completed = completed + 1 end
            if not child.valid then valid = false end
        end
    end
    visiting[nodeKey] = nil
    local required = requiredAmount(node.completionOperator, node.completionAmount, total)
    return {
        visible = true,
        complete = valid and total > 0 and completed >= required,
        completed = completed,
        total = total,
        required = required,
        operator = node.completionOperator,
        amount = node.completionAmount,
        valid = valid and total > 0,
    }
end

function SMQ.EvaluateFormalNode(player, story, nodeKey)
    return evaluateFormalNode(player, story, nodeKey, {})
end

local function aggregateFormalRoots(player, story, nodeKeys, operator, amount)
    local completed = 0
    local total = 0
    local valid = true
    local onlyResult = nil
    for _, nodeKey in ipairs(nodeKeys or {}) do
        local result = evaluateFormalNode(player, story, nodeKey, {})
        if result.visible then
            total = total + 1
            onlyResult = result
            if result.complete then completed = completed + 1 end
            if not result.valid then valid = false end
        end
    end
    if total == 1 and onlyResult then
        return onlyResult
    end
    local required = requiredAmount(operator, amount, total)
    return {
        visible = total > 0, complete = valid and total > 0 and completed >= required,
        completed = completed, total = total, required = required,
        operator = operator, amount = amount, valid = valid and total > 0,
    }
end

local function chapterTasks(catalog, chapter)
    return chapter and chapter.tasks or {}
end

local function taskIsOptionalChapter(task)
    return task ~= nil and task.taskFlags ~= nil
        and task.taskFlags % 2 == TASK_FLAG_OPTIONAL_CHAPTER
end

local function chapterIsComplete(player, chapter, catalog)
    if not chapter then
        return false
    end
    local formalStory = formalStoryForChapter(catalog, chapter)
    if formalStory then
        if not formalStory.formalValid then return false end
        local result = aggregateFormalRoots(
            player,
            formalStory,
            formalStory.chapterCompletionRoots[chapter.chapterNo],
            chapter.completionOperator or "ALL",
            chapter.completionAmount or 0
        )
        return result.valid and result.complete
    end
    if chapter.completionRule == "QUEST_REWARDED" and chapter.endQuestId and chapter.endQuestId > 0 then
        return isQuestRewarded(player, chapter.endQuestId)
    end
    local skipOptional = chapter.completionRule == "ALL_TASKS"
    local requiredVisible = 0
    for _, task in ipairs(chapterTasks(catalog, chapter)) do
        if SMQ.TaskVisible(player, task) and (not skipOptional or not taskIsOptionalChapter(task)) then
            requiredVisible = requiredVisible + 1
            if not isQuestRewarded(player, task.questId) then
                return false
            end
        end
    end
    return requiredVisible > 0
end

local function dependenciesMet(player, task, catalog)
    if not task.chapterId or task.chapterId == 0 then
        return true
    end
    local dependencies = catalog.dependencies[task.chapterId] or {}
    for _, dependency in ipairs(dependencies) do
        local required = catalog.chapters[dependency.requiredChapterId]
        if not chapterIsComplete(player, required, catalog) then
            return false
        end
    end
    return true
end

local function coreCanStart(player, questId)
    local quest = GetQuest(questId)
    if not quest then
        return false
    end
    local minimumLevel = tonumber(quest:GetMinLevel()) or 0
    if minimumLevel > 0 and player:GetLevel() < minimumLevel then
        return false
    end
    local saw, canSee = pcall(function()
        return player:CanSeeStartQuest(quest)
    end)
    local took, canTake = pcall(function()
        return player:CanTakeQuest(quest, false)
    end)
    return saw and took and canSee and canTake
end

function SMQ.QuestState(player, task)
    if not SMQ.TaskVisible(player, task) then
        return SMQ.TaskState.HIDDEN
    end

    local status = player:GetQuestStatus(task.questId)
    if status == QUEST_STATUS_REWARDED or player:GetQuestRewardStatus(task.questId) then
        return SMQ.TaskState.REWARDED
    end
    if status == QUEST_STATUS_COMPLETE or player:CanRewardQuest(task.questId) then
        return SMQ.TaskState.COMPLETE
    end
    if status == QUEST_STATUS_INCOMPLETE or status == QUEST_STATUS_FAILED then
        return SMQ.TaskState.ACTIVE
    end

    if status == QUEST_STATUS_NONE and coreCanStart(player, task.questId) then
        return SMQ.TaskState.AVAILABLE
    end
    local catalog = SMQ.Catalog
    if not catalog or not dependenciesMet(player, task, catalog) then
        return SMQ.TaskState.LOCKED
    end
    return SMQ.TaskState.LOCKED
end

function SMQ.ChapterSummary(player, chapter)
    local catalog = SMQ.Catalog
    local summary = {
        chapterId = chapter and chapter.chapterId or 0,
        chapterNo = chapter and chapter.chapterNo or 0,
        state = SMQ.TaskState.HIDDEN,
        completed = 0,
        total = 0,
        currentQuestId = 0,
        required = 0,
        operator = chapter and chapter.completionOperator or "ALL",
        amount = chapter and chapter.completionAmount or 0,
    }
    if not catalog or not chapter then
        return summary
    end

    local formalStory = formalStoryForChapter(catalog, chapter)
    if formalStory then
        if not SMQ.MaskAllows(chapter.teamMask, SMQ.TeamBit(player)) then
            return summary
        end
        if not formalStory.formalValid then
            summary.state = SMQ.TaskState.LOCKED
            summary.formalError = true
            return summary
        end
        local result = aggregateFormalRoots(
            player,
            formalStory,
            formalStory.chapterCompletionRoots[chapter.chapterNo],
            chapter.completionOperator or "ALL",
            chapter.completionAmount or 0
        )
        summary.completed = result.completed
        summary.total = result.total
        summary.required = result.required
        summary.operator = result.operator
        summary.amount = result.amount
        if not result.valid then
            summary.state = SMQ.TaskState.LOCKED
            summary.formalError = true
            return summary
        end
        local sawActive = false
        local sawAvailable = false
        local sawProgress = result.completed > 0
        local sawLocked = false
        for _, task in ipairs(chapterTasks(catalog, chapter)) do
            if SMQ.TaskDiscoverable(player, task) then
                local state = SMQ.QuestState(player, task)
                if state == SMQ.TaskState.ACTIVE or state == SMQ.TaskState.COMPLETE then
                    sawActive = true
                    if summary.currentQuestId == 0 then summary.currentQuestId = task.questId end
                elseif state == SMQ.TaskState.AVAILABLE then
                    sawAvailable = true
                    if summary.currentQuestId == 0 then summary.currentQuestId = task.questId end
                elseif state == SMQ.TaskState.LOCKED then
                    sawLocked = true
                end
            end
        end
        if result.complete then
            summary.state = SMQ.TaskState.COMPLETE
        elseif sawActive or sawProgress then
            summary.state = SMQ.TaskState.ACTIVE
        elseif sawAvailable then
            summary.state = SMQ.TaskState.AVAILABLE
        elseif sawLocked or result.total > 0 then
            summary.state = SMQ.TaskState.LOCKED
        end
        return summary
    end

    local sawActive = false
    local sawAvailable = false
    local sawProgress = false
    local sawLocked = false
    for _, task in ipairs(chapterTasks(catalog, chapter)) do
        if SMQ.TaskDiscoverable(player, task) then
            local state = SMQ.QuestState(player, task)
            if state == SMQ.TaskState.HIDDEN then
                state = SMQ.TaskState.LOCKED
            end
            local countsForProgress = chapter.completionRule ~= "ALL_TASKS"
                or not taskIsOptionalChapter(task)
            if countsForProgress then
                summary.total = summary.total + 1
            end
            if state == SMQ.TaskState.REWARDED then
                if countsForProgress then
                    summary.completed = summary.completed + 1
                end
                sawProgress = true
            elseif state == SMQ.TaskState.ACTIVE or state == SMQ.TaskState.COMPLETE then
                sawActive = true
                sawProgress = true
                if summary.currentQuestId == 0 then
                    summary.currentQuestId = task.questId
                end
            elseif state == SMQ.TaskState.AVAILABLE then
                sawAvailable = true
                if summary.currentQuestId == 0 then
                    summary.currentQuestId = task.questId
                end
            elseif state == SMQ.TaskState.LOCKED then
                sawLocked = true
            end
        end
    end

    if summary.total > 0 and chapterIsComplete(player, chapter, catalog) then
        summary.state = SMQ.TaskState.COMPLETE
        summary.completed = summary.total
    elseif sawActive or sawProgress then
        summary.state = SMQ.TaskState.ACTIVE
    elseif sawAvailable then
        summary.state = SMQ.TaskState.AVAILABLE
    elseif sawLocked then
        summary.state = SMQ.TaskState.LOCKED
    end
    return summary
end

function SMQ.StorySummary(player, story)
    local summary = {
        storyId = story and story.storyId or 0,
        storyKey = story and story.storyKey or "",
        state = SMQ.TaskState.HIDDEN,
        completed = 0,
        total = 0,
        chapters = {},
        required = 0,
        operator = "ALL",
        amount = 0,
    }
    if not SMQ.StoryDiscoverable(player, story) then
        return summary
    end

    if (story.formalSource or story.formalDataPresent) and not story.formalValid then
        summary.state = SMQ.TaskState.LOCKED
        summary.formalError = true
        return summary
    end

    local sawActive = false
    local sawAvailable = false
    local sawLocked = false
    for _, chapter in ipairs(story.chapters or {}) do
        local chapterSummary = SMQ.ChapterSummary(player, chapter)
        summary.chapters[#summary.chapters + 1] = chapterSummary
        if chapterSummary.state ~= SMQ.TaskState.HIDDEN then
            summary.total = summary.total + 1
            if chapterSummary.state == SMQ.TaskState.COMPLETE then
                summary.completed = summary.completed + 1
            elseif chapterSummary.state == SMQ.TaskState.ACTIVE then
                sawActive = true
            elseif chapterSummary.state == SMQ.TaskState.AVAILABLE then
                sawAvailable = true
            elseif chapterSummary.state == SMQ.TaskState.LOCKED then
                sawLocked = true
            end
        end
    end

    if story.formalSource or story.formalDataPresent then
        local visibleRoot
        for _, root in ipairs(story.formalRoots or {}) do
            if SMQ.MaskAllows(root.rootTeamMask, SMQ.TeamBit(player)) then
                visibleRoot = root
                break
            end
        end
        if not visibleRoot then
            summary.state = SMQ.TaskState.LOCKED
            summary.formalError = true
            return summary
        end
        local rootResult = evaluateFormalNode(player, story, visibleRoot.rootId, {})
        summary.completed = rootResult.completed
        summary.total = rootResult.total
        summary.required = rootResult.required
        summary.operator = rootResult.operator
        summary.amount = rootResult.amount
        if not rootResult.valid then
            summary.state = SMQ.TaskState.LOCKED
            summary.formalError = true
        elseif rootResult.complete then
            summary.state = SMQ.TaskState.COMPLETE
        elseif sawActive or summary.completed > 0 then
            summary.state = SMQ.TaskState.ACTIVE
        elseif sawAvailable then
            summary.state = SMQ.TaskState.AVAILABLE
        else
            summary.state = SMQ.TaskState.LOCKED
        end
        return summary
    end

    if summary.total > 0 and summary.completed == summary.total then
        summary.state = SMQ.TaskState.COMPLETE
    elseif sawActive or summary.completed > 0 then
        summary.state = SMQ.TaskState.ACTIVE
    elseif sawAvailable then
        summary.state = SMQ.TaskState.AVAILABLE
    elseif sawLocked then
        summary.state = SMQ.TaskState.LOCKED
    end
    return summary
end

local function storyLess(left, right)
    if left.sortOrder ~= right.sortOrder then
        return left.sortOrder < right.sortOrder
    end
    if left.storyKey ~= right.storyKey then
        return left.storyKey < right.storyKey
    end
    return left.storyId < right.storyId
end

local function taskLess(left, right)
    if left.displayOrder ~= right.displayOrder then
        return left.displayOrder < right.displayOrder
    end
    if left.storyId ~= right.storyId then
        return left.storyId < right.storyId
    end
    return left.taskId < right.taskId
end

local function uniqueStoriesFromItems(items, catalog, target, seen)
    for _, item in ipairs(items or {}) do
        local story = nil
        if item.storyKey and item.storyId then
            story = catalog.stories[item.storyId]
        elseif item.storyId then
            story = catalog.stories[item.storyId]
        elseif item.taskId then
            local task = catalog.tasks[item.taskId]
            story = task and catalog.stories[task.storyId] or nil
        end
        if story and not seen[story.storyId] then
            seen[story.storyId] = true
            target[#target + 1] = story
        end
    end
end

function SMQ.AffectedStoriesForQuest(questId)
    local catalog = SMQ.Catalog
    local result = {}
    local seen = {}
    if catalog then
        uniqueStoriesFromItems(catalog.Index.quest[questId], catalog, result, seen)
        uniqueStoriesFromItems(catalog.Index.formalQuest and catalog.Index.formalQuest[questId], catalog, result, seen)
    end
    table.sort(result, storyLess)
    return result
end

function SMQ.FormalStoriesForQuest(questId)
    local catalog = SMQ.Catalog
    local result = {}
    local seen = {}
    if catalog and catalog.Index.formalQuest then
        uniqueStoriesFromItems(catalog.Index.formalQuest[questId], catalog, result, seen)
    end
    table.sort(result, storyLess)
    return result
end

function SMQ.TasksForKill(entry)
    local catalog = SMQ.Catalog
    local result = {}
    local seen = {}
    if catalog then
        for _, task in ipairs(catalog.Index.objectiveKill[entry] or {}) do
            if not seen[task.taskId] then
                seen[task.taskId] = true
                result[#result + 1] = task
            end
        end
    end
    table.sort(result, taskLess)
    return result
end

function SMQ.TasksForItem(entry)
    local catalog = SMQ.Catalog
    local result = {}
    local seen = {}
    if catalog then
        for _, task in ipairs(catalog.Index.objectiveItem[entry] or {}) do
            if not seen[task.taskId] then
                seen[task.taskId] = true
                result[#result + 1] = task
            end
        end
    end
    table.sort(result, taskLess)
    return result
end

function SMQ.MarkerCandidatesForNpc(entry)
    local catalog = SMQ.Catalog
    local result = {}
    local seen = {}
    if catalog then
        for _, task in ipairs(catalog.Index.npc[entry] or {}) do
            if not seen[task.taskId] then
                seen[task.taskId] = true
                result[#result + 1] = task
            end
        end
    end
    table.sort(result, taskLess)
    return result
end

function SMQ.StoriesForArea(mapId, zoneId, areaId)
    local catalog = SMQ.Catalog
    local result = {}
    local seen = {}
    if catalog then
        uniqueStoriesFromItems(catalog.Index.map[mapId], catalog, result, seen)
        uniqueStoriesFromItems(catalog.Index.zone[zoneId], catalog, result, seen)
        uniqueStoriesFromItems(catalog.Index.area[areaId], catalog, result, seen)
    end
    table.sort(result, storyLess)
    return result
end

SMQ.Modules.progress = {
    loaded = true,
}
