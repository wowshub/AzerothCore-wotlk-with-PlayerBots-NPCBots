-- CQM exact native-status resolver. This module computes decisions only; it never sends packets.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ or not SMQ.CQM then
    error("CQM logging must load before 15_cqm_resolver.lua")
end

local CQM = SMQ.CQM
local NPC_MARKER_FLAG = 1

CQM.DialogStatus = {
    NONE = 0,
    UNAVAILABLE = 1,
    LOW_LEVEL_AVAILABLE = 2,
    LOW_LEVEL_REWARD_REP = 3,
    LOW_LEVEL_AVAILABLE_REP = 4,
    INCOMPLETE = 5,
    REWARD_REP = 6,
    AVAILABLE_REP = 7,
    AVAILABLE = 8,
    REWARD2 = 9,
    REWARD = 10,
}

local function defaultStatusProvider(player, entry, questId, role)
    if not player or type(player.GetCqmQuestCandidateDialogStatus) ~= "function" then
        return nil, "binding_unavailable"
    end
    return player:GetCqmQuestCandidateDialogStatus(entry, questId, role)
end

CQM.CandidateStatusProvider = defaultStatusProvider

local function normalDecision(entry, status, reason, candidates)
    return {
        category = "Normal",
        classified = false,
        entry = entry,
        nativeStatus = status,
        reason = reason,
        candidates = candidates or {},
    }
end

local function hasNpcMarker(task)
    local taskType = task and task.taskType
    local flags = tonumber(taskType and taskType.behaviorFlags) or 0
    return math.floor(flags / NPC_MARKER_FLAG) % 2 == 1
        and task.typeKey ~= "area"
        and task.typeKey ~= "world_event"
end

local function taskVisible(player, task)
    if type(SMQ.TaskVisible) ~= "function" then
        return true
    end
    local ok, visible = pcall(SMQ.TaskVisible, player, task)
    return ok and visible == true
end

local function candidateLess(left, right)
    if left.npcPriority ~= right.npcPriority then
        return left.npcPriority > right.npcPriority
    end
    if left.displayOrder ~= right.displayOrder then
        return left.displayOrder < right.displayOrder
    end
    if left.questId ~= right.questId then
        return left.questId < right.questId
    end
    if left.category ~= right.category then
        return left.category < right.category
    end
    return left.role < right.role
end

local function relevantRoles(task, entry)
    local roles = {}
    local seen = {}
    for _, object in ipairs(task.objects or {}) do
        local role = string.upper(tostring(object.objectRole or ""))
        if object.objectType == "C" and tonumber(object.objectEntry) == entry
            and (role == "STARTER" or role == "ENDER") and not seen[role] then
            roles[#roles + 1] = role
            seen[role] = true
        end
    end
    table.sort(roles)
    return roles
end

function CQM.Resolve(player, entry, aggregatedStatus)
    entry = tonumber(entry)
    aggregatedStatus = tonumber(aggregatedStatus)
    if not entry or entry <= 0 or entry ~= math.floor(entry) then
        return normalDecision(entry or 0, aggregatedStatus or -1, "invalid_entry")
    end
    if not aggregatedStatus or aggregatedStatus < 0 or aggregatedStatus > 10
        or aggregatedStatus ~= math.floor(aggregatedStatus) then
        return normalDecision(entry, aggregatedStatus or -1, "invalid_native_status")
    end

    local catalog = SMQ.Catalog
    local bucket = catalog and catalog.Index and catalog.Index.npc and catalog.Index.npc[entry]
    if type(bucket) ~= "table" or #bucket == 0 then
        return normalDecision(entry, aggregatedStatus, "unmarked_entry")
    end

    local candidates = {}
    local unavailable = {}
    local seenCandidates = {}
    local provider = CQM.CandidateStatusProvider or defaultStatusProvider
    for _, task in ipairs(bucket) do
        if task and task.enabled ~= false and hasNpcMarker(task) and taskVisible(player, task) then
            for _, role in ipairs(relevantRoles(task, entry)) do
                local candidateKey = table.concat({
                    tostring(task.taskId or task.questId or 0),
                    tostring(task.questId or 0),
                    role,
                }, "|")
                if not seenCandidates[candidateKey] then
                    seenCandidates[candidateKey] = true
                local ok, status, sourceReason = pcall(
                    provider, player, entry, tonumber(task.questId) or 0, role)
                if not ok then
                    unavailable[#unavailable + 1] = {
                        questId = tonumber(task.questId) or 0,
                        role = role,
                        reason = "provider_error",
                    }
                elseif status == nil then
                    unavailable[#unavailable + 1] = {
                        questId = tonumber(task.questId) or 0,
                        role = role,
                        reason = sourceReason or "exact_status_unavailable",
                    }
                else
                    status = tonumber(status)
                    if status and status >= 0 and status <= 10 and status == math.floor(status) then
                        candidates[#candidates + 1] = {
                            questId = tonumber(task.questId) or 0,
                            role = role,
                            status = status,
                            category = tostring(task.typeKey or ""),
                            npcPriority = tonumber(task.taskType and task.taskType.npcPriority) or 0,
                            displayOrder = tonumber(task.displayOrder) or 0,
                            sourceReason = sourceReason or "exact_core",
                        }
                    else
                        unavailable[#unavailable + 1] = {
                            questId = tonumber(task.questId) or 0,
                            role = role,
                            reason = "provider_invalid_status",
                        }
                    end
                end
                end
            end
        end
    end

    local exact = {}
    for _, candidate in ipairs(candidates) do
        if candidate.status == aggregatedStatus then
            exact[#exact + 1] = candidate
        end
    end
    table.sort(exact, candidateLess)

    if #exact == 0 then
        local reason = #candidates > 0 and "no_exact_match" or
            (#unavailable > 0 and "exact_status_unavailable" or "no_eligible_candidate")
        local decision = normalDecision(entry, aggregatedStatus, reason, candidates)
        decision.unavailable = unavailable
        return decision
    end

    local categoryBest = {}
    for _, candidate in ipairs(exact) do
        if candidate.category ~= "" and not categoryBest[candidate.category] then
            categoryBest[candidate.category] = candidate
        end
    end

    local categories = {}
    for _, candidate in pairs(categoryBest) do
        categories[#categories + 1] = candidate
    end
    table.sort(categories, candidateLess)
    if #categories == 0 then
        return normalDecision(entry, aggregatedStatus, "missing_category", candidates)
    end

    if #categories > 1 then
        local first = categories[1]
        local second = categories[2]
        if first.npcPriority == second.npcPriority and first.displayOrder == second.displayOrder then
            local decision = normalDecision(entry, aggregatedStatus, "ambiguous_priority", candidates)
            decision.exactCandidates = exact
            return decision
        end
    end

    local winner = categories[1]
    return {
        category = winner.category,
        classified = true,
        entry = entry,
        nativeStatus = aggregatedStatus,
        reason = #categories == 1 and (#exact > 1 and "same_category" or "exact_match")
            or "priority_winner",
        winner = winner,
        candidates = candidates,
        exactCandidates = exact,
        unavailable = unavailable,
    }
end

SMQ.Modules.cqm_resolver = {
    loaded = true,
}
