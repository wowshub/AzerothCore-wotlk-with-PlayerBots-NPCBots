-- RebornShop (SHOP1A): price, buy button and GM price editor for the collections journal.
-- Server: lua_scripts/RebornShop.lua, addon whisper to yourself with prefix RBSHOP.
-- Kinds: 1 mount, 2 companion, 3 form / demon look, 4 transmog appearance, 5 wings.
local PREFIX = "RBSHOP"

local L = {
    owned = "|cff40ff40已永久拥有|r", price = "价格：", buy = "购买", set = "设置价格", free = "免费",
    none = "不在出售范围", noserver = "服务器没有回应", loading = "正在读取……",
    confirm = "花费 %s 永久解锁「%s」，只对当前角色生效。确定购买吗？",
    modes = { [0] = "金币购买", [1] = "任务奖励", [2] = "成就或首领", [3] = "活动发放", [4] = "暂不开放" },
    editor = "GM：价格与获取方式", mode = "获取方式", gold = "金", silver = "银",
    note = "获取说明（给玩家看）", save = "保存", grant = "发放给目标", close = "关闭",
    msg = {
        bought = "购买成功。", claimed = "GM：已直接获得。", owned = "你已经拥有了。", nomoney = "金币不够。", notforsale = "这个不能用金币购买。",
        noteligible = "你的种族或职业不能拥有这个。", saved = "已保存。", denied = "没有 GM 权限。",
        badvalue = "价格或方式不正确。", granted = "已发放。", received = "GM 给你发放了一项收藏。",
        targetowned = "对方已经拥有了。", notowned = "还没有解锁这对翅膀。",
        worn = "翅膀已装备。", later = "现在是变形或死亡状态，变回原形后自动戴上。", unworn = "翅膀已取下。", targetnoteligible = "对方的种族或职业不能拥有这个。",
    },
}

RebornShop = {}
local bars, data, isGM = {}, {}, false

local function send(...) SendAddonMessage(PREFIX, table.concat({ ... }, "\t"), "WHISPER", UnitName("player")) end
local function say(text) DEFAULT_CHAT_FRAME:AddMessage("|cffffd200[收藏商店]|r " .. text) end
local function money(copper) if copper == 0 then return L.free end return GetCoinTextureString(copper) end

local function paint(bar)
    local info = bar.kind and data[bar.kind .. ":" .. bar.id]
    if not bar.kind then bar:Hide() return end
    bar:Show()
    bar.buy:Hide()
    if isGM then bar.edit:Show() else bar.edit:Hide() end
    if not info then
        bar.text:SetText(bar.waiting and L.loading or L.noserver)
    elseif info.state == 1 then
        bar.text:SetText(L.owned)
    elseif info.state == 3 then
        bar.text:SetText("|cffffd200GM 可直接使用|r（玩家价格 " .. money(info.copper) .. "）")
    elseif info.state == 4 then
        bar.text:SetText("|cffffd200GM 免费|r（玩家价格 " .. money(info.copper) .. "）")
        bar.buy:SetText("获得")
        bar.buy:Show()
    elseif info.state == 2 then
        bar.text:SetText(L.none)
    elseif info.mode == 0 then
        bar.buy:SetText(L.buy)
        bar.text:SetText(L.price .. money(info.copper))
        bar.buy:Show()
    else
        local text = L.modes[info.mode] or ""
        if info.note ~= "" then text = text .. "：" .. info.note end
        bar.text:SetText(text)
    end
    if bar.onState then bar.onState(not info or info.state == 1 or info.state == 3) end
end

local function paintAll() for _, bar in ipairs(bars) do paint(bar) end end

StaticPopupDialogs.REBORNSHOP_BUY = {
    text = "%s", button1 = ACCEPT, button2 = CANCEL, timeout = 0, whileDead = 1, hideOnEscape = 1,
    OnAccept = function(_, data_) send("buy", data_[1], data_[2]) end,
}

-- price editor -------------------------------------------------------------
local editor
-- GMINFO1A: what the GM types to get this entry for testing (spell / item / display ids as the shop uses them)
local KIND_NAME = { [1] = "坐骑", [2] = "小宠物", [3] = "形态/恶魔外观(显示ID)", [4] = "幻化外观(物品ID)", [5] = "翅膀/背包/杂项(光环法术ID)", [6] = "特效(法术ID)" }
local function gmCommands(kind, id)
    if kind == 1 or kind == 2 then return ".learn " .. id, ".unlearn " .. id
    elseif kind == 3 then return ".modify morph " .. id, ".demorph"
    elseif kind == 4 then return ".additem " .. id, ".additem " .. id .. " 1"
    elseif kind == 5 then return ".aura " .. id, ".unaura " .. id
    elseif kind == 6 then return ".cast " .. id, ".cooldown   (炉石类先清冷却)"
    end
    return "", ""
end

local function buildEditor()
    editor = CreateFrame("Frame", "RebornShopEditor", UIParent)
    editor:SetSize(300, 276)
    editor:SetPoint("CENTER")
    editor:SetFrameStrata("FULLSCREEN_DIALOG")
    editor:SetBackdrop({ bgFile = "Interface\\DialogFrame\\UI-DialogBox-Background",
        edgeFile = "Interface\\DialogFrame\\UI-DialogBox-Border", tile = true, tileSize = 32, edgeSize = 32,
        insets = { left = 11, right = 12, top = 12, bottom = 11 } })
    editor:EnableMouse(true)
    editor:SetMovable(true)
    editor:RegisterForDrag("LeftButton")
    editor:SetScript("OnDragStart", editor.StartMoving)
    editor:SetScript("OnDragStop", editor.StopMovingOrSizing)
    editor:Hide()

    local function label(text, x, y)
        local f = editor:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
        f:SetPoint("TOPLEFT", x, y)
        f:SetText(text)
        return f
    end
    local function button(text, width)
        local b = CreateFrame("Button", nil, editor, "UIPanelButtonTemplate")
        b:SetSize(width, 22)
        b:SetText(text)
        return b
    end
    local function input(name, width, x, y)
        local box = CreateFrame("EditBox", name, editor, "InputBoxTemplate")
        box:SetSize(width, 20)
        box:SetPoint("TOPLEFT", x, y)
        box:SetAutoFocus(false)
        box:SetScript("OnEscapePressed", box.ClearFocus)
        box:SetScript("OnEnterPressed", box.ClearFocus)
        return box
    end

    editor.title = label(L.editor, 20, -18)
    editor.item = label("", 20, -36)
    label(L.mode, 20, -62)
    editor.mode = button("", 120)
    editor.mode:SetPoint("TOPLEFT", 90, -56)
    editor.mode:SetScript("OnClick", function()
        editor.value = (editor.value + 1) % 5
        editor.mode:SetText(L.modes[editor.value])
    end)
    label(L.price, 20, -90)
    editor.gold = input("RebornShopGold", 80, 96, -86)
    editor.gold:SetNumeric(true)
    editor.gold:SetMaxLetters(6)
    label(L.gold, 182, -90)
    editor.silver = input("RebornShopSilver", 30, 206, -86)
    editor.silver:SetNumeric(true)
    editor.silver:SetMaxLetters(2)
    label(L.silver, 242, -90)
    label(L.note, 20, -114)
    editor.note = input("RebornShopNote", 250, 28, -130)
    editor.note:SetMaxLetters(40)

    -- GMINFO1A: copyable ID and test commands (click, Ctrl+C)
    editor.idLine = label("", 20, -158)
    local function readonly(name, y)
        local box = input(name, 250, 28, y)
        box:SetScript("OnEditFocusGained", function(self) self:HighlightText() end)
        box:SetScript("OnTextChanged", function(self) if self.fixed and self:GetText() ~= self.fixed then self:SetText(self.fixed) end end)
        return box
    end
    editor.cmd1 = readonly("RebornShopCmd1", -176)
    editor.cmd2 = readonly("RebornShopCmd2", -200)
    local save = button(L.save, 80)
    save:SetPoint("BOTTOMLEFT", 20, 18)
    save:SetScript("OnClick", function()
        local copper = (tonumber(editor.gold:GetText()) or 0) * 10000 + (tonumber(editor.silver:GetText()) or 0) * 100
        send("set", editor.kind, editor.id, editor.value, copper, (editor.note:GetText():gsub("\t", " ")))
    end)
    local grant = button(L.grant, 100)
    grant:SetPoint("LEFT", save, "RIGHT", 6, 0)
    grant:SetScript("OnClick", function() send("grant", editor.kind, editor.id) end)
    local close = button(L.close, 60)
    close:SetPoint("LEFT", grant, "RIGHT", 6, 0)
    close:SetScript("OnClick", function() editor:Hide() end)

    -- corner grip: drag to make the window larger or smaller
    local grip = CreateFrame("Button", nil, editor)
    grip:SetSize(16, 16)
    grip:SetPoint("BOTTOMRIGHT", -6, 6)
    grip:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
    grip:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
    grip:SetScript("OnMouseDown", function(self)
        self.x, self.scale = GetCursorPosition(), editor:GetScale()
        self:SetScript("OnUpdate", function()
            editor:SetScale(math.min(1.8, math.max(0.7, self.scale + (GetCursorPosition() - self.x) / 300)))
        end)
    end)
    grip:SetScript("OnMouseUp", function(self) self:SetScript("OnUpdate", nil) end)
    tinsert(UISpecialFrames, "RebornShopEditor")
end

local function fillEditor()
    local info = data[editor.kind .. ":" .. editor.id]
    editor.value = info and info.mode or 0
    editor.mode:SetText(L.modes[editor.value])
    local copper = info and info.copper or 10000
    editor.gold:SetText(math.floor(copper / 10000))
    editor.silver:SetText(math.floor(copper % 10000 / 100))
    editor.note:SetText(info and info.note or "")
end

function RebornShop.Edit(kind, id, title)
    if not editor then buildEditor() end
    editor.kind, editor.id = kind, id
    editor.item:SetText(title or ("ID " .. id))
    editor.idLine:SetText((KIND_NAME[kind] or "类型" .. kind) .. "  ID: |cffffffff" .. id .. "|r   测试命令（点框复制）：")
    local c1, c2 = gmCommands(kind, id)
    editor.cmd1.fixed, editor.cmd2.fixed = c1, c2
    editor.cmd1:SetText(c1); editor.cmd1:SetCursorPosition(0)
    editor.cmd2:SetText(c2); editor.cmd2:SetCursorPosition(0)
    fillEditor()
    editor.filled = data[kind .. ":" .. id] ~= nil
    send("q", kind, id)
    editor:Show()
end

-- a bar: price text, buy button, GM button ----------------------------------
function RebornShop.CreateBar(parent, width)
    local bar = CreateFrame("Frame", nil, parent)
    local narrow = width < 250 -- price on its own line, buttons under it
    bar:SetSize(width, narrow and 46 or 26)
    bar:SetFrameLevel(parent:GetFrameLevel() + 10)
    local back = bar:CreateTexture(nil, "BACKGROUND")
    back:SetAllPoints()
    back:SetTexture(0, 0, 0, 0.6)
    bar.edit = CreateFrame("Button", nil, bar, "UIPanelButtonTemplate")
    bar.edit:SetSize(70, 22)
    bar.edit:SetPoint("BOTTOMRIGHT", -2, 2)
    bar.edit:SetText(L.set)
    bar.edit:SetScript("OnClick", function() RebornShop.Edit(bar.kind, bar.id, bar.title) end)
    bar.buy = CreateFrame("Button", nil, bar, "UIPanelButtonTemplate")
    bar.buy:SetSize(50, 22)
    bar.buy:SetPoint("RIGHT", bar.edit, "LEFT", -2, 0)
    bar.buy:SetText(L.buy)
    bar.buy:SetScript("OnClick", function()
        local info = data[bar.kind .. ":" .. bar.id]
        if info and info.state == 4 then
            send("buy", bar.kind, bar.id)
        elseif info then
            StaticPopup_Show("REBORNSHOP_BUY", format(L.confirm, money(info.copper), bar.title or ("ID " .. bar.id)), nil, { bar.kind, bar.id })
        end
    end)
    bar.text = bar:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    if narrow then
        bar.text:SetPoint("TOPLEFT", 4, -5)
        bar.text:SetPoint("TOPRIGHT", -4, -5)
    else
        bar.text:SetPoint("LEFT", 6, 0)
        bar.text:SetPoint("RIGHT", bar.buy, "LEFT", -4, 0)
        bar.text:SetJustifyH("LEFT")
    end

    function bar:Set(kind, id, title)
        if not id then kind = nil end
        local changed = kind ~= self.kind or id ~= self.id
        self.kind, self.id, self.title = kind, id, title
        if kind and changed then
            self.waiting = 4
            send("q", kind, id)
        end
        paint(self)
    end

    bar:SetScript("OnShow", function(self)
        if self.kind then self.waiting = 4; send("q", self.kind, self.id) end
    end)
    bar:SetScript("OnUpdate", function(self, elapsed)
        if not self.waiting then return end
        self.waiting = self.waiting - elapsed
        if self.waiting <= 0 then self.waiting = nil; paint(self) end
    end)
    bar:Hide()
    tinsert(bars, bar)
    return bar
end

-- source (expansion) of mounts and companions -------------------------------
local ORIGIN = {
    [1] = { "经典 1.x", "经典", "ffd9b36c" }, [2] = { "燃烧的远征 2.x", "TBC", "ff7ee04a" },
    [3] = { "巫妖王之怒 3.x", "WLK", "ff69ccf0" }, [4] = { "大地的裂变 4.x", "CTM", "ffff8040" },
    [5] = { "熊猫人之谜 5.x", "MoP", "ff00ff98" }, [6] = { "德拉诺之王 6.x", "WoD", "ffc07040" },
    [7] = { "军团再临 7.x", "LEG", "ff80ff40" }, [8] = { "争霸艾泽拉斯 8.x", "BfA", "ffe0c050" },
    [9] = { "暗影国度 9.x", "SL", "ffb0b0ff" }, [10] = { "巨龙时代 10.x", "DF", "ffff6060" },
    [11] = { "地心之战 11.x", "TWW", "ffffa0d0" }, [12] = { "至暗之夜 12.x", "MN", "ffa060ff" },
    [20] = { "自定义", "自定义", "ffffd200" }, [21] = { "飞升 CoA", "CoA", "ffff40ff" },
    [22] = { "乌龟服", "乌龟", "ff40ffb0" }, [23] = { "无限服", "无限", "ff40b0ff" },
    [24] = { "Sirus 移植", "Sirus", "ffff6040" },
}
local filter = {} -- kind -> chosen source, nil = all

local function originOf(kind, id)
    local set = RebornShopOrigin and RebornShopOrigin[kind]
    return set and set[id] or 20
end
local function badge(code) local o = ORIGIN[code]; return o and ("|c" .. o[3] .. o[2] .. "|r") or "" end

function RebornShop.Hides(kind, id) return filter[kind] ~= nil and originOf(kind, id) ~= filter[kind] end

-- imported mounts are not in the ezCollections data, so unowned ones would not be listed at all
local function addMounts()
    if not (ezCollections and ezCollections.Mounts and RebornShopMounts) then return end
    for spell, info in pairs(RebornShopMounts) do
        if not ezCollections.Mounts[spell] then ezCollections.Mounts[spell] = info end
    end
end
addMounts()

local function refresh(kind)
    if kind == 1 then
        C_MountJournal.RefreshMounts()
        MountJournal_UpdateMountList()
    else
        C_PetJournal.RefreshPets()
        PetJournal_UpdatePetList()
    end
end

local menuFrame
local function sourceButton(parent, anchor, kind)
    local b = CreateFrame("Button", nil, parent, "UIPanelButtonTemplate")
    b:SetSize(150, 22)
    b:SetPoint("LEFT", anchor, "RIGHT", 8, 0)
    local function label()
        b:SetText("来源：" .. (filter[kind] and ORIGIN[filter[kind]][2] or "全部"))
    end
    label()
    b:SetScript("OnClick", function()
        local count = {}
        for _, code in pairs(RebornShopOrigin and RebornShopOrigin[kind] or {}) do count[code] = (count[code] or 0) + 1 end
        local function pick(code)
            return function() filter[kind] = code; label(); refresh(kind) end
        end
        local menu = { { text = "全部来源", checked = not filter[kind], func = pick(nil) } }
        for code = 1, 23 do
            if ORIGIN[code] then -- empty sources stay listed, for what gets imported later
                tinsert(menu, { text = "|c" .. ORIGIN[code][3] .. ORIGIN[code][1] .. "|r  (" .. (count[code] or 0) .. ")",
                    checked = filter[kind] == code, func = pick(code) })
            end
        end
        menuFrame = menuFrame or CreateFrame("Frame", "RebornShopSourceMenu", UIParent, "UIDropDownMenuTemplate")
        EasyMenu(menu, menuFrame, b, 0, 0, "MENU")
    end)
end

local function rowBadges(journal, kind, field)
    local scroll = journal.ListScrollFrame
    local function paintRows()
        for _, button in ipairs(scroll.buttons or {}) do
            if not button.shopSource then
                button.shopSource = button:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
                button.shopSource:SetPoint("BOTTOMRIGHT", -4, 3)
            end
            local id = button:IsShown() and button.index and button[field]
            button.shopSource:SetText(id and badge(originOf(kind, id)) or "")
        end
    end
    local name = kind == 1 and "MountJournal_UpdateMountList" or "PetJournal_UpdatePetList"
    hooksecurefunc(name, paintRows)
    scroll.update = _G[name] -- scrolling calls the stored function
    paintRows()
end

-- attach to the journal -----------------------------------------------------
local wardrobe
local function paintWardrobe()
    if not wardrobe then return end
    local illusions = LE_TRANSMOG_TYPE_ILLUSION and wardrobe.transmogType == LE_TRANSMOG_TYPE_ILLUSION
    for _, model in ipairs(wardrobe.Models) do
        if isGM and not illusions and model.visualInfo and model:IsShown() then
            if not model.shopButton then
                local b = CreateFrame("Button", nil, model, "UIPanelButtonTemplate")
                b:SetSize(24, 18)
                b:SetPoint("TOPRIGHT", 2, 2)
                b:SetFrameLevel(model:GetFrameLevel() + 5)
                b:SetText("价")
                b:SetScript("OnClick", function()
                    local info = model.visualInfo
                    if info then RebornShop.Edit(4, info.visualID, GetItemInfo(info.visualID)) end
                end)
                model.shopButton = b
            end
            model.shopButton:Show()
        elseif model.shopButton then
            model.shopButton:Hide()
        end
    end
end

local function companionBar(display, updateName, selected, kind)
    local bar = RebornShop.CreateBar(display, 320)
    bar:SetPoint("BOTTOM", display, "BOTTOM", 0, 6)
    local function update()
        local id, name = selected()
        bar:Set(kind, id, name or (id and GetSpellInfo(id)))
        if not display.shopSource then
            display.shopSource = bar:CreateFontString(nil, "OVERLAY", "GameFontNormal")
            display.shopSource:SetPoint("TOPRIGHT", display, "TOPRIGHT", -12, -44)
        end
        display.shopSource:SetText(id and ("来源：" .. badge(originOf(kind, id))) or "")
    end
    hooksecurefunc(updateName, update)
    update()
end

local attached = {}
local function attach()
    addMounts()
    if not attached.mountSource and MountJournal and MountJournal.MountCount and MountJournal.ListScrollFrame then
        attached.mountSource = true
        sourceButton(MountJournal, MountJournal.MountCount, 1)
        rowBadges(MountJournal, 1, "spellID")
    end
    if not attached.petSource and PetJournal and PetJournal.PetCount and PetJournal.ListScrollFrame then
        attached.petSource = true
        sourceButton(PetJournal, PetJournal.PetCount, 2)
        rowBadges(PetJournal, 2, "spellID")
    end
    -- the count label prints a raw "%d" in this translation
    for _, frame in ipairs({ MountJournal and MountJournal.MountCount, PetJournal and PetJournal.PetCount }) do
        local label = frame and frame.Label
        local text = label and label:GetText()
        if text and text:find("%d", 1, true) then
            label:SetText((text:gsub("%%d", ""):gsub("%s+$", ""):gsub("：$", ""):gsub(":$", ""):gsub("%s+$", "")))
        end
    end
    if not attached.mount and MountJournal and MountJournal.MountDisplay and MountJournal_UpdateMountDisplay then
        attached.mount = true
        -- the same mount the large preview and its title show
        companionBar(MountJournal.MountDisplay, "MountJournal_UpdateMountDisplay", function()
            if not MountJournal.selectedMountID then return nil end
            local name, spell = C_MountJournal.GetMountInfoByID(MountJournal.selectedMountID)
            return spell, name
        end, 1)
    end
    if not attached.pet and PetJournal and PetJournal.PetDisplay and PetJournal_UpdatePetDisplay then
        attached.pet = true
        companionBar(PetJournal.PetDisplay, "PetJournal_UpdatePetDisplay", function()
            local id = PetJournal.selectedPetID -- the summon spell
            return id, id and C_PetJournal.GetPetInfoBySpeciesID(id)
        end, 2)
    end
    local items = WardrobeCollectionFrame and WardrobeCollectionFrame.ItemsCollectionFrame
    if not attached.wardrobe and items and items.Models and items.UpdateItems then
        attached.wardrobe = true
        wardrobe = items
        hooksecurefunc(items, "UpdateItems", paintWardrobe)
    end
end

local events = CreateFrame("Frame")
events:RegisterEvent("PLAYER_LOGIN")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("PLAYER_ENTERING_WORLD")
events:RegisterEvent("CHAT_MSG_ADDON")
events:SetScript("OnEvent", function(_, event, prefix, message, _, sender)
    if event ~= "CHAT_MSG_ADDON" then
        local ok, err = pcall(attach)
        if not ok then say("|cffff4040" .. tostring(err) .. "|r") end
        -- messages sent while loading are lost, so ask a few seconds later
        events.ask = 5
        events:SetScript("OnUpdate", function(self, elapsed)
            self.ask = self.ask - elapsed
            if self.ask <= 0 then self:SetScript("OnUpdate", nil); send("gm") end
        end)
        return
    end
    if prefix ~= PREFIX or sender ~= UnitName("player") then return end
    local command, a, b, c, d, e, f, g = strsplit("\t", message)
    if command == "gm" then
        isGM = a == "1"
        paintWardrobe()
        paintAll()
    elseif command == "i" then
        local key = a .. ":" .. b
        data[key] = { state = tonumber(c), mode = tonumber(d), copper = tonumber(e), note = g or "" }
        isGM = f == "1"
        if editor and editor:IsShown() and key == editor.kind .. ":" .. editor.id and not editor.filled then
            editor.filled = true
            fillEditor()
        end
        for _, bar in ipairs(bars) do
            if bar.kind and bar.kind .. ":" .. bar.id == key then bar.waiting = nil end
        end
        paintAll()
    elseif command == "msg" then
        say(L.msg[a] or a)
    end
end)
