-- RebornLFDAll (RebornWOW LFDALL1A)
-- Adds "all dungeons (any level)" to the stock Dungeon Finder's type drop-down, right under
-- "specific dungeons". The stock "specific dungeons" entry keeps its level filtering.
--   * 1.x-3.x: the real finder entries, never hidden by level; checking and queueing are stock.
--     Dungeons the server locks (level too low, item level, season) stay visible with the lock.
--   * 4.x-12.x, Ascension CoA, Turtle WoW: names from RebornDungeonBook's list, shown locked
--     because the finder has no entry for them yet. They are never sent to the server.

local ALL = "rebornall"
-- Chinese by default (this client reports enUS although it shows Chinese); a button switches 中文/EN.
local TEXTS = {
    zh = {
        option = "全部地下城（不限等级）", clear = "全不选", switch = "EN",
        unport = "未移植", pending = "待加入口",
        tipNo = "这个副本还没有移植，暂时不能排队。",
        tipWait = "地图已移植，查找器入口还没加。可先用副本大全传送。",
    },
    en = {
        option = "All dungeons (any level)", clear = "Clear", switch = "中文",
        unport = "not ported", pending = "no entry",
        tipNo = "This dungeon is not ported yet.",
        tipWait = "Map is ported; the finder entry is not added yet.",
    },
}
-- English titles for the stock finder's own groups, by expansion * 10 + difficulty
local STOCK_EN = {
    [0] = "1.x Classic", [10] = "2.x Burning Crusade", [11] = "2.x Burning Crusade (Heroic)",
    [20] = "3.x Wrath", [21] = "3.x Wrath (Heroic)", [99] = "World Events",
}
-- entries this server added to the finder (LFDALL1B); their compendium rows are not repeated as grey ones
local REAL = {
    [300] = { key = "m936", en = "Vaults of the Inquisition" },
    [301] = { key = "m937", en = "Road to De Other Side" },
    [302] = { key = "m802", en = "Crescent Grove" },
    [303] = { key = "m12859", en = "The Blinding Vale" },
}
-- their finder groups are shown inside the matching compendium section, not as extra sections on top
local GROUPS = { [-12] = true, [-13] = true, [-14] = true }
local SECTION_GROUP = { coa = -12, tw = -13, c12 = -14 }
local COUNT = { zh = "%s（可排 %d / 共 %d）", en = "%s (%d of %d ready)" }
local function Lang()
    return (RebornLFDAllDB and RebornLFDAllDB.lang == "en") and "en" or "zh"
end
local TEXT = setmetatable({}, { __index = function(_, key) return TEXTS[Lang()][key] end })

local allMode = false
local trimmed = false
local sections            -- fake sections built from the compendium
local fake = {}           -- id -> { header = bool, status = n, en = "..." }
local collapsed = {}      -- fake header id -> true/false
local realNames = {}      -- real header id -> stock name
local clearButton, langButton

local function Say(msg)
    DEFAULT_CHAT_FRAME:AddMessage("|cffff3333RebornLFDAll: " .. tostring(msg) .. "|r")
end

local function BuildSections()
    sections = {}
    local data = RebornDungeonBookData
    if not data or not data.list or not data.categories then return end
    local nextID, nextHeader = 900000, 900
    local queueable = {}
    for id, r in pairs(REAL) do
        if GetLFGDungeonInfo(id) then queueable[r.key], queueable[r.en] = true, true end
    end
    for _, cat in ipairs(data.categories) do
        local key = cat[1]
        if key ~= "c1" and key ~= "c2" and key ~= "c3" then
            local rows = {}
            for _, d in ipairs(data.list) do
                if d[1] == key and d[5] == "d5" and d[8] ~= 1 and not queueable[d[2]] and not queueable[d[4]] then
                    rows[#rows + 1] = d
                end
            end
            if #rows > 0 or SECTION_GROUP[key] then
                nextHeader = nextHeader + 1
                local section = { header = -nextHeader, group = SECTION_GROUP[key],
                    zh = cat[2], en = cat[3] or cat[2], children = {} }
                fake[section.header] = { header = true }
                collapsed[section.header] = true
                for _, d in ipairs(rows) do
                    nextID = nextID + 1
                    fake[nextID] = { status = d[8], zh = d[3], en = d[4], level = d[7] or 0 }
                    section.children[#section.children + 1] = { id = nextID, zh = d[3], en = d[4], level = d[7] or 0 }
                end
                sections[#sections + 1] = section
            end
        end
    end
end

-- Lua-side records for the fake rows, in the shape GetLFDChoiceInfo uses.
local function Describe(id, name, level, group)
    local V = LFG_RETURN_VALUES
    local t = {}
    t[V.name], t[V.typeID], t[V.groupID] = name, 1, group
    t[V.minLevel], t[V.maxLevel], t[V.recLevel] = level, level, level > 0 and level or 1
    t[V.minRecLevel], t[V.maxRecLevel] = level, level
    t[V.expansionLevel], t[V.texture], t[V.difficulty], t[V.maxPlayers] = 0, "", 0, 5
    LFGDungeonInfo[id] = t
end

local function StripFake(list)
    if not list then return end
    for i = #list, 1, -1 do
        if fake[list[i]] then table.remove(list, i) end
    end
end

local function RestoreNames()
    if not LFGDungeonInfo then return end
    for id, name in pairs(realNames) do
        if LFGDungeonInfo[id] then LFGDungeonInfo[id][LFG_RETURN_VALUES.name] = name end
    end
end

-- expansion of a real header, from any dungeon filed under it
local function HeaderRank(headerID)
    local V = LFG_RETURN_VALUES
    for _, list in ipairs({ LFDDungeonList, LFDHiddenByCollapseList }) do
        for _, id in ipairs(list) do
            if id > 0 and not fake[id] then
                local info = LFGDungeonInfo[id]
                if info and info[V.groupID] == headerID then
                    if headerID == -11 then return 99, nil end        -- world events: last, name unchanged
                    local e = info[V.expansionLevel]
                    return e * 10 + (info[V.difficulty] or 0), (e + 1) .. ".x "
                end
            end
        end
    end
    return 98, nil
end

local function Arrange()
    if not LFGDungeonInfo or not LFDDungeonList or not LFGLockList or not LFGCollapseList then return end
    if not sections then BuildSections() end
    StripFake(LFDDungeonList)
    StripFake(LFDHiddenByCollapseList)
    -- real entries: header blocks in version order
    local blocks, current = {}, nil
    for _, id in ipairs(LFDDungeonList) do
        if id < 0 then
            current = { header = id, ids = { id }, order = #blocks }
            blocks[#blocks + 1] = current
        elseif current then
            current.ids[#current.ids + 1] = id
        else
            blocks[#blocks + 1] = { header = 0, ids = { id }, order = #blocks }
        end
    end
    for _, b in ipairs(blocks) do
        local rank, prefix = 98, nil
        if b.header < 0 and not GROUPS[b.header] then rank, prefix = HeaderRank(b.header) end
        b.rank = rank
        if (prefix or rank == 99) and LFGDungeonInfo[b.header] then
            realNames[b.header] = realNames[b.header] or LFGDungeonInfo[b.header][LFG_RETURN_VALUES.name]
            local title = Lang() == "en" and STOCK_EN[rank] or ((prefix or "") .. realNames[b.header])
            LFGDungeonInfo[b.header][LFG_RETURN_VALUES.name] = title
        end
    end
    for id, r in pairs(REAL) do
        if LFGDungeonInfo[id] then
            realNames[id] = realNames[id] or LFGDungeonInfo[id][LFG_RETURN_VALUES.name]
            LFGDungeonInfo[id][LFG_RETURN_VALUES.name] = Lang() == "en" and r.en or realNames[id]
        end
    end
    table.sort(blocks, function(a, b)
        if a.rank ~= b.rank then return a.rank < b.rank end
        return a.order < b.order
    end)
    local out, events, ported = {}, {}, {}
    for _, b in ipairs(blocks) do
        if GROUPS[b.header] then
            ported[b.header] = b
        else
            local into = (b.rank >= 98) and events or out
            for _, id in ipairs(b.ids) do into[#into + 1] = id end
        end
    end
    local V = LFG_RETURN_VALUES
    for _, s in ipairs(sections) do
        local real = s.group and ported[s.group]
        local header, closed
        if real then
            -- one section: the finder's own header (so its check box and +/- stay stock) carries the grey rows too
            ported[s.group] = nil
            header, closed = s.group, LFGCollapseList[s.group]
            local ready = 0
            for id in pairs(REAL) do
                if LFGDungeonInfo[id] and LFGDungeonInfo[id][V.groupID] == s.group then ready = ready + 1 end
            end
            realNames[header] = realNames[header] or LFGDungeonInfo[header][V.name]
            LFGDungeonInfo[header][V.name] = string.format(COUNT[Lang()], s[Lang()], ready, ready + #s.children)
            for _, id in ipairs(real.ids) do out[#out + 1] = id end
        elseif #s.children > 0 then
            header, closed = s.header, collapsed[s.header]
            Describe(header, s[Lang()] .. " (" .. #s.children .. ")", 0, 0)
            LFGLockList[header], LFGEnabledList[header] = true, false
            LFGCollapseList[header] = closed
            out[#out + 1] = header
        end
        if header then
            for _, c in ipairs(s.children) do
                Describe(c.id, c[Lang()], c.level, header)
                LFGLockList[c.id], LFGEnabledList[c.id] = true, false
                LFGCollapseList[c.id] = closed
                if closed then
                    LFDHiddenByCollapseList[#LFDHiddenByCollapseList + 1] = c.id
                else
                    out[#out + 1] = c.id
                end
            end
        end
    end
    -- without the compendium (or a matching section) the finder's own group simply follows
    for _, h in ipairs({ -14, -12, -13 }) do
        if ported[h] then
            for _, id in ipairs(ported[h].ids) do out[#out + 1] = id end
        end
    end
    for _, id in ipairs(events) do out[#out + 1] = id end
    for i = #LFDDungeonList, 1, -1 do LFDDungeonList[i] = nil end
    for i, id in ipairs(out) do LFDDungeonList[i] = id end
end

-- the first time in this session: dungeons that the level-filtered list never showed start unchecked,
-- so that "find group" does not queue dozens of old dungeons by accident
local function TrimOnce(previousFilter)
    if trimmed or not LFGEnabledList or not LFDDungeonList then return end
    local mode = GetLFGMode()
    if mode == "queued" or mode == "listed" or mode == "rolecheck" or mode == "proposal" then return end
    trimmed = true
    for _, list in ipairs({ LFDDungeonList, LFDHiddenByCollapseList }) do
        for _, id in ipairs(list) do
            if id > 0 and not fake[id] and not previousFilter(id) then LFDList_SetDungeonEnabled(id, false) end
        end
    end
    LFGListUpdateHeaderEnabledAndLockedStates(LFDDungeonList, LFGEnabledList, LFGLockList, LFDHiddenByCollapseList)
end

local function ClearChecks()
    if not LFDDungeonList then return end
    for _, list in ipairs({ LFDDungeonList, LFDHiddenByCollapseList }) do
        for _, id in ipairs(list) do
            if id > 0 and not fake[id] then LFDList_SetDungeonEnabled(id, false) end
        end
    end
    LFGListUpdateHeaderEnabledAndLockedStates(LFDDungeonList, LFGEnabledList, LFGLockList, LFDHiddenByCollapseList)
    LFDQueueFrameSpecificList_Update()
end

local function Label()
    if langButton then
        if allMode and LFDQueueFrameSpecific:IsShown() then
            langButton:SetText(TEXT.switch)
            langButton:Show()
        else
            langButton:Hide()
        end
    end
    if clearButton then clearButton:SetText(TEXT.clear) end
    if allMode then
        UIDropDownMenu_SetSelectedValue(LFDQueueFrameTypeDropDown, ALL)
        UIDropDownMenu_SetText(LFDQueueFrameTypeDropDown, TEXT.option)
    end
    if clearButton then
        if allMode and LFDQueueFrameSpecific:IsShown() then
            clearButton:Show()
            local mode = GetLFGMode()
            if mode == "queued" or mode == "listed" or mode == "rolecheck" or mode == "proposal" then
                clearButton:Disable()
            else
                clearButton:Enable()
            end
        else
            clearButton:Hide()
        end
    end
end

local function Install()
    assert(type(LFDQueueFrame_Update) == "function" and type(LFD_CURRENT_FILTER) == "function"
        and type(LFDQueueFrame_SetType) == "function" and LFG_RETURN_VALUES, "stock dungeon finder not found")
    local V = LFG_RETURN_VALUES
    local previousFilter = LFD_CURRENT_FILTER          -- stock, or RebornLFG81's
    local stockUpdate, stockSetType = LFDQueueFrame_Update, LFDQueueFrame_SetType
    local stockCollapse = LFDList_SetHeaderCollapsed
    local stockEnable = LFDList_SetDungeonEnabled
    -- a group's check box walks every row under it; the grey rows must never reach the client's C side
    LFDList_SetDungeonEnabled = function(id, ...)
        if fake[id] then return end
        return stockEnable(id, ...)
    end
    local endgame = IsAddOnLoaded("RebornLFG81")

    LFD_CURRENT_FILTER = function(id)
        if not allMode then return previousFilter(id) end
        local info = LFGGetDungeonInfoByID(id)
        return info ~= nil and info[V.groupID] ~= 0 and EXPANSION_LEVEL >= info[V.expansionLevel]
    end

    LFDQueueFrame_Update = function(...)
        if type(LFDQueueFrame.type) == "number" and allMode then
            allMode = false
            RestoreNames()
        end
        StripFake(LFDDungeonList)
        stockUpdate(...)
        if allMode then
            local ok, err = pcall(function()
                TrimOnce(previousFilter)
                Arrange()
                LFDQueueFrameSpecificList_Update()
            end)
            if not ok then Say(err) end
        end
        Label()
    end

    LFDQueueFrame_SetType = function(value)
        if value == ALL then
            allMode = true
            stockSetType("specific")
        else
            allMode = false
            RestoreNames()
            stockSetType(value)
        end
        LFDQueueFrame_Update()
    end

    LFDList_SetHeaderCollapsed = function(headerID, isCollapsed)
        if fake[headerID] then
            collapsed[headerID] = isCollapsed and true or false
            LFDQueueFrame_Update()
        else
            stockCollapse(headerID, isCollapsed)
        end
    end

    -- the type drop-down: stock entries, plus ours right under "specific dungeons"
    local function Displayable(id)
        local _, _, minLevel, maxLevel, _, _, _, expansionLevel = GetLFGDungeonInfo(id)
        if not minLevel then return false end
        local level = UnitLevel("player")
        local fits = level <= maxLevel or (endgame and maxLevel >= 80)
        return level >= minLevel and fits and EXPANSION_LEVEL >= expansionLevel
    end

    local function Initialize()
        local info = UIDropDownMenu_CreateInfo()
        info.text, info.value = SPECIFIC_DUNGEONS, "specific"
        info.func = LFDQueueFrameTypeDropDownButton_OnClick
        info.checked = (not allMode) and LFDQueueFrame.type == "specific"
        UIDropDownMenu_AddButton(info)

        info = UIDropDownMenu_CreateInfo()
        info.text, info.value = TEXT.option, ALL
        info.func = LFDQueueFrameTypeDropDownButton_OnClick
        info.checked = allMode
        UIDropDownMenu_AddButton(info)

        for i = 1, GetNumRandomDungeons() do
            local id, name = GetLFGRandomDungeonInfo(i)
            if Displayable(id) then
                info = UIDropDownMenu_CreateInfo()
                info.text, info.value = name, id
                if IsLFGDungeonJoinable(id) then
                    info.func = LFDQueueFrameTypeDropDownButton_OnClick
                    info.checked = (LFDQueueFrame.type == id)
                else
                    info.disabled = 1
                    info.tooltipWhileDisabled = 1
                    info.tooltipOnButton = 1
                    info.tooltipTitle = YOU_MAY_NOT_QUEUE_FOR_THIS
                    info.tooltipText = LFDConstructDeclinedMessage(id)
                end
                UIDropDownMenu_AddButton(info)
            end
        end
    end
    LFDQueueFrameTypeDropDown_Initialize = Initialize
    LFDQueueFrameTypeDropDown.initialize = Initialize

    -- fake rows: a short note instead of a level range, and our own tooltip
    hooksecurefunc("LFDQueueFrameSpecificListButton_SetDungeon", function(button, dungeonID)
        local f = fake[dungeonID]
        if f and not f.header then
            button.level:SetText((f.status == 4 or f.status == 5) and TEXT.unport or TEXT.pending)
            button.level:SetFontObject(QuestDifficulty_Header)
        end
    end)
    for i = 1, NUM_LFD_CHOICE_BUTTONS do
        local button = _G["LFDQueueFrameSpecificListButton" .. i]
        if button then
            local stockEnter = button:GetScript("OnEnter")
            button:SetScript("OnEnter", function(self, ...)
                local f = fake[self.id]
                if not f then
                    if stockEnter then return stockEnter(self, ...) end
                    return
                end
                if f.header then return end
                GameTooltip:SetOwner(self, "ANCHOR_TOP")
                GameTooltip:AddLine(LFGDungeonInfo[self.id][V.name], 1, 0.82, 0)
                local other = Lang() == "en" and f.zh or f.en           -- the tooltip always has both names
                if other then GameTooltip:AddLine(other, 0.8, 0.8, 0.8) end
                GameTooltip:AddLine((f.status == 4 or f.status == 5) and TEXT.tipNo or TEXT.tipWait, 1, 0.5, 0.5, 1)
                GameTooltip:Show()
            end)
        end
    end

    clearButton = CreateFrame("Button", "RebornLFDAllClearButton", LFDQueueFrame, "UIPanelButtonTemplate")
    clearButton:SetWidth(66)
    clearButton:SetHeight(22)
    clearButton:SetPoint("LEFT", LFDQueueFrameFindGroupButton, "RIGHT", 6, 0)
    clearButton:SetFrameLevel(LFDQueueFrameFindGroupButton:GetFrameLevel() + 1)
    clearButton:SetText(TEXT.clear)
    clearButton:SetScript("OnClick", ClearChecks)
    clearButton:Hide()

    -- left of the "type:" label
    langButton = CreateFrame("Button", "RebornLFDAllLangButton", LFDQueueFrame, "UIPanelButtonTemplate")
    langButton:SetWidth(48)
    langButton:SetHeight(20)
    langButton:SetPoint("TOPLEFT", LFDQueueFrame, "TOPLEFT", 26, -128)
    langButton:SetFrameLevel(LFDQueueFrameTypeDropDown:GetFrameLevel() + 2)
    langButton:SetScript("OnClick", function()
        RebornLFDAllDB = RebornLFDAllDB or {}
        RebornLFDAllDB.lang = Lang() == "en" and "zh" or "en"
        CloseDropDownMenus()
        LFDQueueFrame_Update()
    end)
    langButton:Hide()
end

local f = CreateFrame("Frame")
f:RegisterEvent("PLAYER_LOGIN")
f:SetScript("OnEvent", function(self)
    self:UnregisterEvent("PLAYER_LOGIN")
    local ok, err = pcall(Install)
    if not ok then Say(err) end
end)
