-- RebornBoatShop (NAVAL2C): the sea-fight screen. Layout follows Codex's U1 mock-up: it sits around the
-- game's own vehicle bar and leaves the middle of the screen free.
-- Hull and ammunition are read from the boat itself; gear, timers, enemy and warnings come from mod-reborn-boat:
--   SEA gear boost repair enemyPercent enemyLevel cannonRange gunRange minRange distance enemyName
--       once a second (percent -1: no enemy)
--   WARN milliseconds side     (0 here, 1 ahead, 2 left, 3 astern, 4 right)
--   SUNK seconds
--   SEAOFF

local PREFIX = "RBSHIP"
local FONT = STANDARD_TEXT_FONT or "Fonts\\FRIZQT__.TTF"
local BAR = "Interface\\TargetingFrame\\UI-StatusBar"
local GRIP = "Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-"

local L = {
    zh = {
        hull = "船体", ammo = "弹药", enemy = "敌舰", lv = "%d 级", gear = "航速",
        gears = { [0] = "慢速", [1] = "巡航", [2] = "全速" }, drain = "全速航行正在消耗弹药",
        boost = "冲刺 %d 秒", repair = "抢修中 %d 秒", low = "弹药不足",
        warn = "炮击预警 %.1f 秒", sides = { [0] = "落点就在脚下", "落点在前方", "落点在左舷", "落点在船尾", "落点在右舷" },
        move = "驶离红圈！", ranges = "射程：大炮 %d · 轻炮 %d 码", dist = "距离 %d 码",
        far = "超出射程", near = "大炮盲区", gunfar = "超出轻炮射程",
        reach = "距离 %d 码 · 大炮 %d / 轻炮 %d", closer = "再靠近一些", sunk = "船只被击沉", again = "%d 秒后可以重新下水",
        locked = "海战界面已锁定。", unlocked = "海战界面可以移动：拖动面板，拖右下角缩放，双击复位。再输入 /boathud 锁定。",
        reset = "海战界面位置已复位。", off = "海战界面已关闭，/boathud on 打开。", on = "海战界面已打开。",
    },
    en = {
        hull = "Hull", ammo = "Ammo", enemy = "Enemy", lv = "Lv %d", gear = "Speed",
        gears = { [0] = "Slow", [1] = "Cruise", [2] = "Full" }, drain = "Full sail is using up ammunition",
        boost = "Boost %ds", repair = "Repairing %ds", low = "Low ammunition",
        warn = "Incoming in %.1fs", sides = { [0] = "Falling on you", "Falling ahead", "Falling to port", "Falling astern", "Falling to starboard" },
        move = "Leave the red circle!", ranges = "Range: cannon %d, gun %d yd", dist = "%d yd",
        far = "out of range", near = "too close for cannon", gunfar = "out of gun range",
        reach = "%d yd - cannon %d / gun %d", closer = "Get closer", sunk = "Your boat was sunk", again = "Relaunch in %ds",
        locked = "Sea screen locked.", unlocked = "Sea screen unlocked: drag panels, drag the corner to size, double click to reset. /boathud locks.",
        reset = "Sea screen positions reset.", off = "Sea screen off; /boathud on.", on = "Sea screen on.",
    },
}

-- Default places, from the bottom or top middle of the screen.
local DEFAULT = {
    hull = { "BOTTOM", -420, 12 },
    ammo = { "BOTTOM", 420, 12 },
    enemy = { "TOP", 0, -90 },
    gear = { "BOTTOM", -420, 82 },
    warn = { "CENTER", 330, 40 },
}

local panels = {}
local unlocked = false
local state                      -- last SEA report
local seen = 0                   -- seconds since it
local warnLeft, warnSide = 0, 0
local sunkLeft = 0
local failed = false

local function DB()
    RebornBoatShopDB = RebornBoatShopDB or {}
    RebornBoatShopDB.hud = RebornBoatShopDB.hud or {}
    return RebornBoatShopDB.hud
end

local function T(k) return L[RebornBoatShopDB and RebornBoatShopDB.lang or "zh"][k] end
local function Red(msg) DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop HUD|r " .. tostring(msg)) end
local function Say(msg) DEFAULT_CHAT_FRAME:AddMessage("|cff60c0ff" .. msg .. "|r") end

local function OnBoat()
    local guid = UnitGUID("vehicle")
    local entry = guid and tonumber(guid:sub(7, 12), 16)
    return entry ~= nil and entry >= 9190000 and entry < 9190100
end

---------------------------------------------------------------------------------------------------------------------
-- panels

local function Put(panel)
    local saved = DB()[panel.key]
    local scale = saved and saved.scale or 1
    panel:SetScale(scale)
    panel:ClearAllPoints()
    if saved and saved.x then
        panel:SetPoint("CENTER", UIParent, "BOTTOMLEFT", saved.x / scale, saved.y / scale)
    else
        local d = DEFAULT[panel.key]
        panel:SetPoint(d[1], UIParent, d[1], d[2] / scale, d[3] / scale)
    end
end

local function Save(panel)
    local x, y = panel:GetCenter()
    if not x then return end
    local scale = panel:GetScale()
    DB()[panel.key] = { x = x * scale, y = y * scale, scale = scale }
end

local function Reset(panel)
    DB()[panel.key] = nil
    Put(panel)
end

local function Text(parent, size, point, x, y, r, g, b)
    local fs = parent:CreateFontString(nil, "OVERLAY")
    fs:SetFont(FONT, size, "OUTLINE")
    fs:SetPoint(point, parent, point, x, y)
    fs:SetTextColor(r, g, b)
    return fs
end

local function Panel(key, w, h, clickThrough)
    local f = CreateFrame("Frame", "RebornBoatHud_" .. key, UIParent)
    f.key, f.clickThrough = key, clickThrough
    f:SetWidth(w)
    f:SetHeight(h)
    f:SetFrameStrata("MEDIUM")
    f:SetClampedToScreen(true)
    f:SetBackdrop({ bgFile = "Interface\\Tooltips\\UI-Tooltip-Background", edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
        edgeSize = 12, insets = { left = 3, right = 3, top = 3, bottom = 3 } })
    f:SetBackdropColor(0.03, 0.08, 0.14, 0.85)
    f:SetBackdropBorderColor(0.72, 0.58, 0.28, 1)
    f:SetMovable(true)
    f:EnableMouse(not clickThrough)
    f:RegisterForDrag("LeftButton")
    f:SetScript("OnDragStart", function(self) self:StartMoving() end)
    f:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        Save(self)
    end)
    f:SetScript("OnMouseUp", function(self)
        local now = GetTime()
        if self.clicked and now - self.clicked < 0.35 then Reset(self) end
        self.clicked = now
    end)

    -- resize from the lower right corner: the whole panel scales
    local grip = CreateFrame("Button", nil, f)
    grip:SetWidth(14)
    grip:SetHeight(14)
    grip:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -2, 2)
    grip:SetNormalTexture(GRIP .. "Up")
    grip:SetHighlightTexture(GRIP .. "Highlight")
    grip:SetPushedTexture(GRIP .. "Down")
    local function Release(self)
        if self.x then
            self.x = nil
            Save(f)
        end
    end
    grip:SetScript("OnMouseDown", function(self)
        Save(f)
        self.x = GetCursorPosition()
        self.from = f:GetScale()
        self.left, self.top = f:GetLeft() * self.from, f:GetTop() * self.from
    end)
    grip:SetScript("OnMouseUp", Release)
    grip:SetScript("OnHide", function(self) self.x = nil end)
    grip:SetScript("OnUpdate", function(self)
        if not self.x then return end
        if not IsMouseButtonDown("LeftButton") then return Release(self) end
        local cursor = GetCursorPosition()
        local scale = math.max(0.6, math.min(1.8, self.from + (cursor - self.x) / UIParent:GetEffectiveScale() / w))
        f:SetScale(scale)
        f:ClearAllPoints()
        f:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", self.left / scale, self.top / scale)
    end)
    f.grip = grip
    if clickThrough then grip:Hide() end

    panels[key] = f
    Put(f)
    f:Hide()
    return f
end

local function Gauge(parent, y, h, r, g, b)
    local bar = CreateFrame("StatusBar", nil, parent)
    bar:SetPoint("TOPLEFT", parent, "TOPLEFT", 10, y)
    bar:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -10, y)
    bar:SetHeight(h)
    bar:SetStatusBarTexture(BAR)
    bar:SetStatusBarColor(r, g, b)
    bar:SetMinMaxValues(0, 1)
    local back = bar:CreateTexture(nil, "BACKGROUND")
    back:SetAllPoints(bar)
    back:SetTexture(0, 0, 0, 0.6)
    bar.text = Text(bar, 11, "CENTER", 0, 0, 1, 1, 1)
    return bar
end

local function Build()
    if panels.hull then return end

    local hull = Panel("hull", 230, 62)
    hull.title = Text(hull, 13, "TOPLEFT", 10, -9, 1, 0.82, 0.35)
    hull.note = Text(hull, 11, "TOPRIGHT", -10, -10, 0.5, 1, 0.6)
    hull.bar = Gauge(hull, -28, 20, 0.2, 0.75, 0.3)

    local ammo = Panel("ammo", 230, 62)
    ammo.title = Text(ammo, 13, "TOPLEFT", 10, -9, 1, 0.82, 0.35)
    ammo.note = Text(ammo, 11, "TOPRIGHT", -10, -10, 1, 0.45, 0.35)
    ammo.bar = Gauge(ammo, -28, 20, 0.9, 0.6, 0.15)

    local gear = Panel("gear", 230, 58)
    gear.title = Text(gear, 13, "TOP", 0, -9, 1, 1, 1)
    gear.note = Text(gear, 10, "BOTTOM", 0, 21, 1, 0.6, 0.35)
    gear.range = Text(gear, 10, "BOTTOM", 0, 8, 0.7, 0.85, 1)

    local enemy = Panel("enemy", 380, 66)
    enemy.title = Text(enemy, 14, "TOP", 0, -8, 1, 0.82, 0.35)
    enemy.bar = Gauge(enemy, -27, 16, 0.8, 0.15, 0.12)
    enemy.note = Text(enemy, 11, "BOTTOM", 0, 7, 0.8, 0.9, 1)

    local warn = Panel("warn", 230, 66, true)
    warn:SetBackdropColor(0.3, 0.02, 0.02, 0.9)
    warn:SetBackdropBorderColor(1, 0.35, 0.2, 1)
    warn.title = Text(warn, 17, "TOP", 0, -9, 1, 0.85, 0.3)
    warn.side = Text(warn, 12, "TOP", 0, -31, 1, 1, 1)
    warn.note = Text(warn, 11, "TOP", 0, -47, 1, 0.6, 0.4)
end

---------------------------------------------------------------------------------------------------------------------
-- drawing

local function Show(panel, yes)
    if yes then panel:Show() else panel:Hide() end
end

local function Fill(bar, now, max)
    bar:SetMinMaxValues(0, math.max(1, max))
    bar:SetValue(now)
end

local function Draw()
    if not panels.hull then return end
    local off = DB().off
    local sailing = not off and state ~= nil and seen < 3 and OnBoat()
    local hull, ammo, gear, enemy, warn = panels.hull, panels.ammo, panels.gear, panels.enemy, panels.warn
    local sample = unlocked

    Show(hull, sailing or sample)
    Show(ammo, sailing or sample)
    Show(gear, sailing or sample)
    Show(enemy, sample or (sailing and state.enemy >= 0))
    -- aiming at something the guns cannot reach: say so before the click
    local short = sailing and not sample and state.enemy >= 0 and state.dist > state.gunRange
        and SpellIsTargeting() and true or false
    Show(warn, sample or (not off and (sunkLeft > 0 or (sailing and (warnLeft > 0 or short)))))

    if sailing or sample then
        local hp, hpMax = sample and 80 or UnitHealth("vehicle"), sample and 100 or UnitHealthMax("vehicle")
        local mp, mpMax = sample and 60 or UnitPower("vehicle"), sample and 100 or UnitPowerMax("vehicle")
        hull.title:SetText(T("hull"))
        Fill(hull.bar, hp, hpMax)
        local percent = hpMax > 0 and hp / hpMax or 0
        hull.bar.text:SetText(string.format("%d / %d  (%d%%)", hp, hpMax, math.floor(percent * 100 + 0.5)))
        if percent > 0.5 then hull.bar:SetStatusBarColor(0.2, 0.75, 0.3)
        elseif percent > 0.25 then hull.bar:SetStatusBarColor(0.9, 0.7, 0.1)
        else hull.bar:SetStatusBarColor(0.85, 0.15, 0.1) end
        local repair = sailing and state.repair or 0
        hull.note:SetText(repair > 0 and string.format(T("repair"), repair) or "")

        ammo.title:SetText(T("ammo"))
        Fill(ammo.bar, mp, mpMax)
        ammo.bar.text:SetText(string.format("%d / %d", mp, mpMax))
        ammo.note:SetText(mp < 10 and T("low") or "")

        local g = sample and 2 or state.gear
        gear.title:SetText(T("gear") .. "  " .. (T("gears")[g] or "?"))
        local boost = sailing and state.boost or 0
        if boost > 0 then gear.note:SetText(string.format(T("boost"), boost))
        elseif g == 2 then gear.note:SetText(T("drain"))
        else gear.note:SetText("") end
        gear.range:SetText(string.format(T("ranges"), sample and 60 or state.range, sample and 50 or state.gunRange))
    end

    if sample or (sailing and state.enemy >= 0) then
        local pct = sample and 70 or state.enemy
        local name = sample and T("enemy") or state.name
        local level = sample and 20 or state.level
        enemy.title:SetText(name .. "  " .. string.format(T("lv"), level))
        Fill(enemy.bar, pct, 100)
        enemy.bar.text:SetText(pct .. "%")
        local dist = sample and 52 or state.dist
        local note = string.format(T("dist"), dist)
        if not sample and dist > state.range then
            note = note .. "  |cffff5040" .. T("far") .. "|r"
        elseif not sample and dist < state.blind then
            note = note .. "  |cffffa030" .. T("near") .. "|r"
        end
        enemy.note:SetText(note)
    end

    if sunkLeft > 0 and not sample then
        warn.title:SetText(T("sunk"))
        warn.side:SetText(string.format(T("again"), math.ceil(sunkLeft)))
        warn.note:SetText("")
    elseif sample or warnLeft > 0 then
        warn.title:SetText(string.format(T("warn"), sample and 1.7 or warnLeft))
        warn.side:SetText(T("sides")[sample and 4 or warnSide] or "")
        warn.note:SetText(T("move"))
    elseif short then
        warn.title:SetText(state.dist > state.range and T("far") or T("gunfar"))
        warn.side:SetText(string.format(T("reach"), state.dist, state.range, state.gunRange))
        warn.note:SetText(T("closer"))
    end
end

local function Unlock(yes)
    unlocked = yes
    local warn = panels.warn
    warn:EnableMouse(yes)
    Show(warn.grip, yes)
end

---------------------------------------------------------------------------------------------------------------------
-- messages and time

local function OnServer(msg)
    local verb, rest = msg:match("^(%u+)\t?(.*)$")
    if verb == "SEA" then
        local gear, boost, repair, pct, level, range, gunRange, blind, dist, name =
            rest:match("^(%d+)\t(%d+)\t(%d+)\t(-?%d+)\t(%d+)\t(%d+)\t(%d+)\t(%d+)\t(%d+)\t(.*)$")
        if not gear then return end
        Build()
        state = { gear = tonumber(gear), boost = tonumber(boost), repair = tonumber(repair),
            enemy = tonumber(pct), level = tonumber(level), range = tonumber(range), gunRange = tonumber(gunRange),
            blind = tonumber(blind), dist = tonumber(dist), name = name }
        seen, sunkLeft = 0, 0
        Draw()
    elseif verb == "WARN" then
        local ms, side = rest:match("^(%d+)\t(%d+)$")
        if not ms then return end
        Build()
        warnLeft, warnSide = tonumber(ms) / 1000, tonumber(side)
        Draw()
    elseif verb == "SUNK" then
        Build()
        sunkLeft, warnLeft, state = tonumber(rest) or 0, 0, nil
        Draw()
    elseif verb == "SEAOFF" then
        state, warnLeft = nil, 0
        Draw()
    end
end

local function Guard(fn, ...)
    if failed then return end
    local ok, err = pcall(fn, ...)
    if not ok then
        failed = true
        Red(err)
    end
end

local clock = CreateFrame("Frame")
local since = 0
clock:SetScript("OnUpdate", function(_, elapsed)
    seen = seen + elapsed
    if warnLeft > 0 then warnLeft = math.max(0, warnLeft - elapsed) end
    if sunkLeft > 0 then sunkLeft = math.max(0, sunkLeft - elapsed) end
    since = since + elapsed
    if since < 0.1 then return end
    since = 0
    Guard(Draw)
end)

clock:RegisterEvent("CHAT_MSG_ADDON")
clock:SetScript("OnEvent", function(_, _, prefix, msg, _, sender)
    if prefix == PREFIX and sender == UnitName("player") then
        Guard(OnServer, msg or "")
    end
end)

SLASH_REBORNBOATHUD1 = "/boathud"
SlashCmdList["REBORNBOATHUD"] = function(text)
    Guard(function()
        Build()
        if text == "reset" then
            for _, panel in pairs(panels) do Reset(panel) end
            Say(T("reset"))
        elseif text == "off" then
            DB().off = true
            Unlock(false)
            Say(T("off"))
        elseif text == "on" then
            DB().off = nil
            Say(T("on"))
        else
            Unlock(not unlocked)
            Say(unlocked and T("unlocked") or T("locked"))
        end
        Draw()
    end)
end
