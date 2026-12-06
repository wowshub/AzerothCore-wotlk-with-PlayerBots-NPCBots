local Guide = _G.SoloAdventureGuide

local Detail = {}
Guide.AdventureGuideJourneyDetail = Detail

local function nonempty(value)
    return value ~= nil and value ~= ""
end

local function chapterDisplayText(view)
    local chapter = view.chapter or {}
    local status = view.status or chapter.state or "locked"
    if status == "locked" or status == "not_started" or status == "unknown" then
        if nonempty(chapter.summary) then
            return chapter.summary
        end
        local minLevel = tonumber(chapter.minLevel) or 0
        if minLevel > 0 then
            return "达到" .. tostring(minLevel) .. "级后开放。"
        end
        return "完成前置章节后开放。"
    end
    if status == "completed" and nonempty(chapter.completion) then
        return chapter.completion
    end
    if nonempty(chapter.story_text) then
        return chapter.story_text
    end
    if nonempty(chapter.summary) then
        return chapter.summary
    end
    return view.summary or "暂无章节记录。"
end

local CHAPTER_ICONS = {
    completed = "Interface\\RaidFrame\\ReadyCheck-Ready",
    active = "Interface\\GossipFrame\\ActiveQuestIcon",
    available = "Interface\\GossipFrame\\AvailableQuestIcon",
    locked = "Interface\\Icons\\INV_Misc_Map_01",
    syncing = "Interface\\Icons\\INV_Misc_Map_01",
    unavailable = "Interface\\Icons\\INV_Misc_Map_01",
}

local function buildChapterView(chapter)
    chapter = chapter or {}
    local status = chapter.state or "locked"
    local completed = tonumber(chapter.completed) or 0
    local total = tonumber(chapter.total) or 0
    local required = tonumber(chapter.required) or total
    local view = {
        chapter = chapter,
        title = chapter.title
            or ("章节 " .. tostring(chapter.chapter or "")),
        summary = chapter.story_text or chapter.summary
            or "暂无章节记录。",
        status = status,
        statusLabel = status,
        minLevel = tonumber(chapter.minLevel) or 0,
        completed = completed,
        total = total,
        required = required,
        isFormal = chapter.isFormal == true,
        operator = chapter.operator,
        currentQuest = tonumber(chapter.currentQuest) or 0,
        tasks = chapter.tasks or {},
        icon = CHAPTER_ICONS[status] or CHAPTER_ICONS.locked,
    }
    view.progress = view.isFormal
        and ("完成 " .. tostring(completed) .. " / 需要 "
            .. tostring(required))
        or (tostring(completed) .. "/" .. tostring(total))
    view.displayText = chapterDisplayText(view)
    return view
end

function Detail:BuildModel(cardModel, context, stateStore)
    local zone = cardModel and (cardModel.zone or cardModel) or {}
    stateStore = stateStore or Guide.StateStore
    local journeyProgress = Guide.CoreAPI.ProgressProjection:GetJourney(
        zone,
        {state_store = stateStore}
    ) or {
        state = "unavailable",
        completed = nil,
        total = 0,
        chapters = {},
    }
    local chapters = {}
    for _, chapter in ipairs(journeyProgress.chapters or {}) do
        chapters[#chapters + 1] = buildChapterView(chapter)
    end
    local panel = {
        visible = #chapters > 0,
        heading = "地区故事",
        title = zone.title
            or (cardModel and cardModel.title)
            or "地区故事",
        summary = zone.summary or "暂无地区故事简介。",
        completed = tonumber(journeyProgress.completed) or 0,
        total = tonumber(journeyProgress.total) or #chapters,
        chapters = chapters,
    }
    local track = Guide.AdventureGuideJourneyChapterTrack:BuildModel(chapters)
    local progress = Guide.AdventureGuideProgressBar:BuildModel(
        journeyProgress and journeyProgress.completed,
        journeyProgress and journeyProgress.total or panel.total or 0,
        journeyProgress and journeyProgress.state or "syncing")
    local reward = Guide.AdventureGuideRewardDisplay:BuildModel(
        zone.reward,
        Guide.AdventureGuideProgress
            and Guide.AdventureGuideProgress:HasProvider("reward_claim"))
    local completion = Guide.AdventureGuideJourneyCompletionPanel:BuildModel(
        zone, journeyProgress, stateStore, context)

    return {
        card = cardModel,
        zone = zone,
        title = zone.title or (cardModel and cardModel.title) or "地区故事",
        routeLabel = cardModel and cardModel.routeLabel or "旅程",
        panel = panel,
        chapters = chapters,
        track = track,
        selected = track.selectedIndex and chapters[track.selectedIndex] or nil,
        progress = progress,
        reward = reward,
        completion = completion,
    }
end

local function setDirectoryVisible(directory, visible)
    local method = visible and "Show" or "Hide"
    for _, widget in ipairs({directory.title, directory.identity, directory.route, directory.scroll}) do
        local skip = widget == directory.route and visible and directory.opts
            and (directory.opts.hideRoute or directory.opts.showCards == false)
        if widget and widget[method] and not skip then widget[method](widget) end
    end
    for _, button in ipairs(directory.continentButtons or {}) do
        if button and button[method] then button[method](button) end
    end
end

local function createInsetPanel(parent, width, height)
    local panel = CreateFrame("Frame", nil, parent)
    panel:SetWidth(width)
    panel:SetHeight(height)
    panel:SetBackdrop({
        bgFile = "Interface\\Buttons\\WHITE8X8",
        edgeFile = "Interface\\Buttons\\WHITE8X8",
        tile = true,
        tileSize = 16,
        edgeSize = 1,
        insets = {left = 1, right = 1, top = 1, bottom = 1},
    })
    panel:SetBackdropColor(0.07, 0.075, 0.095, 0.92)
    panel:SetBackdropBorderColor(0.85, 0.65, 0.22, 0.85)
    panel:SetBackdropColor(0.025, 0.022, 0.018, 0.88)
    panel:SetBackdropBorderColor(0.42, 0.34, 0.18, 0.78)
    return panel
end

local TASK_STATE_LABELS = {
    completed = "完成",
    active = "进行",
    available = "可接",
    locked = "锁定",
    not_started = "锁定",
    unknown = "未知",
}

local function createTaskRow(parent)
    local row = CreateFrame("Button", nil, parent)
    row:SetWidth(330)
    row:SetHeight(18)
    row.label = row:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    row.label:SetAllPoints(row)
    row.label:SetJustifyH("LEFT")
    return row
end

local function createRenderer(directory)
    local frame = CreateFrame("Frame", nil, directory.parent)
    frame:SetAllPoints(directory.parent)
    frame:SetBackdrop({
        bgFile = "Interface\\Buttons\\WHITE8X8",
        edgeFile = "Interface\\Buttons\\WHITE8X8",
        tile = true,
        tileSize = 16,
        edgeSize = 1,
        insets = {left = 1, right = 1, top = 1, bottom = 1},
    })
    frame:SetBackdropColor(0.07, 0.075, 0.095, 0.92)
    frame:SetBackdropBorderColor(0.85, 0.65, 0.22, 0.85)

    local renderer = {directory = directory, frame = frame}
    renderer.back = CreateFrame("Button", nil, frame, "UIPanelButtonTemplate")
    renderer.back:SetWidth(80)
    renderer.back:SetHeight(22)
    renderer.back:SetPoint("TOPLEFT", frame, "TOPLEFT", 15, -14)
    renderer.back:SetText("返回")

    renderer.breadcrumb = frame:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.breadcrumb:SetPoint("LEFT", renderer.back, "RIGHT", 10, 0)

    renderer.scroll = CreateFrame("ScrollFrame",
        "SoloAdventureGuideJourneyDetailScrollFrame",
        frame, "UIPanelScrollFrameTemplate")
    renderer.scroll:SetPoint("TOPLEFT", frame, "TOPLEFT", 15, -48)
    renderer.scroll:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -29, 17)
    renderer.scroll:EnableMouseWheel(true)

    renderer.content = CreateFrame("Frame", nil, renderer.scroll)
    renderer.content:SetWidth(704)
    renderer.content:SetHeight(1)
    renderer.scroll:SetScrollChild(renderer.content)

    renderer.hero = createInsetPanel(renderer.content, 704, 78)
    renderer.hero:SetPoint("TOPLEFT", renderer.content, "TOPLEFT", 0, 0)
    renderer.hero:SetPoint("TOPRIGHT", renderer.content, "TOPRIGHT", 0, 0)
    renderer.hero:SetBackdropColor(0.06, 0.043, 0.018, 0.90)
    renderer.hero:SetBackdropBorderColor(0.67, 0.49, 0.14, 0.92)

    renderer.title = renderer.hero:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    renderer.title:SetPoint("TOPLEFT", renderer.hero, "TOPLEFT", 14, -11)
    renderer.route = Guide.AdventureGuideStateBadge:Create(renderer.hero)
    renderer.route:SetPoint("LEFT", renderer.title, "RIGHT", 10, 0)

    renderer.progressLabel = renderer.hero:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    renderer.progressLabel:SetPoint("BOTTOMLEFT", renderer.hero, "BOTTOMLEFT", 14, 14)
    renderer.progressLabel:SetText("区域进度")
    renderer.progressBar = Guide.AdventureGuideProgressBar:Create(renderer.hero, 570, 14)
    renderer.progressBar:SetPoint("LEFT", renderer.progressLabel, "RIGHT", 12, 0)
    renderer.progressBar:SetPoint("RIGHT", renderer.hero, "RIGHT", -14, 0)

    renderer.trackHeading = renderer.content:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    renderer.trackHeading:SetPoint("TOPLEFT", renderer.content, "TOPLEFT", 4, -93)
    renderer.trackHeading:SetText("章节路线")
    renderer.trackHint = renderer.content:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.trackHint:SetPoint("TOPRIGHT", renderer.content, "TOPRIGHT", -4, -94)
    renderer.trackHint:SetText("点击节点查看旅程故事")
    renderer.trackHint:SetTextColor(0.62, 0.58, 0.48)

    renderer.track = Guide.AdventureGuideJourneyChapterTrack:Create(renderer.content)
    renderer.track:SetPoint("TOPLEFT", renderer.content, "TOPLEFT", 0, -116)

    renderer.storyPanel = createInsetPanel(renderer.content, 432, 150)
    renderer.storyHeading = renderer.storyPanel:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    renderer.storyHeading:SetPoint("TOPLEFT", renderer.storyPanel, "TOPLEFT", 12, -11)
    renderer.storyHeading:SetText("当前章节")
    renderer.storyHeading:SetTextColor(0.72, 0.60, 0.32)
    renderer.chapterTitle = renderer.storyPanel:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    renderer.chapterTitle:SetPoint("TOPLEFT", renderer.storyPanel, "TOPLEFT", 12, -31)
    renderer.chapterTitle:SetPoint("RIGHT", renderer.storyPanel, "RIGHT", -105, 0)
    renderer.chapterTitle:SetJustifyH("LEFT")
    renderer.chapterStatus = Guide.AdventureGuideStateBadge:Create(renderer.storyPanel)
    renderer.chapterStatus:SetPoint("LEFT", renderer.chapterTitle, "RIGHT", 10, 0)
    renderer.storyDivider = renderer.storyPanel:CreateTexture(nil, "BORDER")
    renderer.storyDivider:SetTexture(0.52, 0.40, 0.18, 0.48)
    renderer.storyDivider:SetHeight(1)
    renderer.storyDivider:SetPoint("TOPLEFT", renderer.storyPanel, "TOPLEFT", 12, -54)
    renderer.storyDivider:SetPoint("RIGHT", renderer.storyPanel, "RIGHT", -12, 0)
    renderer.chapterText = renderer.storyPanel:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.chapterText:SetPoint("TOPLEFT", renderer.storyPanel, "TOPLEFT", 12, -65)
    renderer.chapterText:SetPoint("RIGHT", renderer.storyPanel, "RIGHT", -12, 0)
    renderer.chapterText:SetHeight(72)
    renderer.chapterText:SetJustifyH("LEFT")
    renderer.chapterText:SetJustifyV("TOP")

    renderer.completionPanel = createInsetPanel(renderer.content, 254, 150)
    renderer.completion = Guide.AdventureGuideJourneyCompletionPanel:Create(renderer.completionPanel)
    renderer.completion:SetPoint("TOPLEFT", renderer.completionPanel, "TOPLEFT", 12, -12)

    renderer.taskPanel = createInsetPanel(renderer.content, 704, 78)
    renderer.taskHeading = renderer.taskPanel:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    renderer.taskHeading:SetPoint("TOPLEFT", renderer.taskPanel, "TOPLEFT", 12, -11)
    renderer.taskHeading:SetText("章节任务明细")
    renderer.taskSummary = renderer.taskPanel:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.taskSummary:SetPoint("TOPRIGHT", renderer.taskPanel, "TOPRIGHT", -12, -12)
    renderer.taskEmpty = renderer.taskPanel:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.taskEmpty:SetPoint("TOPLEFT", renderer.taskPanel, "TOPLEFT", 12, -39)
    renderer.taskEmpty:SetText("本章暂无可显示的任务明细。")
    renderer.taskEmpty:SetTextColor(0.55, 0.55, 0.55)
    renderer.taskRows = {}

    renderer.rewardPanel = createInsetPanel(renderer.content, 704, 94)
    renderer.rewardHeading = renderer.rewardPanel:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    renderer.rewardHeading:SetPoint("TOPLEFT", renderer.rewardPanel, "TOPLEFT", 12, -12)
    renderer.rewardHeading:SetText("最终奖励")
    renderer.rewardText = renderer.rewardPanel:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    renderer.rewardText:SetPoint("TOPLEFT", renderer.rewardHeading, "BOTTOMLEFT", 0, -8)
    renderer.rewardText:SetPoint("RIGHT", renderer.rewardPanel, "RIGHT", -116, 0)
    renderer.rewardText:SetJustifyH("LEFT")
    renderer.claim = CreateFrame("Button", nil, renderer.rewardPanel, "UIPanelButtonTemplate")
    renderer.claim:SetWidth(88)
    renderer.claim:SetHeight(22)
    renderer.claim:SetPoint("TOPRIGHT", renderer.rewardPanel, "TOPRIGHT", -12, -11)
    renderer.claim:SetText("领取奖励")

    function renderer:ApplyWidth()
        local width = (self.scroll:GetWidth() or 742) - 38
        if width < 704 then width = 704 end
        if width == self.contentWidth then return end
        self.contentWidth = width
        self.content:SetWidth(width)
        self.track:SetTrackWidth(width)
        if self.rendered then
            self:RenderSelected()
            self:LayoutContent()
        end
    end

    function renderer:LayoutContent()
        local trackHeight = self.track:GetHeight()
        local panelsTop = 116 + trackHeight + 22
        self.completionPanel:ClearAllPoints()
        self.completionPanel:SetPoint("TOPRIGHT", self.content, "TOPRIGHT", 0, -panelsTop)
        self.storyPanel:ClearAllPoints()
        self.storyPanel:SetPoint("TOPLEFT", self.content, "TOPLEFT", 0, -panelsTop)
        self.storyPanel:SetPoint("TOPRIGHT", self.completionPanel, "TOPLEFT", -12, 0)
        local taskTop = panelsTop + 166
        self.taskPanel:ClearAllPoints()
        self.taskPanel:SetPoint("TOPLEFT", self.content, "TOPLEFT", 0, -taskTop)
        self.taskPanel:SetPoint("TOPRIGHT", self.content, "TOPRIGHT", 0, -taskTop)
        local rewardTop = taskTop + self.taskPanel:GetHeight() + 12
        self.rewardPanel:ClearAllPoints()
        self.rewardPanel:SetPoint("TOPLEFT", self.content, "TOPLEFT", 0, -rewardTop)
        self.rewardPanel:SetPoint("TOPRIGHT", self.content, "TOPRIGHT", 0, -rewardTop)
        self.content:SetHeight(rewardTop + 110)
    end

    function renderer:RenderTasks(selected)
        local tasks = selected and selected.tasks or {}
        local completed = tonumber(selected and selected.completed) or 0
        local total = tonumber(selected and selected.total) or 0
        self.taskSummary:SetText("本章任务  " .. tostring(completed) .. "/" .. tostring(total))

        for index, task in ipairs(tasks) do
            local row = self.taskRows[index]
            if not row then
                row = createTaskRow(self.taskPanel)
                self.taskRows[index] = row
            end
            local rowIndex = math.floor((index - 1) / 2)
            local column = (index - 1) % 2
            local columnWidth = math.floor(((self.contentWidth or 704) - 24) / 2)
            row:SetWidth(columnWidth - 14)
            row:ClearAllPoints()
            row:SetPoint("TOPLEFT", self.taskPanel, "TOPLEFT",
                12 + column * columnWidth, -38 - rowIndex * 20)
            row.entry = task
            local state = task.state or "unknown"
            local style = Guide.AdventureGuideStateBadge:GetStyle(state)
            row.label:SetText("[" .. (TASK_STATE_LABELS[state] or "未知") .. "] "
                .. tostring(task.title or ("任务 " .. tostring(task.questId or ""))))
            row.label:SetTextColor(style.color[1], style.color[2], style.color[3])
            row:SetScript("OnEnter", function(owner)
                if not GameTooltip then return end
                GameTooltip:SetOwner(owner, "ANCHOR_RIGHT")
                GameTooltip:SetText(task.title or "章节任务")
                if tonumber(task.questId) and tonumber(task.questId) > 0 then
                    GameTooltip:AddLine("任务编号 " .. tostring(task.questId), 0.62, 0.58, 0.48)
                end
                if task.current then
                    GameTooltip:AddLine("当前正在进行", 1.00, 0.82, 0.20)
                end
                GameTooltip:Show()
            end)
            row:SetScript("OnLeave", function()
                if GameTooltip then GameTooltip:Hide() end
            end)
            row:Show()
        end
        for index = #tasks + 1, #self.taskRows do
            self.taskRows[index]:Hide()
        end
        if #tasks > 0 then self.taskEmpty:Hide() else self.taskEmpty:Show() end
        local taskRows = math.ceil(#tasks / 2)
        self.taskPanel:SetHeight(math.max(78, 54 + taskRows * 20))
    end

    function renderer:RenderSelected()
        local selected = self.model and self.model.selected
        if selected then
            self.chapterTitle:SetText(selected.title or "章节")
            self.chapterStatus:SetState(selected.status)
            self.chapterText:SetText(selected.displayText)
            self:RenderTasks(selected)
        else
            self.chapterTitle:SetText("暂无章节")
            self.chapterStatus:SetState("unknown")
            self.chapterText:SetText("这个地区暂时没有可显示的章节记录。")
            self:RenderTasks(nil)
        end
    end

    function renderer:SelectChapter(index)
        local selected = Guide.AdventureGuideJourneyChapterTrack:Select(self.model.track, index)
        if not selected then return false end
        self.model.selected = selected
        self.track:Render(self.model.track, function(selectedIndex)
            self:SelectChapter(selectedIndex)
        end)
        self:RenderSelected()
        self:LayoutContent()
        return true
    end

    function renderer:Render(model)
        self.model = model
        self:ApplyWidth()
        self.breadcrumb:SetText(((self.directory and self.directory.opts and self.directory.opts.title) or "地域探险") .. " / " .. model.title)
        self.title:SetText(model.title)
        self.route:SetText(model.routeLabel)
        self.progressBar:SetProgress(model.progress)
        self.track:Render(model.track, function(index) self:SelectChapter(index) end)
        self.completion:Render(model.completion)
        self:RenderSelected()
        self:LayoutContent()
        local rewardRows = {}
        for _, row in ipairs(model.reward.rows or {}) do
            rewardRows[#rewardRows + 1] = row.text
        end
        self.rewardText:SetText(#rewardRows > 0 and table.concat(rewardRows, "  ") or "暂无已确认奖励")
        if model.reward.showClaimButton then self.claim:Show() else self.claim:Hide() end
        self.rendered = true
        self.scroll:SetVerticalScroll(0)
    end

    function renderer:Back()
        self.frame:Hide()
        setDirectoryVisible(self.directory, true)
    end

    renderer.back:SetScript("OnClick", function() renderer:Back() end)
    renderer.scroll:SetScript("OnSizeChanged", function() renderer:ApplyWidth() end)
    return renderer
end

function Detail:Show(directoryRenderer, cardModel)
    if not directoryRenderer or not directoryRenderer.parent or not cardModel then
        return false
    end
    setDirectoryVisible(directoryRenderer, false)
    local renderer = directoryRenderer.detailRenderer
    if not renderer then
        renderer = createRenderer(directoryRenderer)
        directoryRenderer.detailRenderer = renderer
        directoryRenderer.detailFrame = renderer.frame
    end
    renderer:Render(self:BuildModel(cardModel, directoryRenderer.context))
    renderer.frame:Show()
    return true
end
