-- RebornBoatShop (SHIPA2): the shipwright's window. Talks to mod-reborn-boat (SHIPA1) over addon whispers.
-- Layout follows Codex's SHIPUI2A mock-ups. Prices, level, ownership and money come from the server only.

local PREFIX = "RBSHIP"
local ART = "Interface\\AddOns\\RebornBoatShop\\art\\"
local FONT = STANDARD_TEXT_FONT or "Fonts\\FRIZQT__.TTF"
local WIDTH, HEIGHT = 960, 540
local ROWS, ROW_H = 7, 35
local IMAGE_V = 356 / 512          -- the picture fills the top of a 512 x 512 texture

local STATIC = RebornBoatShopData  -- Data.lua: names, sizes, model paths by key
local BYKEY = {}
for _, s in ipairs(STATIC) do BYKEY[s.key] = s end

local L = {
    zh = {
        title = "造船师 · 购船图鉴", list = "船只目录", count = "%d 艘可浏览", all = "全部", owned = "已拥有", small = "小型",
        mid = "中型", large = "大型", sort = "排序", price = "价格", length = "长度", seats = "载客", wheel = "滚轮浏览全部船只",
        gold = "金", yard = "码", current = "当前", soon = "即将推出", info = "船只资料", size = "船体尺寸",
        cap = "可载人数", speed = "航行速度", level = "需要等级", sell = "单船售价", ref = "参考售价", state = "船只状态",
        people = "%d 人", times = "%.1f 倍", lv = "%d 级", wallet = "角色等级 %d    钱包 %s 金", buy = "购买此船",
        bought = "已经拥有", set = "设为当前船", summon = "召唤船只", dismiss = "收回船只", route = "查看航标",
        sCurrent = "当前使用", sOwned = "已拥有", sBuy = "可购买", sShort = "等级或金币不足", sSoon = "即将推出",
        sOff = "未连接服务器", empty = "这个分类里还没有船。", image = "图片", model = "3D 模型",
        hintImage = "静态预览图", hintModel = "左键拖动旋转 · 右键拖动平移 · 滚轮远近 · 双击复位",
        waiting = "正在向服务器要目录……", timeout = "服务器没有回应：请确认 SHIPA1 已编译、SQL 已执行。下面是本地参考资料。",
        ready = "购买前会再确认一次；价格与资格由服务器核对。", confirm = "花 %s 金购买「%s」吗？\n账号内所有角色都能使用。",
        yes = "购买", no = "取消", okBuy = "购买成功，已设为当前船。", okSet = "已设为当前船。", okDismiss = "船已收回。",
        routeSent = "世界地图和小地图上的红旗就是航标，方向也写在聊天框里。", noReply = "操作没有收到回应，请刷新。", refresh = "刷新",
        e = { LEVEL = "等级不够。", MONEY = "金币不够。", OWNED = "你已经拥有这艘船。", NOTOWNED = "请先购买并选择一艘船。",
              UNAVAILABLE = "这艘船还没有开放。", SUMMON = "召唤失败，原因见聊天框（需要面向足够深的水）。" },
        noModel = "这艘船的 3D 模型还没有移植，只能看图片。",
    },
    en = {
        title = "Shipwright - Boat Catalog", list = "Boats", count = "%d boats", all = "All", owned = "Owned",
        small = "Small", mid = "Medium", large = "Large", sort = "Sort", price = "Price", length = "Length",
        seats = "Seats", wheel = "Mouse wheel scrolls", gold = "g", yard = "yd", current = "Current", soon = "Soon",
        info = "Details", size = "Size", cap = "Capacity", speed = "Speed", level = "Level", sell = "Price",
        ref = "List price", state = "Status", people = "%d", times = "%.1fx", lv = "%d",
        wallet = "Level %d    Money %sg", buy = "Buy", bought = "Owned", set = "Make current", summon = "Summon",
        dismiss = "Put away", route = "Sea route", sCurrent = "In use", sOwned = "Owned", sBuy = "For sale",
        sShort = "Level or gold short", sSoon = "Coming soon", sOff = "Not connected", empty = "No boats here yet.",
        image = "Picture", model = "3D model", hintImage = "Still preview",
        hintModel = "Drag: rotate - right drag: move - wheel: distance - double click: reset",
        waiting = "Asking the server...", timeout = "No answer from the server (SHIPA1 built and SQL run?). Local data shown.",
        ready = "You confirm before buying; the server checks price and level.",
        confirm = "Pay %s gold for the %s?\nEvery character on the account can use it.", yes = "Buy", no = "Cancel",
        okBuy = "Bought and selected.", okSet = "Selected.", okDismiss = "Boat put away.",
        routeSent = "Red flags on the maps mark the buoys; see chat too.", noReply = "No reply; please refresh.", refresh = "Refresh",
        e = { LEVEL = "Your level is too low.", MONEY = "Not enough gold.", OWNED = "You already own it.",
              NOTOWNED = "Buy and select a boat first.", UNAVAILABLE = "This boat is not open yet.",
              SUMMON = "Could not summon; see chat (face deep enough water)." },
        noModel = "The 3D model is not imported yet.",
    },
}

-- NAVAL5A: upgrade page texts
local UX = {
    zh = {
        tabInfo = "资料", tabUp = "升级改装", upHull = "血量", upAtk = "攻击力(炮击)", upArmor = "护甲", upDodge = "闪避",
        upSpeed = "航行速度", upRam = "撞角", upRange = "射程", partNames = { "船炮", "船体护甲", "引擎风帆", "撞角" },
        armorVal = "%d%% 减伤", dodgeVal = "%d%% 几率躲开炮弹", ramVal = "%d 伤害 · 眩晕 %.1f 秒", rangeVal = "大炮 %d · 轻炮 %d 码",
        level = "%d / %d 级", maxed = "已满级", notOwned = "先购买这艘船，才能改装。",
        next0 = "下一级：炮击攻击 +%d%%，射程 +%d%%", next1 = "下一级：血量 +%d%%，护甲 +%d%%，闪避 +%d%%",
        next2 = "下一级：航行速度 +%d%%", next3 = "下一级：撞击伤害 +%d%%，眩晕 +%.1f 秒",
        up = "升级到 %d 级  ·  %d 金", upMoney = "钱包 %d 金", upAsk = "花 %d 金把「%s」的%s升到 %d 级吗？", upWait = "正在读取升级数据……",
        upDone = "升级完成。",
    },
    en = {
        tabInfo = "Details", tabUp = "Upgrades", upHull = "Hull", upAtk = "Shell damage", upArmor = "Armor", upDodge = "Dodge",
        upSpeed = "Speed", upRam = "Ram", upRange = "Range", partNames = { "Cannon", "Hull & armor", "Engine & sails", "Ram" },
        armorVal = "%d%% less damage", dodgeVal = "%d%% chance shells miss", ramVal = "%d damage - stun %.1f s", rangeVal = "Cannon %d - gun %d yd",
        level = "Lv %d / %d", maxed = "Maxed", notOwned = "Buy this boat first to upgrade it.",
        next0 = "Next: shell damage +%d%%, range +%d%%", next1 = "Next: hull +%d%%, armor +%d%%, dodge +%d%%",
        next2 = "Next: speed +%d%%", next3 = "Next: ram damage +%d%%, stun +%.1f s",
        up = "Upgrade to Lv %d - %dg", upMoney = "Money %dg", upAsk = "Pay %dg: %s - %s to level %d?", upWait = "Reading upgrade data...",
        upDone = "Upgraded.",
    },
}
for lang, set in pairs(UX) do
    for k, v in pairs(set) do L[lang][k] = v end
end

local up = { tab = "info", data = {}, asked = nil }      -- upgrade page state: data[boat id] = last UPG message
local DrawUpgrades                                       -- defined below, after the widgets exist

local db                                   -- saved variables
local frame, ui = nil, {}
local ships, byId = {}, {}                 -- what the list shows
local server = { live = false, money = 0, level = 0 }
local incoming
local selected                             -- key
local offset = 0
local jumpToCurrent = false             -- on opening: scroll the list to the boat in use once the server list arrives
local waitList, waitAction                 -- seconds left before giving up
local statusKey, statusBad = "waiting", false
local stage = "start"

local function T(k) return L[db and db.lang or "zh"][k] end
local function Red(msg) DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop|r " .. tostring(msg)) end

local function Name(s) return (db.lang == "en" and s.en or s.zh) or s.key end

local function Comma(n)
    local s = tostring(math.floor(n))
    while true do
        local out, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
        s = out
        if k == 0 then return s end
    end
end

local function StaticShips()
    ships, byId = {}, {}
    for _, s in ipairs(STATIC) do
        table.insert(ships, { key = s.key, zh = s.zh, en = s.en, id = s.id, gold = s.gold, level = s.level,
            seats = s.seats, speed = s.speed, len = s.len, wid = s.wid, hei = s.hei, entry = s.model and 1 or 0 })
    end
end

local function Selected()
    for _, s in ipairs(ships) do
        if s.key == selected then return s end
    end
end

local function Send(msg)
    SendAddonMessage(PREFIX, msg, "WHISPER", UnitName("player"))
end

local function Visible()
    local out = {}
    for _, s in ipairs(ships) do
        local f, keep = db.filter, true
        if f == "owned" then keep = s.owned
        elseif f == "small" then keep = s.len < 12
        elseif f == "mid" then keep = s.len >= 12 and s.len <= 30
        elseif f == "large" then keep = s.len > 30 end
        if keep then table.insert(out, s) end
    end
    local field = db.sort == "length" and "len" or db.sort == "seats" and "seats" or "gold"
    table.sort(out, function(a, b)
        if a[field] ~= b[field] then
            if db.desc then return a[field] > b[field] end
            return a[field] < b[field]
        end
        if a.len ~= b.len then return a.len < b.len end
        return a.id < b.id
    end)
    return out
end

---------------------------------------------------------------------------------------------------------------------
-- widgets

local function Box(parent, x, y, w, h, r, g, b, a, border)
    local f = CreateFrame("Frame", nil, parent)
    f:SetPoint("TOPLEFT", parent, "TOPLEFT", x, -y)
    f:SetWidth(w)
    f:SetHeight(h)
    f:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
    f:SetBackdropColor(r, g, b, a)
    border = border or { 0.45, 0.40, 0.28 }
    f:SetBackdropBorderColor(border[1], border[2], border[3], 0.9)
    return f
end

local COLORS = { pale = { 0.95, 0.91, 0.81 }, muted = { 0.67, 0.73, 0.76 }, gold = { 0.87, 0.72, 0.40 },
    green = { 0.60, 0.84, 0.67 }, red = { 0.94, 0.46, 0.41 } }

local function Paint(fs, color)
    local c = COLORS[color]
    fs:SetTextColor(c[1], c[2], c[3])
end

local function Text(parent, x, y, size, color, w, justify)
    local fs = parent:CreateFontString(nil, "OVERLAY")
    fs:SetFont(FONT, size)
    fs:SetPoint("TOPLEFT", parent, "TOPLEFT", x, -y)
    if w then
        fs:SetWidth(w)
        fs:SetHeight(size + 3)
    end
    fs:SetJustifyH(justify or "LEFT")
    Paint(fs, color or "pale")
    return fs
end

local function Skin(button, on, primary)
    if primary and on then
        button:SetBackdropColor(0.41, 0.28, 0.14, 1)
        button:SetBackdropBorderColor(0.87, 0.72, 0.40, 1)
    elseif on then
        button:SetBackdropColor(0.08, 0.20, 0.24, 1)
        button:SetBackdropBorderColor(0.41, 0.45, 0.41, 1)
    else
        button:SetBackdropColor(0.18, 0.22, 0.23, 0.95)
        button:SetBackdropBorderColor(0.35, 0.38, 0.37, 1)
    end
end

local function Button(parent, x, y, w, h, size, onClick)
    local b = CreateFrame("Button", nil, parent)
    b:SetPoint("TOPLEFT", parent, "TOPLEFT", x, -y)
    b:SetWidth(w)
    b:SetHeight(h)
    b:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
    b.label = b:CreateFontString(nil, "OVERLAY")
    b.label:SetFont(FONT, size or 12)
    b.label:SetPoint("CENTER", b, "CENTER", 0, 0)
    local hl = b:CreateTexture(nil, "HIGHLIGHT")
    hl:SetAllPoints(b)
    hl:SetTexture(1, 0.9, 0.6, 0.10)
    b.on = true
    b:SetScript("OnClick", function(self)
        if not self.on then return end
        PlaySound("igMainMenuOptionCheckBoxOn")
        local ok, err = pcall(onClick, self)
        if not ok then Red(err) end
    end)
    function b:State(on, primary)
        self.on = on and true or false
        Skin(self, self.on, primary)
        Paint(self.label, self.on and "pale" or "muted")
    end
    b:State(true)
    return b
end

---------------------------------------------------------------------------------------------------------------------
-- preview

local view = { facing = 0.6, x = 0, y = 0, z = 0 }

local function ModelReset()
    view.facing, view.x, view.y, view.z = 0.6, 0, 0, 0
end

local function ModelApply()
    local m = ui.model
    if not m then return end
    m:SetPosition(view.x, view.y, view.z)
    m:SetFacing(view.facing)
end

local function ModelLoad(s)
    local m = ui.model
    local info = BYKEY[s.key]
    local ok, err = pcall(function()
        m:ClearModel()
        m:SetModel(info.model)
        -- every hull is drawn at about the same size, however big it really is
        m:SetModelScale(math.min(1.6, 4 / math.max(1, info.native)))
        ModelApply()
    end)
    if not ok then Red(err) end
end

local function ShowPreview(s)
    local info = BYKEY[s.key]
    local has3d = info and info.model and true or false
    local use3d = has3d and db.view3d

    ui.viewImage:State(true, not use3d)
    ui.viewModel:State(has3d, use3d)

    if use3d then
        ui.picture:Hide()
        ui.model:Show()
        ui.drag:Show()
        if ui.loaded ~= s.key then
            ui.loaded = s.key
            ModelReset()
            ModelLoad(s)
        end
        ui.hint:SetText(T("hintModel"))
    else
        ui.model:Hide()
        ui.drag:Hide()
        ui.loaded = nil
        if info then
            ui.picture:SetTexture(ART .. s.key)
            ui.picture:Show()
        else
            ui.picture:Hide()
        end
        ui.hint:SetText(has3d and T("hintImage") or T("noModel"))
    end
end

---------------------------------------------------------------------------------------------------------------------
-- refresh

local function Status(key, bad)
    statusKey, statusBad = key, bad
    if not ui.status then return end
    local text = L[db.lang].e[key] or T(key) or key
    ui.status:SetText(text)
    Paint(ui.status, bad and "red" or "gold")
end

local function StateOf(s)
    if s.current then return "sCurrent", "green" end
    if s.owned then return "sOwned", "green" end
    if s.entry == 0 then return "sSoon", "gold" end
    if not server.live then return "sOff", "muted" end
    if server.level < s.level or server.money < s.gold * 10000 then return "sShort", "red" end
    return "sBuy", "gold"
end

local function RefreshBase()
    if not frame or not frame:IsShown() then return end

    ui.title:SetText(T("title"))
    ui.listTitle:SetText(T("list"))
    ui.listCount:SetText(string.format(T("count"), #ships))
    ui.lang.label:SetText(db.lang == "zh" and "EN" or "中文")
    ui.refresh.label:SetText(T("refresh"))
    for _, b in ipairs(ui.filters) do
        b.label:SetText(T(b.key))
        b:State(true, db.filter == b.key)
    end
    ui.sortTitle:SetText(T("sort"))
    for _, b in ipairs(ui.sorts) do
        local mark = db.sort == b.key and (db.desc and " ↓" or " ↑") or ""
        b.label:SetText(T(b.key) .. mark)
        b:State(true, db.sort == b.key)
    end
    ui.wheel:SetText(T("wheel"))

    local list = Visible()
    local found = false
    for _, s in ipairs(list) do
        if s.key == selected then found = true end
    end
    if not found then selected = list[1] and list[1].key or selected end

    local maxOffset = math.max(0, #list - ROWS)
    -- Just opened: jump at once to the boat in use. Before the server's list is here that is the one remembered from
    -- last time; when the real list arrives it is checked again.
    if jumpToCurrent then
        for i, s in ipairs(list) do
            if (server.live and s.current) or (not server.live and db and db.lastCurrent == s.key) then
                selected = s.key
                offset = math.max(0, math.min(maxOffset, i - 1 - math.floor(ROWS / 2)))
                break
            end
        end
        if server.live then jumpToCurrent = false end
    end
    offset = math.min(math.max(offset, 0), maxOffset)
    ui.slider.quiet = true
    ui.slider:SetMinMaxValues(0, maxOffset)
    ui.slider:SetValue(offset)
    ui.slider.quiet = false

    for i, row in ipairs(ui.rows) do
        local s = list[offset + i]
        if s then
            row.key = s.key
            row.name:SetText(Name(s))
            row.sub:SetText(string.format("%s %s · %.1f %s", Comma(s.gold), T("gold"), s.len, T("yard")))
            local tag, color = "", "gold"
            if s.current then tag, color = T("current"), "green"
            elseif s.owned then tag, color = T("owned"), "green"
            elseif s.entry == 0 then tag = T("soon") end
            row.tag:SetText(tag)
            Paint(row.tag, color)
            local active = s.key == selected
            row:SetBackdropColor(0.36, 0.25, 0.14, active and 1 or 0)
            row:SetBackdropBorderColor(0.87, 0.72, 0.40, active and 1 or 0)
            Paint(row.name, active and "pale" or "muted")
            Paint(row.sub, active and "gold" or "muted")
            row:Show()
        else
            row:Hide()
        end
    end
    if #list == 0 then ui.empty:SetText(T("empty")) else ui.empty:SetText("") end

    local s = Selected()
    if not s then return end

    ui.name:SetText(Name(s))
    ui.sub:SetText((db.lang == "en" and s.zh or s.en) or "")
    ui.viewImage.label:SetText(T("image"))
    ui.viewModel.label:SetText(T("model"))
    ShowPreview(s)

    ui.infoTitle:SetText(T("info"))
    local labels = { "size", "cap", "speed", "level", server.live and "sell" or "ref" }
    local values = {
        string.format("%.1f × %.1f × %.1f %s", s.len, s.wid, s.hei, T("yard")),
        string.format(T("people"), s.seats),
        string.format(T("times"), s.speed),
        string.format(T("lv"), s.level),
        Comma(s.gold) .. " " .. T("gold"),
    }
    for i, f in ipairs(ui.fields) do
        f.label:SetText(T(labels[i]))
        f.value:SetText(values[i])
        Paint(f.value, "pale")
    end
    if server.live and not s.owned then
        if server.level < s.level then Paint(ui.fields[4].value, "red") end
        if server.money < s.gold * 10000 then Paint(ui.fields[5].value, "red") end
    end

    local state, color = StateOf(s)
    ui.stateTitle:SetText(T("state"))
    ui.stateValue:SetText(T(state))
    Paint(ui.stateValue, color)
    if server.live then
        ui.wallet:SetText(string.format(T("wallet"), server.level, Comma(server.money / 10000)))
    else
        ui.wallet:SetText("")
    end

    local idle = server.live and not waitAction and not waitList
    local anyCurrent = false
    for _, x in ipairs(ships) do
        if x.current then anyCurrent = true end
    end

    ui.buy.label:SetText(s.owned and T("bought") or T("buy"))
    ui.buy:State(idle and state == "sBuy" and BYKEY[s.key], true)
    ui.set.label:SetText(T("set"))
    ui.set:State(idle and s.owned and not s.current and s.entry ~= 0, true)
    ui.summon.label:SetText(T("summon"))
    ui.summon:State(idle and anyCurrent)
    ui.dismiss.label:SetText(T("dismiss"))
    ui.dismiss:State(server.live)
    ui.route.label:SetText(T("route"))
    ui.route:State(server.live)

    Status(statusKey, statusBad)
end

local function Refresh()
    RefreshBase()
    if DrawUpgrades and frame and frame:IsShown() then DrawUpgrades() end
end

local function RequestList()
    waitList = 5
    incoming = nil
    Send("LIST")
end

local function Action(msg)
    if waitAction then return end
    waitAction = 5
    Send(msg)
    Refresh()
end

---------------------------------------------------------------------------------------------------------------------
-- window

local function Popup()
    local s = Selected()
    if not s then return end
    local dialog = StaticPopupDialogs["REBORNBOATSHOP_BUY"]
    dialog.button1, dialog.button2 = T("yes"), T("no")
    dialog.text = string.format(T("confirm"), Comma(s.gold), Name(s))
    local shown = StaticPopup_Show("REBORNBOATSHOP_BUY")
    if shown then
        shown.data = s.id
        shown:SetFrameStrata("TOOLTIP")
        shown:Raise()
    end
end

local MIN_SCALE = 0.5

local function MaxScale()
    return math.max(MIN_SCALE, math.min(1.6, UIParent:GetWidth() / WIDTH, UIParent:GetHeight() / HEIGHT))
end

local function FitScale()
    return math.min(1, (UIParent:GetWidth() - 20) / WIDTH, (UIParent:GetHeight() - 20) / HEIGHT)
end

-- Top-left corner of the window in UIParent units (nil before the client has placed it).
local function Corner()
    local left, top = frame:GetLeft(), frame:GetTop()
    if not left or not top then return end
    local ratio = frame:GetEffectiveScale() / UIParent:GetEffectiveScale()
    return left * ratio, top * ratio
end

-- Scale and place the window; x, y is where its top-left corner goes. Without them it keeps its saved spot.
local function Place(scale, x, y)
    scale = math.max(MIN_SCALE, math.min(MaxScale(), scale))
    frame:SetScale(scale)
    x, y = x or db.x, y or db.y
    frame:ClearAllPoints()
    if x and y then
        frame:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", x / scale, y / scale)
    else
        frame:SetPoint("CENTER", UIParent, "CENTER", 0, 0)
    end
end

local function ApplyScale()
    Place(db.scale or FitScale())
end

local function Remember()
    local x, y = Corner()
    if x then db.x, db.y = x, y end
end

local function Resize(scale)
    local x, y = Corner()
    scale = math.max(MIN_SCALE, math.min(MaxScale(), scale))
    db.scale = scale
    Place(scale, x, y)
    if x then db.x, db.y = x, y end
end

local function Build()
    stage = "frame"
    frame = CreateFrame("Frame", "RebornBoatShopFrame", UIParent)
    frame:Hide()
    frame:SetWidth(WIDTH)
    frame:SetHeight(HEIGHT)
    frame:SetPoint("CENTER", UIParent, "CENTER", 0, 0)
    frame:SetFrameStrata("FULLSCREEN_DIALOG")
    frame:SetToplevel(true)
    frame:SetClampedToScreen(true)
    frame:EnableMouse(true)
    frame:SetMovable(true)
    tinsert(UISpecialFrames, "RebornBoatShopFrame")

    local bg = frame:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints(frame)
    bg:SetTexture(ART .. "dock")
    local edge = Box(frame, 0, 0, WIDTH, HEIGHT, 0.02, 0.05, 0.09, 0.45, { 0.75, 0.59, 0.33 })

    stage = "header"
    local header = Box(edge, 10, 9, 940, 53, 0.02, 0.07, 0.11, 0.93)
    header:EnableMouse(true)
    header:RegisterForDrag("LeftButton")
    header:SetScript("OnDragStart", function() frame:StartMoving() end)
    header:SetScript("OnDragStop", function()
        frame:StopMovingOrSizing()
        Remember()
    end)
    ui.title = Text(header, 20, 14, 23, "pale", 460)

    local close = Button(header, 900, 12, 30, 28, 16, function() frame:Hide() end)
    close.label:SetText("×")
    ui.lang = Button(header, 840, 12, 52, 28, 12, function()
        db.lang = db.lang == "zh" and "en" or "zh"
        StaticPopup_Hide("REBORNBOATSHOP_BUY")
        Refresh()
    end)
    local bigger = Button(header, 804, 12, 28, 28, 14, function()
        Resize(frame:GetScale() + 0.1)
        ui.loaded = nil
        Refresh()
    end)
    bigger.label:SetText("+")
    local smaller = Button(header, 772, 12, 28, 28, 14, function()
        Resize(frame:GetScale() - 0.1)
        ui.loaded = nil
        Refresh()
    end)
    smaller.label:SetText("-")
    ui.refresh = Button(header, 698, 12, 66, 28, 12, function()
        Status("waiting")
        RequestList()
        Refresh()
    end)

    stage = "list"
    local left = Box(edge, 22, 72, 208, 456, 0.03, 0.10, 0.14, 0.95)
    ui.listTitle = Text(left, 12, 10, 16, "gold", 180)
    ui.listCount = Text(left, 12, 32, 10, "muted", 180)
    ui.filters = {}
    local spots = { { "all", 10, 50, 52 }, { "owned", 66, 50, 68 }, { "small", 138, 50, 60 },
        { "mid", 10, 76, 52 }, { "large", 66, 76, 68 } }
    for _, p in ipairs(spots) do
        local b = Button(left, p[2], p[3], p[4], 22, 11, function(self)
            db.filter = self.key
            offset = 0
            Refresh()
        end)
        b.key = p[1]
        table.insert(ui.filters, b)
    end
    ui.sortTitle = Text(left, 10, 108, 10, "muted", 32)
    ui.sorts = {}
    for i, key in ipairs({ "price", "length", "seats" }) do
        local b = Button(left, 44 + (i - 1) * 52, 103, 50, 22, 10, function(self)
            if db.sort == self.key then db.desc = not db.desc else db.sort, db.desc = self.key, false end
            offset = 0
            Refresh()
        end)
        b.key = key
        table.insert(ui.sorts, b)
    end

    local well = Box(left, 8, 132, 192, ROWS * ROW_H + 8, 0.02, 0.08, 0.11, 0.95)
    well:EnableMouseWheel(true)
    local function Scroll(_, delta)
        offset = offset - delta * 2
        Refresh()
    end
    well:SetScript("OnMouseWheel", Scroll)
    ui.empty = Text(well, 10, 14, 11, "muted", 165)
    ui.rows = {}
    for i = 1, ROWS do
        local row = CreateFrame("Button", nil, well)
        row:SetPoint("TOPLEFT", well, "TOPLEFT", 4, -4 - (i - 1) * ROW_H)
        row:SetWidth(172)
        row:SetHeight(ROW_H - 2)
        row:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
        row.name = Text(row, 6, 3, 12, "muted", 116)
        row.sub = Text(row, 6, 18, 11, "muted", 116)
        row.tag = Text(row, 122, 3, 9, "gold", 46, "RIGHT")
        row:SetScript("OnClick", function(self)
            selected = self.key
            up.asked = nil
            StaticPopup_Hide("REBORNBOATSHOP_BUY")
            local ok, err = pcall(Refresh)
            if not ok then Red(err) end
        end)
        row:EnableMouseWheel(true)
        row:SetScript("OnMouseWheel", Scroll)
        ui.rows[i] = row
    end

    local slider = CreateFrame("Slider", nil, well)
    slider:SetPoint("TOPLEFT", well, "TOPLEFT", 179, -4)
    slider:SetWidth(9)
    slider:SetHeight(ROWS * ROW_H)
    slider:SetOrientation("VERTICAL")
    slider:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8" })
    slider:SetBackdropColor(0.11, 0.17, 0.19, 1)
    local thumb = slider:CreateTexture(nil, "OVERLAY")
    thumb:SetTexture(0.59, 0.49, 0.32, 1)
    thumb:SetWidth(9)
    thumb:SetHeight(40)
    slider:SetThumbTexture(thumb)
    slider:SetMinMaxValues(0, 0)
    slider:SetValueStep(1)
    slider:SetValue(0)
    slider:SetScript("OnValueChanged", function(self, value)
        if self.quiet then return end
        offset = math.floor(value + 0.5)
        Refresh()
    end)
    ui.slider = slider
    ui.wheel = Text(left, 12, 437, 10, "muted", 184)

    stage = "preview"
    local mid = Box(edge, 240, 72, 398, 456, 0.02, 0.08, 0.13, 0.93)
    ui.name = Text(mid, 16, 12, 18, "pale", 366)
    ui.sub = Text(mid, 17, 38, 11, "muted", 200)
    ui.viewImage = Button(mid, 250, 36, 62, 20, 10, function()
        db.view3d = false
        Refresh()
    end)
    ui.viewModel = Button(mid, 316, 36, 68, 20, 10, function()
        db.view3d = true
        Refresh()
    end)

    local stageBox = Box(mid, 12, 62, 374, 300, 0.02, 0.07, 0.11, 0.96)
    ui.picture = stageBox:CreateTexture(nil, "ARTWORK")
    ui.picture:SetPoint("CENTER", stageBox, "CENTER", 0, 0)
    ui.picture:SetWidth(368)
    ui.picture:SetHeight(256)
    ui.picture:SetTexCoord(0, 1, 0, IMAGE_V)

    ui.model = CreateFrame("PlayerModel", nil, stageBox)
    ui.model:SetPoint("TOPLEFT", stageBox, "TOPLEFT", 2, -2)
    ui.model:SetPoint("BOTTOMRIGHT", stageBox, "BOTTOMRIGHT", -2, 2)
    ui.model:Hide()

    local drag = CreateFrame("Button", nil, stageBox)
    drag:SetAllPoints(stageBox)
    drag:SetFrameLevel(ui.model:GetFrameLevel() + 2)
    drag:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    drag:EnableMouseWheel(true)
    drag:Hide()
    drag:SetScript("OnMouseDown", function(self, button)
        self.button = button
        self.cx, self.cy = GetCursorPosition()
    end)
    drag:SetScript("OnMouseUp", function(self) self.button = nil end)
    drag:SetScript("OnHide", function(self) self.button = nil end)
    drag:SetScript("OnUpdate", function(self)
        if not self.button then return end
        local x, y = GetCursorPosition()
        local dx, dy = x - self.cx, y - self.cy
        self.cx, self.cy = x, y
        if dx == 0 and dy == 0 then return end
        if self.button == "LeftButton" then
            view.facing = view.facing + dx * 0.012
        else
            view.y = view.y + dx * 0.008
            view.z = view.z + dy * 0.008
        end
        ModelApply()
    end)
    drag:SetScript("OnMouseWheel", function(_, delta)
        view.x = math.max(-60, math.min(8, view.x + delta * 0.6))
        ModelApply()
    end)
    drag:SetScript("OnDoubleClick", function()
        ModelReset()
        ModelApply()
    end)
    ui.drag = drag

    ui.hint = Text(mid, 16, 370, 10, "muted", 366)
    ui.status = mid:CreateFontString(nil, "OVERLAY")
    ui.status:SetFont(FONT, 12)
    ui.status:SetPoint("TOPLEFT", mid, "TOPLEFT", 16, -396)
    ui.status:SetWidth(366)
    ui.status:SetHeight(48)
    ui.status:SetJustifyH("LEFT")
    ui.status:SetJustifyV("TOP")

    stage = "details"
    local right = Box(edge, 648, 72, 290, 456, 0.04, 0.09, 0.14, 0.96, { 0.56, 0.45, 0.28 })
    ui.infoTitle = Text(right, 16, 12, 17, "gold", 150)
    local line = right:CreateTexture(nil, "ARTWORK")
    line:SetTexture(0.60, 0.49, 0.30, 1)
    line:SetPoint("TOPLEFT", right, "TOPLEFT", 16, -40)
    line:SetWidth(258)
    line:SetHeight(1)
    ui.fields = {}
    for i = 1, 5 do
        local y = 56 + (i - 1) * 34
        ui.fields[i] = { label = Text(right, 16, y, 12, "muted", 92), value = Text(right, 112, y, 12, "pale", 164) }
    end
    local coin = right:CreateTexture(nil, "ARTWORK")
    ui.coin = coin
    coin:SetTexture("Interface\\MoneyFrame\\UI-GoldIcon")
    coin:SetWidth(13)
    coin:SetHeight(13)
    coin:SetPoint("TOPLEFT", right, "TOPLEFT", 94, -192)

    local line2 = right:CreateTexture(nil, "ARTWORK")
    ui.line2 = line2
    line2:SetTexture(0.42, 0.36, 0.25, 1)
    line2:SetPoint("TOPLEFT", right, "TOPLEFT", 16, -228)
    line2:SetWidth(258)
    line2:SetHeight(1)
    ui.stateTitle = Text(right, 16, 242, 12, "muted", 92)
    ui.stateValue = Text(right, 112, 241, 13, "gold", 164)
    ui.wallet = Text(right, 16, 266, 11, "muted", 260)

    ui.buy = Button(right, 16, 296, 125, 30, 12, Popup)
    ui.set = Button(right, 149, 296, 125, 30, 12, function()
        local s = Selected()
        if s then Action("SET\t" .. s.id) end
    end)
    ui.summon = Button(right, 16, 334, 125, 30, 12, function() Action("SUMMON") end)
    ui.dismiss = Button(right, 149, 334, 125, 30, 12, function() Action("DISMISS") end)
    ui.route = Button(right, 16, 372, 258, 30, 12, function()
        Send("ROUTE")
        Status("routeSent")
    end)

    stage = "upgrade"
    ui.right = right
    ui.tabInfo = Button(right, 168, 10, 50, 22, 11, function() up.tab = "info"; Refresh() end)
    ui.tabUp = Button(right, 222, 10, 56, 22, 11, function() up.tab = "up"; Refresh() end)
    local page = CreateFrame("Frame", nil, right)
    page:SetPoint("TOPLEFT", right, "TOPLEFT", 0, -44)
    page:SetWidth(290)
    page:SetHeight(410)
    page:Hide()
    ui.up = page
    ui.upStats = {}
    for i = 1, 7 do
        local y = 4 + (i - 1) * 17
        ui.upStats[i] = { label = Text(page, 16, y, 11, "muted", 84), value = Text(page, 100, y, 11, "pale", 176) }
    end
    local sep = page:CreateTexture(nil, "ARTWORK")
    sep:SetTexture(0.42, 0.36, 0.25, 1)
    sep:SetPoint("TOPLEFT", page, "TOPLEFT", 16, -128)
    sep:SetWidth(258)
    sep:SetHeight(1)
    ui.upRows = {}
    for part = 1, 4 do
        local y = 136 + (part - 1) * 62
        local row = {}
        row.name = Text(page, 16, y, 12, "gold", 150)
        row.level = Text(page, 150, y, 11, "pale", 124, "RIGHT")
        row.next = Text(page, 16, y + 16, 10, "muted", 258)
        row.button = Button(page, 16, y + 32, 258, 22, 11, function()
            local s = Selected()
            local data = s and up.data[s.id]
            if not s or not data then return end
            local level = data.levels[part]
            local price = data.prices[part]
            if price <= 0 then return end
            local shown
            if (data.money or 0) < price then
                -- not enough gold: say so, in a popup above the shop window
                local en = db.lang == "en"
                StaticPopupDialogs["REBORNBOATSHOP_NOGOLD"].text = string.format(
                    en and "Not enough gold: this upgrade costs %dg, you have %dg." or "金币不足：这次升级需要 %d 金，你只有 %d 金。",
                    price, data.money or 0)
                shown = StaticPopup_Show("REBORNBOATSHOP_NOGOLD")
            else
                ui.upAskData = { id = s.id, part = part - 1 }
                local boatName = (db.lang == "en") and s.en or s.zh
                StaticPopupDialogs["REBORNBOATSHOP_UPGRADE"].text = string.format(T("upAsk"), price, boatName, T("partNames")[part], level + 1)
                shown = StaticPopup_Show("REBORNBOATSHOP_UPGRADE")
            end
            -- the shop window is FULLSCREEN_DIALOG, a stock popup is DIALOG: lift it above the window
            if shown then shown:SetFrameStrata("TOOLTIP"); shown:Raise() end
        end)
        ui.upRows[part] = row
    end
    ui.upMoney = Text(page, 16, 388, 11, "muted", 258)
    ui.upNote = Text(page, 16, 388, 11, "red", 258)
    ui.upNote:Hide()

    stage = "grip"
    -- drag the bottom-right corner to enlarge or shrink the whole window; double click puts it back
    local grip = CreateFrame("Button", nil, frame)
    grip:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -1, 1)
    grip:SetWidth(18)
    grip:SetHeight(18)
    grip:SetFrameLevel(frame:GetFrameLevel() + 20)
    grip:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
    grip:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
    grip:SetPushedTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Down")
    local function Release(self)
        if not self.x then return end
        self.x, self.y = nil, nil
        ui.loaded = nil          -- the 3D model must be loaded again at the new size
        Refresh()
    end
    grip:SetScript("OnMouseDown", function(self, button)
        if button ~= "LeftButton" then return end
        self.x, self.y = Corner()
    end)
    grip:SetScript("OnMouseUp", Release)
    grip:SetScript("OnHide", function(self) self.x, self.y = nil, nil end)
    grip:SetScript("OnUpdate", function(self)
        if not self.x then return end
        if IsMouseButtonDown and not IsMouseButtonDown("LeftButton") then
            Release(self)
            return
        end
        local cx, cy = GetCursorPosition()
        local ui_scale = UIParent:GetEffectiveScale()
        local scale = math.max((cx / ui_scale - self.x) / WIDTH, (self.y - cy / ui_scale) / HEIGHT)
        scale = math.max(MIN_SCALE, math.min(MaxScale(), scale))
        db.scale, db.x, db.y = scale, self.x, self.y
        Place(scale, self.x, self.y)
    end)
    grip:SetScript("OnDoubleClick", function()
        db.scale, db.x, db.y = nil, nil, nil
        ApplyScale()
        ui.loaded = nil
        Refresh()
    end)
    ui.grip = grip

    stage = "scripts"
    StaticPopupDialogs["REBORNBOATSHOP_UPGRADE"] = {
        text = "", button1 = "OK", button2 = "Cancel", timeout = 0, whileDead = 1, hideOnEscape = 1,
        OnAccept = function()
            local d = ui.upAskData
            if d then Send("UPGBUY\t" .. d.id .. "\t" .. d.part) end
        end,
        OnHide = function(self) self:SetFrameStrata("DIALOG") end,
    }
    StaticPopupDialogs["REBORNBOATSHOP_NOGOLD"] = {
        text = "", button1 = "OK", timeout = 0, whileDead = 1, hideOnEscape = 1,
        OnHide = function(self) self:SetFrameStrata("DIALOG") end,
    }
    StaticPopupDialogs["REBORNBOATSHOP_BUY"] = {
        text = "", button1 = "OK", button2 = "Cancel", timeout = 0, whileDead = 1, hideOnEscape = 1,
        OnAccept = function(self)
            if self.data then Action("BUY\t" .. self.data) end
        end,
        OnHide = function(self) self:SetFrameStrata("DIALOG") end,
    }
    frame:SetScript("OnShow", function(self)
        self:Raise()
        jumpToCurrent = true
        up.tab, up.asked, up.data = "info", nil, {}
        ui.loaded = nil
        waitAction = nil
        server.live = false
        StaticShips()
        Status("waiting")
        RequestList()
        Refresh()
    end)
    frame:SetScript("OnHide", function()
        StaticPopup_Hide("REBORNBOATSHOP_BUY")
        ui.drag.button = nil
        waitList, waitAction = nil, nil
    end)
    frame:SetScript("OnUpdate", function(_, elapsed)
        if waitList then
            waitList = waitList - elapsed
            if waitList <= 0 then
                waitList = nil
                incoming = nil
                if not server.live then Status("timeout", true) else Status("noReply", true) end
                Refresh()
            end
        end
        if waitAction then
            waitAction = waitAction - elapsed
            if waitAction <= 0 then
                waitAction = nil
                Status("noReply", true)
                Refresh()
            end
        end
    end)
    ApplyScale()
    stage = "done"
end

local function Open()
    if stage ~= "done" then
        Red("界面没有建成，停在: " .. stage)
        return
    end
    if frame:IsShown() then
        RequestList()
    else
        frame:Show()
    end
end

function RebornBoatShop_Toggle()
    if frame and frame:IsShown() then frame:Hide() else Open() end
end

---------------------------------------------------------------------------------------------------------------------
-- upgrade page

local function Pct(n) return string.format("%d", n) end

function DrawUpgrades()
    if not ui.up then return end
    local showUp = up.tab == "up"
    -- info widgets
    for _, f in ipairs(ui.fields) do
        if showUp then f.label:Hide(); f.value:Hide() else f.label:Show(); f.value:Show() end
    end
    for _, w in ipairs({ ui.coin, ui.line2, ui.stateTitle, ui.stateValue, ui.wallet, ui.buy, ui.set, ui.summon, ui.dismiss, ui.route }) do
        if showUp then w:Hide() else w:Show() end
    end
    ui.tabInfo.label:SetText(T("tabInfo"))
    ui.tabUp.label:SetText(T("tabUp"))
    ui.tabInfo:State(true, not showUp)
    ui.tabUp:State(true, showUp)
    if not showUp then
        ui.up:Hide()
        ui.infoTitle:SetText(T("info"))
        return
    end
    ui.up:Show()
    ui.infoTitle:SetText(T("tabUp"))

    local s = Selected()
    if not s then return end
    local data = up.data[s.id]
    if up.asked ~= s.id or not data then
        if up.asked ~= s.id and server.live then
            up.asked = s.id
            Send("UPG\t" .. s.id)
        end
    end
    if not data then
        for i = 1, 7 do ui.upStats[i].label:SetText(""); ui.upStats[i].value:SetText("") end
        for part = 1, 4 do
            local r = ui.upRows[part]
            r.name:SetText(""); r.level:SetText(""); r.next:SetText(""); r.button:Hide()
        end
        ui.upMoney:SetText(T("upWait"))
        return
    end

    local names = { T("upHull"), T("upAtk"), T("upArmor"), T("upDodge"), T("upSpeed"), T("upRam"), T("upRange") }
    local values = {
        string.format("%d", data.hp), string.format("%d", data.attack), string.format(T("armorVal"), data.armor),
        string.format(T("dodgeVal"), data.dodge), string.format(T("times"), data.speed / 10),
        string.format(T("ramVal"), data.ram, data.stun / 1000), string.format(T("rangeVal"), data.range, data.gun),
    }
    for i = 1, 7 do
        ui.upStats[i].label:SetText(names[i])
        ui.upStats[i].value:SetText(values[i])
    end
    local st = data.steps
    local nexts = {
        string.format(T("next0"), st.atk, st.range),
        string.format(T("next1"), st.hp, st.armor, st.dodge),
        string.format(T("next2"), st.sail),
        string.format(T("next3"), st.ramDmg, st.stun / 1000),
    }
    for part = 1, 4 do
        local r = ui.upRows[part]
        r.name:SetText(T("partNames")[part])
        r.level:SetText(string.format(T("level"), data.levels[part], 5))
        local price = data.prices[part]
        r.button:Show()
        if not data.owned then
            r.next:SetText(T("notOwned"))
            r.button.label:SetText("-")
            r.button:State(false)
        elseif price <= 0 then
            r.next:SetText(T("maxed"))
            r.button.label:SetText(T("maxed"))
            r.button:State(false)
        else
            r.next:SetText(nexts[part])
            r.button.label:SetText(string.format(T("up"), data.levels[part] + 1, price))
            r.button:State(true, data.money >= price)      -- always clickable: too poor gets a message, not silence
        end
    end
    ui.upMoney:SetText(string.format(T("upMoney"), data.money))
end

---------------------------------------------------------------------------------------------------------------------
-- server messages

local function Split(text)
    local out = {}
    for part in (text .. "\t"):gmatch("([^\t]*)\t") do table.insert(out, part) end
    return out
end

local function OnServer(msg)
    local p = Split(msg)
    local verb = p[1]
    if p[2] == "FLOAT" and (verb == "OK" or verb == "ERR") then
        -- the boat button is used with the window closed, so answer in chat
        local zh = not db or db.lang ~= "en"
        DEFAULT_CHAT_FRAME:AddMessage(verb == "OK"
            and (zh and "船只复位中，几秒后回到水面。" or "Bringing your boat back to the surface.")
            or (zh and "无法复位：你要活着、在自己的船上，并且船在水域里。" or "Cannot do that here: be alive, aboard your own boat, on water."))
    elseif verb == "OPEN" then
        Open()
    elseif verb == "BEGIN" then
        incoming = { count = tonumber(p[2]) or 0, list = {} }
    elseif verb == "SHIP" and incoming then
        local key = p[3]
        local info = BYKEY[key]
        table.insert(incoming.list, {
            id = tonumber(p[2]) or 0, key = key, zh = info and info.zh or key, en = info and info.en or key,
            entry = (tonumber(p[14]) == 1) and (tonumber(p[4]) or 0) or 0,
            gold = tonumber(p[5]) or 0, level = tonumber(p[6]) or 1, seats = tonumber(p[7]) or 1,
            speed = (tonumber(p[8]) or 10) / 10, len = (tonumber(p[9]) or 0) / 10,
            wid = (tonumber(p[10]) or 0) / 10, hei = (tonumber(p[11]) or 0) / 10,
            owned = p[12] == "1", current = p[13] == "1",
        })
    elseif verb == "END" and incoming then
        if #incoming.list ~= incoming.count then
            incoming = nil
            Status("noReply", true)
        else
            ships = incoming.list
            incoming = nil
            for _, boat in ipairs(ships) do
                if boat.current and db then db.lastCurrent = boat.key end
            end
            server.live = true
            server.money = tonumber(p[2]) or 0
            server.level = tonumber(p[3]) or 0
            waitList, waitAction = nil, nil
            if statusKey == "waiting" or statusKey == "timeout" or statusKey == "noReply" then Status("ready") end
        end
        Refresh()
    elseif verb == "UPG" then
        -- the server echoes our own request back (UPG<TAB>id, no stats); only the full reply has 29 fields
        local id = tonumber(p[2])
        if id and #p >= 29 then
            local n = function(i) return tonumber(p[i]) or 0 end
            up.data[id] = {
                owned = p[3] == "1", levels = { n(4), n(5), n(6), n(7) }, prices = { n(8), n(9), n(10), n(11) },
                hp = n(12), attack = n(13), armor = n(14), dodge = n(15), speed = n(16), ram = n(17), stun = n(18),
                range = n(19), gun = n(20), money = n(21),
                steps = { hp = n(22), armor = n(23), dodge = n(24), atk = n(25), range = n(26), sail = n(27), ramDmg = n(28), stun = n(29) },
            }
            Refresh()
        end
    elseif verb == "OK" and p[2] == "UPGBUY" then
        up.asked = nil          -- the fresh UPG message came with it
        Refresh()
    elseif verb == "OK" then
        waitAction = nil
        if p[2] == "SUMMON" then
            if frame then frame:Hide() end
            return
        end
        Status(p[2] == "BUY" and "okBuy" or p[2] == "SET" and "okSet" or "okDismiss")
        Refresh()
    elseif verb == "ERR" then
        waitAction = nil
        Status(p[2] or "noReply", true)
        if p[2] ~= "SUMMON" then RequestList() end
        Refresh()
    end
end

---------------------------------------------------------------------------------------------------------------------
-- "back to the surface": a button above the vehicle bar's leave arrow, shown only on our boats

local floatButton

local function OnBoat()
    local guid = UnitGUID("vehicle")
    local entry = guid and tonumber(guid:sub(7, 12), 16)
    return entry ~= nil and entry >= 9190000 and entry < 9190100
end

local VEHICLE_ART = "Interface\\Vehicles\\UI-Vehicles-Button-"

local function MakeFloatButton()
    -- the vehicle bar's own up-arrow button, so it matches the arrows already there
    local btn = CreateFrame("Button", "RebornBoatFloatButton", UIParent)
    btn:SetWidth(34)
    btn:SetHeight(32)
    btn:SetFrameStrata("HIGH")
    btn:SetNormalTexture(VEHICLE_ART .. "Pitch-Up")
    btn:SetPushedTexture(VEHICLE_ART .. "Pitch-Down")
    btn:GetNormalTexture():SetTexCoord(0.21875, 0.765625, 0.234375, 0.78125)
    btn:GetPushedTexture():SetTexCoord(0.21875, 0.765625, 0.234375, 0.78125)
    btn:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
    btn:SetScript("OnClick", function() Send("FLOAT") end)
    btn:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        GameTooltip:AddLine("复位 · Refloat")
        GameTooltip:AddLine("船沉到水下或位置不对时，把船放回水面。", 1, 1, 1)
        GameTooltip:AddLine("Puts a sunken or misplaced boat back on the water.", 0.75, 0.75, 0.75)
        GameTooltip:Show()
    end)
    btn:SetScript("OnLeave", function() GameTooltip:Hide() end)
    return btn
end

-- The rested-XP marker belongs to the experience bar under the vehicle bar, but draws above it and covers
-- the "aim down" arrow. Keep it away while sailing and give it back afterwards.
local hidTick = false

local function UpdateRestedTick(sailing)
    local tick = ExhaustionTick
    if not tick then return end
    if sailing then
        if tick:IsShown() then
            hidTick = true
            tick:Hide()
        end
    elseif hidTick then
        hidTick = false
        tick:Show()
    end
end

local function UpdateFloatButton()
    UpdateRestedTick(OnBoat())
    if not OnBoat() then
        if floatButton then floatButton:Hide() end
        return
    end
    floatButton = floatButton or MakeFloatButton()
    floatButton:ClearAllPoints()
    local leave = VehicleMenuBarLeaveButton
    if leave and leave:IsVisible() then
        floatButton:SetPoint("LEFT", leave, "RIGHT", 4, 0)
    else
        floatButton:SetPoint("BOTTOM", UIParent, "BOTTOM", 260, 140)
    end
    floatButton:Show()
end

local watch = CreateFrame("Frame")
local since = 0
watch:SetScript("OnUpdate", function(_, elapsed)
    since = since + elapsed
    if since < 0.5 then return end
    since = 0
    local ok, err = pcall(UpdateFloatButton)
    if not ok then
        watch:SetScript("OnUpdate", nil)
        Red(err)
    end
end)

local events = CreateFrame("Frame")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("CHAT_MSG_ADDON")
events:SetScript("OnEvent", function(_, event, a1, a2, _, a4)
    if event == "ADDON_LOADED" and a1 == "RebornBoatShop" then
        RebornBoatShopDB = RebornBoatShopDB or {}
        db = RebornBoatShopDB
        db.lang = db.lang or "zh"
        db.filter = db.filter or "all"
        db.sort = db.sort or "price"
        StaticShips()
        local ok, err = pcall(Build)
        if not ok then Red("建造失败(" .. stage .. "): " .. tostring(err)) end
    elseif event == "CHAT_MSG_ADDON" and a1 == PREFIX and db and a4 == UnitName("player") then
        -- our own requests echo back here too; OnServer ignores their first words
        local ok, err = pcall(OnServer, a2 or "")
        if not ok then Red(err) end
    end
end)

SLASH_REBORNBOATSHOP1 = "/boatshop"
SlashCmdList["REBORNBOATSHOP"] = function(text)
    if text == "cam" then
        DEFAULT_CHAT_FRAME:AddMessage(string.format("RebornBoatShop %s: facing %.2f  x %.2f  y %.2f  z %.2f",
            tostring(selected), view.facing, view.x, view.y, view.z))
        return
    end
    RebornBoatShop_Toggle()
end
