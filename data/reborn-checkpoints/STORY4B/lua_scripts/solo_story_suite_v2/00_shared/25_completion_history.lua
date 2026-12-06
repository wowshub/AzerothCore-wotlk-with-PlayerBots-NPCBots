-- Batched quest completion history for formal leaves whose Core API hides repeatable rewards.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 25_completion_history.lua")
end

SMQ.CompletionHistory = SMQ.CompletionHistory or {}

local function guidOf(player)
    return player and tonumber(player:GetGUIDLow()) or 0
end

local function sortedHistoryQuestIds()
    local result = {}
    for _, questId in ipairs(SMQ.Catalog and SMQ.Catalog.historyQuestIds or {}) do
        questId = tonumber(questId) or 0
        if questId > 0 then
            result[#result + 1] = questId
        end
    end
    table.sort(result)
    return result
end

function SMQ.LoadCompletionHistory(player)
    local guid = guidOf(player)
    if guid <= 0 then
        return false
    end
    local cache = {loaded = true, quests = {}}
    SMQ.CompletionHistory[guid] = cache
    local questIds = sortedHistoryQuestIds()
    if #questIds == 0 then
        return true
    end
    -- RebornWOW STORY1A: ask for this character's rows only (primary key lookup) instead of sending thousands of ids
    local wanted = {}
    for _, questId in ipairs(questIds) do
        wanted[questId] = true
    end
    local result = CharDBQuery(string.format(
        "SELECT quest_id FROM mod_smq_quest_completion WHERE guid = %u", guid))
    if result then
        repeat
            local questId = tonumber(result:GetString(0)) or 0
            if wanted[questId] then
                cache.quests[questId] = true
            end
        until not result:NextRow()
    end
    return true
end

function SMQ.HadQuestCompletion(player, questId)
    questId = tonumber(questId) or 0
    local cache = SMQ.CompletionHistory[guidOf(player)]
    if cache ~= nil and cache.quests[questId] == true then
        return true
    end
    if not player or questId <= 0 then
        return false
    end
    local rewardedOk, rewarded = pcall(function()
        return player:GetQuestRewardStatus(questId)
    end)
    if rewardedOk and rewarded then
        return true
    end
    local statusOk, status = pcall(function()
        return player:GetQuestStatus(questId)
    end)
    return statusOk and tonumber(status) == 6
end

function SMQ.MarkQuestCompletion(player, questId)
    local guid = guidOf(player)
    questId = tonumber(questId) or 0
    if guid <= 0 or questId <= 0 then
        return false
    end
    CharDBExecute(string.format([[
        INSERT IGNORE INTO mod_smq_quest_completion (guid, quest_id, first_completed_at)
        VALUES (%u, %u, CURRENT_TIMESTAMP)
    ]], guid, questId))
    local cache = SMQ.CompletionHistory[guid]
    if not cache then
        cache = {loaded = false, quests = {}}
        SMQ.CompletionHistory[guid] = cache
    end
    cache.quests[questId] = true
    return true
end

function SMQ.ClearCompletionHistory(player)
    local guid = guidOf(player)
    if guid > 0 then
        SMQ.CompletionHistory[guid] = nil
    end
end

SMQ.Modules.completion_history = {
    loaded = true,
    storage = "mod_smq_quest_completion",
    batched = true,
}
