local Core = _G.SoloStoryCore

local Store = {
    key = nil,
    character = nil,
    scopeIndexes = nil,
    scopeIndexStats = nil,
}
Core.StateStore = Store

local EMPTY_FAMILY_RECORDS = {}

local function database()
    if type(_G.SoloStoryCoreDB) ~= "table" then
        _G.SoloStoryCoreDB = {}
    end
    local db = _G.SoloStoryCoreDB
    if type(db.characters) ~= "table" then
        db.characters = {}
    end
    return db
end

local function characterKey()
    local realm = GetRealmName and GetRealmName() or "unknown-realm"
    local name = UnitName and UnitName("player") or "unknown-player"
    return tostring(realm) .. ":" .. tostring(name)
end

local function currentFaction()
    return UnitFactionGroup and UnitFactionGroup("player") or "UNKNOWN"
end

local function copyMap(source)
    local result = {}
    for key, value in pairs(source or {}) do
        result[key] = value
    end
    return result
end

local function localCatalogIdentity()
    return Core.StoryRepository:GetCatalogIdentity() or {}
end

function Store:Initialize()
    local db = database()
    local key = characterKey()
    local character = db.characters[key]
    if type(character) ~= "table" then
        character = {}
        db.characters[key] = character
    end
    character.cache_schema = Core.cacheSchema
    character.scopes = type(character.scopes) == "table" and character.scopes or {}
    character.catalog_revision = tonumber(
        character.catalog_revision or character.catalogVersion
    ) or 0
    character.catalog_checksum = tostring(
        character.catalog_checksum or character.catalogChecksum or ""
    )
    character.protocol_version = tonumber(
        character.protocol_version or character.protocolVersion
    ) or 0
    self.key = key
    self.character = character
    self.scopeIndexes = setmetatable({}, {__mode = "k"})
    self.scopeIndexStats = {
        builds = 0,
        hits = 0,
    }
    self:RefreshCacheVisibility(character)
    return character
end

function Store:GetCharacter()
    return self.character or self:Initialize()
end

function Store:RefreshCacheVisibility(selectedCharacter)
    local character = selectedCharacter or self:GetCharacter()
    local faction = currentFaction()
    local identity = localCatalogIdentity()
    if character.faction and character.faction ~= faction then
        character.cache_hidden_reason = "faction_mismatch"
    elseif character.catalog_revision > 0
        and tonumber(identity.catalog_revision) > 0
        and character.catalog_revision ~= tonumber(identity.catalog_revision) then
        character.cache_hidden_reason = "catalog_revision_mismatch"
    elseif character.catalog_checksum ~= ""
        and tostring(identity.catalog_checksum or "") ~= ""
        and character.catalog_checksum ~= tostring(identity.catalog_checksum) then
        character.cache_hidden_reason = "catalog_checksum_mismatch"
    elseif not Core.StoryRepository:IsReady() then
        character.cache_hidden_reason = "local_catalog_unavailable"
    else
        character.cache_hidden_reason = nil
    end
    character.faction = faction
    -- Compatibility readers can inspect the legacy spelling while products
    -- migrate, but Core itself only writes the snake_case field.
    character.cacheHiddenReason = character.cache_hidden_reason
    return character.cache_hidden_reason == nil
end

local function defaultRecordIdentity(record)
    local fields = record.fields or {}
    return table.concat({
        tostring(record.family or ""),
        tostring(fields[1] or ""),
    }, "|")
end

local function descriptorFor(family)
    if Core.Protocol and Core.Protocol.GetRecordFamily then
        return Core.Protocol:GetRecordFamily(family)
    end
    return nil
end

local function recordIdentity(record)
    local descriptor = descriptorFor(record.family)
    if descriptor and type(descriptor.identity) == "function" then
        local ok, identity = pcall(descriptor.identity, record)
        if not ok or type(identity) ~= "string" or identity == "" then
            return nil, ok and "invalid_record_identity" or tostring(identity)
        end
        return identity
    end
    return defaultRecordIdentity(record)
end

local function incomingCatalog(records)
    for _, record in ipairs(records or {}) do
        if record.family == "HI" then
            return tonumber(record.fields and record.fields[2]) or 0,
                tostring(record.fields and record.fields[3] or "")
        end
    end
    return nil, nil
end

function Store:CommitBatch(scopeKey, mode, revision, records, session, batch)
    if type(scopeKey) ~= "string" or scopeKey == ""
        or (mode ~= "REPLACE" and mode ~= "DELTA") then
        return false, "invalid_scope_commit"
    end
    local character = self:GetCharacter()
    local nextCharacter = Core.ShallowCopy(character)
    nextCharacter.scopes = copyMap(character.scopes)

    local incomingRevision, incomingChecksum = incomingCatalog(records)
    if incomingRevision then
        local revisionChanged = incomingRevision > 0
            and incomingRevision ~= tonumber(character.catalog_revision or 0)
        local checksumChanged = incomingChecksum ~= ""
            and incomingChecksum ~= tostring(character.catalog_checksum or "")
        if revisionChanged or checksumChanged then
            nextCharacter.scopes = {}
        end
        nextCharacter.catalog_revision = incomingRevision
        nextCharacter.catalog_checksum = incomingChecksum
    end

    local previous = nextCharacter.scopes[scopeKey]
    local scope = {
        revision = tonumber(revision) or 0,
        session = tonumber(session) or 0,
        batch = tonumber(batch) or 0,
        records = {},
        committed_at = time and time() or 0,
    }
    if mode == "DELTA" and previous and type(previous.records) == "table" then
        scope.records = copyMap(previous.records)
    end

    local prepared = {}
    for _, record in ipairs(records or {}) do
        local descriptor = descriptorFor(record.family)
        if not descriptor or descriptor.direct == true then
            return false, "unregistered_record_family"
        end
        local identity, identityError = recordIdentity(record)
        if not identity then
            return false, identityError
        end
        scope.records[identity] = record
        prepared[#prepared + 1] = {
            descriptor = descriptor,
            record = record,
        }
        if record.family == "HI" then
            nextCharacter.protocol_version =
                tonumber(record.fields[1]) or nextCharacter.protocol_version
        end
    end

    local transaction = {
        character = nextCharacter,
        scope = scope,
        scope_key = scopeKey,
        mode = mode,
        revision = tonumber(revision) or 0,
    }
    for _, item in ipairs(prepared) do
        local reducer = item.descriptor.reduce
        if type(reducer) == "function" then
            local ok, accepted, message = pcall(
                reducer, transaction, item.record
            )
            if not ok then
                return false, "record_reducer_error:" .. tostring(accepted)
            end
            if accepted == false then
                return false, tostring(message or "record_reducer_rejected")
            end
        end
    end

    nextCharacter.scopes[scopeKey] = scope
    nextCharacter.last_batch_error = nil
    nextCharacter.last_valid_batch_at =
        date and date("%Y-%m-%d %H:%M:%S") or tostring(time and time() or 0)
    self:RefreshCacheVisibility(nextCharacter)

    local db = database()
    db.characters[self.key] = nextCharacter
    self.character = nextCharacter

    Core.EventBus:Publish(
        "state:" .. scopeKey, scopeKey, scope, mode, tonumber(revision) or 0
    )
    Core.EventBus:Publish(
        "state:*", scopeKey, scope, mode, tonumber(revision) or 0
    )
    return true
end

local function staleStoryReason(scopeKey, scope)
    local storyKey = tostring(scopeKey or ""):match("^story:(.+)$")
    if not storyKey or not scope or type(scope.records) ~= "table" then
        return nil
    end
    local story = Core.StoryRepository:GetStory(storyKey)
    if not story then
        return "unknown_story"
    end
    local expectedVersion = tostring(story.content_version or "")
    if expectedVersion == "" then
        return nil
    end
    for _, record in pairs(scope.records) do
        if record.family == "YD" then
            local actualVersion = tostring(
                record.fields and record.fields[5] or ""
            )
            if actualVersion ~= "" and actualVersion ~= expectedVersion then
                return "story_content_version_mismatch"
            end
            return nil
        end
    end
    return nil
end

function Store:GetScope(scopeKey)
    local character = self:GetCharacter()
    if character.cache_hidden_reason then
        return nil
    end
    local scope = character.scopes[scopeKey]
    local staleReason = staleStoryReason(scopeKey, scope)
    if staleReason then
        character.scopes[scopeKey] = nil
        Core.Diagnostics:Record("warning", "stale_scope_evicted", {
            scope = scopeKey,
            reason = staleReason,
        })
        Core.EventBus:Publish(
            "state:freshness", scopeKey, "stale", staleReason
        )
        return nil
    end
    return scope
end

local function familyRecordSort(left, right)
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
end

function Store:GetScopeIndex(scopeOrKey)
    local scope = scopeOrKey
    if type(scopeOrKey) == "string" then
        scope = self:GetScope(scopeOrKey)
    end
    if type(scope) ~= "table" then
        return nil
    end

    if type(self.scopeIndexes) ~= "table" then
        self.scopeIndexes = setmetatable({}, {__mode = "k"})
    end
    if type(self.scopeIndexStats) ~= "table" then
        self.scopeIndexStats = {builds = 0, hits = 0}
    end

    local cached = self.scopeIndexes[scope]
    if cached then
        self.scopeIndexStats.hits = self.scopeIndexStats.hits + 1
        return cached
    end

    local families = {}
    for _, record in pairs(scope.records or {}) do
        local family = tostring(record.family or "")
        local rows = families[family]
        if not rows then
            rows = {}
            families[family] = rows
        end
        rows[#rows + 1] = record
    end
    for _, rows in pairs(families) do
        table.sort(rows, familyRecordSort)
    end

    local index = {
        families = families,
        revision = tonumber(scope.revision) or 0,
        session = tonumber(scope.session) or 0,
        batch = tonumber(scope.batch) or 0,
    }
    self.scopeIndexes[scope] = index
    self.scopeIndexStats.builds = self.scopeIndexStats.builds + 1
    return index
end

function Store:GetFamilyRecords(scopeOrKey, family)
    local index = self:GetScopeIndex(scopeOrKey)
    if not index then
        return EMPTY_FAMILY_RECORDS
    end
    return index.families[tostring(family or "")]
        or EMPTY_FAMILY_RECORDS
end

function Store:GetScopeIndexDiagnostics()
    local stats = self.scopeIndexStats or {}
    return {
        builds = tonumber(stats.builds) or 0,
        hits = tonumber(stats.hits) or 0,
    }
end

function Store:GetFreshness(scopeKey)
    local character = self:GetCharacter()
    if character.cache_hidden_reason then
        return {
            state = "hidden",
            reason = character.cache_hidden_reason,
        }
    end
    local scope = character.scopes[scopeKey]
    if not scope then
        return {state = "missing", reason = "scope_missing"}
    end
    local staleReason = staleStoryReason(scopeKey, scope)
    if staleReason then
        return {state = "stale", reason = staleReason}
    end
    return {
        state = "fresh",
        revision = tonumber(scope.revision) or 0,
        session = tonumber(scope.session) or 0,
        batch = tonumber(scope.batch) or 0,
        committed_at = tonumber(scope.committed_at) or 0,
    }
end

function Store:Subscribe(scopeKey, callback, owner)
    if type(scopeKey) ~= "string" or scopeKey == "" then
        return nil, "invalid_scope"
    end
    return Core.EventBus:Subscribe(
        "state:" .. scopeKey, callback, owner or "state_consumer"
    )
end

function Store:SetBatchError(message)
    local character = self:GetCharacter()
    character.last_batch_error = tostring(message or "unknown")
    character.lastBatchError = character.last_batch_error
    Core.Diagnostics:Record("error", "batch_rejected", {
        message = character.last_batch_error,
    })
end

function Store:GetDiagnostics()
    local result = {
        scopes = 0,
        records = 0,
        families = {},
        hidden_reason = self:GetCharacter().cache_hidden_reason,
    }
    for _, scope in pairs(self:GetCharacter().scopes or {}) do
        result.scopes = result.scopes + 1
        for _, record in pairs(scope.records or {}) do
            result.records = result.records + 1
            local family = tostring(record.family or "")
            result.families[family] = (result.families[family] or 0) + 1
        end
    end
    return result
end
