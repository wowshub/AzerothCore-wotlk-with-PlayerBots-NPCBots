local SMQ = _G.SoloMainQuest

local Options = {}
SMQ.RegisterModule("Options", Options)

local panel
local controls = {}
local optionControls = {}
local refreshControls

local optionLabels = {
    enableMapMarkers = "地图主线任务叹号",
    showMapPanel = "地图章节面板",
    debug = "调试消息",
}

local function setStatus(message)
    SMQ.ProductDB.last_options_status = message
    if controls.status then
        controls.status:SetText("最后操作: " .. tostring(message or "暂无"))
    end
end

local function announceStatus(message)
    setStatus(message)
    SMQ.Print(message)
end

local function createTitle(parent, text)
    local title = parent:CreateFontString(nil, "ARTWORK", "GameFontNormalLarge")
    title:SetPoint("TOPLEFT", parent, "TOPLEFT", 16, -16)
    title:SetText(text)
    return title
end

local function createSubText(parent, anchor, text)
    local line = parent:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
    line:SetPoint("TOPLEFT", anchor, "BOTTOMLEFT", 0, -8)
    line:SetWidth(560)
    line:SetJustifyH("LEFT")
    line:SetText(text)
    return line
end

local function applyOption(key, enabled)
    SMQ.SetOption(key, enabled and true or false)
    announceStatus((optionLabels[key] or key) .. ": " .. (enabled and "开启" or "关闭"))
end

local function createOptionRow(parent, key, text, anchor, offsetY)
    local row = CreateFrame("Button", "SoloMainQuestOptionRow" .. key, parent)
    row:SetWidth(430)
    row:SetHeight(28)
    row:SetPoint("TOPLEFT", anchor, "BOTTOMLEFT", 0, offsetY or -8)
    row:EnableMouse(true)
    if parent.GetFrameLevel and row.SetFrameLevel then
        row:SetFrameLevel(parent:GetFrameLevel() + 10)
    end

    row.highlight = row:CreateTexture(nil, "BACKGROUND")
    row.highlight:SetTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight")
    row.highlight:SetBlendMode("ADD")
    row.highlight:SetAllPoints(row)
    row.highlight:Hide()

    row.box = row:CreateTexture(nil, "ARTWORK")
    row.box:SetWidth(24)
    row.box:SetHeight(24)
    row.box:SetPoint("LEFT", row, "LEFT", 0, 0)
    row.box:SetTexture("Interface\\Buttons\\UI-CheckBox-Up")

    row.check = row:CreateTexture(nil, "OVERLAY")
    row.check:SetWidth(24)
    row.check:SetHeight(24)
    row.check:SetPoint("CENTER", row.box, "CENTER", 0, 0)
    row.check:SetTexture("Interface\\Buttons\\UI-CheckBox-Check")

    row.text = row:CreateFontString(nil, "ARTWORK", "GameFontNormal")
    row.text:SetPoint("LEFT", row.box, "RIGHT", 4, 0)
    row.text:SetText(text)

    row:SetScript("OnEnter", function(self)
        self.highlight:Show()
    end)
    row:SetScript("OnLeave", function(self)
        self.highlight:Hide()
    end)
    row:SetScript("OnMouseUp", function(_, button)
        if button == "LeftButton" then
            applyOption(key, not SMQ.GetOption(key))
        end
    end)

    controls[key] = row
    optionControls[key] = row
    return row
end

function Options:ClearManualTracking()
    local map = SMQ.modules and SMQ.modules.Map
    if map and map.ClearManualTracking and map:ClearManualTracking() then
        announceStatus("已请求清除手动追踪，等待服务端确认。")
        return true
    end
    announceStatus("清除手动追踪请求发送失败。")
    return false
end

refreshControls = function()
    if not panel then
        return
    end
    for key, control in pairs(optionControls) do
        local enabled = SMQ.GetOption(key) and true or false
        if enabled then
            control.check:Show()
            control.text:SetTextColor(1, 0.82, 0, 1)
        else
            control.check:Hide()
            control.text:SetTextColor(0.55, 0.55, 0.55, 1)
        end
    end
    if controls.version then
        controls.version:SetText("当前数据版本: " .. tostring(SMQ.dataVersion or "unknown"))
    end
    if controls.lastSync then
        local character = SMQ.StateStore:GetCharacter()
        controls.lastSync:SetText("上次服务端同步: "
            .. tostring(character.last_valid_batch_at
                or "暂无（当前显示缓存）"))
    end
    if controls.connection then
        local character = SMQ.StateStore:GetCharacter()
        local connected = SMQ.Protocol:GetCurrentSession() > 0
            and character.last_valid_batch_at
        controls.connection:SetText(connected and "服务端连接: 已同步" or "服务端连接: 离线（显示缓存摘要）")
    end
    if controls.protocol then
        local character = SMQ.StateStore:GetCharacter()
        controls.protocol:SetText("SMQ2 session="
            .. tostring(SMQ.Protocol:GetCurrentSession())
            .. " catalogRevision="
            .. tostring(character.catalog_revision or 0)
            .. " lastBatchError="
            .. tostring(character.last_batch_error or "none"))
    end
    if controls.status then
        controls.status:SetText("最后操作: "
            .. tostring(SMQ.ProductDB.last_options_status or "暂无"))
    end
end

local function buildPanel()
    if panel then
        return panel
    end

    panel = CreateFrame("Frame", "SoloMainQuestOptionsPanel", UIParent)
    panel.name = "Solo Main Quest"
    panel:EnableMouse(true)

    local title = createTitle(panel, "Solo Main Quest")
    local subtitle = createSubText(panel, title, "主线任务地图和章节面板设置。")

    local anchor = subtitle
    anchor = createOptionRow(panel, "enableMapMarkers", "显示地图主线任务叹号", anchor, -18)
    anchor = createOptionRow(panel, "showMapPanel", "显示地图章节面板", anchor, -6)
    anchor = createOptionRow(panel, "debug", "显示调试消息", anchor, -6)

    controls.clearTracking = CreateFrame("Button", "SoloMainQuestClearTrackingButton", panel, "UIPanelButtonTemplate")
    controls.clearTracking:SetWidth(170)
    controls.clearTracking:SetHeight(24)
    controls.clearTracking:SetPoint("TOPLEFT", anchor, "BOTTOMLEFT", 0, -12)
    controls.clearTracking:SetText("清除手动追踪")
    controls.clearTracking:SetScript("OnClick", function()
        Options:ClearManualTracking()
    end)
    anchor = controls.clearTracking

    controls.status = panel:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
    controls.status:SetPoint("TOPLEFT", anchor, "BOTTOMLEFT", 0, -14)
    controls.status:SetWidth(440)
    controls.status:SetJustifyH("LEFT")
    controls.status:SetText("")

    controls.version = panel:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
    controls.version:SetPoint("TOPLEFT", controls.status, "BOTTOMLEFT", 0, -8)
    controls.version:SetText("")

    controls.connection = panel:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
    controls.connection:SetPoint("TOPLEFT", controls.version, "BOTTOMLEFT", 0, -8)
    controls.connection:SetText("")

    controls.lastSync = panel:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
    controls.lastSync:SetPoint("TOPLEFT", controls.connection, "BOTTOMLEFT", 0, -8)
    controls.lastSync:SetText("")

    controls.protocol = panel:CreateFontString(nil, "ARTWORK", "GameFontHighlightSmall")
    controls.protocol:SetPoint("TOPLEFT", controls.lastSync, "BOTTOMLEFT", 0, -8)
    controls.protocol:SetWidth(560)
    controls.protocol:SetJustifyH("LEFT")
    controls.protocol:SetText("")

    panel:SetScript("OnShow", refreshControls)
    if InterfaceOptions_AddCategory then
        InterfaceOptions_AddCategory(panel)
    end

    refreshControls()
    return panel
end

function Options:Initialize()
    buildPanel()
end

SMQ.RegisterListener("OPTIONS_CHANGED", refreshControls)
SMQ.RegisterListener("STATUS_UPDATED", refreshControls)

SLASH_SOLOMAINQUESTOPTIONS1 = "/smqoptions"
SlashCmdList.SOLOMAINQUESTOPTIONS = function()
    buildPanel()
    if InterfaceOptionsFrame_OpenToCategory then
        InterfaceOptionsFrame_OpenToCategory(panel)
    elseif InterfaceOptionsFrame then
        InterfaceOptionsFrame:Show()
    end
end
