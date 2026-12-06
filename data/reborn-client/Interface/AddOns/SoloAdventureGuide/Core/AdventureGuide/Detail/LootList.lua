local Guide = _G.SoloAdventureGuide

local LootList = {}
Guide.AdventureGuideDetailLootList = LootList

local ROW_WIDTH = 321
local ROW_HEIGHT = 45
local ROW_POOL_SIZE = 9

local CLASS_OPTIONS = {
    {token = nil, text = "所有掉落"},
    {token = "WARRIOR", text = "战士"},
    {token = "PALADIN", text = "圣骑士"},
    {token = "HUNTER", text = "猎人"},
    {token = "ROGUE", text = "潜行者"},
    {token = "PRIEST", text = "牧师"},
    {token = "DEATHKNIGHT", text = "死亡骑士"},
    {token = "SHAMAN", text = "萨满祭司"},
    {token = "MAGE", text = "法师"},
    {token = "WARLOCK", text = "术士"},
    {token = "DRUID", text = "德鲁伊"},
}

local EQUIPMENT_SLOT_OPTIONS = {
    {key = "HEAD", text = "头部", inventoryTypes = {[1] = true}},
    {key = "NECK", text = "颈部", inventoryTypes = {[2] = true}},
    {key = "SHOULDER", text = "肩部", inventoryTypes = {[3] = true}},
    {key = "BACK", text = "背部", inventoryTypes = {[16] = true}},
    {key = "CHEST", text = "胸部", inventoryTypes = {[5] = true, [20] = true}},
    {key = "WRIST", text = "手腕", inventoryTypes = {[9] = true}},
    {key = "HANDS", text = "手部", inventoryTypes = {[10] = true}},
    {key = "WAIST", text = "腰部", inventoryTypes = {[6] = true}},
    {key = "LEGS", text = "腿部", inventoryTypes = {[7] = true}},
    {key = "FEET", text = "脚部", inventoryTypes = {[8] = true}},
    {key = "FINGER", text = "手指", inventoryTypes = {[11] = true}},
    {key = "TRINKET", text = "饰品", inventoryTypes = {[12] = true}},
    {key = "WEAPON", text = "武器", inventoryTypes = {[13] = true, [17] = true, [21] = true}},
    {key = "OFF_HAND", text = "副手", inventoryTypes = {[14] = true, [22] = true, [23] = true}},
    {key = "RANGED", text = "远程", inventoryTypes = {[15] = true, [25] = true, [26] = true, [28] = true}},
}

local SLOT_BY_KEY = {}
for _, option in ipairs(EQUIPMENT_SLOT_OPTIONS) do
    SLOT_BY_KEY[option.key] = option
end

local INVENTORY_LABELS = {
    [0] = "非装备物品", [1] = "头部", [2] = "颈部", [3] = "肩部",
    [4] = "衬衣", [5] = "胸部", [6] = "腰部", [7] = "腿部",
    [8] = "脚部", [9] = "手腕", [10] = "手部", [11] = "手指",
    [12] = "饰品", [13] = "单手武器", [14] = "盾牌", [15] = "远程",
    [16] = "背部", [17] = "双手武器", [18] = "容器", [19] = "战袍",
    [20] = "长袍", [21] = "主手", [22] = "副手", [23] = "副手物品",
    [24] = "弹药", [25] = "投掷武器", [26] = "远程武器", [28] = "圣物",
}

local QUALITY_COLORS = {
    [0] = {0.62, 0.62, 0.62}, [1] = {1, 1, 1}, [2] = {0.12, 1, 0},
    [3] = {0, 0.44, 0.87}, [4] = {0.64, 0.21, 0.93},
    [5] = {1, 0.5, 0}, [6] = {0.9, 0.8, 0.5}, [7] = {0, 0.8, 1},
}

local function setAtlasRegion(texture, coordinates)
    texture:SetTexture(Guide.AdventureGuideAssets.atlas)
    texture:SetTexCoord(unpack(coordinates))
end

local function getItemDisplay(item)
    local itemID = item.itemID or item.id
    local cachedName, link, quality, _, _, itemType, itemSubType, _, equipLoc, texture
    if GetItemInfo then
        cachedName, link, quality, _, _, itemType, itemSubType, _, equipLoc, texture =
            GetItemInfo(itemID)
    end
    if not texture and GetItemIcon then
        texture = GetItemIcon(itemID)
    end
    return cachedName or item.name or ("物品 " .. tostring(itemID)),
        link or item.link, quality or item.quality or 1,
        texture or item.icon or "Interface\\Icons\\INV_Misc_QuestionMark",
        itemSubType or item.subClassName or item.itemSubType or "",
        equipLoc
end

function LootList:GetEquipmentSlotOptions()
    return EQUIPMENT_SLOT_OPTIONS
end

function LootList:GetSlotMenuOptions()
    local result = {{key = "ALL", text = "所有装备栏"}}
    for _, option in ipairs(EQUIPMENT_SLOT_OPTIONS) do
        table.insert(result, option)
    end
    return result
end

function LootList:FilterBySlot(items, slotKey)
    if not slotKey or slotKey == "ALL" then return items end
    local option = SLOT_BY_KEY[slotKey]
    local result = {}
    if not option then return result end
    for _, item in ipairs(items or {}) do
        local inventoryType = item.inventoryType or item.InventoryType or 0
        if option.inventoryTypes[inventoryType] then
            table.insert(result, item)
        end
    end
    return result
end

function LootList:SelectSlotFilter(view, slotKey)
    view.slotFilter = slotKey or "ALL"
    view.scroll:SetVerticalScroll(0)
    view:RefreshRows()
end

function LootList:HandleItemInfoReceived(view, itemID, success)
    if not success or not view or not view.GetVisibleItems then
        return false
    end
    for _, item in ipairs(view:GetVisibleItems() or {}) do
        if (item.id or item.itemID) == itemID then
            if view.IsShown and view:IsShown() then
                view:RefreshRows()
            else
                view.itemInfoDirty = true
            end
            return true
        end
    end
    return false
end

function LootList:HandleLootViewShown(view)
    if not view or not view.itemInfoDirty then return false end
    view.itemInfoDirty = false
    view:RefreshRows()
    return true
end

function LootList:GetTooltipLink(item)
    if not item then return nil end
    return item.link or (item.id and ("item:" .. tostring(item.id)))
        or (item.itemID and ("item:" .. tostring(item.itemID)))
end

function LootList:HandleRowEnter(row, tooltip)
    local hyperlink = self:GetTooltipLink(row and row.item)
    if not hyperlink or not tooltip then return end
    tooltip:SetOwner(row, "ANCHOR_RIGHT")
    tooltip:SetHyperlink(hyperlink)
    tooltip:Show()
end

local function createRow(parent)
    local row = CreateFrame("Button", nil, parent)
    row:SetWidth(ROW_WIDTH)
    row:SetHeight(ROW_HEIGHT)

    row.background = row:CreateTexture(nil, "BACKGROUND")
    row.background:SetAllPoints(row)
    setAtlasRegion(row.background, Guide.AdventureGuideAssets.lootRow)

    row.icon = row:CreateTexture(nil, "ARTWORK")
    row.icon:SetWidth(42)
    row.icon:SetHeight(42)
    row.icon:SetPoint("TOPLEFT", row, "TOPLEFT", 2, -2)

    row.iconBorder = row:CreateTexture(nil, "OVERLAY")
    row.iconBorder:SetTexture("Interface\\Common\\WhiteIconFrame")
    row.iconBorder:SetWidth(37)
    row.iconBorder:SetHeight(37)
    row.iconBorder:SetPoint("CENTER", row.icon, "CENTER", 0, 0)

    row.name = row:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    row.name:SetWidth(250)
    row.name:SetHeight(14)
    row.name:SetPoint("TOPLEFT", row.icon, "TOPRIGHT", 7, -7)
    row.name:SetJustifyH("LEFT")

    row.slot = row:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    row.slot:SetWidth(122)
    row.slot:SetHeight(13)
    row.slot:SetPoint("BOTTOMLEFT", row.icon, "BOTTOMRIGHT", 7, 5)
    row.slot:SetJustifyH("LEFT")
    row.slot:SetTextColor(0.25, 0.1484375, 0.02)

    row.type = row:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    row.type:SetWidth(122)
    row.type:SetHeight(13)
    row.type:SetPoint("BOTTOMRIGHT", row, "BOTTOMRIGHT", -8, 7)
    row.type:SetJustifyH("RIGHT")
    row.type:SetTextColor(0.25, 0.1484375, 0.02)

    row:SetScript("OnEnter", function(self)
        LootList:HandleRowEnter(self, GameTooltip)
    end)
    row:SetScript("OnLeave", function() GameTooltip:Hide() end)
    row:SetScript("OnClick", function(self)
        local hyperlink = LootList:GetTooltipLink(self.item)
        if hyperlink and HandleModifiedItemClick then
            HandleModifiedItemClick(hyperlink)
        end
    end)
    return row
end

local function getClassText(token)
    for _, option in ipairs(CLASS_OPTIONS) do
        if option.token == token then return option.text end
    end
    return "所有掉落"
end

function LootList:GetMetrics()
    return {rowWidth = ROW_WIDTH, rowHeight = ROW_HEIGHT, poolSize = ROW_POOL_SIZE}
end

function LootList:Build(parent, pageKey)
    local suffix = pageKey == "raids" and "Raids" or "Dungeons"
    local view = CreateFrame("Frame", nil, parent)
    view:SetAllPoints(parent)
    view.items = {}
    view.filteredItems = {}
    view.rows = {}
    local _, playerClass = UnitClass and UnitClass("player")
    view.classToken = playerClass
    view.slotFilter = "ALL"
    local layoutMetrics = Guide.AdventureGuideDetailLayout:GetMetrics()

    view.classMenu = CreateFrame("Frame", "SoloAdventureGuide" .. suffix .. "LootClassMenu",
        view, "UIDropDownMenuTemplate")
    view.classMenu:SetPoint("TOPLEFT", view, "TOPLEFT", 31, layoutMetrics.lootFilters.y)
    view.classMenu:SetFrameLevel(view:GetFrameLevel() + 10)
    UIDropDownMenu_SetWidth(view.classMenu, 120)
    UIDropDownMenu_Initialize(view.classMenu, function(_, level)
        for _, option in ipairs(CLASS_OPTIONS) do
            local info = UIDropDownMenu_CreateInfo()
            info.text = option.text
            info.checked = view.classToken == option.token
            info.func = function()
                view.classToken = option.token
                UIDropDownMenu_SetText(view.classMenu, option.text)
                view:RefreshModel()
            end
            UIDropDownMenu_AddButton(info, level)
        end
    end)
    UIDropDownMenu_SetText(view.classMenu, getClassText(view.classToken))

    view.slotMenu = CreateFrame("Frame", "SoloAdventureGuide" .. suffix .. "LootSlotMenu",
        view, "UIDropDownMenuTemplate")
    view.slotMenu:SetPoint("LEFT", view.classMenu, "RIGHT", -14, 0)
    view.slotMenu:SetFrameLevel(view:GetFrameLevel() + 10)
    UIDropDownMenu_SetWidth(view.slotMenu, 90)
    UIDropDownMenu_Initialize(view.slotMenu, function(_, level)
        for _, option in ipairs(LootList:GetSlotMenuOptions()) do
            local info = UIDropDownMenu_CreateInfo()
            info.text = option.text
            info.checked = view.slotFilter == option.key
            info.func = function()
                UIDropDownMenu_SetText(view.slotMenu, option.text)
                LootList:SelectSlotFilter(view, option.key)
            end
            UIDropDownMenu_AddButton(info, level)
        end
    end)
    UIDropDownMenu_SetText(view.slotMenu, "所有装备栏")

    view.scroll = CreateFrame("ScrollFrame", "SoloAdventureGuide" .. suffix .. "LootScrollFrame",
        view, "UIPanelScrollFrameTemplate")
    view.scroll:SetWidth(layoutMetrics.lootScroll.width)
    view.scroll:SetHeight(layoutMetrics.lootScroll.height)
    view.scroll:SetPoint("TOPRIGHT", view, "TOPRIGHT",
        layoutMetrics.lootScroll.x, layoutMetrics.lootScroll.y)
    view.child = CreateFrame("Frame", nil, view.scroll)
    view.child:SetWidth(325)
    view.child:SetHeight(383)
    view.scroll:SetScrollChild(view.child)

    view.emptyText = view.child:CreateFontString(nil, "OVERLAY", "GameFontHighlightSmall")
    view.emptyText:SetWidth(280)
    view.emptyText:SetPoint("CENTER", view.child, "CENTER", 0, 0)

    for index = 1, ROW_POOL_SIZE do
        view.rows[index] = createRow(view.child)
    end

    function view:GetVisibleItems()
        return LootList:FilterBySlot(self.filteredItems, self.slotFilter)
    end

    function view:RefreshRows()
        local items = self:GetVisibleItems()
        local offset = math.floor((self.scroll:GetVerticalScroll() or 0) / ROW_HEIGHT)
        for index, row in ipairs(self.rows) do
            local item = items[offset + index]
            if item then
                local name, link, quality, texture, itemSubType = getItemDisplay(item)
                local color = QUALITY_COLORS[quality] or QUALITY_COLORS[1]
                local inventoryType = item.inventoryType or item.InventoryType or 0
                row.item = item
                row.itemLink = link or LootList:GetTooltipLink(item)
                row.icon:SetTexture(texture)
                row.name:SetText(name)
                row.name:SetTextColor(color[1], color[2], color[3])
                row.slot:SetText(INVENTORY_LABELS[inventoryType] or "")
                row.type:SetText(itemSubType)
                row:ClearAllPoints()
                row:SetPoint("TOPLEFT", self.child, "TOPLEFT", 2,
                    -((offset + index - 1) * ROW_HEIGHT))
                row:Show()
            else
                row.item, row.itemLink = nil, nil
                row:Hide()
            end
        end
        self.child:SetHeight(math.max(383, #items * ROW_HEIGHT + 4))
        if #items > 0 then
            self.emptyText:Hide()
        else
            self.emptyText:SetText(#self.items == 0
                and "此首领在当前难度下没有可显示的战利品"
                or "没有符合当前过滤条件的战利品")
            self.emptyText:Show()
        end
    end

    function view:RefreshModel()
        if self.boss and Guide.AdventureGuideLootData then
            self.filteredItems = Guide.AdventureGuideLootData:GetForBoss(
                self.boss.id, self.difficulty, self.classToken, nil, self.boss) or {}
        else
            self.filteredItems = {}
        end
        self.scroll:SetVerticalScroll(0)
        self:RefreshRows()
    end

    function view:SetBoss(boss, difficulty)
        self.boss = boss
        self.difficulty = difficulty or 0
        if boss and Guide.AdventureGuideLootData then
            self.items = Guide.AdventureGuideLootData:GetForBoss(
                boss.id, self.difficulty, nil, nil, boss) or {}
        else
            self.items = {}
        end
        self:RefreshModel()
    end

    view.scroll:HookScript("OnVerticalScroll", function() view:RefreshRows() end)
    view.itemInfoWatcher = CreateFrame("Frame", nil, view)
    view.itemInfoWatcher:RegisterEvent("GET_ITEM_INFO_RECEIVED")
    view.itemInfoWatcher:SetScript("OnEvent", function(_, _, itemID, success)
        LootList:HandleItemInfoReceived(view, itemID, success)
    end)
    view:HookScript("OnShow", function()
        LootList:HandleLootViewShown(view)
    end)
    view:SetBoss(nil, 0)
    return view
end
