local Guide = _G.SoloAdventureGuide

local ContentPane = {}
Guide.AdventureGuideDetailContentPane = ContentPane

function ContentPane:BuildLootModel(boss, difficulty, classToken, source)
    local items = {}
    if boss and Guide.AdventureGuideLootData then
        items = Guide.AdventureGuideLootData:GetForBoss(
            boss.id, difficulty or 0, classToken, source) or {}
    end
    return {
        bossID = boss and boss.id,
        difficulty = difficulty or 0,
        items = items,
        empty = #items == 0,
        emptyText = "该首领在当前难度下没有可用战利品",
    }
end

function ContentPane:GetModeFrameType()
    return "ScrollFrame"
end

function ContentPane:GetBossModelParent(pane)
    return pane
end

function ContentPane:ShouldShowLore(mode)
    return mode ~= "loot"
end

function ContentPane:ApplyModeVisibility(pane, mode)
    local visible = self:ShouldShowLore(mode)
    if visible then
        pane.lore:Show()
        pane.title:Show()
    else
        pane.lore:Hide()
        pane.title:Hide()
    end
end

function ContentPane:Acquire(pane)
    if pane and pane.bossModel and pane.bossModel.Acquire then
        pane.bossModel:Acquire()
        return true
    end
    return false
end

function ContentPane:Release(pane)
    if pane and pane.bossModel and pane.bossModel.Release then
        pane.bossModel:Release()
        return true
    end
    return false
end

local function makeModeFrame(parent, text, frameName)
    local metrics = Guide.AdventureGuideDetailLayout:GetMetrics().contentScroll
    local frame = CreateFrame(ContentPane:GetModeFrameType(), frameName,
        parent, "UIPanelScrollFrameTemplate")
    frame:SetWidth(metrics.width)
    frame:SetHeight(metrics.height)
    frame:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -5, 1)

    frame.child = CreateFrame("Frame", nil, frame)
    frame.child:SetWidth(320)
    frame.child:SetHeight(372)
    frame:SetScrollChild(frame.child)

    frame.placeholder = frame.child:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
    frame.placeholder:SetPoint("CENTER", frame.child, "CENTER", 0, -10)
    frame.placeholder:SetText(text)
    return frame
end

function ContentPane:Build(parent, options)
    local metrics = Guide.AdventureGuideDetailLayout:GetMetrics()
    local loreMetrics = metrics.lore
    local titleMetrics = metrics.contentTitle
    local pane = CreateFrame("Frame", nil, parent)
    pane:SetWidth(metrics.contentPane.width)
    pane:SetHeight(metrics.contentPane.height)
    pane:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", metrics.contentPane.x, metrics.contentPane.y)

    pane.lore = pane:CreateTexture(nil, "BACKGROUND")
    pane.lore:SetTexture(Guide.AdventureGuideAssets.loreBackground)
    pane.lore:SetWidth(loreMetrics.width)
    pane.lore:SetHeight(loreMetrics.height)
    pane.lore:SetPoint("TOP", pane, "TOP", loreMetrics.x, loreMetrics.y)
    pane.lore:SetTexCoord(unpack(loreMetrics.texCoord))

    pane.title = pane:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
    pane.title:SetWidth(titleMetrics.width)
    pane.title:SetHeight(titleMetrics.height)
    pane.title:SetPoint(titleMetrics.point, pane, titleMetrics.point,
        titleMetrics.x, titleMetrics.y)
    pane.title:SetJustifyH("LEFT")

    pane.difficulty = CreateFrame("Frame", options.difficultyDropdownName,
        pane, "UIDropDownMenuTemplate")
    pane.difficulty:SetFrameLevel(pane:GetFrameLevel() + 10)
    pane.difficulty:SetPoint("TOPRIGHT", pane, "TOPRIGHT",
        metrics.difficultyMenu.x, metrics.difficultyMenu.y)
    UIDropDownMenu_SetWidth(pane.difficulty, metrics.difficultyMenu.width)

    local suffix = options.pageKey == "raids" and "Raids" or "Dungeons"
    local namePrefix = "SoloAdventureGuide" .. suffix .. "Detail"
    pane.overview = makeModeFrame(pane, "副本总览", namePrefix .. "OverviewScrollFrame")
    pane.overview.description = pane.overview.child:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    pane.overview.description:SetPoint("TOPLEFT", pane.overview.child, "TOPLEFT", 28, -100)
    pane.overview.description:SetWidth(295)
    pane.overview.description:SetJustifyH("LEFT")
    pane.bossModel = Guide.AdventureGuideDetailBossModel:Build(
        self:GetBossModelParent(pane), metrics.bossModel)

    pane.loot = Guide.AdventureGuideDetailLootList:Build(pane, options.pageKey)
    pane.abilities = makeModeFrame(pane, "选择首领后显示技能", namePrefix .. "AbilitiesScrollFrame")
    pane.views = {overview = pane.overview, loot = pane.loot, abilities = pane.abilities}

    pane.tabs = Guide.AdventureGuideDetailTabs:Build(pane, function(key)
        pane:SetMode(key)
    end)

    function pane:SetMode(key)
        for modeKey, view in pairs(self.views) do
            if modeKey == key then
                view:Show()
            else
                view:Hide()
            end
        end
        self.mode = key
        ContentPane:ApplyModeVisibility(self, key)
        self.bossModel:SetMode(key)
        Guide.AdventureGuideDetailTabs:Refresh(self.tabs, key)
    end

    function pane:Acquire()
        return ContentPane:Acquire(self)
    end

    function pane:Release()
        return ContentPane:Release(self)
    end

    function pane:SetCard(card)
        local instanceData = Guide.AdventureGuideInstanceData
        self.card = card
        self.boss = nil
        self.bossModel:SetBoss(nil)
        self.selectedDifficulty = instanceData:GetDefaultDifficulty(card)
        self.title:SetText(card.name)
        self.overview.description:SetText(card.description or "")

        UIDropDownMenu_Initialize(self.difficulty, function(_, level)
            for difficulty = 0, 3 do
                local variant = card.variants and card.variants[difficulty]
                if variant then
                    local info = UIDropDownMenu_CreateInfo()
                    info.text = instanceData:GetDifficultyLabel(difficulty, variant, options.pageKey)
                    info.checked = self.selectedDifficulty == difficulty
                    info.func = function()
                        self.selectedDifficulty = difficulty
                        self:RefreshDifficulty()
                        if options.onDifficultyChanged then
                            options.onDifficultyChanged(difficulty)
                        end
                    end
                    UIDropDownMenu_AddButton(info, level)
                end
            end
        end)
        self:RefreshDifficulty()
        self:SetMode(Guide.AdventureGuideDetailTabs:GetDefaultKey())
    end

    function pane:RefreshDifficulty()
        local entry = self.card and self.card.variants
            and self.card.variants[self.selectedDifficulty]
        if not entry then
            return
        end
        self.overview.description:SetText(entry.description or self.card.description or "")
        UIDropDownMenu_SetText(self.difficulty,
            Guide.AdventureGuideInstanceData:GetDifficultyLabel(
                self.selectedDifficulty, entry, options.pageKey))
        self.loot:SetBoss(self.boss, self.selectedDifficulty)
    end

    function pane:SetBoss(boss)
        self.boss = boss
        self.bossModel:SetBoss(boss)
        self.loot:SetBoss(boss, self.selectedDifficulty)
        local resolvedMode = Guide.AdventureGuideDetailTabs:ResolveModeForBoss(self.mode, boss)
        if resolvedMode ~= self.mode then
            self:SetMode(resolvedMode)
        end
        if boss then
            self.overview.placeholder:Hide()
            self.overview.description:Hide()
            self.title:SetText(boss.name)
            self.overview.placeholder:SetText("首领总览")
            self.abilities.placeholder:SetText("首领技能将在后续阶段载入")
        else
            self.overview.placeholder:Show()
            self.overview.description:Show()
            self.title:SetText(self.card and self.card.name or "")
            self.overview.placeholder:SetText("副本总览")
            self.abilities.placeholder:SetText("选择首领后显示技能")
        end
    end

    pane:SetMode(Guide.AdventureGuideDetailTabs:GetDefaultKey())
    return pane
end
