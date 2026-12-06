-- SMQ2 explicit epic unlock allowlist. Database rows select code; they never contain code.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 55_epic_unlocks.lua")
end

local QUEST_STATUS_REWARDED = 6

SMQ.EpicActions = SMQ.EpicActions or {}

function SMQ.RegisterEpicAction(actionKey, fn)
    if type(actionKey) ~= "string" or not string.match(actionKey, "^[a-z][a-z0-9_]*$") then
        return false, "invalid epic action key"
    end
    if type(fn) ~= "function" then
        return false, "epic action must be a function"
    end
    SMQ.EpicActions[actionKey] = fn
    return true
end

function SMQ.ExecuteEpicUnlock(player, task, reason)
    local unlock = SMQ.Catalog and SMQ.Catalog.epicUnlocks[task.taskId]
    if not unlock then
        return true, "no_unlock"
    end
    if not player:GetQuestRewardStatus(task.questId)
        and player:GetQuestStatus(task.questId) ~= QUEST_STATUS_REWARDED then
        return false, "quest_not_rewarded"
    end
    local action = SMQ.EpicActions[unlock.actionKey]
    if not action then
        return false, "action_not_allowlisted"
    end
    local checkOk, alreadyApplied = pcall(
        action, player, unlock.targetParameter, "is_applied", unlock.idempotencyKey
    )
    if not checkOk then
        return false, "state_check_failed"
    end
    if alreadyApplied then
        return true, "already_applied"
    end
    local applyOk, applied = pcall(
        action, player, unlock.targetParameter, "apply", unlock.idempotencyKey
    )
    if not applyOk or applied == false then
        return false, "apply_failed"
    end
    local verifyOk, verified = pcall(
        action, player, unlock.targetParameter, "is_applied", unlock.idempotencyKey
    )
    if not verifyOk or not verified then
        return false, "post_apply_verification_failed"
    end
    return true, "applied"
end

function SMQ.ReconcileEpicUnlocks(player, reason, onlyTask)
    if onlyTask then
        return SMQ.ExecuteEpicUnlock(player, onlyTask, reason)
    end
    local tasks = {}
    for taskId in pairs(SMQ.Catalog and SMQ.Catalog.epicUnlocks or {}) do
        local task = SMQ.Catalog.tasks[taskId]
        if task then
            tasks[#tasks + 1] = task
        end
    end
    table.sort(tasks, function(left, right)
        return left.taskId < right.taskId
    end)
    for _, task in ipairs(tasks) do
        SMQ.ExecuteEpicUnlock(player, task, reason)
    end
    return true
end

SMQ.RegisterAdapter("epic", {
    OnLogin = function(player)
        SMQ.ReconcileEpicUnlocks(player, "epic_login")
    end,
    OnQuestChanged = function(player, task, reason)
        if task and task.typeKey == "epic" then
            SMQ.ReconcileEpicUnlocks(player, reason, task)
        end
    end,
})

SMQ.Modules.epic_unlocks = {
    loaded = true,
}
