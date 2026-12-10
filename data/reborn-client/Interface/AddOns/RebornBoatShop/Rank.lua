-- RebornBoatShop (NAVAL6C1/7A/7B): the sea ranking window. Boards: arena rating 1v1, 2v2, 5v5, sinkings, best run,
-- duels (top 20), your own line, the arena queue button and the invitation popup. /searena opens the arena board.
-- Open from the sea duel menu or with /searank (works ashore too). Drag to move, bottom-right corner to resize,
-- mouse wheel scrolls, Esc or x closes. /searank reset puts the window back.

local PREFIX = "RBSHIP"
local K = RebornBoatSkin                        -- shared frame helpers from Expedition.lua
if not K then return end

local L = {
    zh = {
        title = "海战排行榜", tabs = { "1v1", "2v2", "5v5", "击沉榜", "连胜榜", "决斗榜" },
        rating = "积分", wins = "胜", losses = "负", arenaRecord = "%s 积分 %d · %d 胜 %d 负 · 排队比赛可得荣誉点数",
        queue = "%s 排队", unqueue = "取消排队",
        waiting = "%s 排队中：已等 %d 秒 · %d 秒后电脑战船补位", entering = "%s 排队中：已等 %d 秒 · 正在安排进场…", starting = "开战倒计时：%d 秒", invite = "%s 邀请你到竞技海域比一场（不计积分）", accept = "接受", decline = "拒绝",
        place = "名次", name = "船长", sunk = "击沉/被沉", best = "最高连胜", duel = "决斗胜/负",
        loading = "正在读取…", empty = "这个榜上还没有人。", silent = "没有收到服务端回应（服务端是否已更新？）",
        mine = "我的名次：%s / 上榜 %d 人", unlisted = "未上榜",
        record = "击沉 %d · 被沉 %d · 当前连胜 %d · 最高 %d · 决斗 %d 胜 %d 负",
        refresh = "刷新", lang = "EN", total = "总击沉", reset = "海战排行榜窗口已复位。",
    },
    en = {
        title = "Sea War Ranking", tabs = { "1v1", "2v2", "5v5", "Sinkings", "Best run", "Duels" },
        rating = "Rating", wins = "Won", losses = "Lost", arenaRecord = "%s rating %d · %d won %d lost · queue matches pay honor",
        queue = "Queue %s", unqueue = "Leave queue",
        waiting = "%s queued %d s · computer ships in %d s", entering = "%s queued %d s · finding a match…", starting = "Fight starts in %d s", invite = "%s invites you to a sea arena match (unrated)", accept = "Accept", decline = "Decline",
        place = "#", name = "Captain", sunk = "Sunk/Lost", best = "Best run", duel = "Duel W/L",
        loading = "Loading…", empty = "Nobody is on this board yet.", silent = "No answer from the server (is it updated?)",
        mine = "Your place: %s of %d", unlisted = "unlisted",
        record = "Sunk %d · lost %d · run %d · best %d · duels %d won %d lost",
        refresh = "Refresh", lang = "中文", total = "Sunk", reset = "Ranking window is back in place.",
    },
}
local function Lang() return RebornBoatShopDB and RebornBoatShopDB.lang or "zh" end
local function T(k) return L[Lang()][k] end
local function Red(msg) DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBoatShop rank|r " .. tostring(msg)) end
local function Saved()
    RebornBoatShopDB = RebornBoatShopDB or {}
    RebornBoatShopDB.rank = RebornBoatShopDB.rank or {}
    return RebornBoatShopDB.rank
end

local CLASS = { "WARRIOR", "PALADIN", "HUNTER", "ROGUE", "PRIEST", "DEATHKNIGHT", "SHAMAN", "MAGE", "WARLOCK", nil, "DRUID" }
local SIDE = { [0] = "Interface\\PVPFrame\\PVP-Currency-Alliance", [1] = "Interface\\PVPFrame\\PVP-Currency-Horde" }
local function Badge(team) return "|T" .. SIDE[team] .. ":16:16|t" end
local ROW_H, ROW_TOP, BOTTOM, MAXROWS = 22, 112, 112, 20
local W_SUNK, W_BEST, W_DUEL = 92, 70, 88

local window
local board, offset = 1, 0                      -- tab 1..6 on screen
local WIRE = { 3, 4, 5, 0, 1, 2 }               -- the server's number for each tab
local TAB = { [3] = 1, [4] = 2, [5] = 3, [0] = 4, [1] = 5, [2] = 6 }
local SIZE = { 1, 2, 5 }                        -- players a side on the three arena tabs
local function Versus(n) return n .. "v" .. n end
local queued, pick, queuedSize = false, 1, 1    -- pick: the size the queue button offers
local queuedAt, aiAfter, fightAt = 0, 20, 0
local data = {}                                 -- data[board] = { rows = {...}, mine = {...} }
local incoming, askedAt

local function Ask()
    askedAt = GetTime()
    SendAddonMessage(PREFIX, "RANK\t" .. WIRE[board], "WHISPER", UnitName("player"))
end

local function Send(text) SendAddonMessage(PREFIX, text, "WHISPER", UnitName("player")) end

local function Capacity()
    return math.max(1, math.min(MAXROWS, math.floor((window:GetHeight() - ROW_TOP - BOTTOM) / ROW_H)))
end

-- The line above the buttons: how long in the queue, or how long until the fight.
local function Clock()
    if not window then return end
    local now = GetTime()
    local text = ""
    if fightAt > now then
        text = string.format(T("starting"), math.ceil(fightAt - now))
    elseif queued then
        local waited = math.floor(now - queuedAt)
        if waited < aiAfter then text = string.format(T("waiting"), Versus(queuedSize), waited, aiAfter - waited)
        else text = string.format(T("entering"), Versus(queuedSize), waited) end
    end
    window.timer:SetText(text)
end

local function Draw()
    local f = window
    if not f then return end
    f.title:SetText(T("title")); f.lang.text:SetText(T("lang")); f.refresh:SetText(T("refresh"))
    for i, tab in ipairs(f.tabs) do
        tab:SetText(T("tabs")[i])
        tab.skin:Set(i == board and "Skin_OptX" or "Skin_OptN")
    end
    local arena = SIZE[board] ~= nil
    if arena then pick = SIZE[board] end
    f.head.place:SetText(T("place")); f.head.name:SetText(T("name"))
    f.head.sunk:SetText(T(arena and "rating" or "sunk")); f.head.best:SetText(T(arena and "wins" or "best"))
    f.head.duel:SetText(T(arena and "losses" or "duel"))
    f.queue:SetText(queued and T("unqueue") or string.format(T("queue"), Versus(pick)))
    Clock()

    local d = data[board]
    local rows = d and d.rows or {}
    local shown = Capacity()
    offset = math.max(0, math.min(offset, #rows - shown))
    local me = UnitName("player")
    for i = 1, MAXROWS do
        local line, r = f.rows[i], i <= shown and rows[i + offset] or nil
        if r then
            line.place:SetText(r.place); line.name:SetText(r.name)
            if SIDE[r.team] then line.side:SetTexture(SIDE[r.team]); line.side:Show() else line.side:Hide() end
            if arena then               -- the same fields carry rating, wins, losses
                line.sunk:SetText(r.sunk); line.best:SetText(r.lost); line.duel:SetText(r.best)
            else
                line.sunk:SetText(r.sunk .. " / " .. r.lost); line.best:SetText(r.best)
                line.duel:SetText(r.dw .. " / " .. r.dl)
            end
            local c = RAID_CLASS_COLORS and CLASS[r.class] and RAID_CLASS_COLORS[CLASS[r.class]]
            if c then line.name:SetTextColor(c.r, c.g, c.b) else line.name:SetTextColor(0.95, 0.91, 0.82) end
            if r.name == me then line.back:SetVertexColor(0.55, 0.43, 0.16, 0.55)
            else line.back:SetVertexColor(0.04, 0.12, 0.19, i % 2 == 0 and 0.75 or 0.40) end
            line:Show()
        else
            line:Hide()
        end
    end

    if not d then f.note:SetText(T("loading")) elseif #rows == 0 then f.note:SetText(T("empty")) else f.note:SetText("") end
    local m = d and d.mine
    f.total:SetText(m and string.format("%s  %s %d : %d %s", T("total"), Badge(0), m.alliance, m.horde, Badge(1)) or "")
    if m then
        f.mine:SetText(string.format(T("mine"), m.place > 0 and tostring(m.place) or T("unlisted"), m.listed))
        if arena then f.record:SetText(string.format(T("arenaRecord"), Versus(SIZE[board]), m.sunk, m.lost, m.streak))
        else f.record:SetText(string.format(T("record"), m.sunk, m.lost, m.streak, m.best, m.dw, m.dl)) end
    else
        f.mine:SetText(""); f.record:SetText("")
    end
end

local function Build()
    if window then return end
    local f = CreateFrame("Frame", "RebornSeaRankWindow", UIParent)
    f:SetFrameStrata("FULLSCREEN_DIALOG"); f:SetToplevel(true)
    f:SetWidth(520); f:SetHeight(460)
    K.PanelSkin(f)
    f:SetClampedToScreen(true); f:SetMovable(true); f:SetResizable(true)
    f:SetMinResize(500, 340); f:SetMaxResize(760, 660)
    f:EnableMouse(true); f:EnableMouseWheel(true)
    tinsert(UISpecialFrames, "RebornSeaRankWindow")
    local saved = Saved().window
    if saved then
        f:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", saved.x, saved.y)
        f:SetWidth(math.max(500, saved.w)); f:SetHeight(math.max(340, saved.h))
    else
        f:SetPoint("CENTER", UIParent, "CENTER", 0, 40)
    end
    local function Keep() Saved().window = { x = f:GetLeft(), y = f:GetTop(), w = f:GetWidth(), h = f:GetHeight() } end
    K.DragWith(f, f, Keep)

    f.title = K.Text(f, 21); f.title:SetPoint("TOPLEFT", 28, -22); f.title:SetTextColor(0.95, 0.91, 0.82)
    local x = CreateFrame("Button", nil, f, "UIPanelCloseButton")
    x:SetPoint("TOPRIGHT", -8, -8)
    x:SetScript("OnClick", function() f:Hide() end)
    f.lang = CreateFrame("Button", nil, f)
    f.lang:SetWidth(44); f.lang:SetHeight(18); f.lang:SetPoint("TOPRIGHT", -44, -16)
    f.lang.text = K.Text(f.lang, 12, "CENTER"); f.lang.text:SetAllPoints()
    f.lang:SetScript("OnClick", function()
        RebornBoatShopDB = RebornBoatShopDB or {}
        RebornBoatShopDB.lang = Lang() == "zh" and "en" or "zh"
        Draw()
    end)

    f.total = K.Text(f, 13, "RIGHT"); f.total:SetPoint("TOPRIGHT", -98, -23); f.total:SetTextColor(0.94, 0.83, 0.63)

    f.tabs = {}
    for i = 1, 6 do
        local b = K.MakeButton(f, 72, 30, 13)
        b:SetPoint("TOPLEFT", 24 + (i - 1) * 76, -52)
        b:SetScript("OnClick", function() board, offset = i, 0; Ask(); Draw() end)
        b:SetScript("OnLeave", function(self) self.skin:Set(i == board and "Skin_OptX" or "Skin_OptN") end)
        f.tabs[i] = b
    end

    -- Columns: place and name from the left, the three numbers from the right, so the name gets the spare width.
    local function Columns(parent, size)
        local c = {}
        c.place = K.Text(parent, size, "CENTER"); c.place:SetPoint("LEFT", 4, 0); c.place:SetWidth(36)
        c.duel = K.Text(parent, size, "CENTER"); c.duel:SetPoint("RIGHT", -4, 0); c.duel:SetWidth(W_DUEL)
        c.best = K.Text(parent, size, "CENTER"); c.best:SetPoint("RIGHT", -4 - W_DUEL, 0); c.best:SetWidth(W_BEST)
        c.sunk = K.Text(parent, size, "CENTER"); c.sunk:SetPoint("RIGHT", -4 - W_DUEL - W_BEST, 0); c.sunk:SetWidth(W_SUNK)
        c.name = K.Text(parent, size); c.name:SetPoint("LEFT", 68, 0)
        c.name:SetPoint("RIGHT", -8 - W_DUEL - W_BEST - W_SUNK, 0); c.name:SetHeight(size + 2)
        return c
    end
    local top = CreateFrame("Frame", nil, f)
    top:SetPoint("TOPLEFT", 24, -90); top:SetPoint("TOPRIGHT", -24, -90); top:SetHeight(18)
    f.head = Columns(top, 12)
    for _, fs in pairs(f.head) do fs:SetTextColor(0.88, 0.76, 0.54) end
    local rule = f:CreateTexture(nil, "ARTWORK")
    rule:SetTexture("Interface\\Buttons\\WHITE8X8"); rule:SetVertexColor(0.66, 0.54, 0.36, 1)
    rule:SetPoint("TOPLEFT", 24, -109); rule:SetPoint("TOPRIGHT", -24, -109); rule:SetHeight(1)

    f.rows = {}
    for i = 1, MAXROWS do
        local line = CreateFrame("Frame", nil, f)
        line:SetPoint("TOPLEFT", 24, -ROW_TOP - (i - 1) * ROW_H)
        line:SetPoint("TOPRIGHT", -24, -ROW_TOP - (i - 1) * ROW_H)
        line:SetHeight(ROW_H)
        line.back = line:CreateTexture(nil, "BACKGROUND")
        line.back:SetTexture("Interface\\Buttons\\WHITE8X8"); line.back:SetAllPoints()
        for key, fs in pairs(Columns(line, 13)) do line[key] = fs end
        line.side = line:CreateTexture(nil, "ARTWORK")
        line.side:SetWidth(16); line.side:SetHeight(16); line.side:SetPoint("LEFT", 44, 0)
        line:Hide()
        f.rows[i] = line
    end
    f.note = K.Text(f, 14, "CENTER"); f.note:SetPoint("TOP", 0, -ROW_TOP - 26)

    f.mine = K.Text(f, 15); f.mine:SetPoint("BOTTOMLEFT", 28, 52); f.mine:SetTextColor(0.94, 0.83, 0.63)
    f.record = K.Text(f, 12); f.record:SetPoint("BOTTOMLEFT", 28, 28); f.record:SetPoint("BOTTOMRIGHT", -40, 28)
    f.record:SetHeight(14)
    f.refresh = K.MakeButton(f, 90, 28, 13)
    f.refresh:SetPoint("BOTTOMRIGHT", -34, 48)
    f.refresh:SetScript("OnClick", function() data[board] = nil; Ask(); Draw() end)
    f.timer = K.Text(f, 14); f.timer:SetPoint("BOTTOMLEFT", 28, 84); f.timer:SetPoint("BOTTOMRIGHT", -28, 84)
    f.timer:SetHeight(16); f.timer:SetTextColor(0.55, 0.95, 0.70)

    f.queue = K.MakeButton(f, 112, 28, 13, nil, "Skin_OptX")
    f.queue:SetPoint("BOTTOMRIGHT", -130, 48)
    f.queue:SetScript("OnLeave", function(self) self.skin:Set("Skin_OptX") end)
    f.queue:SetScript("OnClick", function() Send(queued and "AQLEAVE" or ("AQJOIN\t" .. pick)) end)

    f:SetScript("OnMouseWheel", function(_, delta) offset = offset - delta * 3; Draw() end)
    f:SetScript("OnSizeChanged", function() if f.record then Draw() end end)
    local grip = K.Grip(f, 22)
    grip:SetPoint("BOTTOMRIGHT", -7, 7)
    grip:SetScript("OnMouseDown", function() f:StartSizing("BOTTOMRIGHT") end)
    grip:SetScript("OnMouseUp", function() f:StopMovingOrSizing(); Keep(); Draw() end)

    local watch = CreateFrame("Frame", nil, f)          -- says so when the server does not answer
    local since = 0
    watch:SetScript("OnUpdate", function(_, elapsed)
        since = since + (elapsed or 0)
        if since >= 0.25 then since = 0; Clock() end
        if askedAt and GetTime() - askedAt > 4 then
            askedAt = nil
            if not data[board] then f.note:SetText(T("silent")) end
        end
    end)
    f:Hide()
    window = f
end

StaticPopupDialogs["REBORN_ARENA_INVITE"] = {
    text = "%s", button1 = "OK", button2 = "No", timeout = 30, whileDead = 0, hideOnEscape = 1, exclusive = 0,
    OnShow = function(self) self:SetFrameStrata("FULLSCREEN_DIALOG"); self:Raise() end,
    OnAccept = function() Send("AACC") end,
    OnCancel = function(_, _, reason) if reason == "clicked" then Send("ADEC") end end,
}

local function Open(tab)
    local ok, err = pcall(function()
        Build()
        board = tab or board
        offset = 0
        window:Show(); window:Raise()
        Ask(); Draw()
    end)
    if not ok then Red(err) end
end

local listener = CreateFrame("Frame")
listener:RegisterEvent("CHAT_MSG_ADDON")
listener:SetScript("OnEvent", function(_, _, prefix, msg, _, sender)
    if prefix ~= PREFIX or not msg or sender ~= UnitName("player") then return end
    -- our own requests come back too (AQJOIN, AINVITE): only the replies carry a tab right after the word
    local queueState, waited, wait, size = msg:match("^AQ\t(%d)\t?(%d*)\t?(%d*)\t?(%d*)$")
    if queueState then
        queued = queueState == "1"
        if queued then
            queuedAt = GetTime() - (tonumber(waited) or 0)
            aiAfter = tonumber(wait) or 20
            queuedSize = tonumber(size) or 1
            fightAt = 0
        end
        if window then Draw() end
        return
    end
    local countdown = msg:match("^AC\t(%d+)$")
    if countdown then
        queued, fightAt = false, GetTime() + tonumber(countdown)
        if window then Draw() end
        return
    end
    local inviter = msg:match("^AINV\t(.+)$")
    if inviter then
        local dialog = StaticPopupDialogs["REBORN_ARENA_INVITE"]
        dialog.button1, dialog.button2 = T("accept"), T("decline")
        StaticPopup_Show("REBORN_ARENA_INVITE", string.format(T("invite"), inviter))
        return
    end
    if msg:sub(1, 2) ~= "RK" then return end
    local ok, err = pcall(function()
        local p = { strsplit("\t", msg) }
        local function N(i) return tonumber(p[i]) or 0 end
        if p[1] == "RKB" then
            incoming = { board = TAB[N(2)] or 1, rows = {} }
        elseif p[1] == "RKR" and incoming then
            table.insert(incoming.rows, { place = N(2), name = p[3], class = N(4), sunk = N(5), lost = N(6),
                best = N(7), dw = N(8), dl = N(9), team = tonumber(p[10]) })
        elseif p[1] == "RKM" and incoming then
            incoming.mine = { place = N(2), sunk = N(3), lost = N(4), streak = N(5), best = N(6), dw = N(7),
                dl = N(8), listed = N(9), alliance = N(10), horde = N(11) }
        elseif p[1] == "RKE" and incoming then
            data[incoming.board] = incoming
            incoming, askedAt = nil, nil
            Draw()
        end
    end)
    if not ok then Red(err) end
end)

RebornSeaRank = { Open = Open }

SLASH_REBORNSEARANK1 = "/searank"
SLASH_REBORNSEAARENA1 = "/searena"
SlashCmdList["REBORNSEAARENA"] = function() Open(1) end
SlashCmdList["REBORNSEARANK"] = function(arg)
    if (arg or ""):lower() == "reset" then
        Saved().window = nil
        if window then
            window:Hide(); window:ClearAllPoints(); window:SetPoint("CENTER", UIParent, "CENTER", 0, 40)
            window:SetWidth(520); window:SetHeight(460)
        end
        DEFAULT_CHAT_FRAME:AddMessage("|cff60c0ff" .. T("reset") .. "|r")
        return
    end
    Open()
end
