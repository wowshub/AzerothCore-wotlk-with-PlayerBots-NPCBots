-- RebornBoatShop (NAVAL5A V5): sea expedition panel, start icon and difficulty menu in Codex's SEAICON1A Warcraft-style skin.
-- One panel, three states, driven by messages from mod-reborn-boat:
--   EXPED BEGIN countdown crew waves            -> countdown
--   EXPED PROG wave waves alive seconds pause   -> every second
--   EXPED WAVE wave waves kinds / EXPED SHIP entry count name hp damage shots interval range note
--   EXPED END won seconds ships sunk gold note  -> result (stays until closed)
-- Drag the title to move, the bottom-right corner to resize, "中文/EN" switches language.
-- The difficulty menu: drag the title, drag the corner to scale (0.85-1.35), double-click the corner to reset, click outside / Esc closes.
-- Everything is built inside pcall; a failure prints one red line and stops the panel.

local PREFIX = "RBSHIP"
local FONT = STANDARD_TEXT_FONT or "Fonts\\FRIZQT__.TTF"
local WHITE = "Interface\\Buttons\\WHITE8X8"
local ART = "Interface\\AddOns\\RebornBoatShop\\art\\"
local SHIP_ART = ART .. "ExpedShip"
local failed = false

local L = {
    zh = {
        title = "海域远征", wave = "第 %d / %d 波", alive = "场上敌船 %d", time = "用时 %d:%02d", next = "下一波：%d 秒后",
        nextwait = "下一波：清场后 %d 秒", nearest = "最近 %d 码 %s", kinds = "本波敌船：%d 类", sunk = "已击沉 %d / 出现 %d",
        count = "距离出征", crew = "出征船只 %d 艘 · 共 %d 波",
        hints = { "红圈是炮弹落点，及时驶离。", "旗舰会撞角冲锋和布水雷，横向躲开。", "船沉了不要慌，同伴打赢也算成功。",
            "10 分钟内重复通关只发一次金币。" },
        hp = "血量 %s", dmg = "单发 %s × %d", gap = "每 %d 秒", range = "射程 %d 码", row = "%s × %d",
        won = "远征成功", lost = "远征失败", ships = "出现敌船", killed = "已击沉", gold = "金币奖励",
        nogold = "本次没有金币奖励", later = "徽记、图纸、掉落：后续开放", close = "关闭",
        quit = "退出远征", quitask = "确定放弃这场远征吗？敌船会消失，没有奖励。", yes = "放弃", no = "继续战斗",
        launch = "海域远征", launchtip = "点击选择难度出征", pick = "选择远征难度", closehint = "Esc 或右上角 × 关闭  ·  拖动移动  ·  右下角缩放", crumb = "海域远征  /  NAVAL EXPEDITION", picksub = "每一场航行，都将面对不同的风景。",
        dlines = { [0] = "血量60% · 伤害60% · 金币60%", "血量100% · 伤害100% · 金币100%", "血量150% · 伤害130% · 金币200%" },
        dnames = { [0] = "简单", "普通", "困难" },
        diffs = { [0] = "简单", "普通", "困难" }, drag = "拖动标题移动 · 右下角缩放", more = "滚轮翻页 %d/%d", lang = "EN", fighting = "战斗中", wait = "休整中",
        running = "远征进行中，点击查看面板", moveTip = "按住左键可拖动位置", menuTip = "拖标题移动 · 拖右下角缩放 · 双击角落复位",
    },
    en = {
        title = "Sea Expedition", wave = "Wave %d / %d", alive = "Afloat %d", time = "Time %d:%02d", next = "Next wave in %d s",
        nextwait = "Next wave: %d s after clearing", nearest = "nearest %d yd %s", kinds = "Enemy kinds: %d", sunk = "Sunk %d / %d",
        count = "Setting out in", crew = "%d ships · %d waves",
        hints = { "Red rings mark shell impacts, sail out of them.", "The flagship rams and lays mines; dodge sideways.",
            "If your ship sinks, your crew can still win it.", "Gold is paid once per 10 minutes." },
        hp = "Hull %s", dmg = "Shell %s × %d", gap = "every %d s", range = "range %d yd", row = "%s × %d",
        won = "Expedition cleared", lost = "Expedition failed", ships = "Enemy ships", killed = "Sunk", gold = "Gold reward",
        nogold = "No gold this time", later = "Badges, plans, loot: coming later", close = "Close",
        quit = "Abandon", quitask = "Abandon this expedition? The ships vanish and there is no reward.", yes = "Abandon", no = "Keep fighting",
        launch = "Sea Expedition", launchtip = "Click to pick a difficulty and set out", pick = "Choose difficulty", closehint = "Esc or the × closes  ·  drag to move  ·  corner to scale", crumb = "SEA EXPEDITION", picksub = "Every voyage meets a different storm.",
        dlines = { [0] = "HP 60% · DMG 60% · Gold 60%", "HP 100% · DMG 100% · Gold 100%", "HP 150% · DMG 130% · Gold 200%" },
        dnames = { [0] = "Easy", "Normal", "Hard" },
        diffs = { [0] = "Easy", "Normal", "Hard" }, drag = "Drag title to move · corner to resize", more = "Wheel: page %d/%d", lang = "中文", fighting = "In battle", wait = "Regrouping",
        running = "Expedition running, click to show the panel", moveTip = "Hold left button to drag", menuTip = "Drag title to move · corner to scale · double-click corner to reset",
    },
}
local function Lang() return RebornBoatShopDB and RebornBoatShopDB.lang or "zh" end
local function T(k) return L[Lang()][k] end
local function Red(msg) DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop expedition|r " .. tostring(msg)) end
local function Saved()
    RebornBoatShopDB = RebornBoatShopDB or {}
    RebornBoatShopDB.exped = RebornBoatShopDB.exped or {}
    return RebornBoatShopDB.exped
end

local GOLD, BLUE, RED_ = "|cffe8c070", "|cff80c8ff", "|cffff8a80"
local function Send(text) SendAddonMessage(PREFIX, text, "WHISPER", UnitName("player")) end

StaticPopupDialogs["REBORN_EXPED_QUIT"] = {
    text = "%s", button1 = YES, button2 = NO, timeout = 0, whileDead = 1, hideOnEscape = 1, exclusive = 0,
    OnAccept = function() Send("EXPSTOP") end,
}

local panel, cards, state = nil, {}, { ships = {} }
local seaAt = 0                          -- when the last SEA report (a boat at the helm) came
local MAXCARDS = 4
local CARD_H, CARD_GAP, CARD_TOP, BOTTOM = 70, 4, 146, 76

local function Text(parent, size, justify)
    local fs = parent:CreateFontString(nil, "OVERLAY")
    fs:SetFont(FONT, size, "")
    fs:SetJustifyH(justify or "LEFT")
    fs:SetTextColor(0.77, 0.84, 0.88)
    return fs
end

---------------------------------------------------------------------------------------------------------------------
-- nine-slice skin: one texture cut into 4 corners, 4 edges and a centre (Codex: panel 128x128 / 20 px, button 256x64 / 16x12)

local function Slice(frame, name, srcW, srcH, ex, ey, layer, dx, dy)
    local s = { path = ART .. name, pieces = {} }
    local l, t = ex / srcW, ey / srcH
    local ox, oy = ex, ey                      -- source cut
    ex, ey = dx or ex, dy or ey                -- shown edge size
    local function Piece(coords, setup)
        local tex = frame:CreateTexture(nil, layer or "BACKGROUND")
        setup(tex)
        table.insert(s.pieces, { tex = tex, c = coords })
    end
    Piece({ 0, l, 0, t }, function(x) x:SetPoint("TOPLEFT"); x:SetWidth(ex); x:SetHeight(ey) end)
    Piece({ 1 - l, 1, 0, t }, function(x) x:SetPoint("TOPRIGHT"); x:SetWidth(ex); x:SetHeight(ey) end)
    Piece({ 0, l, 1 - t, 1 }, function(x) x:SetPoint("BOTTOMLEFT"); x:SetWidth(ex); x:SetHeight(ey) end)
    Piece({ 1 - l, 1, 1 - t, 1 }, function(x) x:SetPoint("BOTTOMRIGHT"); x:SetWidth(ex); x:SetHeight(ey) end)
    Piece({ l, 1 - l, 0, t }, function(x) x:SetPoint("TOPLEFT", ex, 0); x:SetPoint("TOPRIGHT", -ex, 0); x:SetHeight(ey) end)
    Piece({ l, 1 - l, 1 - t, 1 }, function(x) x:SetPoint("BOTTOMLEFT", ex, 0); x:SetPoint("BOTTOMRIGHT", -ex, 0); x:SetHeight(ey) end)
    Piece({ 0, l, t, 1 - t }, function(x) x:SetPoint("TOPLEFT", 0, -ey); x:SetPoint("BOTTOMLEFT", 0, ey); x:SetWidth(ex) end)
    Piece({ 1 - l, 1, t, 1 - t }, function(x) x:SetPoint("TOPRIGHT", 0, -ey); x:SetPoint("BOTTOMRIGHT", 0, ey); x:SetWidth(ex) end)
    Piece({ l, 1 - l, t, 1 - t }, function(x) x:SetPoint("TOPLEFT", ex, -ey); x:SetPoint("BOTTOMRIGHT", -ex, ey) end)
    function s:Set(file)
        local path = ART .. (file or name)
        for _, p in ipairs(self.pieces) do
            p.tex:SetTexture(path)
            p.tex:SetTexCoord(p.c[1], p.c[2], p.c[3], p.c[4])
        end
    end
    s:Set()
    return s
end

local function PanelSkin(f)
    f.skin = Slice(f, "Skin_Panel2", 128, 128, 12, 12, "BACKGROUND", 24, 24)
end

-- a skinned button (Codex option-card skin 512x128, 16x12 slices): default / hover; `variant` "Skin_OptX" = the gold-accent card
local function MakeButton(parent, w, h, size, label, variant)
    local b = CreateFrame("Button", nil, parent)
    b:SetWidth(w); b:SetHeight(h)
    local base = variant or "Skin_OptN"
    b.skin = Slice(b, base, 256, 64, 8, 6, "BACKGROUND", 16, 12)
    if label ~= false then
        local fs = b:CreateFontString(nil, "OVERLAY")
        fs:SetFont(FONT, size or 13, "")
        fs:SetTextColor(0.88, 0.76, 0.54)
        b:SetFontString(fs)
    end
    b:SetScript("OnEnter", function(self) self.skin:Set("Skin_OptH") end)
    b:SetScript("OnLeave", function(self) self.skin:Set(base) end)
    return b
end

local function Grip(parent, size)
    local g = CreateFrame("Button", nil, parent)
    g:SetWidth(size); g:SetHeight(size)
    g:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
    g:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
    g:SetPushedTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Down")
    return g
end

-- move a frame by dragging `handle`: plain cursor maths, the frame is always anchored TOPLEFT -> UIParent BOTTOMLEFT
local function DragWith(handle, target, done)
    handle:EnableMouse(true)
    handle:SetScript("OnMouseDown", function(self, button)
        if button and button ~= "LeftButton" then return end
        local startX, startY = GetCursorPosition()
        local eff = target:GetEffectiveScale()
        local left, top = target:GetLeft() * eff, target:GetTop() * eff
        self:SetScript("OnUpdate", function()
            local cx, cy = GetCursorPosition()
            target:ClearAllPoints()
            target:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", (left + cx - startX) / eff, (top + cy - startY) / eff)
        end)
    end)
    local function Stop(self) self:SetScript("OnUpdate", nil); if done then done() end end
    handle:SetScript("OnMouseUp", Stop)
    handle:SetScript("OnHide", function(self) self:SetScript("OnUpdate", nil) end)
end

local Draw

local function Capacity()
    local h = panel:GetHeight() - CARD_TOP - BOTTOM
    return math.max(1, math.min(MAXCARDS, math.floor((h + CARD_GAP) / (CARD_H + CARD_GAP))))
end

local function Build()
    if panel then return end
    local f = CreateFrame("Frame", "RebornExpedPanel", UIParent)
    f:SetFrameStrata("FULLSCREEN_DIALOG"); f:SetToplevel(true)
    f:SetWidth(380); f:SetHeight(440)
    PanelSkin(f)
    f:SetClampedToScreen(true); f:SetMovable(true); f:SetResizable(true)
    f:SetMinResize(340, 360); f:SetMaxResize(560, 600)
    f:EnableMouse(true); f:EnableMouseWheel(true)
    local saved = Saved().panel
    f:ClearAllPoints()
    if saved and saved.v == 2 then
        f:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", saved.x, saved.y)
        f:SetWidth(math.max(340, saved.w)); f:SetHeight(math.max(360, saved.h))
    else
        f:SetPoint("LEFT", UIParent, "LEFT", 16, 40)   -- left side: the middle of the screen stays free for aiming
    end
    local function Keep()
        Saved().panel = { v = 2, x = f:GetLeft(), y = f:GetTop(), w = f:GetWidth(), h = f:GetHeight() }
    end
    local bar = CreateFrame("Frame", nil, f)
    bar:SetPoint("TOPLEFT", 18, -14); bar:SetPoint("TOPRIGHT", -18, -14); bar:SetHeight(28)
    DragWith(bar, f, Keep)
    f.title = Text(bar, 17); f.title:SetPoint("LEFT", 4, 0); f.title:SetTextColor(0.95, 0.91, 0.82)
    f.status = Text(bar, 12, "RIGHT"); f.status:SetPoint("RIGHT", -52, 0); f.status:SetTextColor(0.94, 0.83, 0.63)

    local line = f:CreateTexture(nil, "ARTWORK")
    line:SetTexture(WHITE); line:SetVertexColor(0.72, 0.57, 0.34, 1)
    line:SetPoint("TOPLEFT", 20, -44); line:SetPoint("TOPRIGHT", -20, -44); line:SetHeight(2)

    f.lang = CreateFrame("Button", nil, bar)
    f.lang:SetHeight(18); f.lang:SetWidth(44); f.lang:SetPoint("RIGHT", -2, 0)
    f.lang.text = Text(f.lang, 12, "CENTER"); f.lang.text:SetAllPoints(); f.lang.text:SetTextColor(0.77, 0.84, 0.88)
    f.lang:SetScript("OnEnter", function(self) self.text:SetTextColor(0.96, 0.84, 0.53) end)
    f.lang:SetScript("OnLeave", function(self) self.text:SetTextColor(0.77, 0.84, 0.88) end)
    f.lang:SetScript("OnClick", function()
        RebornBoatShopDB = RebornBoatShopDB or {}
        RebornBoatShopDB.lang = Lang() == "zh" and "en" or "zh"
        Draw()
    end)

    local grip = Grip(f, 20)
    grip:SetPoint("BOTTOMRIGHT", -7, 7)
    grip:SetScript("OnMouseDown", function() f:StartSizing("BOTTOMRIGHT") end)
    grip:SetScript("OnMouseUp", function() f:StopMovingOrSizing(); Keep(); Draw() end)
    DragWith(f, f, Keep)             -- the empty parts of the panel drag it too

    f.h1 = Text(f, 18); f.h1:SetPoint("TOPLEFT", 24, -52); f.h1:SetTextColor(0.94, 0.83, 0.63)
    f.time = Text(f, 12, "RIGHT"); f.time:SetPoint("TOPRIGHT", -24, -57)
    f.h2 = Text(f, 13); f.h2:SetPoint("TOPLEFT", 24, -104); f.h2:SetPoint("RIGHT", f, "RIGHT", -24, 0)
    f.h3 = Text(f, 12); f.h3:SetPoint("TOPLEFT", 24, -124); f.h3:SetPoint("RIGHT", f, "RIGHT", -24, 0)

    -- progress bar: dark track + fill cut by UV (never stretched to a wrong length)
    -- one cell per wave (up to 6): dark cell + gold fill; finished waves full, the current one by how many of its ships are sunk
    f.cells = {}
    for i = 1, 6 do
        local bg = f:CreateTexture(nil, "ARTWORK"); bg:SetTexture(WHITE); bg:SetVertexColor(0.02, 0.07, 0.11, 1); bg:SetHeight(16)
        local fill = f:CreateTexture(nil, "OVERLAY"); fill:SetTexture(WHITE); fill:SetVertexColor(0.86, 0.68, 0.30, 1); fill:SetHeight(16)
        bg:Hide(); fill:Hide()
        f.cells[i] = { bg = bg, fill = fill }
    end

    f.big = Text(f, 72, "CENTER"); f.big:SetPoint("TOP", 0, -100)
    f.tips = {}
    for i = 1, 4 do
        local t = Text(f, 12); t:SetPoint("TOPLEFT", 28, -214 - (i - 1) * 30); t:SetPoint("RIGHT", f, "RIGHT", -26, 0)
        t:SetHeight(28); t:SetJustifyV("TOP"); t:SetTextColor(0.66, 0.74, 0.80)
        f.tips[i] = t
    end

    for i = 1, MAXCARDS do
        local c = CreateFrame("Frame", nil, f)
        c:SetHeight(CARD_H)
        c:SetBackdrop({ bgFile = WHITE, edgeFile = WHITE, edgeSize = 1 })
        c:SetBackdropColor(0.04, 0.12, 0.19, 0.96); c:SetBackdropBorderColor(0.55, 0.43, 0.25, 1)
        c.art = c:CreateTexture(nil, "ARTWORK"); c.art:SetTexture(SHIP_ART); c.art:SetWidth(56); c.art:SetHeight(56)
        c.art:SetPoint("LEFT", 6, 0)
        c.model = CreateFrame("PlayerModel", nil, c)
        c.model:SetWidth(56); c.model:SetHeight(56); c.model:SetPoint("LEFT", 6, 0)
        c.name = Text(c, 13); c.name:SetPoint("TOPLEFT", 70, -6); c.name:SetPoint("RIGHT", c, "RIGHT", -6, 0)
        c.name:SetTextColor(0.94, 0.83, 0.63)
        c.l1 = Text(c, 11); c.l1:SetPoint("TOPLEFT", 70, -23); c.l1:SetPoint("RIGHT", c, "RIGHT", -6, 0)
        c.l2 = Text(c, 11); c.l2:SetPoint("TOPLEFT", 70, -37); c.l2:SetPoint("RIGHT", c, "RIGHT", -6, 0)
        c.l3 = Text(c, 11); c.l3:SetPoint("TOPLEFT", 70, -51); c.l3:SetPoint("RIGHT", c, "RIGHT", -6, 0)
        c.l3:SetTextColor(0.66, 0.74, 0.80)
        for _, fs in ipairs({ c.name, c.l1, c.l2, c.l3 }) do fs:SetHeight(14) end
        c:Hide()
        cards[i] = c
    end

    f.res = {}
    for i = 1, 6 do
        local t = Text(f, i == 1 and 24 or 14); t:SetPoint("RIGHT", f, "RIGHT", -24, 0)
        f.res[i] = t
    end
    f.res[1]:SetPoint("TOPLEFT", 24, -58)
    for i = 2, 5 do f.res[i]:SetPoint("TOPLEFT", 24, -104 - (i - 2) * 28) end
    f.res[6]:SetPoint("TOPLEFT", 24, -104 - 4 * 28 - 8)
    f.res[6]:SetTextColor(0.66, 0.74, 0.80)

    f.close = MakeButton(f, 200, 40, 14)
    f.close:SetPoint("BOTTOM", 0, 28)
    f.close:SetScript("OnClick", function() f:Hide() end)

    f.quit = MakeButton(f, 240, 40, 14)
    f.quit:SetPoint("BOTTOM", 0, 28)
    f.quit:SetScript("OnClick", function()
        StaticPopupDialogs["REBORN_EXPED_QUIT"].button1 = T("yes")
        StaticPopupDialogs["REBORN_EXPED_QUIT"].button2 = T("no")
        StaticPopup_Show("REBORN_EXPED_QUIT", T("quitask"))
    end)
    f.quit:Hide()

    f.hint = Text(f, 11); f.hint:SetPoint("BOTTOMLEFT", 26, 12); f.hint:SetTextColor(0.55, 0.64, 0.70)

    f.page = 0
    f:SetScript("OnMouseWheel", function(_, delta)
        if f.mode ~= "wave" then return end
        local pages = math.max(1, math.ceil(#state.ships / Capacity()))
        f.page = math.max(0, math.min(pages - 1, f.page - delta))
        Draw()
    end)
    f:SetScript("OnSizeChanged", function() if f:IsShown() then Draw() end end)
    f:Hide()
    panel = f
end

local function Clear()
    local f = panel
    f.big:SetText(""); f.h1:SetText(""); f.h2:SetText(""); f.h3:SetText(""); f.time:SetText(""); f.status:SetText("")
    for i = 1, 4 do f.tips[i]:SetText("") end
    for i = 1, MAXCARDS do cards[i]:Hide() end
    for i = 1, 6 do f.res[i]:SetText("") end
    for i = 1, 6 do f.cells[i].bg:Hide(); f.cells[i].fill:Hide() end
    f.close:Hide(); f.quit:Hide()
end

local function Num(n)
    n = tonumber(n) or 0
    local s = tostring(math.floor(n))
    return (s:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", ""))
end

local function DrawCountdown()
    local f = panel
    Clear()
    f.title:SetText(T("title") .. " · " .. T("diffs")[state.diff or 1]); f.status:SetText(T("wait"))
    f.h1:SetText(T("count"))
    f.h2:SetText(string.format(T("crew"), state.crew or 1, state.waves or 0))
    f.h2:ClearAllPoints(); f.h2:SetPoint("TOPLEFT", 24, -82); f.h2:SetPoint("RIGHT", f, "RIGHT", -24, 0)
    f.quit:SetText(T("quit")); f.quit:Show()
    f.big:SetText(GOLD .. (state.pause or 0) .. "|r")
    local hints = T("hints")
    for i = 1, #hints do f.tips[i]:SetText("• " .. hints[i]) end
end

local function DrawWave()
    local f = panel
    Clear()
    f.h2:ClearAllPoints(); f.h2:SetPoint("TOPLEFT", 24, -104); f.h2:SetPoint("RIGHT", f, "RIGHT", -24, 0)
    f.title:SetText(T("title") .. " · " .. T("diffs")[state.diff or 1])
    local s = state
    local fighting = (s.alive or 0) > 0
    f.status:SetText(fighting and T("fighting") or T("wait"))
    f.quit:SetText(T("quit")); f.quit:Show()
    f.h1:SetText(string.format(T("wave"), s.wave or 0, s.waves or 0))
    f.time:SetText(string.format(T("time"), math.floor((s.age or 0) / 60), (s.age or 0) % 60))
    -- overall progress: finished waves + the share of the current wave already sunk
    local inWave = (s.waveTotal or 0) > 0 and (1 - (s.alive or 0) / s.waveTotal) or 0
    inWave = math.max(0, math.min(1, inWave))
    local n = math.max(1, math.min(6, s.waves or 4))
    local gap = 6
    local cellW = (f:GetWidth() - 44 - (n - 1) * gap) / n
    for i = 1, n do
        local c = f.cells[i]
        local x = 22 + (i - 1) * (cellW + gap)
        c.bg:ClearAllPoints(); c.bg:SetPoint("TOPLEFT", f, "TOPLEFT", x, -80); c.bg:SetWidth(cellW); c.bg:Show()
        local share = i < (s.wave or 0) and 1 or (i == (s.wave or 0) and inWave or 0)
        if share > 0.01 then
            c.fill:ClearAllPoints(); c.fill:SetPoint("TOPLEFT", f, "TOPLEFT", x, -80); c.fill:SetWidth(math.max(1, cellW * share)); c.fill:Show()
        end
    end
    local near = ""
    local foes = RebornBoatFoes
    if foes and foes.list[1] and GetTime() - foes.at < 4 then
        near = "  ·  " .. string.format(T("nearest"), math.floor(foes.list[1].dist), foes.Compass(foes.list[1].dx, foes.list[1].dy))
    end
    f.h2:SetText(BLUE .. string.format(T("alive"), s.alive or 0) .. "|r" .. near)
    f.h3:SetText(string.format(T("sunk"), s.sunk or 0, s.launched or 0) .. "   " ..
        (fighting and string.format(T("nextwait"), 8) or ((s.pause or 0) > 0 and string.format(T("next"), s.pause) or "")))

    local cap = Capacity()
    local pages = math.max(1, math.ceil(#s.ships / cap))
    f.page = math.min(f.page or 0, pages - 1)
    for i = 1, MAXCARDS do
        local c = cards[i]
        local ship = (i <= cap) and s.ships[f.page * cap + i] or nil
        if ship then
            c:ClearAllPoints()
            c:SetPoint("TOPLEFT", f, "TOPLEFT", 22, -CARD_TOP - (i - 1) * (CARD_H + CARD_GAP))
            c:SetPoint("RIGHT", f, "RIGHT", -22, 0)
            c:Show()
            c.name:SetText(string.format(T("row"), ship.name, ship.count))
            c.l1:SetText(RED_ .. string.format(T("dmg"), Num(ship.damage), ship.shots) .. "|r · " .. string.format(T("gap"), ship.interval))
            c.l2:SetText(string.format(T("range"), ship.range) .. " · " .. BLUE .. string.format(T("hp"), Num(ship.hp)) .. "|r")
            c.l3:SetText(ship.note)
            if c.entry ~= ship.entry then
                c.entry = ship.entry
                pcall(function() c.model:ClearModel(); c.model:SetCreature(ship.entry) end)
            end
        end
    end
    f.hint:SetText(pages > 1 and string.format(T("more"), f.page + 1, pages) or T("drag"))
end

function Draw()
    if not panel or not panel:IsShown() then return end
    local f = panel
    if f.mode == "count" then DrawCountdown()
    elseif f.mode == "wave" then DrawWave()
    elseif f.mode == "result" then
        local r = state.result
        Clear(); f.close:Show()
        f.title:SetText(T("title") .. " · " .. T("diffs")[state.diff or 1])
        f.res[1]:SetText(r.won and ("|cff50e070" .. T("won") .. "|r") or ("|cffff5050" .. T("lost") .. "|r"))
        f.res[2]:SetText(string.format(T("time"), math.floor(r.age / 60), r.age % 60))
        f.res[3]:SetText(T("ships") .. "：" .. r.ships)
        f.res[4]:SetText(T("killed") .. "：" .. r.sunk)
        f.res[5]:SetText(r.gold > 0 and (GOLD .. T("gold") .. "：" .. r.gold .. "|r") or T("nogold"))
        f.res[6]:SetText(r.note ~= "" and r.note or T("later"))
        f.close:SetText(T("close"))
        f.hint:SetText(T("later"))
    end
    f.lang.text:SetText(T("lang"))
    if f.mode ~= "wave" and f.mode ~= "result" then f.hint:SetText(T("drag")) end
end

local function Open(mode)
    panel.mode = mode
    panel:Show()
    if mode == "result" then panel:Raise() end
    Draw()
end

local function OnServer(msg)
    local verb, rest = msg:match("^EXPED\t(%u+)\t?(.*)$")
    if not verb then return end
    Build()
    if verb == "BEGIN" then
        local c, crew, waves, diff = rest:match("^(%d+)\t(%d+)\t(%d+)\t?(%d*)$")
        state = { ships = {}, wave = 0, waves = tonumber(waves) or 0, pause = tonumber(c) or 0, age = 0, alive = 0,
            sunk = 0, launched = 0, crew = tonumber(crew) or 1, diff = tonumber(diff) or 1, waveTotal = 0 }
        panel.page = 0
        Open("count")
    elseif verb == "PROG" then
        local wave, waves, alive, age, pause = rest:match("^(%d+)\t(%d+)\t(%d+)\t(%d+)\t(%d+)$")
        if not wave then return end
        state.wave, state.waves, state.alive, state.age, state.pause = tonumber(wave), tonumber(waves), tonumber(alive), tonumber(age), tonumber(pause)
        state.sunk = math.max(0, (state.launched or 0) - state.alive)
        if state.wave == 0 then Open("count") elseif panel.mode ~= "result" then Open("wave") end
    elseif verb == "WAVE" then
        local wave, waves, kinds = rest:match("^(%d+)\t(%d+)\t(%d+)$")
        state.wave, state.waves, state.ships, state.expect, state.waveTotal = tonumber(wave), tonumber(waves), {}, tonumber(kinds), 0
        panel.page = 0
        for i = 1, MAXCARDS do cards[i].entry = nil end
    elseif verb == "SHIP" then
        local entry, count, name, hp, dmg, shots, interval, range, note =
            rest:match("^(%d+)\t(%d+)\t([^\t]*)\t(%d+)\t(%d+)\t(%d+)\t(%d+)\t(%d+)\t(.*)$")
        if not entry then return end
        table.insert(state.ships, { entry = tonumber(entry), count = tonumber(count), name = name, hp = tonumber(hp),
            damage = tonumber(dmg), shots = tonumber(shots), interval = tonumber(interval), range = tonumber(range), note = note })
        state.launched = (state.launched or 0) + tonumber(count)
        state.waveTotal = (state.waveTotal or 0) + tonumber(count)
        if #state.ships >= (state.expect or 1) then Open("wave") end
    elseif verb == "END" then
        local won, age, ships, sunk, gold, note = rest:match("^(%d)\t(%d+)\t(%d+)\t(%d+)\t(%d+)\t(.*)$")
        if not won then return end
        state.result = { won = won == "1", age = tonumber(age), ships = tonumber(ships), sunk = tonumber(sunk), gold = tonumber(gold), note = note }
        Open("result")
    end
end


---------------------------------------------------------------------------------------------------------------------
-- the start icon (three Codex states) and the difficulty menu

local launcher, menu, catcher

local function CloseMenu()
    if menu then menu:Hide() end
    if catcher then catcher:Hide() end
end

local function Clamp(v, lo, hi) return math.max(lo, math.min(hi, v)) end

local MW, MH = 430, 422

local function BuildMenu()
    if menu then return end
    catcher = CreateFrame("Frame", nil, UIParent)        -- click anywhere else closes the menu; only exists while the menu is open
    catcher:SetAllPoints(UIParent); catcher:SetFrameStrata("DIALOG"); catcher:EnableMouse(true)
    catcher:SetScript("OnMouseDown", CloseMenu)
    catcher:Hide()

    menu = CreateFrame("Frame", "RebornExpedMenu", UIParent)
    menu:SetFrameStrata("FULLSCREEN_DIALOG"); menu:SetToplevel(true)
    menu:SetWidth(MW); menu:SetHeight(MH)
    PanelSkin(menu)
    menu:SetClampedToScreen(true)
    menu:SetScale(Clamp((Saved().menu and Saved().menu.v == 2 and Saved().menu.scale) or 1, 0.85, 1.25))
    menu:SetScript("OnHide", function() if catcher then catcher:Hide() end end)
    tinsert(UISpecialFrames, "RebornExpedMenu")           -- Esc closes it

    local function Keep()
        Saved().menu = { v = 2, x = menu:GetLeft(), y = menu:GetTop(), scale = menu:GetScale() }
    end
    local bar = CreateFrame("Frame", nil, menu)
    bar:SetPoint("TOPLEFT", 24, -14); bar:SetPoint("TOPRIGHT", -24, -14); bar:SetHeight(70)
    DragWith(bar, menu, Keep)
    DragWith(menu, menu, Keep)       -- the empty parts of the menu drag it too
    menu.crumb = Text(menu, 12); menu.crumb:SetPoint("TOPLEFT", 30, -26); menu.crumb:SetTextColor(0.88, 0.76, 0.54)
    menu.title = Text(menu, 25); menu.title:SetPoint("TOPLEFT", 30, -44); menu.title:SetTextColor(0.95, 0.91, 0.82)
    menu.sub = Text(menu, 12); menu.sub:SetPoint("TOPLEFT", 30, -80); menu.sub:SetTextColor(0.73, 0.82, 0.85)
    local line = menu:CreateTexture(nil, "ARTWORK")
    line:SetTexture(WHITE); line:SetVertexColor(0.66, 0.54, 0.36, 1)
    line:SetPoint("TOPLEFT", 28, -108); line:SetPoint("TOPRIGHT", -28, -108); line:SetHeight(1)

    menu.x = CreateFrame("Button", nil, menu, "UIPanelCloseButton")
    menu.x:SetPoint("TOPRIGHT", -8, -8)
    menu.x:SetScript("OnClick", CloseMenu)

    menu.buttons = {}
    for level = 0, 2 do
        local b = MakeButton(menu, 382, 72, 13, false, level == 2 and "Skin_OptX" or "Skin_OptN")
        b:SetPoint("TOPLEFT", 24, -122 - level * 80)
        b.icon = b:CreateTexture(nil, "ARTWORK"); b.icon:SetTexture(ART .. "Badge" .. level)
        b.icon:SetWidth(44); b.icon:SetHeight(44); b.icon:SetPoint("LEFT", 22, 0)
        b.name = Text(b, 19); b.name:SetPoint("TOPLEFT", 90, -14); b.name:SetPoint("RIGHT", b, "RIGHT", -40, 0)
        b.name:SetTextColor(0.95, 0.91, 0.82); b.name:SetHeight(24)
        b.desc = Text(b, 12); b.desc:SetPoint("TOPLEFT", 90, -42); b.desc:SetPoint("RIGHT", b, "RIGHT", -20, 0)
        b.desc:SetTextColor(0.73, 0.82, 0.85); b.desc:SetHeight(16)
        b:SetScript("OnClick", function() CloseMenu(); Send("EXPSTART" .. string.char(9) .. level) end)
        menu.buttons[level] = b
    end
    menu.hint = Text(menu, 11); menu.hint:SetPoint("BOTTOMLEFT", 30, 22); menu.hint:SetTextColor(0.60, 0.70, 0.75)

    -- corner: relative drag scales the whole menu (0.85-1.25), a double click resets
    local grip = Grip(menu, 24)
    grip:SetPoint("BOTTOMRIGHT", -8, 8)
    local lastUp = 0
    grip:SetScript("OnMouseDown", function(self)
        local ue = UIParent:GetEffectiveScale()
        local eff = menu:GetEffectiveScale()
        local left, top = menu:GetLeft() * eff, menu:GetTop() * eff
        local startX = GetCursorPosition()
        local startWidth = MW * eff
        self:SetScript("OnUpdate", function()
            local cx = GetCursorPosition()
            local scale = Clamp((startWidth + cx - startX) / (MW * ue), 0.85, 1.25)
            menu:SetScale(scale)
            menu:ClearAllPoints()
            menu:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", left / (scale * ue), top / (scale * ue))
        end)
    end)
    grip:SetScript("OnMouseUp", function(self)
        self:SetScript("OnUpdate", nil)
        local now = GetTime()
        if now - lastUp < 0.4 then
            menu:SetScale(1); Saved().menu = nil
            menu:ClearAllPoints(); menu:SetPoint("CENTER", UIParent, "CENTER", 0, 40)
        else
            Keep()
        end
        lastUp = now
    end)
    menu:Hide()
end

local function OpenMenu()
    BuildMenu()
    menu.crumb:SetText(T("crumb"))
    menu.title:SetText(T("pick"))
    menu.sub:SetText(T("picksub"))
    menu.hint:SetText(T("closehint"))
    for level = 0, 2 do
        local b = menu.buttons[level]
        b.name:SetText(T("dnames")[level])
        b.desc:SetText(T("dlines")[level])
    end
    menu:ClearAllPoints()
    local saved = Saved().menu
    if saved and saved.v == 2 then
        menu:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", saved.x, saved.y)
    elseif launcher and launcher:IsShown() then
        local eff = menu:GetEffectiveScale()
        menu:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", launcher:GetLeft() * launcher:GetEffectiveScale() / eff,
            (launcher:GetBottom() * launcher:GetEffectiveScale() - 22) / eff)
    else
        menu:SetPoint("CENTER", UIParent, "CENTER", 0, 40)
    end
    menu:Show(); menu:Raise()           -- no click-outside catcher: only Esc or the x closes it
end

local function ExpeditionRunning()
    return panel and panel:IsShown() and (panel.mode == "count" or panel.mode == "wave")
end

local function LauncherState()
    return ExpeditionRunning() and "P" or "N"
end

local function BuildLauncher()
    if launcher then return end
    launcher = CreateFrame("Button", "RebornExpedLauncher", UIParent)
    launcher:SetFrameStrata("HIGH")
    launcher:SetWidth(48); launcher:SetHeight(48)
    launcher:SetMovable(true); launcher:SetClampedToScreen(true); launcher:RegisterForDrag("LeftButton")
    local saved = Saved().launcher
    launcher:ClearAllPoints()
    if saved then launcher:SetPoint(saved.p, UIParent, saved.p, saved.x, saved.y)
    else launcher:SetPoint("TOP", UIParent, "TOP", -260, -60) end
    launcher.icon = launcher:CreateTexture(nil, "ARTWORK"); launcher.icon:SetTexture(ART .. "Exped_N"); launcher.icon:SetAllPoints()
    launcher.cap = Text(launcher, 12, "CENTER"); launcher.cap:SetPoint("TOP", launcher, "BOTTOM", 0, -2)
    launcher.cap:SetTextColor(0.94, 0.83, 0.63)
    launcher.over = false
    function launcher:Refresh()
        local st = LauncherState()
        if st == "P" then
            self.icon:SetTexture(ART .. "Exped_P")
            if panel.mode == "count" then self.cap:SetText((state.pause or 0) .. "s")
            else self.cap:SetText((state.wave or 0) .. "/" .. (state.waves or 0)) end
        else
            self.icon:SetTexture(ART .. (self.over and "Exped_H" or "Exped_N"))
            self.cap:SetText("")
        end
    end
    launcher:SetScript("OnDragStart", function(self) self:StartMoving() end)
    launcher:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local p, _, _, x, y = self:GetPoint()
        Saved().launcher = { p = p, x = x, y = y }
    end)
    launcher:SetScript("OnClick", function()
        if ExpeditionRunning() then panel:Raise(); return end
        if menu and menu:IsShown() then CloseMenu() else OpenMenu() end
    end)
    launcher:SetScript("OnEnter", function(self)
        self.over = true; self:Refresh()
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
        GameTooltip:AddLine(T("launch"), 1, 0.82, 0)
        GameTooltip:AddLine(ExpeditionRunning() and T("running") or T("launchtip"), 1, 1, 1)
        GameTooltip:AddLine(T("moveTip"), 0.6, 0.7, 0.75)
        GameTooltip:Show()
    end)
    launcher:SetScript("OnLeave", function(self) self.over = false; self:Refresh(); GameTooltip:Hide() end)
    launcher:Hide()
end

local function UpdateLauncher()
    BuildLauncher()
    local want = GetTime() - seaAt < 3 or ExpeditionRunning()
    if want then launcher:Show(); launcher:Refresh() else launcher:Hide(); CloseMenu() end
end

local clock = CreateFrame("Frame")
clock:RegisterEvent("CHAT_MSG_ADDON")
clock:SetScript("OnEvent", function(_, _, prefix, msg, _, sender)
    if failed or prefix ~= PREFIX or sender ~= UnitName("player") then return end
    if msg and msg:sub(1, 4) == "SEA" .. string.char(9) then seaAt = GetTime() end
    local ok, err = pcall(OnServer, msg or "")
    if not ok then failed = true; Red(err) end
end)

local since = 0
clock:SetScript("OnUpdate", function(_, elapsed)
    since = since + elapsed
    if since < 0.5 or failed then return end
    since = 0
    local ok, err = pcall(UpdateLauncher)
    if not ok then failed = true; Red(err) end
end)

-- /exped         say why the start icon is or is not there, and open the difficulty menu right away
-- /exped reset   put the start icon and the menu back to their default place and size
-- /exped stop    give up the running expedition
SLASH_REBORNEXPED1 = "/exped"
SlashCmdList["REBORNEXPED"] = function(arg)
    local ok, err = pcall(function()
        arg = (arg or ""):lower()
        BuildLauncher()
        local function Say(text) DEFAULT_CHAT_FRAME:AddMessage("|cff60c0ff" .. text .. "|r") end
        if arg == "reset" then
            Saved().launcher = nil; Saved().menu = nil
            launcher:ClearAllPoints(); launcher:SetPoint("TOP", UIParent, "TOP", -260, -60)
            if menu then menu:SetScale(1) end
            Say(Lang() == "en" and "Expedition icon and menu moved back to the default place." or "远征开始图标和难度菜单已复位到默认位置（图标在屏幕上方偏左）。")
            return
        end
        if arg == "stop" then Send("EXPSTOP"); return end
        local age = seaAt > 0 and string.format("%.0f", GetTime() - seaAt) or "-"
        if Lang() == "en" then
            Say(string.format("Expedition: last boat report %s s ago, start icon %s%s.", age, launcher:IsShown() and "shown" or "hidden",
                (GetTime() - seaAt >= 3) and " (sit at a boat's helm on the sea; /exped reset moves it back)" or ""))
        else
            Say(string.format("海域远征：最近一次船只报告 %s 秒前，开始图标%s%s。", age, launcher:IsShown() and "已显示" or "未显示",
                (GetTime() - seaAt >= 3) and "（要在海上坐在船长位才会显示；/exped reset 可复位位置）" or ""))
        end
        OpenMenu()
    end)
    if not ok then DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop expedition|r " .. tostring(err)) end
end

-- shared with Pvp.lua (NAVALPVP1A)
RebornBoatSkin = { PanelSkin = PanelSkin, MakeButton = MakeButton, Text = Text, Grip = Grip, DragWith = DragWith }
