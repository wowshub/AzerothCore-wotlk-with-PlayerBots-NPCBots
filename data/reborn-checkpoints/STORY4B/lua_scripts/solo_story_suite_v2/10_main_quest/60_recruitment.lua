-- SMQ2 NPCBot recruitment gate. Native NPCBot code remains authoritative for hiring.

local SMQ = rawget(_G, "SoloStoryServer")
if not SMQ then
    error("SoloStoryServer entry must load before 60_recruitment.lua")
end

local BOTGIVER_SENDER_BASE = 6000
local BOTGIVER_HIRE_ENTRY_SENDER = 6003
local GOSSIP_ACTION_BASE = 1000
local GOSSIP_EVENT_ON_SELECT = 2
local OWNERSHIP_CHECK_DELAY_MS = 500
local QUEST_STATUS_INCOMPLETE = 3
local QUEST_STATUS_REWARDED = 6

local BOT_GIVER_ENTRIES = {
    [70000] = true,
}

local gatePrompts = {
    ["smq.recruitment.prerequisite"] = {
        default = "Complete the required story before recruiting this companion.",
        [4] = "请先完成所需故事线，再招募这名伙伴。",
        [5] = "請先完成所需故事線，再招募這名夥伴。",
    },
}

SMQ.Runtime.recruitmentGossipEntries = SMQ.Runtime.recruitmentGossipEntries or {}
SMQ.Runtime.pendingRecruitmentChecks = SMQ.Runtime.pendingRecruitmentChecks or {}

local function localizedPrompt(player, key)
    local prompt = gatePrompts[key] or gatePrompts["smq.recruitment.prerequisite"]
    local locale = player:GetDbLocaleIndex()
    return prompt[locale] or prompt.default
end

local function prerequisiteMet(player, recruitment)
    local questId = tonumber(recruitment.prerequisiteQuestId) or 0
    return questId == 0
        or player:GetQuestRewardStatus(questId)
        or player:GetQuestStatus(questId) == QUEST_STATUS_REWARDED
end

local function ownerForBot(botEntry)
    local result = CharDBQuery(string.format(
        "SELECT owner FROM characters_npcbot WHERE entry = %d",
        tonumber(botEntry) or 0
    ))
    return result and tonumber(result:GetString(0)) or nil
end

local function completeRecruitmentIfOwned(player, recruitment, reason)
    if not player or not recruitment or ownerForBot(recruitment.botEntry) ~= player:GetGUIDLow() then
        return false, "owner_mismatch"
    end
    local questId = tonumber(recruitment.completionQuestId) or 0
    local status = player:GetQuestStatus(questId)
    if status == QUEST_STATUS_REWARDED then
        return true, "already_rewarded"
    end
    if status ~= QUEST_STATUS_INCOMPLETE then
        return false, "quest_not_incomplete"
    end
    player:CompleteQuest(questId)
    if player:GetQuestStatus(questId) == QUEST_STATUS_INCOMPLETE then
        return false, "complete_not_committed"
    end
    if SMQ.RouteQuestChange then
        SMQ.RouteQuestChange(player, questId, reason or "recruitment_owner")
    end
    return true, "completed"
end

local function scheduleOwnershipCheck(player, recruitment)
    local key = tostring(player:GetGUIDLow()) .. ":" .. tostring(recruitment.botEntry)
    if SMQ.Runtime.pendingRecruitmentChecks[key] then
        return false
    end
    SMQ.Runtime.pendingRecruitmentChecks[key] = true
    player:RegisterEvent(function(eventId, delay, repeats, delayedPlayer)
        SMQ.Runtime.pendingRecruitmentChecks[key] = nil
        if delayedPlayer then
            completeRecruitmentIfOwned(delayedPlayer, recruitment, "recruitment_hire")
        end
    end, OWNERSHIP_CHECK_DELAY_MS, 1)
    return true
end

local function onRecruitmentGossipSelect(event, player, creature, sender, action)
    if sender ~= BOTGIVER_HIRE_ENTRY_SENDER or action <= GOSSIP_ACTION_BASE then
        return false
    end
    local botEntry = action - GOSSIP_ACTION_BASE
    local recruitment = SMQ.Catalog and SMQ.Catalog.recruitmentByBot[botEntry]
    if not recruitment then
        return false
    end
    if not prerequisiteMet(player, recruitment) then
        player:SendBroadcastMessage(localizedPrompt(player, recruitment.gatePromptKey))
        return true
    end
    scheduleOwnershipCheck(player, recruitment)
    return false
end

function SMQ.RegisterRecruitmentGossipHooks()
    local entries = {}
    for entry in pairs(BOT_GIVER_ENTRIES) do
        entries[entry] = true
    end
    for botEntry in pairs(SMQ.Catalog and SMQ.Catalog.recruitmentByBot or {}) do
        entries[botEntry] = true
    end
    for entry in pairs(entries) do
        if not SMQ.Runtime.recruitmentGossipEntries[entry] then
            RegisterCreatureGossipEvent(entry, GOSSIP_EVENT_ON_SELECT, onRecruitmentGossipSelect)
            SMQ.Runtime.recruitmentGossipEntries[entry] = true
        end
    end
end

function SMQ.ReconcileRecruitmentTasks(player, reason)
    local tasks = {}
    for _, recruitment in pairs(SMQ.Catalog and SMQ.Catalog.recruitmentTasks or {}) do
        tasks[#tasks + 1] = recruitment
    end
    table.sort(tasks, function(left, right)
        return left.botEntry < right.botEntry
    end)
    for _, recruitment in ipairs(tasks) do
        completeRecruitmentIfOwned(player, recruitment, reason or "recruitment_login")
    end
end

SMQ.RegisterAdapter("recruitment", {
    OnLogin = function(player)
        SMQ.ReconcileRecruitmentTasks(player, "recruitment_login")
    end,
})

SMQ.Modules.recruitment = {
    loaded = true,
    botgiverSenderBase = BOTGIVER_SENDER_BASE,
    hireEntrySender = BOTGIVER_HIRE_ENTRY_SENDER,
    actionBase = GOSSIP_ACTION_BASE,
}
