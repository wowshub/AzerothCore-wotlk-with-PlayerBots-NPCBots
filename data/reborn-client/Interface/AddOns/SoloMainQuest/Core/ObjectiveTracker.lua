local SMQ = _G.SoloMainQuest
local Tracker = {rows = {}, previousVisibility = {}, previousTasks = {}}
SMQ.RegisterModule("ObjectiveTracker", Tracker)

local WIDTH, PADDING, ROW_GAP = 286, 8, 10
local BAR_HEIGHT, REWARD_CELL_HEIGHT, REWARD_ROW_HEIGHT = 16, 25, 27
local TITLE_MIN_HEIGHT, OBJECTIVE_MIN_HEIGHT = 20, 12
local TEXT_GAP, BAR_GAP, REWARD_GAP, BOTTOM_PADDING = 5, 5, 10, 4
local ENTRY_SOUND = "Interface\\AddOns\\SoloMainQuest\\Sounds\\UI_Scenario_Stage_End.ogg"
local COMPLETE_SOUND = "Interface\\AddOns\\SoloMainQuest\\Sounds\\UI_Bonus_Event_System_Vignettes.ogg"
local BANNER_ATLAS = "Interface\\AddOns\\SoloMainQuest\\Textures\\BonusObjective\\WorldQuestBannerAtlas.blp"
local REWARD_ATLAS = "Interface\\AddOns\\SoloMainQuest\\Textures\\BonusObjective\\ObjectiveRewardsAtlas.blp"
local RETAIL_XP_ICON = "Interface\\AddOns\\SoloMainQuest\\Textures\\BonusObjective\\XP_Icon_Retail.blp"

local function characterState()
    return SMQ.GetProductCharacter and SMQ.GetProductCharacter()
end

local function SetAtlas(texture, path, left, right, top, bottom)
    texture:SetTexture(path)
    texture:SetTexCoord(left, right, top, bottom)
end

local function readVirtualTasks()
    local tasks = {}
    local scope = SMQ.StateStore and SMQ.StateStore:GetScope("virtual_tasks")
    for _, record in pairs(scope and scope.records or {}) do
        if record.family == "VT" then
            local fields = record.fields or {}
            local visible = tonumber(fields[6]) == 1
            tasks[#tasks + 1] = {
                taskId = tonumber(fields[1]) or 0,
                typeKey = fields[2] or "area",
                title = fields[3] ~= "" and fields[3] or "额外目标",
                objective = fields[4] or "",
                state = fields[5] or "HIDDEN",
                visible = visible,
                current = tonumber(fields[7]) or 0,
                required = math.max(1, tonumber(fields[8]) or 1),
                rewardXp = tonumber(fields[9]) or 0,
                rewardMoney = tonumber(fields[10]) or 0,
                rewardItemId = tonumber(fields[11]) or 0,
                rewardItemCount = tonumber(fields[12]) or 0,
            }
        end
    end
    table.sort(tasks, function(left, right) return left.taskId < right.taskId end)
    return tasks
end

local function FormatObjectiveText(task)
    local objective = task.objective ~= "" and task.objective or task.title
    return objective .. "：" .. tostring(task.current) .. "/" .. tostring(task.required)
end

local function FormatMoney(copper)
    if GetMoneyString then return GetMoneyString(copper, true) end
    local gold = math.floor(copper / 10000)
    local silver = math.floor(copper / 100) % 100
    local coins = copper % 100
    local parts = {}
    if gold > 0 then parts[#parts + 1] = gold .. "金" end
    if silver > 0 then parts[#parts + 1] = silver .. "银" end
    if coins > 0 or #parts == 0 then parts[#parts + 1] = coins .. "铜" end
    return table.concat(parts, " ")
end

local function nativeTrackerAnchor()
    local lowest, lowestBottom
    for index = 1, 50 do
        local line = _G["WatchFrameLine" .. index]
        if line and line:IsShown() and line:GetBottom() then
            local bottom = line:GetBottom()
            if not lowestBottom or bottom < lowestBottom then lowest, lowestBottom = line, bottom end
        end
    end
    return lowest or _G.WatchFrame or _G.QuestWatchFrame or _G.ObjectiveTrackerFrame
end

local function anchor(frame)
    frame:ClearAllPoints()
    local character = characterState()
    local saved = character and character.objective_tracker_position
    if saved and saved.point and saved.relativePoint then
        frame:SetPoint(saved.point, UIParent, saved.relativePoint, saved.x or 0, saved.y or 0)
    else
        local target = nativeTrackerAnchor()
        if target then frame:SetPoint("TOPRIGHT", target, "BOTTOMRIGHT", 0, -10)
        else frame:SetPoint("TOPRIGHT", UIParent, "TOPRIGHT", -36, -260) end
    end
end

local function createContainer()
    local frame = CreateFrame("Frame", "SoloMainQuestObjectiveTracker", UIParent)
    frame:SetWidth(WIDTH)
    frame:SetHeight(1)
    frame:SetFrameStrata("HIGH")
    frame:SetMovable(true)
    frame:EnableMouse(true)
    frame:SetClampedToScreen(true)
    frame.dragHandle = CreateFrame("Frame", nil, frame)
    frame.dragHandle:SetPoint("TOPLEFT", frame, "TOPLEFT", 0, 0)
    frame.dragHandle:SetPoint("TOPRIGHT", frame, "TOPRIGHT", 0, 0)
    frame.dragHandle:SetHeight(24)
    frame.dragHandle:EnableMouse(true)
    frame.dragHandle:RegisterForDrag("LeftButton")
    frame.dragHandle:SetScript("OnDragStart", function() frame:StartMoving() end)
    frame.dragHandle:SetScript("OnDragStop", function()
        frame:StopMovingOrSizing()
        Tracker:SavePosition()
    end)
    frame:Hide()
    return frame
end

local function createRewardCell(parent)
    local cell = CreateFrame("Frame", nil, parent)
    cell:SetHeight(REWARD_CELL_HEIGHT)
    cell.icon = cell:CreateTexture(nil, "ARTWORK")
    cell.icon:SetWidth(22); cell.icon:SetHeight(22)
    cell.icon:SetPoint("LEFT", cell, "LEFT", 0, 0)
    cell.label = cell:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    cell.label:SetPoint("LEFT", cell.icon, "RIGHT", 4, 0)
    cell.label:SetJustifyH("LEFT")
    return cell
end

local function LayoutRewardRows(cells, parent, x, y, width)
    for index, cell in ipairs(cells) do
        cell:ClearAllPoints()
        cell:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y - (index - 1) * REWARD_ROW_HEIGHT)
        cell:SetWidth(width)
    end
end

function Tracker:CalculateRowLayout(titleHeight, objectiveHeight, rewardCount)
    local titleBlockHeight = math.max(TITLE_MIN_HEIGHT, math.ceil(tonumber(titleHeight) or 0))
    local objectiveBlockHeight = math.max(OBJECTIVE_MIN_HEIGHT, math.ceil(tonumber(objectiveHeight) or 0))
    local visibleRewards = math.max(0, math.floor(tonumber(rewardCount) or 0))
    local objectiveTop = titleBlockHeight + TEXT_GAP
    local barTop = objectiveTop + objectiveBlockHeight + BAR_GAP
    local rewardsTop = barTop + BAR_HEIGHT + REWARD_GAP
    local height
    if visibleRewards > 0 then
        height = rewardsTop + (visibleRewards - 1) * REWARD_ROW_HEIGHT
            + REWARD_CELL_HEIGHT + BOTTOM_PADDING
    else
        height = barTop + BAR_HEIGHT + BOTTOM_PADDING
    end
    return {
        objectiveTop = objectiveTop,
        barTop = barTop,
        rewardsTop = rewardsTop,
        height = height,
    }
end

local function createRow(parent)
    local row = CreateFrame("Frame", nil, parent)
    row:SetWidth(WIDTH - PADDING * 2); row:SetHeight(1)
    row.icon = row:CreateTexture(nil, "ARTWORK")
    row.icon:SetWidth(20); row.icon:SetHeight(20); row.icon:SetPoint("TOPLEFT", row, "TOPLEFT", 0, 0)
    row.title = row:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    row.title:SetPoint("TOPLEFT", row.icon, "TOPRIGHT", 6, -1)
    row.title:SetWidth(WIDTH - 42); row.title:SetJustifyH("LEFT")
    row.title:SetWordWrap(true)
    row.title:SetTextColor(1, .82, 0)
    row.objective = row:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    row.objective:SetWidth(WIDTH - 46); row.objective:SetJustifyH("LEFT")
    row.objective:SetWordWrap(true)
    row.bar = CreateFrame("StatusBar", nil, row)
    row.bar:SetWidth(WIDTH - 46); row.bar:SetHeight(BAR_HEIGHT)
    row.bar:SetStatusBarTexture("Interface\\TargetingFrame\\UI-StatusBar")
    row.bar:SetStatusBarColor(.08, .42, .78, 1)
    row.bar.bg = row.bar:CreateTexture(nil, "BACKGROUND")
    row.bar.bg:SetAllPoints(row.bar); row.bar.bg:SetTexture(.025, .025, .025, .9)
    row.bar.text = row.bar:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    row.bar.text:SetPoint("CENTER", row.bar, "CENTER", 0, 0)
    row.complete = row:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    row.complete:SetPoint("RIGHT", row.bar, "RIGHT", -3, 0); row.complete:SetText("|cff45ff45✓|r")
    row.rewards = {}
    for i = 1, 3 do
        local cell = createRewardCell(row)
        row.rewards[i] = cell
    end
    row:Hide()
    return row
end

local function itemTooltipEnter(self)
    if not self.itemId or self.itemId == 0 then return end
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:SetHyperlink("item:" .. self.itemId)
    GameTooltip:Show()
end

local function configureRewardCell(cell, kind, amount, itemId)
    cell.itemId = nil
    cell:EnableMouse(false)
    if kind == "xp" then
        cell.icon:SetTexture(RETAIL_XP_ICON)
        cell.label:SetText(tostring(amount) .. " 经验")
    elseif kind == "money" then
        cell.icon:SetTexture("Interface\\Icons\\inv_misc_coin_01")
        cell.label:SetText(FormatMoney(amount))
    else
        local itemName = GetItemInfo(itemId)
        local itemIcon = GetItemIcon(itemId)
        cell.icon:SetTexture(itemIcon or "Interface\\Icons\\INV_Misc_QuestionMark")
        cell.label:SetText((itemName or "读取中") .. (amount > 1 and (" ×" .. amount) or ""))
        cell.itemId = itemId
        cell:EnableMouse(true)
        cell:SetScript("OnEnter", itemTooltipEnter)
        cell:SetScript("OnLeave", function() GameTooltip:Hide() end)
    end
    cell:Show()
end

local function renderRewards(cells, task)
    local rewards = {}
    if task.rewardXp > 0 then rewards[#rewards + 1] = {"xp", task.rewardXp} end
    if task.rewardMoney > 0 then rewards[#rewards + 1] = {"money", task.rewardMoney} end
    if task.rewardItemId > 0 then rewards[#rewards + 1] = {"item", task.rewardItemCount, task.rewardItemId} end
    for index, cell in ipairs(cells) do
        local reward = rewards[index]
        if reward then configureRewardCell(cell, reward[1], reward[2], reward[3]) else cell:Hide() end
    end
    return #rewards
end

local function LayoutRow(row, rewardCount)
    local layout = Tracker:CalculateRowLayout(
        row.title:GetStringHeight(),
        row.objective:GetStringHeight(),
        rewardCount
    )
    row.objective:ClearAllPoints()
    row.objective:SetPoint("TOPLEFT", row, "TOPLEFT", 26, -layout.objectiveTop)
    row.bar:ClearAllPoints()
    row.bar:SetPoint("TOPLEFT", row, "TOPLEFT", 26, -layout.barTop)
    LayoutRewardRows(row.rewards, row, 26, -layout.rewardsTop, WIDTH - 46)
    row:SetHeight(layout.height)
    return layout.height
end

local function render(row, task, offset)
    row:ClearAllPoints(); row:SetPoint("TOPLEFT", Tracker.container, "TOPLEFT", PADDING, -offset)
    row.icon:SetTexture(SMQ.TaskTypes:GetTexture(task.typeKey, task.state == "REWARDED" and "complete" or "active"))
    row.title:SetText(task.title)
    row.objective:SetText(FormatObjectiveText(task))
    row.bar:SetMinMaxValues(0, task.required); row.bar:SetValue(math.min(task.current, task.required))
    row.bar.text:SetText(task.current .. " / " .. task.required)
    if task.state == "REWARDED" then row.complete:Show() else row.complete:Hide() end
    local rewardCount = renderRewards(row.rewards, task)
    local rowHeight = LayoutRow(row, rewardCount)
    row:Show()
    return rowHeight
end

local function createEntryBanner()
    local frame = CreateFrame("Frame", "SoloMainQuestObjectiveEntryBanner", UIParent)
    frame:SetWidth(410); frame:SetHeight(82); frame:SetPoint("TOP", UIParent, "TOP", 0, -170)
    frame:SetFrameStrata("DIALOG"); frame:SetAlpha(0)
    frame.black = frame:CreateTexture(nil, "BACKGROUND")
    frame.black:SetPoint("CENTER", frame, "CENTER", 0, 0); frame.black:SetHeight(64)
    SetAtlas(frame.black, BANNER_ATLAS, 134/512, 464/512, 16/64, 17/64)
    frame.line = frame:CreateTexture(nil, "ARTWORK")
    frame.line:SetPoint("BOTTOM", frame, "BOTTOM", 0, 9); frame.line:SetHeight(5)
    SetAtlas(frame.line, BANNER_ATLAS, 83/512, 433/512, 9/64, 14/64)
    frame.glow = frame:CreateTexture(nil, "OVERLAY")
    frame.glow:SetPoint("CENTER", frame.line, "CENTER", 0, 0); frame.glow:SetHeight(14)
    SetAtlas(frame.glow, BANNER_ATLAS, 83/512, 433/512, 1/64, 7/64)
    frame.title = frame:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    frame.title:SetPoint("CENTER", frame, "CENTER", 0, 9); frame.title:SetWidth(380)
    frame.title:SetTextColor(1, .82, 0)
    frame.subtitle = frame:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    frame.subtitle:SetPoint("TOP", frame.title, "BOTTOM", 0, -6); frame.subtitle:SetText("额外目标")
    frame:SetScript("OnUpdate", function(self, elapsed)
        self.elapsed = (self.elapsed or 0) + elapsed
        local age = self.elapsed
        local width = math.min(1, age / .38) * 410
        self.black:SetWidth(math.max(1, width)); self.line:SetWidth(math.max(1, width)); self.glow:SetWidth(math.max(1, width))
        if age < .18 then self:SetAlpha(age / .18)
        elseif age < 2.05 then self:SetAlpha(1)
        elseif age < 2.75 then
            local progress = (age - 2.05) / .7
            self:SetAlpha(1 - progress); self:SetScale(1 - .38 * progress)
            local destination = Tracker.container
            if destination and destination:IsShown() and destination:GetCenter() then
                local x, y = destination:GetCenter()
                local startX, startY = UIParent:GetWidth()/2, UIParent:GetHeight() - 211
                self:ClearAllPoints(); self:SetPoint("CENTER", UIParent, "BOTTOMLEFT", startX+(x-startX)*progress, startY+(y-startY)*progress)
            end
        else self:Hide() end
    end)
    frame:Hide()
    return frame
end

local function createRewardsToast()
    local frame = CreateFrame("Frame", "SoloMainQuestObjectiveRewardsToast", UIParent)
    frame:SetWidth(330); frame:SetHeight(205); frame:SetPoint("TOP", UIParent, "TOP", 0, -235)
    frame:SetFrameStrata("DIALOG")
    frame.shadow = frame:CreateTexture(nil, "BACKGROUND"); frame.shadow:SetAllPoints(frame)
    SetAtlas(frame.shadow, REWARD_ATLAS, 301/512, 455/512, 216/512, 232/512)
    frame.top = frame:CreateTexture(nil, "ARTWORK"); frame.top:SetPoint("TOP", frame, "TOP", 0, 0)
    frame.top:SetWidth(330); frame.top:SetHeight(48)
    SetAtlas(frame.top, REWARD_ATLAS, 342/512, 509/512, 177/512, 199/512)
    frame.title = frame:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    frame.title:SetPoint("TOP", frame, "TOP", 0, -14); frame.title:SetText("奖励")
    frame.taskTitle = frame:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    frame.taskTitle:SetPoint("TOP", frame.title, "BOTTOM", 0, -8); frame.taskTitle:SetWidth(300)
    frame.rewards = {}
    for i = 1, 3 do
        local cell = createRewardCell(frame)
        frame.rewards[i] = cell
    end
    LayoutRewardRows(frame.rewards, frame, 46, -88, 250)
    frame:SetScript("OnUpdate", function(self, elapsed)
        self.elapsed = (self.elapsed or 0) + elapsed
        if self.elapsed < .25 then self:SetAlpha(self.elapsed/.25)
        elseif self.elapsed < 3.2 then self:SetAlpha(1)
        elseif self.elapsed < 4 then self:SetAlpha(1-(self.elapsed-3.2)/.8)
        else
            self:Hide(); Tracker.completionSnapshot = nil; Tracker:Update(true)
        end
    end)
    frame:Hide()
    return frame
end

function Tracker:ShowRewardsToast(task)
    self.rewardToast = self.rewardToast or createRewardsToast()
    self.rewardToast.taskTitle:SetText(task.title)
    renderRewards(self.rewardToast.rewards, task)
    self.rewardToast.elapsed = 0; self.rewardToast:SetAlpha(0); self.rewardToast:Show()
    if PlaySoundFile then PlaySoundFile(COMPLETE_SOUND) end
end

local function isLiveCompletionTransition(previous, task)
    return task.state == "REWARDED"
        and previous ~= nil
        and previous.visible == true
        and previous.state ~= "REWARDED"
end

function Tracker:Update(suppressEdges)
    if not self.container then return end
    local character = characterState()
    if not (character and character.objective_tracker_position) then
        anchor(self.container)
    end
    local rawTasks, tasks, currentVisibility = readVirtualTasks(), {}, {}
    for _, task in ipairs(rawTasks) do
        local previous = self.previousTasks[task.taskId]
        if not suppressEdges and isLiveCompletionTransition(previous, task) then
            task.current = task.required
            self.completionSnapshot = task
            self:ShowRewardsToast(task)
        end
        if task.visible and task.state ~= "REWARDED" then
            tasks[#tasks + 1] = task; currentVisibility[task.taskId] = true
            if not suppressEdges and not self.previousVisibility[task.taskId] then self:ShowEntryBanner(task) end
        end
        self.previousTasks[task.taskId] = task
    end
    if self.completionSnapshot then tasks[#tasks + 1] = self.completionSnapshot end
    self.previousVisibility = currentVisibility
    if #tasks == 0 then
        for _, row in ipairs(self.rows) do row:Hide() end
        self.container:Hide(); return
    end
    local offset = 0
    for index, task in ipairs(tasks) do
        local row = self.rows[index]
        if not row then row = createRow(self.container); self.rows[index] = row end
        local rowHeight = render(row, task, offset)
        offset = offset + rowHeight + ROW_GAP
    end
    for index = #tasks + 1, #self.rows do self.rows[index]:Hide() end
    self.container:SetHeight(offset - ROW_GAP); self.container:Show()
end

function Tracker:SavePosition()
    local character = characterState()
    if not character or not self.container then return end
    local point, _, relativePoint, x, y = self.container:GetPoint(1)
    character.objective_tracker_position = {
        point = point or "TOPRIGHT",
        relativePoint = relativePoint or "TOPRIGHT",
        x = x or 0,
        y = y or 0,
    }
end

function Tracker:ResetPosition()
    local character = characterState()
    if character then character.objective_tracker_position = nil end
    if self.container then anchor(self.container) end
end

function Tracker:ShowEntryBanner(task)
    self.entryBanner = self.entryBanner or createEntryBanner()
    local banner = self.entryBanner
    banner:ClearAllPoints(); banner:SetPoint("TOP", UIParent, "TOP", 0, -170)
    banner.title:SetText(task.title); banner.elapsed = 0; banner:SetScale(1); banner:SetAlpha(0); banner:Show()
    if PlaySoundFile then PlaySoundFile(ENTRY_SOUND) end
end

function Tracker:Initialize()
    self.container = self.container or createContainer(); anchor(self.container); self:Update()
end

local eventFrame = CreateFrame("Frame")
eventFrame:RegisterEvent("GET_ITEM_INFO_RECEIVED")
eventFrame:SetScript("OnEvent", function() Tracker:Update(true) end)
local function updateTracker() Tracker:Update() end
SMQ.RegisterListener("PLAYER_ENTERING_WORLD", updateTracker)
SMQ.RegisterListener("SMQ_STATE_COMMITTED", function(scopeKey)
    if scopeKey == "virtual_tasks" then Tracker:Update() end
end)
