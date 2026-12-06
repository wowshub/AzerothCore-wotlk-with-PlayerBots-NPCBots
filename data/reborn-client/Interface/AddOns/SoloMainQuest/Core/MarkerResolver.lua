local SMQ = _G.SoloMainQuest
local Resolver = {}
SMQ.MarkerResolver = Resolver

local statePriority = {
    COMPLETE = 300,
    ACTIVE = 200,
    AVAILABLE = 100,
}
local observedQuestStates = {}
local OBSERVED_STATE_TTL = 10

local function currentTime()
    if GetTime then
        return GetTime()
    end
    if time then
        return time()
    end
    return 0
end

function Resolver:ObserveQuestState(questId, state)
    questId = tonumber(questId)
    state = string.upper(tostring(state or ""))
    if not questId or not statePriority[state] then
        return false
    end
    local previous = observedQuestStates[questId]
    local changed = not previous or previous.state ~= state
    observedQuestStates[questId] = {
        state = state,
        observedAt = currentTime(),
    }
    return changed
end

local function observedQuestState(questId)
    local observed = observedQuestStates[questId]
    if not observed then
        return nil
    end
    local now = currentTime()
    if now > 0 and observed.observedAt > 0
        and now - observed.observedAt > OBSERVED_STATE_TTL then
        observedQuestStates[questId] = nil
        return nil
    end
    return observed.state
end

local function markerFromRecord(record)
    local fields = record.fields or {}
    return {
        entry = tonumber(fields[1]) or 0,
        normalizedName = fields[2] or "",
        quest = tonumber(fields[3]) or 0,
        story = fields[4] or "",
        typeKey = fields[5] or "unknown",
        state = fields[6] or "HIDDEN",
        npc_priority = tonumber(fields[7]) or 0,
        map = tonumber(fields[8]) or 0,
        zone = tonumber(fields[9]) or 0,
        area = tonumber(fields[10]) or 0,
        displayOrder = tonumber(fields[11]) or 9999,
        title = fields[12] or "",
        role = fields[13] or "",
    }
end

local function decisionIdentity(candidate)
    return table.concat({
        candidate.entry or 0,
        candidate.quest or 0,
        candidate.story or "",
        candidate.typeKey or "unknown",
        candidate.state or "HIDDEN",
        candidate.role or "",
    }, ":")
end

local function typePriority(candidate)
    local definition = SMQ.TaskTypes:Get(candidate.typeKey)
    return tonumber(candidate.npc_priority) or tonumber(definition.npc_priority) or 0
end

local function candidateLess(left, right)
    local leftState = statePriority[left.state] or 0
    local rightState = statePriority[right.state] or 0
    if leftState ~= rightState then
        return leftState > rightState
    end
    local leftType = typePriority(left)
    local rightType = typePriority(right)
    if leftType ~= rightType then
        return leftType > rightType
    end
    if (left.displayOrder or 9999) ~= (right.displayOrder or 9999) then
        return (left.displayOrder or 9999) < (right.displayOrder or 9999)
    end
    if (left.quest or 0) ~= (right.quest or 0) then
        return (left.quest or 0) < (right.quest or 0)
    end
    return decisionIdentity(left) < decisionIdentity(right)
end

local function committedMarkerCandidates()
    local character = SMQ.StateStore:GetCharacter()
    if character.cacheHiddenReason then
        return {}
    end
    local candidates = {}
    for scopeKey, scope in pairs(character.scopes or {}) do
        if string.sub(scopeKey, 1, 6) == "story:" then
            for _, record in pairs(scope.records or {}) do
                if record.family == "MK" then
                    candidates[#candidates + 1] = markerFromRecord(record)
                end
            end
        end
    end
    return candidates
end

local function committedTaskCandidates()
    local character = SMQ.StateStore:GetCharacter()
    if character.cacheHiddenReason then
        return {}
    end
    local candidates = {}
    for scopeKey in pairs(character.scopes or {}) do
        if string.sub(scopeKey, 1, 6) == "story:" then
            local storyKey = string.sub(scopeKey, 7)
            local summary = SMQ.ProgressProjection:GetTaskSummary({
                source_type = "main_quest_marker",
                source_id = storyKey,
                story_keys = {storyKey},
            }, {state_store = SMQ.StateStore})
            for _, task in ipairs(summary and summary.tasks or {}) do
                if task.title and task.title ~= "" then
                    candidates[#candidates + 1] = {
                        entry = 0,
                        normalizedName = "",
                        quest = tonumber(task.questId) or 0,
                        story = storyKey,
                        typeKey = task.typeKey or "unknown",
                        state = task.protocolState or "HIDDEN",
                        displayOrder =
                            tonumber(task.displayOrder) or 9999,
                        title = task.title,
                    }
                end
            end
        end
    end
    return candidates
end

local function storyScopeIsAuthoritative(storyKey)
    if not storyKey or storyKey == "" then
        return false
    end
    local character = SMQ.StateStore:GetCharacter()
    if character.cacheHiddenReason then
        return false
    end
    return character.scopes and character.scopes["story:" .. storyKey] ~= nil
end

local function localQuestState(candidate)
    local questId = tonumber(candidate.quest)
    if not questId or questId <= 0 then
        return candidate.state
    end
    if IsQuestFlaggedCompleted and IsQuestFlaggedCompleted(questId) then
        return "REWARDED"
    end
    local observedState = observedQuestState(questId)
    if GetNumQuestLogEntries and GetQuestLogTitle then
        for index = 1, (GetNumQuestLogEntries() or 0) do
            local _, _, _, _, isHeader, _, isComplete, _, logQuestId = GetQuestLogTitle(index)
            if not isHeader and tonumber(logQuestId) == questId then
                if isComplete == true or isComplete == 1 or isComplete == "1" then return "COMPLETE" end
                if candidate.state == "COMPLETE" or observedState == "COMPLETE" then return "COMPLETE" end
                return "ACTIVE"
            end
        end
    end
    if observedState then
        return observedState
    end
    if not GetNumQuestLogEntries or not GetQuestLogTitle then
        return candidate.state
    end
    if statePriority[candidate.state] then
        return candidate.state
    end
    return candidate.state
end

local function candidateWithLocalState(candidate)
    local state = localQuestState(candidate)
    if state == candidate.state then
        return candidate
    end
    local copy = {}
    for key, value in pairs(candidate) do
        copy[key] = value
    end
    copy.state = state
    return copy
end

local function candidateVisible(candidate)
    local story = SMQ.GetStory and SMQ.GetStory(candidate.story)
    return not story or not SMQ.Visibility or SMQ.Visibility:StoryVisible(story)
end

local function candidateRoleAllowsState(candidate)
    local role = string.upper(tostring(candidate.role or ""))
    local state = string.upper(tostring(candidate.state or ""))
    if role == "STARTER" then
        return state == "AVAILABLE"
    end
    if role == "ENDER" then
        return state == "ACTIVE" or state == "COMPLETE"
    end
    return true
end

local function descriptor(candidate)
    return {
        entry = candidate.entry,
        normalizedName = candidate.normalizedName,
        quest = candidate.quest,
        story = candidate.story,
        typeKey = candidate.typeKey,
        state = candidate.state,
        priority = typePriority(candidate),
        texture = SMQ.TaskTypes:GetNpcTexture(candidate.typeKey, string.lower(candidate.state or "available")),
        map = candidate.map,
        zone = candidate.zone,
        area = candidate.area,
        title = candidate.title,
        marker = candidate.marker,
        displayOrder = candidate.displayOrder,
        role = candidate.role,
    }
end

function Resolver:ResolveCandidates(candidates)
    local eligible = {}
    local seen = {}
    for _, candidate in ipairs(candidates or {}) do
        candidate = candidateWithLocalState(candidate)
        if statePriority[candidate.state]
            and candidate.typeKey ~= "area"
            and candidate.typeKey ~= "world_event"
            and candidateRoleAllowsState(candidate)
            and candidateVisible(candidate) then
            local identity = decisionIdentity(candidate)
            if not seen[identity] then
                seen[identity] = true
                eligible[#eligible + 1] = candidate
            end
        end
    end
    if #eligible == 0 then
        return nil, "none"
    end
    table.sort(eligible, candidateLess)
    local winner = eligible[1]
    local runnerUp = eligible[2]
    if runnerUp
        and (statePriority[winner.state] or 0) == (statePriority[runnerUp.state] or 0)
        and typePriority(winner) == typePriority(runnerUp)
        and (winner.displayOrder or 9999) == (runnerUp.displayOrder or 9999)
        and decisionIdentity(winner) ~= decisionIdentity(runnerUp) then
        return nil, "ambiguous"
    end
    return descriptor(winner), nil
end

function Resolver:ResolveNpcEntry(entry)
    entry = tonumber(entry)
    if not entry then
        return nil, "none"
    end
    local candidates = {}
    for _, candidate in ipairs(committedMarkerCandidates()) do
        if candidate.entry == entry then
            candidates[#candidates + 1] = candidate
        end
    end
    if #candidates == 0 then
        for _, candidate in ipairs(SMQ.npcEntryIndex and SMQ.npcEntryIndex[entry] or {}) do
            if not storyScopeIsAuthoritative(candidate.story) then
                candidates[#candidates + 1] = candidate
            end
        end
    end
    return self:ResolveCandidates(candidates)
end

local function scopeAllows(candidate, map, zone, area)
    if map and candidate.map and candidate.map > 0 and candidate.map ~= map then
        return false
    end
    if zone and candidate.zone and candidate.zone > 0 and candidate.zone ~= zone then
        return false
    end
    if area and candidate.area and candidate.area > 0 and candidate.area ~= area then
        return false
    end
    return true
end

function Resolver:ResolveName(name, map, zone, area)
    local normalized = SMQ.NormalizeName(name)
    if not normalized then
        return nil, "none"
    end
    local candidates = {}
    for _, candidate in ipairs(committedMarkerCandidates()) do
        if candidate.normalizedName == normalized and scopeAllows(candidate, map, zone, area) then
            candidates[#candidates + 1] = candidate
        end
    end
    if #candidates == 0 then
        for _, candidate in ipairs(SMQ.npcNameIndex and SMQ.npcNameIndex[normalized] or {}) do
            if not storyScopeIsAuthoritative(candidate.story)
                and scopeAllows(candidate, map, zone, area) then
                candidates[#candidates + 1] = candidate
            end
        end
    end
    return self:ResolveCandidates(candidates)
end

function Resolver:ResolveUnit(unit)
    local entry = SMQ.UnitEntry(unit)
    if entry then
        local resolved, reason = self:ResolveNpcEntry(entry)
        if resolved or reason == "ambiguous" then
            return resolved, reason
        end
    end
    local name = UnitName and UnitName(unit)
    local currentMapFile = GetMapInfo and GetMapInfo()
    if currentMapFile then
        return self:ResolveName(name)
    end
    return self:ResolveName(name)
end

local function copyWithState(candidate, state)
    local copy = {}
    for key, value in pairs(candidate) do
        copy[key] = value
    end
    copy.state = state
    return copy
end

function Resolver:ResolveDialog(entry, title, state)
    entry = tonumber(entry)
    local normalizedState = string.upper(tostring(state or "AVAILABLE"))
    local normalizeTitle = SMQ.NormalizeQuestTitle or SMQ.NormalizeName
    local normalizedTitle = normalizeTitle and normalizeTitle(title) or title
    local titleCandidates = SMQ.FindQuestCandidatesByTitle and SMQ.FindQuestCandidatesByTitle(title) or {}
    local questIds = {}
    for _, candidate in ipairs(titleCandidates) do
        if not entry or not candidate.entry or candidate.entry == 0 or candidate.entry == entry then
            questIds[tonumber(candidate.quest) or 0] = true
        end
    end

    local candidates = {}
    for _, candidate in ipairs(committedMarkerCandidates()) do
        local candidateTitle = normalizeTitle and normalizeTitle(candidate.title) or candidate.title
        if (not entry or candidate.entry == entry)
            and (questIds[candidate.quest]
                or (normalizedTitle and candidateTitle == normalizedTitle)) then
            candidates[#candidates + 1] = copyWithState(candidate, normalizedState)
        end
    end
    if #candidates == 0 then
        for _, candidate in ipairs(committedTaskCandidates()) do
            local candidateTitle = normalizeTitle and normalizeTitle(candidate.title) or candidate.title
            if questIds[candidate.quest]
                or (normalizedTitle and candidateTitle == normalizedTitle) then
                candidates[#candidates + 1] = copyWithState(candidate, normalizedState)
            end
        end
    end
    if entry then
        if #candidates == 0 then
            for _, candidate in ipairs(SMQ.npcEntryIndex and SMQ.npcEntryIndex[entry] or {}) do
                if questIds[candidate.quest] and not storyScopeIsAuthoritative(candidate.story) then
                    candidates[#candidates + 1] = copyWithState(candidate, normalizedState)
                end
            end
        end
    elseif #candidates == 0 then
        for _, candidate in ipairs(titleCandidates) do
            candidate.typeKey = candidate.typeKey or (candidate.marker == 4 and "challenge" or "chapter")
            candidates[#candidates + 1] = copyWithState(candidate, normalizedState)
        end
    end
    return self:ResolveCandidates(candidates)
end
