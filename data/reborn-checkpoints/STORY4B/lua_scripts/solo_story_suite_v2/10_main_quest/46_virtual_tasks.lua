-- Server-authoritative virtual area tasks. These tasks never enter the core quest log.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 46_virtual_tasks.lua")
end

local REWARD_XP = 1
local REWARD_MONEY = 2
local REWARD_ITEM = 4
local REWARD_ALL = REWARD_XP + REWARD_MONEY + REWARD_ITEM
local QUEST_STATUS_NONE = 0

local function hasMask(value, flag)
    return math.floor((tonumber(value) or 0) / flag) % 2 == 1
end

local function addMask(value, flag)
    value = tonumber(value) or 0
    return hasMask(value, flag) and value or value + flag
end

local function pointInPolygon(x, y, points)
    if not points or #points < 3 then
        return false
    end
    local inside = false
    local previous = #points
    for current = 1, #points do
        local a = points[current]
        local b = points[previous]
        if ((a.y > y) ~= (b.y > y))
            and x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x then
            inside = not inside
        end
        previous = current
    end
    return inside
end

local function occurrenceKey(definition)
    if definition.repeatPolicy == "ONCE" then
        return "ONCE"
    end
    local event = SMQ.Catalog and SMQ.Catalog.eventByTask[definition.taskId]
    local runtime = event and SMQ.Catalog.eventRuntime[event.eventId]
    return runtime and runtime.occurrenceId or "CLOSED"
end

local function virtualSession(player)
    local session = SMQ.GetSession(player)
    if not session then
        return nil
    end
    session.virtualTasks = session.virtualTasks or {}
    return session
end

local function newProgress(definition)
    return {
        taskId = definition.taskId,
        occurrenceKey = occurrenceKey(definition),
        progressCount = 0,
        state = "HIDDEN",
        rewardMask = 0,
        visible = false,
    }
end

function SMQ.PersistVirtualProgress(player, progress)
    CharDBExecute(string.format([[
        INSERT INTO mod_smq_character_virtual_progress
          (guid, task_id, occurrence_key, progress_count, state, reward_mask, completed_at, updated_at)
        VALUES (%u, %u, '%s', %u, '%s', %u, %s, CURRENT_TIMESTAMP(6))
        ON DUPLICATE KEY UPDATE
          progress_count=VALUES(progress_count), state=VALUES(state), reward_mask=VALUES(reward_mask),
          completed_at=VALUES(completed_at), updated_at=VALUES(updated_at)
    ]],
        player:GetGUIDLow(), progress.taskId, progress.occurrenceKey,
        progress.progressCount, progress.state, progress.rewardMask,
        progress.state == "REWARDED" and "CURRENT_TIMESTAMP(6)" or "NULL"
    ))
end

function SMQ.LoadVirtualProgress(player)
    local session = virtualSession(player)
    if not session then
        return false
    end
    session.virtualTasks = {}
    local result = CharDBQuery(string.format([[
        SELECT task_id, occurrence_key, progress_count, state, reward_mask
        FROM mod_smq_character_virtual_progress WHERE guid=%u
    ]], player:GetGUIDLow()))
    if result then
        repeat
            local taskId = tonumber(result:GetString(0)) or 0
            session.virtualTasks[taskId] = {
                taskId = taskId,
                occurrenceKey = result:GetString(1) or "ONCE",
                progressCount = tonumber(result:GetString(2)) or 0,
                state = result:GetString(3) or "HIDDEN",
                rewardMask = tonumber(result:GetString(4)) or 0,
                visible = false,
            }
        until not result:NextRow()
    end
    return true
end

local function progressFor(player, definition)
    local session = virtualSession(player)
    if not session then
        return nil
    end
    local key = occurrenceKey(definition)
    local progress = session.virtualTasks[definition.taskId]
    if not progress or progress.occurrenceKey ~= key then
        progress = newProgress(definition)
        session.virtualTasks[definition.taskId] = progress
    end
    return progress
end

function SMQ.VirtualTaskInScope(player, definition)
    local task = definition and definition.task
    if not player or not task then
        return false
    end
    for _, polygon in pairs(task.poiPolygons or {}) do
        if tonumber(polygon.mapId) == tonumber(player:GetMapId())
            and pointInPolygon(player:GetX(), player:GetY(), polygon.points) then
            return true
        end
    end
    return false
end

local function notify(player, force)
    if SMQ.SendVirtualTaskScope then
        SMQ.SendVirtualTaskScope(player, force == true)
    end
end

local function lootObjectiveAlreadyMet(player, definition)
    if definition.objectiveType ~= "LOOT_ITEM" then
        return false
    end
    local ok, itemCount = pcall(function()
        return player:GetItemCount(definition.objectiveEntry)
    end)
    if ok and (tonumber(itemCount) or 0) >= definition.requiredCount then
        return true
    end
    local questId = definition.task and tonumber(definition.task.questId) or 0
    return questId > 0
        and (player:GetQuestStatus(questId) ~= QUEST_STATUS_NONE
            or player:GetQuestRewardStatus(questId))
end

local function virtualTaskVisible(player, definition)
    local task = SMQ.Catalog and SMQ.Catalog.tasks and SMQ.Catalog.tasks[definition.taskId]
    return task and SMQ.TaskVisible(player, task) or false
end

local function rewardStep(player, definition, progress, flag, action)
    if hasMask(progress.rewardMask, flag) then
        return true
    end
    local ok, result = pcall(action)
    if not ok or result == false or result == nil then
        return false
    end
    progress.rewardMask = addMask(progress.rewardMask, flag)
    SMQ.PersistVirtualProgress(player, progress)
    return true
end

function SMQ.TryVirtualRewards(player, definition, progress, suppressNotify)
    progress.state = "REWARD_PENDING"
    SMQ.PersistVirtualProgress(player, progress)
    if definition.rewardXp == 0 then
        progress.rewardMask = addMask(progress.rewardMask, REWARD_XP)
    else
        rewardStep(player, definition, progress, REWARD_XP, function()
            player:GiveXP(definition.rewardXp, nil)
            return true
        end)
    end
    if definition.rewardMoney == 0 then
        progress.rewardMask = addMask(progress.rewardMask, REWARD_MONEY)
    else
        rewardStep(player, definition, progress, REWARD_MONEY, function()
            player:ModifyMoney(definition.rewardMoney)
            return true
        end)
    end
    if definition.rewardItemId == 0 or definition.rewardItemCount == 0 then
        progress.rewardMask = addMask(progress.rewardMask, REWARD_ITEM)
    else
        rewardStep(player, definition, progress, REWARD_ITEM, function()
            return player:AddItem(definition.rewardItemId, definition.rewardItemCount)
        end)
    end
    if progress.rewardMask == REWARD_ALL then
        progress.state = "REWARDED"
        progress.visible = false
    end
    SMQ.PersistVirtualProgress(player, progress)
    if not suppressNotify then
        notify(player, true)
    end
    return progress.state == "REWARDED"
end

function SMQ.ReconcileVirtualTasks(player, reason, suppressNotify)
    local changed = false
    for _, definition in pairs(SMQ.Catalog and SMQ.Catalog.virtualTasks or {}) do
        local progress = progressFor(player, definition)
        if progress then
            local previousVisible = progress.visible == true
            local previousState = progress.state
            if not virtualTaskVisible(player, definition) then
                progress.visible = false
                progress.state = "HIDDEN"
            elseif progress.state == "REWARDED" then
                progress.visible = false
            elseif progress.state == "REWARD_PENDING" then
                SMQ.TryVirtualRewards(player, definition, progress, suppressNotify)
            elseif lootObjectiveAlreadyMet(player, definition) then
                progress.progressCount = definition.requiredCount
                SMQ.TryVirtualRewards(player, definition, progress, suppressNotify)
            else
                progress.visible = SMQ.VirtualTaskInScope(player, definition)
                progress.state = progress.visible and "ACTIVE" or "HIDDEN"
            end
            if previousVisible ~= progress.visible or previousState ~= progress.state then
                changed = true
                SMQ.PersistVirtualProgress(player, progress)
            end
        end
    end
    if changed and not suppressNotify then
        notify(player, false)
    end
    return changed
end

function SMQ.OnVirtualKill(player, entry)
    local definitions = SMQ.Catalog and SMQ.Catalog.Index.virtualKillByObjectiveEntry[tonumber(entry) or 0] or {}
    local changed = false
    for _, definition in ipairs(definitions) do
        local progress = progressFor(player, definition)
        if progress and virtualTaskVisible(player, definition)
            and progress.state ~= "REWARDED" and progress.state ~= "REWARD_PENDING"
            and SMQ.VirtualTaskInScope(player, definition) then
            progress.visible = true
            progress.state = "ACTIVE"
            progress.progressCount = math.min(definition.requiredCount, progress.progressCount + 1)
            SMQ.PersistVirtualProgress(player, progress)
            changed = true
            if progress.progressCount >= definition.requiredCount then
                SMQ.TryVirtualRewards(player, definition, progress)
            end
        end
    end
    if changed then
        notify(player, false)
    end
    return changed
end

function SMQ.OnVirtualLoot(player, entry, count)
    local definitions = SMQ.Catalog and SMQ.Catalog.Index.virtualLootByObjectiveEntry[tonumber(entry) or 0] or {}
    local changed = false
    local increment = math.max(1, tonumber(count) or 1)
    for _, definition in ipairs(definitions) do
        local progress = progressFor(player, definition)
        if progress and virtualTaskVisible(player, definition)
            and progress.state ~= "REWARDED" and progress.state ~= "REWARD_PENDING" then
            progress.visible = SMQ.VirtualTaskInScope(player, definition)
            progress.state = "ACTIVE"
            progress.progressCount = math.min(
                definition.requiredCount,
                progress.progressCount + increment
            )
            SMQ.PersistVirtualProgress(player, progress)
            changed = true
            if progress.progressCount >= definition.requiredCount then
                SMQ.TryVirtualRewards(player, definition, progress)
            end
        end
    end
    if changed then
        notify(player, false)
    end
    return changed
end

SMQ.Modules.virtual_tasks = {
    loaded = true,
    rewardMaskAll = REWARD_ALL,
}
