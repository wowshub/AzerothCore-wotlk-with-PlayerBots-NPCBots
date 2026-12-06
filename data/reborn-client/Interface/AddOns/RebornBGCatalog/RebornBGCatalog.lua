-- BGCAT1A: side panel next to the native battleground window. Display only; queueing stays native.
local DATA = RebornBGCatalogData
local ROW_H, W, H = 20, 240, 380
local collapsed = {}
local panel, content, rows = nil, nil, {}

local function nativeIndexFor(bgId)
    if not GetNumBattlegroundTypes or not GetBattlegroundInfo then return nil end
    for i = 1, GetNumBattlegroundTypes() do
        local name, canEnter, _, _, id = GetBattlegroundInfo(i)
        if id == bgId and name then return i, name, canEnter end
    end
end

local function SelectNative(idx)
    -- Never touch the native offset directly (native code then indexes a nil button). Move the native scroll bar,
    -- then click the native button that now shows this battleground.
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

local function GetRow(n)
    local r = rows[n]
    if r then return r end
    r = CreateFrame("Button", nil, content)
    r:SetHeight(ROW_H); r:SetWidth(W - 34)
    r.text = r:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    r.text:SetPoint("LEFT", r, "LEFT", 4, 0); r.text:SetJustifyH("LEFT")
    r.hl = r:CreateTexture(nil, "HIGHLIGHT"); r.hl:SetAllPoints(); r.hl:SetTexture(1, 1, 1, 0.12)
    r:SetScript("OnEnter", function(self)
        if self.tip then GameTooltip:SetOwner(self, "ANCHOR_LEFT"); GameTooltip:SetText(self.tip, 1, 1, 1, 1, 1); GameTooltip:Show() end
    end)
    r:SetScript("OnLeave", function() GameTooltip:Hide() end)
    r:SetScript("OnClick", function(self)
        if self.kind == "head" then
            collapsed[self.key] = not collapsed[self.key]; RebornBGCatalog_Refresh()
        elseif self.kind == "bg" and self.nativeIdx then
            SelectNative(self.nativeIdx)
        end
    end)
    rows[n] = r
    return r
end

function RebornBGCatalog_Refresh()
    if not panel then return end
    local n, y = 0, 0
    for _, era in ipairs(DATA) do
        n = n + 1
        local r = GetRow(n)
        r:ClearAllPoints(); r:SetPoint("TOPLEFT", content, "TOPLEFT", 0, -y); y = y + ROW_H
        r.kind, r.key, r.nativeIdx, r.tip = "head", era.key, nil, nil
        local mark = collapsed[era.key] and "[+] " or "[-] "
        local cnt = #era.items
        r.text:SetText(mark .. era.title .. (cnt > 0 and (" (" .. cnt .. ")") or ""))
        r.text:SetTextColor(1, 0.82, 0)
        r:Show()
        if not collapsed[era.key] then
            if cnt == 0 then
                n = n + 1
                local e = GetRow(n)
                e:ClearAllPoints(); e:SetPoint("TOPLEFT", content, "TOPLEFT", 0, -y); y = y + ROW_H
                e.kind, e.nativeIdx, e.tip = "none", nil, nil
                e.text:SetText("    暂无新增战场"); e.text:SetTextColor(0.5, 0.5, 0.5); e:Show()
            end
            for _, it in ipairs(era.items) do
                n = n + 1
                local b = GetRow(n)
                b:ClearAllPoints(); b:SetPoint("TOPLEFT", content, "TOPLEFT", 0, -y); y = y + ROW_H
                local idx = it.bg and nativeIndexFor(it.bg)
                b.kind = "bg"; b.nativeIdx = idx
                if idx then
                    b.text:SetText("    " .. it.name); b.text:SetTextColor(1, 1, 1)
                    b.tip = "点击：在左侧原生列表中选中此战场"
                else
                    b.text:SetText("    " .. it.name); b.text:SetTextColor(0.5, 0.5, 0.5)
                    b.tip = it.placeholder and "尚未查到可靠清单，核对后补充" or "尚未移植，无法选择"
                end
                b:Show()
            end
        end
    end
    for i = n + 1, #rows do rows[i]:Hide() end
    content:SetHeight(math.max(y, 1))
end

local function Build()
    if panel or not PVPBattlegroundFrame then return end
    panel = CreateFrame("Frame", "RebornBGCatalogPanel", PVPParentFrame or PVPBattlegroundFrame)
    panel:SetWidth(W); panel:SetHeight(H)
    panel:SetPoint("TOPLEFT", PVPParentFrame or PVPBattlegroundFrame, "TOPRIGHT", 6, -20)
    panel:SetFrameStrata("HIGH")
    panel:SetBackdrop({ bgFile = "Interface\\DialogFrame\\UI-DialogBox-Background", edgeFile = "Interface\\DialogFrame\\UI-DialogBox-Border",
        tile = true, tileSize = 16, edgeSize = 16, insets = { left = 4, right = 4, top = 4, bottom = 4 } })
    local solid = panel:CreateTexture(nil, "BACKGROUND"); solid:SetPoint("TOPLEFT", panel, "TOPLEFT", 4, -4); solid:SetPoint("BOTTOMRIGHT", panel, "BOTTOMRIGHT", -4, 4); solid:SetTexture(0.05, 0.05, 0.05, 0.96)
    local title = panel:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    title:SetPoint("TOP", panel, "TOP", 0, -10); title:SetText("战场分类")
    local sf = CreateFrame("ScrollFrame", "RebornBGCatalogScroll", panel, "UIPanelScrollFrameTemplate")
    sf:SetPoint("TOPLEFT", panel, "TOPLEFT", 10, -32); sf:SetPoint("BOTTOMRIGHT", panel, "BOTTOMRIGHT", -30, 14)
    content = CreateFrame("Frame", nil, sf); content:SetWidth(W - 40); content:SetHeight(1)
    sf:SetScrollChild(content)
    RebornBGCatalog_Refresh()
end


-- Make the native PvP window draggable (position kept in RebornBGCatalogDB). The side panel is its child, so it follows.
local function SetupDrag()
    local pf = PVPParentFrame
    if not pf or pf.rebornDrag then return end
    pf.rebornDrag = true
    RebornBGCatalogDB = RebornBGCatalogDB or {}
    pf:SetMovable(true); pf:EnableMouse(true); pf:SetClampedToScreen(true)
    pf:RegisterForDrag("LeftButton")
    pf:SetScript("OnDragStart", function(self) self:StartMoving() end)
    pf:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local p, _, rp, x, y = self:GetPoint(1)
        if p then RebornBGCatalogDB.pos = { p, rp, x, y } end
    end)
    local function restore()
        local d = RebornBGCatalogDB and RebornBGCatalogDB.pos
        if d then pf:ClearAllPoints(); pf:SetPoint(d[1], UIParent, d[2], d[3], d[4]) end
    end
    pf:HookScript("OnShow", function() pcall(restore) end)
    pcall(restore)
end

local f = CreateFrame("Frame")
f:RegisterEvent("PLAYER_ENTERING_WORLD"); f:RegisterEvent("UPDATE_BATTLEFIELD_STATUS")
f:SetScript("OnEvent", function()
    local ok, err = pcall(function()
        Build(); SetupDrag()
        if panel then RebornBGCatalog_Refresh() end
    end)
    if not ok and not f.warned then f.warned = true; DEFAULT_CHAT_FRAME:AddMessage("|cffff4040RebornBGCatalog: " .. tostring(err) .. "|r") end
end)
if PVPBattlegroundFrame then PVPBattlegroundFrame:HookScript("OnShow", function() pcall(Build); pcall(SetupDrag); pcall(RebornBGCatalog_Refresh) end) end
