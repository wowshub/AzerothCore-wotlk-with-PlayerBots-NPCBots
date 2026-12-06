local Guide = _G.SoloAdventureGuide

local View = {}
Guide.AdventureGuideDetailView = View

function View:CreateState(pageKey)
    return {
        pageKey = pageKey,
        mode = "list",
        selectedCard = nil,
        selectedBoss = nil,
        selectedTab = Guide.AdventureGuideDetailTabs:GetDefaultKey(),
    }
end

function View:SelectCard(state, card)
    state.mode = "detail"
    state.selectedCard = card
    state.selectedBoss = nil
    state.breadcrumbs = Guide.AdventureGuideDetailBreadcrumb:Build(state.pageKey, card)
end


function View:SelectBoss(state, boss)
    state.selectedBoss = boss
    state.breadcrumbs = Guide.AdventureGuideDetailBreadcrumb:Build(
        state.pageKey, state.selectedCard, boss)
end

function View:SelectBreadcrumb(state, index)
    if index == 1 then
        state.mode = "list"
        state.selectedCard = nil
        state.selectedBoss = nil
        state.breadcrumbs = Guide.AdventureGuideDetailBreadcrumb:Build(state.pageKey)
    end
end

function View:Build(parent, options)
    local metrics = Guide.AdventureGuideDetailLayout:GetMetrics()
    local view = {
        parent = parent,
        options = options,
        state = self:CreateState(options.pageKey),
    }

    view.frame = CreateFrame("Frame", nil, parent)
    view.frame:SetWidth(metrics.frame.width)
    view.frame:SetHeight(metrics.frame.height)
    view.frame:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", -1, 2)

    view.background = view.frame:CreateTexture(nil, "BACKGROUND")
    view.background:SetTexture(Guide.AdventureGuideAssets.journalBackground)
    view.background:SetAllPoints(view.frame)
    view.background:SetTexCoord(0, 0.766601562, 0, 0.830078125)

    view.leftHeader = view.frame:CreateTexture(nil, "ARTWORK")
    view.leftHeader:SetTexture(Guide.AdventureGuideAssets.atlas)
    view.leftHeader:SetWidth(386)
    view.leftHeader:SetHeight(39)
    view.leftHeader:SetPoint("TOPLEFT", view.frame, "TOPLEFT", 0, -11)
    view.leftHeader:SetTexCoord(unpack(Guide.AdventureGuideAssets.detailPageHeader.left))

    view.rightHeader = view.frame:CreateTexture(nil, "ARTWORK")
    view.rightHeader:SetTexture(Guide.AdventureGuideAssets.atlas)
    view.rightHeader:SetWidth(386)
    view.rightHeader:SetHeight(39)
    view.rightHeader:SetPoint("TOPRIGHT", view.frame, "TOPRIGHT", 0, -11)
    view.rightHeader:SetTexCoord(unpack(Guide.AdventureGuideAssets.detailPageHeader.right))

    view.bossList = Guide.AdventureGuideDetailBossList:Build(view.frame, options.pageKey,
        function(boss)
            View:SelectBoss(view.state, boss)
            view.breadcrumb:SetSelection(view.state.selectedCard, boss)
            view.content:SetBoss(boss)
        end)

    local contentOptions = {
        pageKey = options.pageKey,
        difficultyDropdownName = options.difficultyDropdownName,
        onDifficultyChanged = function(difficulty)
            View:RefreshBosses(view, difficulty)
        end,
    }
    view.content = Guide.AdventureGuideDetailContentPane:Build(view.frame, contentOptions)

    local rootFrame = options.rootFrame
    view.breadcrumb = Guide.AdventureGuideDetailBreadcrumb:Render(rootFrame,
        options.pageKey, function(index)
            View:SelectBreadcrumb(view.state, index)
            if index == 1 and options.onBack then
                options.onBack()
            elseif index == 2 then
                View:SelectBoss(view.state, nil)
                view.bossList:SetSelectedBoss(nil)
                view.breadcrumb:SetSelection(view.state.selectedCard, nil)
                view.content:SetBoss(nil)
            end
        end)

    view.frame:Hide()
    parent:SetScript("OnHide", function()
        if view.state.mode == "detail" and options.onBack then
            options.onBack()
        else
            View:Hide(view)
        end
    end)
    return view
end


function View:RefreshBosses(view, difficulty)
    local previousBoss = view.state.selectedBoss
    local card = view.state.selectedCard
    local variant = card and card.variants and card.variants[difficulty]
    local lfgDungeonID = variant and variant.id
    local bosses = card and Guide.AdventureGuideEncounterData:GetBosses(
        card.mapID, difficulty, nil, lfgDungeonID) or {}
    view.bossList:SetBosses(bosses)
    local restoredBoss
    if previousBoss then
        for _, boss in ipairs(bosses) do
            if boss.id == previousBoss.id
                or (boss.encounterIndex == previousBoss.encounterIndex
                    and boss.name == previousBoss.name) then
                restoredBoss = boss
                break
            end
        end
    end
    self:SelectBoss(view.state, restoredBoss)
    view.bossList:SetSelectedBoss(restoredBoss)
    view.breadcrumb:SetSelection(card, restoredBoss)
    view.content:SetBoss(restoredBoss)
end

function View:Show(view, card)
    self:SelectCard(view.state, card)
    view.content:Acquire()
    view.content:SetCard(card)
    view.breadcrumb:SetSelection(card, nil)
    self:RefreshBosses(view, view.content.selectedDifficulty)
    view.frame:Show()
    view.breadcrumb:Show()
    if view.options.rootFrame.title then
        view.options.rootFrame.title:Hide()
    end
end

function View:Hide(view)
    view.content:Release()
    view.frame:Hide()
    view.breadcrumb:Hide()
    if view.options.rootFrame.title then
        view.options.rootFrame.title:Show()
    end
end
