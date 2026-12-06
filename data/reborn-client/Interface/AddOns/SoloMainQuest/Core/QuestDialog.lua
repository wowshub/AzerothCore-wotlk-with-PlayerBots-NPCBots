local SMQ = _G.SoloMainQuest

local QuestDialog = {}
SMQ.RegisterModule("QuestDialog", QuestDialog)

local ICON_SIZE = 18
local ICON_OFFSET_X = 3
local ICON_OFFSET_Y = 1
local TEXT_OFFSET_X = 24
local TEXT_WIDTH_REDUCTION = 4
local REFRESH_INTERVAL = 0.15
local refreshFrame

local function storePoint(region)
    if not region or not region.GetPoint then
        return nil
    end
    local point, relativeTo, relativePoint, xOfs, yOfs = region:GetPoint(1)
    if not point then
        return nil
    end
    return {
        point = point,
        relativeTo = relativeTo,
        relativePoint = relativePoint,
        xOfs = xOfs or 0,
        yOfs = yOfs or 0,
    }
end

local function applyPoint(region, saved, fallbackParent, xOfs, yOfs)
    if not region then
        return
    end
    region:ClearAllPoints()
    if saved and saved.point then
        region:SetPoint(saved.point, saved.relativeTo, saved.relativePoint, saved.xOfs or 0, saved.yOfs or 0)
    elseif fallbackParent then
        region:SetPoint("TOPLEFT", fallbackParent, "TOPLEFT", xOfs or 0, yOfs or 0)
    end
end

local function rememberLayout(button, icon)
    if not button or button.SoloMainQuestOriginalLayout then
        return
    end
    local font = button.GetFontString and button:GetFontString()
    button.SoloMainQuestOriginalLayout = {
        iconWidth = icon and icon.GetWidth and icon:GetWidth() or 16,
        iconHeight = icon and icon.GetHeight and icon:GetHeight() or 16,
        iconPoint = storePoint(icon),
        textWidth = font and font.GetWidth and font:GetWidth() or nil,
        textPoint = storePoint(font),
    }
end

local function restoreLayout(button, icon)
    if not button or not icon then
        return
    end
    local layout = button.SoloMainQuestOriginalLayout
    if not layout then
        return
    end
    icon:SetWidth(layout.iconWidth or 16)
    icon:SetHeight(layout.iconHeight or 16)
    if icon.Show then
        icon:Show()
    end
    applyPoint(icon, layout.iconPoint, button, 4, 2)

    local font = button.GetFontString and button:GetFontString()
    if font then
        if layout.textWidth then
            font:SetWidth(layout.textWidth)
        end
        applyPoint(font, layout.textPoint, button, 20, 0)
    end
end

local function ensureDialogIcon(button)
    if not button then
        return nil
    end
    if button.SoloMainQuestDialogIcon then
        return button.SoloMainQuestDialogIcon
    end
    if not button.CreateTexture then
        return nil
    end
    local icon = button:CreateTexture(nil, "OVERLAY")
    icon.SoloMainQuestOwned = true
    if icon.SetDrawLayer then
        icon:SetDrawLayer("OVERLAY", 7)
    end
    icon:SetWidth(ICON_SIZE)
    icon:SetHeight(ICON_SIZE)
    icon:SetPoint("TOPLEFT", button, "TOPLEFT", ICON_OFFSET_X, ICON_OFFSET_Y)
    icon:Hide()
    button.SoloMainQuestDialogIcon = icon
    return icon
end

local function stripTitle(title)
    if not title then
        return nil
    end
    title = tostring(title)
    title = string.gsub(title, "^%s*%[[%d%s%+%-]+%]%s*", "")
    return title
end

local function resolveDialogMarker(title, state)
    local entry = SMQ.UnitEntry("npc")
    return SMQ.MarkerResolver:ResolveDialog(entry, stripTitle(title), state)
end

local function textureForDialogState(record)
    if not record then
        return nil
    end
    return record.texture or SMQ.TaskTypes:GetTexture(record.typeKey, string.lower(record.state or "AVAILABLE"))
end

local function observeDialogRecord(record)
    return record and SMQ.MarkerResolver.ObserveQuestState
        and SMQ.MarkerResolver:ObserveQuestState(record.quest, record.state)
end

local function setMainQuestIcon(button, stockIcon, record)
    if not button or not stockIcon or not record then
        return
    end
    rememberLayout(button, stockIcon)
    local icon = ensureDialogIcon(button)
    if not icon then
        return
    end

    icon:SetTexture(textureForDialogState(record))
    icon:SetVertexColor(1, 1, 1)
    icon:SetWidth(ICON_SIZE)
    icon:SetHeight(ICON_SIZE)
    icon:ClearAllPoints()
    icon:SetPoint("TOPLEFT", button, "TOPLEFT", ICON_OFFSET_X, ICON_OFFSET_Y)
    icon:Show()
    if stockIcon.Hide then
        stockIcon:Hide()
    end

    local font = button.GetFontString and button:GetFontString()
    if font then
        font:ClearAllPoints()
        font:SetPoint("TOPLEFT", button, "TOPLEFT", TEXT_OFFSET_X, 0)
        local width = button.GetWidth and button:GetWidth() or 300
        font:SetWidth(math.max(1, width - TEXT_OFFSET_X - TEXT_WIDTH_REDUCTION))
    end
    button.SoloMainQuestDialogMarker = record
end

local function resetDialogButton(button, stockIcon)
    if not button or not stockIcon then
        return
    end
    if button.SoloMainQuestDialogIcon then
        button.SoloMainQuestDialogIcon:Hide()
    end
    if button.SoloMainQuestDialogMarker then
        button.SoloMainQuestDialogMarker = nil
        restoreLayout(button, stockIcon)
    elseif stockIcon.Show then
        stockIcon:Show()
    end
end

local function iconLooksComplete(icon)
    if not icon or not icon.GetTexture then
        return false
    end
    local texture = icon:GetTexture()
    texture = texture and tostring(texture) or ""
    return string.find(texture, "ActiveQuestIcon", 1, true) or string.find(texture, "Complete", 1, true)
end

local function gossipButtonIsComplete(button, icon)
    if GetGossipActiveQuests and button and button.GetID then
        local activeQuests = {GetGossipActiveQuests()}
        local activeIndex = tonumber(button:GetID())
        local fieldIndex = activeIndex and ((activeIndex - 1) * 4 + 1)
        if fieldIndex and activeQuests[fieldIndex] ~= nil then
            local isComplete = activeQuests[fieldIndex + 3]
            return isComplete and isComplete ~= 0 or false
        end
    end
    return iconLooksComplete(icon)
end

local function updateQuestGreetingButtons()
    if not GetNumActiveQuests or not GetNumAvailableQuests then
        return
    end
    local numActive = GetNumActiveQuests() or 0
    local numAvailable = GetNumAvailableQuests() or 0
    local maxButtons = MAX_NUM_QUESTS or 32

    local observedState = false
    for i = 1, numActive do
        local button = _G["QuestTitleButton" .. tostring(i)]
        local icon = button and _G[button:GetName() .. "QuestIcon"]
        local title, isComplete = GetActiveTitle(i)
        local record = resolveDialogMarker(title, isComplete and "COMPLETE" or "ACTIVE")
        if record then
            setMainQuestIcon(button, icon, record)
            observedState = observeDialogRecord(record) or observedState
        else
            resetDialogButton(button, icon)
        end
    end

    for i = 1, numAvailable do
        local buttonIndex = numActive + i
        local button = _G["QuestTitleButton" .. tostring(buttonIndex)]
        local icon = button and _G[button:GetName() .. "QuestIcon"]
        local title = GetAvailableTitle(i)
        local record = resolveDialogMarker(title, "AVAILABLE")
        if record then
            setMainQuestIcon(button, icon, record)
            observedState = observeDialogRecord(record) or observedState
        else
            resetDialogButton(button, icon)
        end
    end

    for i = numActive + numAvailable + 1, maxButtons do
        local button = _G["QuestTitleButton" .. tostring(i)]
        local icon = button and _G[button:GetName() .. "QuestIcon"]
        resetDialogButton(button, icon)
    end
    if observedState then
        SMQ.Dispatch("DIALOG_QUEST_STATES_UPDATED")
    end
end

local function updateGossipButtons()
    local maxButtons = NUMGOSSIPBUTTONS or 32
    local observedState = false
    for i = 1, maxButtons do
        local button = _G["GossipTitleButton" .. tostring(i)]
        local icon = button and _G[button:GetName() .. "GossipIcon"]
        if button and icon and button.IsShown and button:IsShown() and (button.type == "Available" or button.type == "Active") then
            local title = button.GetText and button:GetText()
            local state = "AVAILABLE"
            if button.type == "Active" then
                state = gossipButtonIsComplete(button, icon) and "COMPLETE" or "ACTIVE"
            end
            local record = resolveDialogMarker(title, state)
            if record then
                setMainQuestIcon(button, icon, record)
                observedState = observeDialogRecord(record) or observedState
            else
                resetDialogButton(button, icon)
            end
        else
            resetDialogButton(button, icon)
        end
    end
    if observedState then
        SMQ.Dispatch("DIALOG_QUEST_STATES_UPDATED")
    end
end

local function hookFunction(name, callback)
    if not hooksecurefunc or not _G[name] then
        return false
    end
    hooksecurefunc(name, callback)
    return true
end

function QuestDialog:Initialize()
    hookFunction("QuestFrameGreetingPanel_OnShow", updateQuestGreetingButtons)
    hookFunction("GossipFrameUpdate", updateGossipButtons)
    hookFunction("GossipFrameAvailableQuestsUpdate", updateGossipButtons)
    hookFunction("GossipFrameActiveQuestsUpdate", updateGossipButtons)

    if QuestFrameGreetingPanel and QuestFrameGreetingPanel.HookScript then
        QuestFrameGreetingPanel:HookScript("OnShow", updateQuestGreetingButtons)
    end
    if GossipFrame and GossipFrame.HookScript then
        GossipFrame:HookScript("OnShow", updateGossipButtons)
    end

    if CreateFrame and not refreshFrame then
        refreshFrame = CreateFrame("Frame")
        local elapsed = 0
        refreshFrame:SetScript("OnUpdate", function(_, delta)
            elapsed = elapsed + delta
            if elapsed < REFRESH_INTERVAL then
                return
            end
            elapsed = 0
            if QuestFrameGreetingPanel and QuestFrameGreetingPanel.IsShown
                and QuestFrameGreetingPanel:IsShown() then
                updateQuestGreetingButtons()
            end
            if GossipFrame and GossipFrame.IsShown and GossipFrame:IsShown() then
                updateGossipButtons()
            end
        end)
    end
end

local function debugDialogButton(buttonIndex, title, state)
    local button = _G["QuestTitleButton" .. tostring(buttonIndex)]
    local stockIcon = button and _G[button:GetName() .. "QuestIcon"]
    local record, reason = resolveDialogMarker(title, state)
    local customIcon = button and button.SoloMainQuestDialogIcon
    local customShown = customIcon and customIcon.IsShown and customIcon:IsShown() or false
    local customTexture = customIcon and customIcon.GetTexture and customIcon:GetTexture() or "nil"
    local stockShown = stockIcon and stockIcon.IsShown and stockIcon:IsShown() or false
    SMQ.Print("dialog[" .. tostring(buttonIndex) .. "] title=" .. tostring(title)
        .. " resolved=" .. tostring(record and record.quest or reason)
        .. " type=" .. tostring(record and record.typeKey or "nil")
        .. " state=" .. tostring(record and record.state or state)
        .. " custom=" .. tostring(customShown)
        .. " stock=" .. tostring(stockShown)
        .. " texture=" .. tostring(customTexture))
end

SLASH_SOLOMAINQUESTDIALOG1 = "/smqdialog"
SlashCmdList = SlashCmdList or {}
SlashCmdList.SOLOMAINQUESTDIALOG = function()
    updateQuestGreetingButtons()
    local entry = SMQ.UnitEntry("npc")
    local numActive = GetNumActiveQuests and (GetNumActiveQuests() or 0) or 0
    local numAvailable = GetNumAvailableQuests and (GetNumAvailableQuests() or 0) or 0
    local character = SMQ.StateStore and SMQ.StateStore:GetCharacter()
    SMQ.Print("dialog entry=" .. tostring(entry)
        .. " active=" .. tostring(numActive)
        .. " available=" .. tostring(numAvailable)
        .. " cacheHidden=" .. tostring(character and character.cacheHiddenReason or "nil"))
    for index = 1, numActive do
        local title, isComplete = GetActiveTitle(index)
        debugDialogButton(index, title, isComplete and "COMPLETE" or "ACTIVE")
    end
    for index = 1, numAvailable do
        local buttonIndex = numActive + index
        debugDialogButton(buttonIndex, GetAvailableTitle(index), "AVAILABLE")
    end
end
