-- BGCAT1A/2A: side panels next to the native battleground window and the arena window. Display only; queueing stays native.
local ROW_H, W, H = 20, 240, 380
RebornArenaCatalogData = RebornArenaCatalogData

local function nativeIndexFor(bgId)
    if not GetNumBattlegroundTypes or not GetBattlegroundInfo then return nil end
    for i = 1, GetNumBattlegroundTypes() do
        local name, _, _, _, id = GetBattlegroundInfo(i)
        if id == bgId and name then return i end
    end
end

local function SelectNative(idx)
    -- Never touch the native offset directly. Move the native scroll bar, then click the native button.
    if not PVPBattlegroundFrame then return end
    local function findButton()
        for i = 1, (NUM_DISPLAYED_BATTLEGROUNDS or 5) do
            local b = _G["BattlegroundType" .. i]
            if b and b:IsShown() and b.BGindex == idx then return b end
        end
    end
    local b = findButton()
    if not b then
        local bar = _G["PVPBattlegroundFrameTypeScrollFrameScrollBar"]
        if bar and bar.SetValue then
            local lo, hi = bar:GetMinMaxValues()
            bar:SetValue(math.min(hi or 0, math.max(lo or 0, (idx - 1) * 16)))
        end
        b = findButton()
    end
    if b then b:Click() end
end

-- Generic panel. getParent() returns the native frame; isEnabled(item) -> (enabled, nativeIdx).
local function NewPanel(name, titleText, data, getParent, isEnabled)
    local self = { collapsed = {}, rows = {} }
    local panel, content

    local function GetRow(n)
        local r = self.rows[n]
        if r then return r end
        r = CreateFrame("Button", nil, content)
        r:SetHeight(ROW_H); r:SetWidth(W - 34)
        r.text = r:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
        r.text:SetPoint("LEFT", r, "LEFT", 4, 0); r.text:SetJustifyH("LEFT")
        r.hl = r:CreateTexture(nil, "HIGHLIGHT"); r.hl:SetAllPoints(); r.hl:SetTexture(1, 1, 1, 0.12)
        r:SetScript("OnEnter", function(s)
            if s.tip then GameTooltip:SetOwner(s, "ANCHOR_LEFT"); GameTooltip:SetText(s.tip, 1, 1, 1, 1, 1); GameTooltip:Show() end
        end)
        r:SetScript("OnLeave", function() GameTooltip:Hide() end)
        r:SetScript("OnClick", function(s)
            if s.kind == "head" then
                self.collapsed[s.key] = not self.collapsed[s.key]; self.Refresh()
            elseif s.kind == "bg" and s.nativeIdx then
                SelectNative(s.nativeIdx)
            elseif s.kind == "bg" and s.arenaId ~= nil and RebornArenaCatalog_SetPick then
                RebornArenaCatalog_SetPick(s.arenaId)
            end
        end)
        self.rows[n] = r
        return r
    end

    function self.Refresh()
        if not panel then return end
        local n, y = 0, 0
        local function place(r)
            r:ClearAllPoints(); r:SetPoint("TOPLEFT", content, "TOPLEFT", 0, -y); y = y + ROW_H
        end
        for _, era in ipairs(data) do
            n = n + 1
            local r = GetRow(n); place(r)
            r.kind, r.key, r.nativeIdx, r.tip = "head", era.key, nil, nil
            local cnt = #era.items
            r.text:SetText((self.collapsed[era.key] and "[+] " or "[-] ") .. era.title .. (cnt > 0 and (" (" .. cnt .. ")") or ""))
            r.text:SetTextColor(1, 0.82, 0); r:Show()
            if not self.collapsed[era.key] then
                if cnt == 0 then
                    n = n + 1
                    local e = GetRow(n); place(e)
                    e.kind, e.nativeIdx, e.tip = "none", nil, nil
                    e.text:SetText("    暂无新增"); e.text:SetTextColor(0.5, 0.5, 0.5); e:Show()
                end
                for _, it in ipairs(era.items) do
                    n = n + 1
                    local b = GetRow(n); place(b)
                    local ok, idx, aid = isEnabled(it)
                    b.kind = "bg"; b.nativeIdx = idx; b.arenaId = aid
                    b.text:SetText("    " .. it.name)
                    if ok and aid ~= nil then
                        local picked = self.isPicked and self.isPicked(aid)
                        b.text:SetText((picked and "  >> " or "    ") .. it.name)
                        b.text:SetTextColor(picked and 0.3 or 1, 1, picked and 0.3 or 1)
                        b.tip = aid == 0 and "点击：排队时随机选择全部竞技场（默认）"
                            or "点击：把它设为偏好地图。只会和同样选了它或选随机的队伍匹配；等不到人会提示改成随机"
                    elseif ok then
                        b.text:SetTextColor(1, 1, 1)
                        b.tip = idx and "点击：在左侧原生列表中选中此战场" or "已移植"
                    else
                        b.text:SetTextColor(0.5, 0.5, 0.5)
                        b.tip = it.placeholder and "尚未查到可靠清单，核对后补充" or (it.note or "尚未移植，无法选择")
                    end
                    b:Show()
                end
            end
        end
        for i = n + 1, #self.rows do self.rows[i]:Hide() end
        content:SetHeight(math.max(y, 1))
    end

    function self.Build()
        if panel then return end
        local parent = getParent()
        if not parent then return end
        panel = CreateFrame("Frame", name, parent)
        panel:SetWidth(W); panel:SetHeight(H)
        panel:SetPoint("TOPLEFT", parent, "TOPRIGHT", 6, -20)
        panel:SetFrameStrata("HIGH")
        panel:SetBackdrop({ bgFile = "Interface\\DialogFrame\\UI-DialogBox-Background", edgeFile = "Interface\\DialogFrame\\UI-DialogBox-Border",
            tile = true, tileSize = 16, edgeSize = 16, insets = { left = 4, right = 4, top = 4, bottom = 4 } })
        local solid = panel:CreateTexture(nil, "BACKGROUND")
        solid:SetPoint("TOPLEFT", panel, "TOPLEFT", 4, -4); solid:SetPoint("BOTTOMRIGHT", panel, "BOTTOMRIGHT", -4, 4)
        solid:SetTexture(0.05, 0.05, 0.05, 0.96)
        local title = panel:CreateFontString(nil, "OVERLAY", "GameFontNormal")
        title:SetPoint("TOP", panel, "TOP", 0, -10); title:SetText(titleText)
        local sf = CreateFrame("ScrollFrame", name .. "Scroll", panel, "UIPanelScrollFrameTemplate")
        sf:SetPoint("TOPLEFT", panel, "TOPLEFT", 10, -32); sf:SetPoint("BOTTOMRIGHT", panel, "BOTTOMRIGHT", -30, 14)
        content = CreateFrame("Frame", nil, sf); content:SetWidth(W - 40); content:SetHeight(1)
        sf:SetScrollChild(content)
        self.Refresh()
    end
    return self
end


-- ARENAPICK1A: arena map preference. 0 = random (default). Server tells us which arenas exist ("RAP	LIST").
RebornArenaPickDB = RebornArenaPickDB or {}
local serverArenas = nil       -- set of ids reported by the server; nil = server did not answer (module not installed)
local pickId = 0

local function SendRAP(payload)
    if SendAddonMessage and UnitName then pcall(SendAddonMessage, "RAP", payload, "WHISPER", UnitName("player")) end
end
local function SetPick(id)
    pickId = id or 0
    RebornArenaPickDB.pick = pickId
    SendRAP("PICK	" .. pickId)
    if RebornArenaCatalog_Refresh then RebornArenaCatalog_Refresh() end
end
RebornArenaCatalog_SetPick = SetPick

local function ArenaEnabled(it)
    if not it.arena then return false end
    if serverArenas then return serverArenas[it.arena] == true end
    return false
end

local bgPanel = NewPanel("RebornBGCatalogPanel", "战场分类", RebornBGCatalogData,
    function() return PVPParentFrame or PVPBattlegroundFrame end,
    function(it)
        local idx = it.bg and nativeIndexFor(it.bg)
        return idx ~= nil, idx
    end)

local arenaPanel = NewPanel("RebornArenaCatalogPanel", "竞技场分类", RebornArenaCatalogData,
    function() return ArenaFrame end,
    function(it)
        if it.arenaRandom then return true, nil, 0 end
        if not serverArenas then return it.arena ~= nil, nil, nil end   -- server module not answering: show white, no picking
        local ok = ArenaEnabled(it)
        return ok, nil, ok and it.arena or nil
    end)
arenaPanel.isPicked = function(id) return id == pickId end
RebornArenaCatalog_Refresh = function() arenaPanel.Refresh() end

local hooked = {}
local function Setup()
    local function try(fn) local ok, err = pcall(fn); if not ok and not hooked.warned then hooked.warned = true
        DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBGCatalog: " .. tostring(err) .. "|r") end end
    try(function() bgPanel.Build(); bgPanel.Refresh() end)
    try(function() arenaPanel.Build(); arenaPanel.Refresh() end)
    if PVPBattlegroundFrame and not hooked.bg then
        hooked.bg = true
        PVPBattlegroundFrame:HookScript("OnShow", function() try(function() bgPanel.Build(); bgPanel.Refresh() end) end)
    end
    if ArenaFrame and not hooked.arena then
        hooked.arena = true
        ArenaFrame:HookScript("OnShow", function() try(function() arenaPanel.Build(); arenaPanel.Refresh() end) end)
    end
end

local f = CreateFrame("Frame")
f:RegisterEvent("PLAYER_ENTERING_WORLD"); f:RegisterEvent("UPDATE_BATTLEFIELD_STATUS"); f:RegisterEvent("BATTLEFIELDS_SHOW")
f:RegisterEvent("CHAT_MSG_ADDON")

-- "wait too long with a picked map" prompt
local asked = {}
StaticPopupDialogs["REBORN_ARENAPICK_TIMEOUT"] = {
    text = "还没有找到选了同一张竞技场地图的对手。要改成随机地图继续排队吗？",
    button1 = "改成随机", button2 = "继续等待",
    OnAccept = function() if RebornArenaCatalog_SetPick then RebornArenaCatalog_SetPick(0) end end,
    timeout = 0, whileDead = 1, hideOnEscape = 1,
}
local ticker, acc = CreateFrame("Frame"), 0
ticker:SetScript("OnUpdate", function(_, e)
    acc = acc + e
    if acc < 5 then return end
    acc = 0
    if pickId == 0 or not GetBattlefieldStatus then return end
    for i = 1, (MAX_BATTLEFIELD_QUEUES or 3) do
        local status, _, _, _, _, teamSize, registered = GetBattlefieldStatus(i)
        if status == "queued" and teamSize and teamSize > 0 and not registered and GetBattlefieldTimeWaited then
            local waited = (GetBattlefieldTimeWaited(i) or 0) / 1000
            if waited >= 90 and not asked[i] then
                asked[i] = true
                StaticPopup_Show("REBORN_ARENAPICK_TIMEOUT")
            end
        elseif status ~= "queued" then
            asked[i] = nil
        end
    end
end)

f:SetScript("OnEvent", function(_, event, prefix, msg)
    if event == "CHAT_MSG_ADDON" then
        if prefix == "RAP" and type(msg) == "string" then
            -- Our own "RAP	LIST" request is echoed back to us as a self-whisper ("LIST" with no tab): ignore it.
            -- Only the server's answer has the form "LIST	<ids>" (the list may be empty after the tab).
            local rest = msg:match("^LIST	(.*)$")
            if rest then
                serverArenas = {}
                for id in string.gmatch(rest, "%d+") do serverArenas[tonumber(id)] = true end
                pcall(RebornArenaCatalog_Refresh)
            end
        end
        return
    end
    if event == "PLAYER_ENTERING_WORLD" then
        pickId = (RebornArenaPickDB and RebornArenaPickDB.pick) or 0
        SendRAP("LIST"); SendRAP("PICK	" .. pickId)
    elseif event == "BATTLEFIELDS_SHOW" then
        SendRAP("LIST")
    end
    Setup()
end)
