local SMQ = _G.SoloMainQuest
local TaskTypes = {
    byKey = {},
    serverOverrides = {},
}
SMQ.TaskTypes = TaskTypes

local fallbackTypeKeys = {
    "chapter",
    "route",
    "area",
    "challenge",
    "epic",
    "recruitment",
    "world_event",
}

local TEXTURE_ROOT = "Interface\\AddOns\\SoloMainQuest\\Textures\\"
local function texture(fileName)
    return TEXTURE_ROOT .. fileName
end

local iconTextures = {
    CampaignAvailable = texture("AvailableCampaignQuest"),
    CampaignActive = texture("IncompleteCampaignQuest"),
    CampaignComplete = texture("CompleteCampaignQuest"),
    CampaignMap = texture("MapCampaignQuest"),
    QuestlineAvailable = texture("AvailableQuestlineQuest"),
    QuestlineActive = texture("IncompleteQuestlineQuest"),
    QuestlineComplete = texture("CompleteQuestlineQuest"),
    QuestlineMap = texture("MapQuestlineQuest"),
    BonusObjectiveAvailable = texture("AvailableBonusObjectiveQuest"),
    BonusObjectiveActive = texture("IncompleteBonusObjectiveQuest"),
    BonusObjectiveComplete = texture("CompleteBonusObjectiveQuest"),
    BonusObjectiveMap = texture("MapBonusObjectiveQuest"),
    ImportantAvailable = texture("AvailableChallengeQuest"),
    ImportantActive = texture("IncompleteChallengeQuest"),
    ImportantComplete = texture("CompleteChallengeQuest"),
    ImportantMap = texture("MapChallengeQuest"),
    LegendaryAvailable = texture("AvailableEpicQuest"),
    LegendaryActive = texture("IncompleteEpicQuest"),
    LegendaryComplete = texture("CompleteEpicQuest"),
    LegendaryMap = texture("MapEpicQuest"),
    FollowerAvailable = texture("AvailableFollowerQuest"),
    FollowerActive = texture("IncompleteFollowerQuest"),
    FollowerComplete = texture("CompleteFollowerQuest"),
    FollowerMap = texture("MapFollowerQuest"),
    WorldQuestAvailable = texture("AvailableWorldQuestQuest"),
    WorldQuestActive = texture("IncompleteWorldQuestQuest"),
    WorldQuestComplete = texture("CompleteWorldQuestQuest"),
    WorldQuestMap = texture("MapWorldQuestQuest"),
}

local npcTextureTypes = {
    chapter = true,
    route = true,
    challenge = true,
    epic = true,
    recruitment = true,
}

local unknown = {
    type_key = "unknown",
    display_order = 9999,
    behavior_flags = 0,
    npc_priority = 0,
    enabled = true,
    adapter_key = "unknown",
    icons = {
        available = "CampaignAvailable",
        active = "CampaignActive",
        complete = "CampaignComplete",
        map = "CampaignMap",
    },
}

local function copyType(source)
    return {
        type_key = source.type_key,
        display_order = tonumber(source.display_order) or 9999,
        behavior_flags = tonumber(source.behavior_flags) or 0,
        npc_priority = tonumber(source.npc_priority) or 0,
        enabled = source.enabled ~= false,
        adapter_key = source.adapter_key or "unknown",
        icons = {
            available = source.icons and source.icons.available or "CampaignAvailable",
            active = source.icons and source.icons.active or "CampaignActive",
            complete = source.icons and source.icons.complete or "CampaignComplete",
            map = source.icons and source.icons.map or "CampaignMap",
        },
    }
end

function TaskTypes:Initialize()
    self.byKey = {}
    local registry = SMQ.generatedCatalog
        and SMQ.generatedCatalog.task_type_registry
    for _, definition in ipairs(registry and registry.task_types or {}) do
        self.byKey[definition.type_key] = copyType(definition)
    end
    for _, key in ipairs(fallbackTypeKeys) do
        if not self.byKey[key] then
            local fallback = copyType(unknown)
            fallback.type_key = key
            self.byKey[key] = fallback
        end
    end
    for key, fields in pairs(self.serverOverrides) do
        self:ApplyServerType(fields)
    end
end

function TaskTypes:ApplyServerType(fields)
    if not fields or not fields[1] then
        return false
    end
    self.serverOverrides[fields[1]] = fields
    local definition = self.byKey[fields[1]] or copyType(unknown)
    definition.type_key = fields[1]
    definition.behavior_flags = tonumber(fields[2]) or definition.behavior_flags
    definition.npc_priority = tonumber(fields[3]) or definition.npc_priority
    definition.icons.available = fields[4] or definition.icons.available
    definition.icons.active = fields[5] or definition.icons.active
    definition.icons.complete = fields[6] or definition.icons.complete
    definition.icons.map = fields[7] or definition.icons.map
    definition.enabled = (tonumber(fields[8]) or 1) ~= 0
    self.byKey[definition.type_key] = definition
    return true
end

function TaskTypes:Get(typeKey)
    return self.byKey[typeKey] or unknown
end

function TaskTypes:GetTexture(typeKey, state)
    local definition = self:Get(typeKey)
    local iconKey = definition.icons[state] or definition.icons.available
    return iconTextures[iconKey] or iconTextures.CampaignAvailable or SMQ.textures.available
end

function TaskTypes:GetNpcTexture(typeKey, state)
    if not npcTextureTypes[typeKey] then
        return nil
    end
    return self:GetTexture(typeKey, state)
end
