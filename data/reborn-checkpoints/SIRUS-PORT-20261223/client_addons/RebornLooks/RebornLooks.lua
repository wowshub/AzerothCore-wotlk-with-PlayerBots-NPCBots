-- RebornLooks: pick the body of druid forms, Metamorphosis and warlock demons.
-- A page of its own (tab 7) in the collections journal: picture cards on the left, a large preview on the right.
-- Server: mod-reborn-looks (addon whisper to yourself, prefix RBLOOK) and lua_scripts/RebornPreviewCache.lua,
-- which tells the client about the preview creatures so SetCreature can draw them.
local PREFIX = "RBLOOK"
local TAB = 7
local COLS, ROWS = 3, 3
local CARDS = COLS * ROWS

local L = {
    tab = "外观形态", title = "形态与恶魔外观", apply = "使用这个外观", restore = "恢复默认",
    none = "你的职业没有可更换的外观。", used = "|cff40ff40当前正在使用|r", pick = "点左边的图片看大图",
    ok = "外观已保存。", err = "服务器没有接受这个外观。", noserver = "服务器没有回应（模块未安装？）。",
    hint = "拖动旋转，滚轮缩放", page = "%d / %d",
}

local panel, preview, cards, tabs, pageText, status, nameText, applyButton
local cats, current, selected, page = {}, nil, nil, 1
local chosen = {}
local waiting
local shopBar
local ownedWings, onlyOwned, search, wingTools, sideText = {}, false, "", nil, nil
local redraw = 0 -- seconds since the models were (re)assigned; two late redraws cover slow creature data

local function send(body) SendAddonMessage(PREFIX, body, "WHISPER", UnitName("player")) end

local function say(text) DEFAULT_CHAT_FRAME:AddMessage("|cffc8a2ff[" .. L.title .. "]|r " .. text) end

local function shop(...) SendAddonMessage("RBSHOP", table.concat({ ... }, "\t"), "WHISPER", UnitName("player")) end

local function draw(model, look)
    model:ClearModel()
    model:SetCreature(look[2])
    model:SetFacing(model.facing)
    model.height = look[4] or 0 -- wings hang around their attach point, so they are lifted into view
    model:SetPosition(model.zoom or 0, 0, model.height + (model.lift or 0))
end

-- wings are flat pictures (the client cannot frame a lone wing model), forms stay 3D
local function wingPicture(look) return "Interface\\AddOns\\RebornLooks\\" .. ((current and current.dir) or "Wings") .. "\\" .. look[1] end -- EFX3A: effect icons are in Effects

local function showPreview()
    if current and current.wing then
        preview:Hide()
        if selected then
            local side = preview:GetParent()
            local size = math.max(120, math.min(side:GetWidth() - 14, side:GetHeight() - 180))
            preview.picture:SetSize(size, size)
            preview.picture:SetTexture(wingPicture(selected))
            preview.picture:Show()
        else
            preview.picture:Hide()
        end
    else
        preview.picture:Hide()
        preview:Show()
        if selected then draw(preview, selected) else preview:ClearModel() end
    end
end

local function drawAll()
    for i = 1, CARDS do
        local card = cards[i]
        if card.look then
            if current.wing then
                card.model:Hide()
                card.picture:SetTexture(wingPicture(card.look))
                card.picture:Show()
            else
                card.picture:Hide()
                card.model:Show()
                draw(card.model, card.look)
            end
        end
    end
    showPreview()
end

local previewButton
local function refreshText()
    if previewButton then if current.kind == 6 and selected then previewButton:Show() else previewButton:Hide() end end
    if shopBar then shopBar:Set(current.kind or (current.wing and 5 or 3), selected and selected[1], selected and selected[3]) end
    if selected then
        nameText:SetText(selected[3])
        status:SetText(chosen[current.id] == selected[1] and L.used or (current.wing and "" or L.hint))
        applyButton:Enable()
    else
        nameText:SetText("")
        status:SetText(L.pick)
        applyButton:Disable()
    end
    for i = 1, CARDS do
        local card, look = cards[i], cards[i].look
        if look then
            local used = chosen[current.id] == look[1]
            card.text:SetText(used and ("|cff40ff40✔ " .. look[3] .. "|r") or look[3])
            if selected == look then
                card:SetBackdropBorderColor(1, 0.82, 0, 1)
            elseif used then
                card:SetBackdropBorderColor(0.25, 1, 0.25, 1)
            else
                card:SetBackdropBorderColor(0.45, 0.42, 0.5, 1)
            end
        end
    end
    for _, tab in ipairs(tabs) do
        if tab.cat == current then tab:LockHighlight() else tab:UnlockHighlight() end
    end
end

local function filterWings()
    if not (current and current.wing) then return end
    local list = {}
    for _, look in ipairs(current.all) do
        if (not onlyOwned or ownedWings[look[1]]) and (search == "" or look[3]:find(search, 1, true)) then
            list[#list + 1] = look
        end
    end
    current.looks = list
end

local function showPage()
    if not current then return end
    if wingTools then if current.wing then wingTools:Show() else wingTools:Hide() end end
    if panel:IsVisible() then CollectionsJournalTitleText:SetText(current.wing and (current.name or "翅膀") or L.title) end
    local pages = math.max(1, math.ceil(#current.looks / CARDS))
    page = math.min(math.max(page, 1), pages)
    pageText:SetText(format(L.page, page, pages))
    for i = 1, CARDS do
        local card = cards[i]
        card.look = current.looks[(page - 1) * CARDS + i]
        if card.look then card:Show() else card:Hide() end
    end
    redraw = 0
    drawAll()
    refreshText()
end

local function choose(cat)
    current, selected, page = cat, nil, 1
    filterWings()
    for i, look in ipairs(cat.looks) do
        if chosen[cat.id] == look[1] then selected, page = look, math.ceil(i / CARDS) end
    end
    preview.facing, preview.zoom, preview.lift = 0.3, 0, 0
    showPage()
end

local function button(parent, text, width, height)
    local b = CreateFrame("Button", nil, parent, "UIPanelButtonTemplate")
    b:SetSize(width, height or 24)
    b:SetText(text)
    return b
end

local BACKDROP = {
    bgFile = "Interface\\Tooltips\\UI-Tooltip-Background", edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
    tile = true, tileSize = 16, edgeSize = 14, insets = { left = 3, right = 3, top = 3, bottom = 3 },
}

local function box(kind, parent)
    local f = CreateFrame(kind, nil, parent)
    f:SetBackdrop(BACKDROP)
    f:SetBackdropColor(0.07, 0.06, 0.09, 0.96)
    f:SetBackdropBorderColor(0.45, 0.42, 0.5, 1)
    return f
end

local function build()
    panel = CreateFrame("Frame", "RebornLooksPanel", CollectionsJournal)
    panel:SetPoint("TOPLEFT", 6, -62)
    panel:SetPoint("BOTTOMRIGHT", -8, 8)
    panel:Hide()

    tabs = {}
    for i, cat in ipairs(cats) do
        local tab = button(panel, cat.name, 92)
        tab.cat = cat
        tab:SetPoint("TOPLEFT", 4, -4 - (i - 1) * 28)
        tab:SetScript("OnClick", function() choose(cat) end)
        tabs[i] = tab
    end

    -- wings: search by name, or only the unlocked ones
    wingTools = CreateFrame("Frame", nil, panel)
    wingTools:SetPoint("BOTTOMLEFT", 2, 4)
    wingTools:SetSize(96, 76)
    local hint = wingTools:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    hint:SetPoint("TOPLEFT", 4, 0)
    hint:SetText("搜索名称")
    local find = CreateFrame("EditBox", "RebornLooksWingSearch", wingTools, "InputBoxTemplate")
    find:SetSize(84, 20)
    find:SetPoint("TOPLEFT", 8, -14)
    find:SetAutoFocus(false)
    find:SetScript("OnEscapePressed", find.ClearFocus)
    find:SetScript("OnEnterPressed", find.ClearFocus)
    find:SetScript("OnTextChanged", function(self)
        local text = self:GetText() or ""
        if text ~= search then search = text; page = 1; filterWings(); showPage() end
    end)
    local only = CreateFrame("CheckButton", "RebornLooksWingOwned", wingTools, "UICheckButtonTemplate")
    only:SetPoint("TOPLEFT", 0, -38)
    _G[only:GetName() .. "Text"]:SetText("已拥有")
    only:SetScript("OnClick", function(self) onlyOwned = self:GetChecked() and true or false; page = 1; filterWings(); showPage() end)

    cards = {}
    for i = 1, CARDS do
        local column, line = (i - 1) % COLS, math.floor((i - 1) / COLS)
        local card = box("Button", panel)
        card:SetSize(130, 160)
        card:SetPoint("TOPLEFT", 102 + column * 132, -2 - line * 162)
        card.model = CreateFrame("PlayerModel", nil, card)
        card.model:SetPoint("TOPLEFT", 5, -5)
        card.model:SetPoint("BOTTOMRIGHT", -5, 30)
        card.model.facing = 0.45
        card.picture = card:CreateTexture(nil, "ARTWORK")
        card.picture:SetPoint("TOP", 0, -5)
        card.picture:SetSize(120, 120)
        card.picture:Hide()
        card.text = card:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
        card.text:SetPoint("BOTTOMLEFT", 6, 6)
        card.text:SetWidth(118)
        card.text:SetHeight(24)
        card:SetScript("OnClick", function(self)
            selected = self.look
            preview.facing, preview.zoom, preview.lift = 0.3, 0, 0
            showPreview()
            refreshText()
        end)
        cards[i] = card
    end

    local previous = button(panel, "<", 32)
    previous:SetPoint("BOTTOMLEFT", 210, 6)
    previous:SetScript("OnClick", function() page = page - 1; showPage() end)
    pageText = panel:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    pageText:SetPoint("LEFT", previous, "RIGHT", 6, 0)
    pageText:SetWidth(110)
    local nextButton = button(panel, ">", 32)
    nextButton:SetPoint("LEFT", previous, "RIGHT", 122, 0)
    nextButton:SetScript("OnClick", function() page = page + 1; showPage() end)
    panel:EnableMouseWheel(true)
    panel:SetScript("OnMouseWheel", function(_, delta) page = page - delta; showPage() end)

    local side = box("Frame", panel)
    side:SetPoint("TOPLEFT", 500, -2)
    side:SetPoint("BOTTOMRIGHT", 0, 2)
    nameText = side:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    nameText:SetPoint("TOPLEFT", 8, -10)
    nameText:SetPoint("TOPRIGHT", -8, -10)

    preview = CreateFrame("PlayerModel", nil, side)
    preview:SetPoint("TOPLEFT", 6, -40)
    preview:SetPoint("BOTTOMRIGHT", -6, 136)
    preview.facing, preview.zoom = 0.3, 0
    preview.picture = side:CreateTexture(nil, "ARTWORK")
    preview.picture:SetPoint("TOP", 0, -36)
    preview.picture:Hide()
    preview:EnableMouse(true)
    preview:EnableMouseWheel(true)
    preview.lift = 0
    preview:SetScript("OnMouseDown", function(self) local x, y = GetCursorPosition(); self.from, self.fromY = x, y end)
    preview:SetScript("OnMouseUp", function(self) self.from = nil end)
    preview:SetScript("OnMouseWheel", function(self, delta)
        self.zoom = math.min(3, math.max(-6, self.zoom + delta * 0.4))
        self:SetPosition(self.zoom, 0, (self.height or 0) + self.lift)
    end)
    preview:SetScript("OnUpdate", function(self)
        if not self.from then return end
        local x, y = GetCursorPosition()
        self.facing, self.from = self.facing + (x - self.from) * 0.012, x
        self.lift, self.fromY = self.lift + (y - self.fromY) * 0.01, y -- drag up and down to move it
        self:SetFacing(self.facing)
        self:SetPosition(self.zoom, 0, (self.height or 0) + self.lift)
    end)

    status = side:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    status:SetPoint("BOTTOMLEFT", 8, 119)
    status:SetPoint("BOTTOMRIGHT", -8, 119)

    applyButton = button(side, L.apply, 140, 28)
    applyButton:SetPoint("BOTTOM", 0, 38)
    applyButton:SetScript("OnClick", function()
        if not selected then return end
        if current.wing then shop("wear", current.kind or 5, selected[1]) return end
        waiting = 3; send("set\t" .. current.id .. "\t" .. selected[1])
    end)
    local restore = button(side, L.restore, 110, 24)
    -- EFX3A V2: play the effect on yourself (server casts it and interrupts the long hearthstone cast)
    previewButton = button(side, "预览特效", 110, 24)
    previewButton:SetPoint("BOTTOM", 0, 140)
    previewButton:SetFrameLevel(side:GetFrameLevel() + 5)
    previewButton:Hide()
    previewButton:SetScript("OnClick", function()
        if selected and current and current.kind == 6 then shop("preview", 6, selected[1]) end
    end)

    if RebornShop then -- price, buy and GM button; a look can be used once it is unlocked
        shopBar = RebornShop.CreateBar(side, 176)
        shopBar:SetPoint("BOTTOM", 0, 68)
        shopBar.onState = function(owned)
            if selected and owned then applyButton:Enable() else applyButton:Disable() end
        end
    end
    restore:SetPoint("BOTTOM", 0, 8)
    restore:SetScript("OnClick", function()
        if current.wing then shop("wear", current.kind or 5, 0, current.fam or (current.id == 101 and "b" or (current.id == 102 and "o" or "w"))) return end
        waiting = 3; send("set\t" .. current.id .. "\t0")
    end)

    panel:SetScript("OnShow", function()
        choose(current or cats[1])
        if not cats[1].wing then waiting = 3; send("list") end -- druid and warlock forms
        shop("wings")
    end)
    panel:SetScript("OnUpdate", function(_, elapsed)
        if redraw then
            local before = redraw
            redraw = redraw + elapsed
            if (before < 0.4 and redraw >= 0.4) or (before < 1.5 and redraw >= 1.5) then drawAll() end
            if redraw >= 1.5 then redraw = nil end
        end
        if waiting then
            waiting = waiting - elapsed
            if waiting <= 0 then waiting = nil; say(L.noserver) end
        end
    end)

    -- the tab under the journal, and showing/hiding with it
    local tab = CreateFrame("Button", "CollectionsJournalTab" .. TAB, CollectionsJournal, "CollectionsJournalTab")
    tab:SetID(TAB)
    tab:SetPoint("LEFT", CollectionsJournalTab6, "RIGHT", -16, 0)
    tab:SetText(L.tab)
    PanelTemplates_TabResize(tab, 0)
    PanelTemplates_DeselectTab(tab)
    PanelTemplates_SetNumTabs(CollectionsJournal, TAB)

    hooksecurefunc("CollectionsJournal_UpdateSelectedTab", function(journal)
        if journal ~= CollectionsJournal then return end
        if PanelTemplates_GetSelectedTab(journal) == TAB then
            CollectionsJournalTitleText:SetText(L.title)
            panel:Show()
        else
            panel:Hide()
        end
    end)
end

local function open()
    if not panel then say(L.none) return end
    if panel:IsVisible() then HideUIPanel(CollectionsJournal) return end
    ShowUIPanel(CollectionsJournal)
    CollectionsJournal_SetTab(CollectionsJournal, TAB)
end

local events = CreateFrame("Frame")
events:RegisterEvent("PLAYER_LOGIN")
events:RegisterEvent("PLAYER_LOGOUT")
events:RegisterEvent("CHAT_MSG_ADDON")
events:SetScript("OnEvent", function(_, event, prefix, message, _, sender)
    if event == "PLAYER_LOGIN" then
        RebornLooksDB = RebornLooksDB or {}
        local _, class = UnitClass("player")
        for _, cat in ipairs(RebornLooksData) do
            if (cat.class == class or cat.wing) and #cat.looks > 0 then
                cat.all = cat.looks
                tinsert(cats, cat)
            end
        end
        if #cats > 0 and CollectionsJournal then build() end
        return
    end
    if event == "PLAYER_LOGOUT" then
        -- never leave the journal remembering a tab that only exists while this addon is enabled
        if CollectionsJournal and PanelTemplates_GetSelectedTab(CollectionsJournal) == TAB then
            ezCollections:SetCVar("petJournalTab", 1)
        end
        return
    end
    if prefix == "RBSHOP" and sender == UnitName("player") and panel then
        local command, rest = strsplit("\t", message, 2)
        if command == "wings" then
            chosen[100] = tonumber(rest) ~= 0 and tonumber(rest) or nil
            wipe(ownedWings)
            if current and current.wing then refreshText() end
        elseif command == "pack" then
            chosen[101] = tonumber(rest) ~= 0 and tonumber(rest) or nil
            if current and current.wing then refreshText() end
        elseif command == "orbs" then
            chosen[102] = tonumber(rest) ~= 0 and tonumber(rest) or nil
            if current and current.wing then refreshText() end
        elseif command == "efx" then   -- EFX3A: worn death / spawn / hearthstone effect
            local d, s, h = strsplit(",", rest or "")
            chosen[103], chosen[104], chosen[105] = tonumber(d) ~= 0 and tonumber(d) or nil, tonumber(s) ~= 0 and tonumber(s) or nil, tonumber(h) ~= 0 and tonumber(h) or nil
            if current and current.wing then refreshText() end
        elseif command == "wown" then
            for id in string.gmatch(rest or "", "%d+") do ownedWings[tonumber(id)] = true end
            if current and current.wing and onlyOwned then filterWings(); showPage() end
        elseif command == "msg" and (rest == "bought" or rest == "granted" or rest == "received") then
            shop("wings")
        end
        return
    end
    if prefix ~= PREFIX or sender ~= UnitName("player") or not panel then return end
    local command, rest = strsplit("\t", message, 2)
    if command == "list" then
        waiting = nil
        local worn, wornPack, wornOrbs, e1, e2, e3 = chosen[100], chosen[101], chosen[102], chosen[103], chosen[104], chosen[105]
        wipe(chosen)
        chosen[100], chosen[101], chosen[102], chosen[103], chosen[104], chosen[105] = worn, wornPack, wornOrbs, e1, e2, e3
        for category, display in string.gmatch(rest or "", "(%d+):(%d+)") do chosen[tonumber(category)] = tonumber(display) end
        if panel:IsVisible() and current then choose(current) end
    elseif command == "ok" then
        waiting = nil
        local category, display = strsplit("\t", rest or "")
        category, display = tonumber(category), tonumber(display)
        if category then chosen[category] = (display ~= 0) and display or nil end
        say(L.ok)
        refreshText()
    elseif command == "locked" then
        waiting = nil
        say("这个外观还没有解锁。")
    elseif command == "err" then
        waiting = nil
        say(L.err)
    end
end)

SLASH_REBORNLOOKS1, SLASH_REBORNLOOKS2, SLASH_REBORNLOOKS3 = "/looks", "/变身", "/外观"
SlashCmdList.REBORNLOOKS = open
