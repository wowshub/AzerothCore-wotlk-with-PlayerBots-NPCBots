-- RebornBoatShop (NAVALPVP1A): the sea PVP icon beside the expedition (PVE) icon, and its small menu.
-- The buttons only send what a captain could type: .boat duel, .boat pvp [on|off] (ranking: Rank.lua); surrender is the client's CancelDuel().
-- Drag the icon to move it. Menu: drag to move, bottom-right corner to scale, double-click the corner to reset,
-- Esc or the x closes. /pvpsea opens the menu, /pvpsea reset puts icon and menu back.

local PREFIX = "RBSHIP"
local K = RebornBoatSkin                        -- shared frame helpers from Expedition.lua
if not K then return end

local L = {
    zh = {
        name = "海上对决", crumb = "海战 PVP  /  NAVAL PVP", title = "海上对决", sub = "先点选对方的人或船，再发起决斗。",
        target = "当前目标：%s", notarget = "还没有选中对手",
        duel = "发起船决斗", duelDesc = "对方也要在驾船 · 两船 120 码以内",
        quit = "认输 / 取消决斗", quitDesc = "和普通决斗的认输一样",
        zone = "阵营海战战区", zoneDesc = "在聊天框里显示位置和是否开放",
        rank = "战绩排行", rankDesc = "打开排行榜：击沉、连胜、决斗",
        gmon = "开放战区 (GM)", gmoff = "关闭战区 (GM)", queue = "海战竞技场 1v1/2v2/5v5", ask = "邀请目标进竞技场",
        hint = "Esc 或 × 关闭 · 拖动移动 · 右下角缩放", tip = "点击打开决斗菜单", move = "按住左键可拖动位置", lang = "EN",
        reset = "海上对决图标和菜单已复位。",
    },
    en = {
        name = "Sea Duel", crumb = "NAVAL PVP", title = "Sea Duel", sub = "Target the other captain or their boat, then challenge.",
        target = "Target: %s", notarget = "No opponent targeted",
        duel = "Challenge to a boat duel", duelDesc = "Both at the helm, boats within 120 yards",
        quit = "Surrender / cancel", quitDesc = "Same as giving up a normal duel",
        zone = "Faction war zone", zoneDesc = "Prints where it is and whether it is open",
        rank = "War record", rankDesc = "Boards: sinkings, best run, duels",
        gmon = "Open zone (GM)", gmoff = "Close zone (GM)", queue = "Sea arena", ask = "Invite target",
        hint = "Esc or x closes · drag to move · corner to scale", tip = "Click to open the duel menu", move = "Hold left button to drag", lang = "中文",
        reset = "Sea duel icon and menu are back in place.",
    },
}
local function Lang() return RebornBoatShopDB and RebornBoatShopDB.lang or "zh" end
local function T(k) return L[Lang()][k] end
local function Red(msg) DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop pvp|r " .. tostring(msg)) end
local function Saved()
    RebornBoatShopDB = RebornBoatShopDB or {}
    RebornBoatShopDB.pvp = RebornBoatShopDB.pvp or {}
    return RebornBoatShopDB.pvp
end
local function Command(text) SendChatMessage(text, "SAY") end     -- a dot command is taken by the server, not said

local MW, MH = 430, 550
local launcher, menu
local seaAt, failed = 0, false

local function Clamp(v, lo, hi) return math.max(lo, math.min(hi, v)) end

local function Fill()
    if not menu then return end
    menu.crumb:SetText(T("crumb")); menu.title:SetText(T("title")); menu.sub:SetText(T("sub"))
    menu.hint:SetText(T("hint")); menu.lang.text:SetText(T("lang"))
    for _, b in ipairs(menu.cards) do b.name:SetText(T(b.key)); b.desc:SetText(T(b.key .. "Desc")) end
    menu.gmon:SetText(T("gmon")); menu.gmoff:SetText(T("gmoff"))
    menu.queue:SetText(T("queue")); menu.ask:SetText(T("ask"))
    local name = UnitExists("target") and not UnitIsUnit("target", "player") and UnitName("target")
    menu.who:SetText(name and string.format(T("target"), name) or T("notarget"))
end

local function BuildMenu()
    if menu then return end
    local f = CreateFrame("Frame", "RebornSeaPvpMenu", UIParent)
    f:SetFrameStrata("FULLSCREEN_DIALOG"); f:SetToplevel(true)
    f:SetWidth(MW); f:SetHeight(MH)
    K.PanelSkin(f)
    f:SetClampedToScreen(true); f:SetMovable(true); f:EnableMouse(true)
    f:SetScale(Clamp((Saved().menu and Saved().menu.scale) or 1, 0.85, 1.25))
    tinsert(UISpecialFrames, "RebornSeaPvpMenu")
    local function Keep() Saved().menu = { x = f:GetLeft(), y = f:GetTop(), scale = f:GetScale() } end
    K.DragWith(f, f, Keep)

    f.crumb = K.Text(f, 12); f.crumb:SetPoint("TOPLEFT", 30, -26); f.crumb:SetTextColor(0.88, 0.76, 0.54)
    f.title = K.Text(f, 25); f.title:SetPoint("TOPLEFT", 30, -44); f.title:SetTextColor(0.95, 0.91, 0.82)
    f.sub = K.Text(f, 12); f.sub:SetPoint("TOPLEFT", 30, -80); f.sub:SetTextColor(0.73, 0.82, 0.85)
    local line = f:CreateTexture(nil, "ARTWORK")
    line:SetTexture("Interface\\Buttons\\WHITE8X8"); line:SetVertexColor(0.66, 0.54, 0.36, 1)
    line:SetPoint("TOPLEFT", 28, -100); line:SetPoint("TOPRIGHT", -28, -100); line:SetHeight(1)
    f.who = K.Text(f, 14); f.who:SetPoint("TOPLEFT", 30, -112); f.who:SetPoint("RIGHT", f, "RIGHT", -30, 0)
    f.who:SetTextColor(0.94, 0.83, 0.63); f.who:SetHeight(18)

    local x = CreateFrame("Button", nil, f, "UIPanelCloseButton")
    x:SetPoint("TOPRIGHT", -8, -8)
    x:SetScript("OnClick", function() f:Hide() end)
    f.lang = CreateFrame("Button", nil, f)
    f.lang:SetWidth(44); f.lang:SetHeight(18); f.lang:SetPoint("TOPRIGHT", -44, -16)
    f.lang.text = K.Text(f.lang, 12, "CENTER"); f.lang.text:SetAllPoints()
    f.lang:SetScript("OnClick", function()
        RebornBoatShopDB = RebornBoatShopDB or {}
        RebornBoatShopDB.lang = Lang() == "zh" and "en" or "zh"
        Fill()
    end)

    f.cards = {}
    local function Card(index, key, icon, click, variant)
        local b = K.MakeButton(f, 382, 64, 13, false, variant)
        b:SetPoint("TOPLEFT", 24, -140 - (index - 1) * 70)
        b.key = key
        b.icon = b:CreateTexture(nil, "ARTWORK"); b.icon:SetTexture(icon); b.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
        b.icon:SetWidth(40); b.icon:SetHeight(40); b.icon:SetPoint("LEFT", 22, 0)
        b.name = K.Text(b, 17); b.name:SetPoint("TOPLEFT", 78, -12); b.name:SetPoint("RIGHT", b, "RIGHT", -20, 0)
        b.name:SetTextColor(0.95, 0.91, 0.82); b.name:SetHeight(20)
        b.desc = K.Text(b, 12); b.desc:SetPoint("TOPLEFT", 78, -38); b.desc:SetPoint("RIGHT", b, "RIGHT", -20, 0)
        b.desc:SetTextColor(0.73, 0.82, 0.85); b.desc:SetHeight(16)
        b:SetScript("OnClick", click)
        f.cards[index] = b
    end
    Card(1, "duel", "Interface\\Icons\\Ability_DualWield", function() Command(".boat duel"); f:Hide() end, "Skin_OptX")
    Card(2, "quit", "Interface\\Icons\\Spell_Shadow_SacrificialShield", function() CancelDuel() end)
    Card(3, "zone", "Interface\\Icons\\INV_BannerPVP_02", function() Command(".boat pvp") end)

    Card(4, "rank", "Interface\\Icons\\Achievement_PVP_A_01", function()
        if RebornSeaRank then f:Hide(); RebornSeaRank.Open(4) else Command(".boat rank") end
    end)

    local function Send(text) SendAddonMessage(PREFIX, text, "WHISPER", UnitName("player")) end
    f.queue = K.MakeButton(f, 186, 40, 14, nil, "Skin_OptX")
    f.queue:SetPoint("TOPLEFT", 24, -422)
    f.queue:SetScript("OnLeave", function(self) self.skin:Set("Skin_OptX") end)
    f.queue:SetScript("OnClick", function()
        f:Hide()
        if RebornSeaRank then RebornSeaRank.Open(1)       -- the window picks the size, queues and cancels
        else Command(".boat arena join") end
    end)
    f.ask = K.MakeButton(f, 186, 40, 14)
    f.ask:SetPoint("TOPLEFT", 220, -422)
    f.ask:SetScript("OnClick", function() Send("AINVITE") end)

    f.gmon = K.MakeButton(f, 186, 36, 13)
    f.gmon:SetPoint("TOPLEFT", 24, -474)
    f.gmon:SetScript("OnClick", function() Command(".boat pvp on") end)
    f.gmoff = K.MakeButton(f, 186, 36, 13)
    f.gmoff:SetPoint("TOPLEFT", 220, -474)
    f.gmoff:SetScript("OnClick", function() Command(".boat pvp off") end)

    f.hint = K.Text(f, 11); f.hint:SetPoint("BOTTOMLEFT", 30, 16); f.hint:SetTextColor(0.60, 0.70, 0.75)

    local grip = K.Grip(f, 24)
    grip:SetPoint("BOTTOMRIGHT", -8, 8)
    local lastUp = 0
    grip:SetScript("OnMouseDown", function(self)
        local ue, eff = UIParent:GetEffectiveScale(), f:GetEffectiveScale()
        local left, top = f:GetLeft() * eff, f:GetTop() * eff
        local startX, startWidth = GetCursorPosition(), MW * eff
        self:SetScript("OnUpdate", function()
            local cx = GetCursorPosition()
            local scale = Clamp((startWidth + cx - startX) / (MW * ue), 0.85, 1.25)
            f:SetScale(scale)
            f:ClearAllPoints(); f:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", left / (scale * ue), top / (scale * ue))
        end)
    end)
    grip:SetScript("OnMouseUp", function(self)
        self:SetScript("OnUpdate", nil)
        local now = GetTime()
        if now - lastUp < 0.4 then
            f:SetScale(1); Saved().menu = nil
            f:ClearAllPoints(); f:SetPoint("CENTER", UIParent, "CENTER", 0, 40)
        else
            Keep()
        end
        lastUp = now
    end)

    local since = 0
    f:SetScript("OnUpdate", function(_, elapsed)           -- the target line follows what is clicked
        since = since + elapsed
        if since > 0.3 then since = 0; Fill() end
    end)
    f:Hide()
    menu = f
end

local function OpenMenu()
    BuildMenu()
    menu:ClearAllPoints()
    local saved = Saved().menu
    if saved then
        menu:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", saved.x, saved.y)
    else
        menu:SetPoint("CENTER", UIParent, "CENTER", 0, 40)
    end
    Fill()
    menu:Show(); menu:Raise()
end

local function Home()
    launcher:ClearAllPoints(); launcher:SetPoint("TOP", UIParent, "TOP", -196, -60)    -- right of the expedition icon
end

local function BuildLauncher()
    if launcher then return end
    local b = CreateFrame("Button", "RebornSeaPvpLauncher", UIParent)
    b:SetFrameStrata("HIGH"); b:SetWidth(44); b:SetHeight(44)
    b:SetMovable(true); b:SetClampedToScreen(true); b:RegisterForDrag("LeftButton")
    b:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 2 })
    b:SetBackdropColor(0.04, 0.12, 0.19, 1); b:SetBackdropBorderColor(0.72, 0.57, 0.34, 1)
    local icon = b:CreateTexture(nil, "ARTWORK")
    icon:SetTexture("Interface\\Icons\\Ability_DualWield"); icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
    icon:SetPoint("TOPLEFT", 3, -3); icon:SetPoint("BOTTOMRIGHT", -3, 3)
    b:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
    launcher = b
    local saved = Saved().launcher
    if saved then b:SetPoint(saved.p, UIParent, saved.p, saved.x, saved.y) else Home() end
    b:SetScript("OnDragStart", function(self) self:StartMoving() end)
    b:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local p, _, _, px, py = self:GetPoint()
        Saved().launcher = { p = p, x = px, y = py }
    end)
    b:SetScript("OnClick", function()
        if menu and menu:IsShown() then menu:Hide() else OpenMenu() end
    end)
    b:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
        GameTooltip:AddLine(T("name"), 1, 0.82, 0)
        GameTooltip:AddLine(T("tip"), 1, 1, 1)
        GameTooltip:AddLine(T("move"), 0.6, 0.7, 0.75)
        GameTooltip:Show()
    end)
    b:SetScript("OnLeave", function() GameTooltip:Hide() end)
    b:Hide()
end

local clock = CreateFrame("Frame")
clock:RegisterEvent("CHAT_MSG_ADDON")
clock:SetScript("OnEvent", function(_, _, prefix, msg, _, sender)
    if prefix == PREFIX and sender == UnitName("player") and msg and msg:sub(1, 4) == "SEA" .. string.char(9) then
        seaAt = GetTime()                      -- a boat at the helm, same signal the expedition icon uses
    end
end)
local since = 0
clock:SetScript("OnUpdate", function(_, elapsed)
    since = since + elapsed
    if since < 0.5 or failed then return end
    since = 0
    local ok, err = pcall(function()
        BuildLauncher()
        -- NAVAL7B: the icon stays ashore too, it is the way to the arena and the ranking.
        if Saved().hidden then launcher:Hide() else launcher:Show() end
    end)
    if not ok then failed = true; Red(err) end
end)

SLASH_REBORNSEAPVP1 = "/pvpsea"
SlashCmdList["REBORNSEAPVP"] = function(arg)
    local ok, err = pcall(function()
        BuildLauncher()
        local word = (arg or ""):lower()
        if word == "hide" or word == "show" then
            Saved().hidden = word == "hide" or nil
            if Saved().hidden then launcher:Hide() else launcher:Show() end
            return
        end
        if word == "reset" then
            Saved().launcher = nil; Saved().menu = nil; Saved().hidden = nil
            Home()
            if menu then menu:SetScale(1); menu:Hide() end
            DEFAULT_CHAT_FRAME:AddMessage("|cff60c0ff" .. T("reset") .. "|r")
            return
        end
        OpenMenu()
    end)
    if not ok then Red(err) end
end
