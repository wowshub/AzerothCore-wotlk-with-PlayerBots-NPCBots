-- SirusStoreDump V3: scrapes the store UI buttons (C_CustomizationsStore is hidden from addons).
-- Open the store window, type /ssd, wait for DONE, then /reload.
SirusStoreDumpDB = SirusStoreDumpDB or {}
local f = CreateFrame("Frame")
local co
local timers = {}
function C_Timer_After_compat(sec, fn) timers[#timers + 1] = { t = sec, fn = fn } end
local autoWait, autoDone = 0, false

local function say(m) DEFAULT_CHAT_FRAME:AddMessage("|cff66ccff[SSD]|r " .. tostring(m)) end

local function wait(sec)
    local t = 0
    while t < sec do
        local dt = coroutine.yield()
        t = t + (dt or 0.02)
    end
end

local function texts(frame, depth, out)
    out = out or {}
    if frame.GetRegions then
        for _, r in ipairs({ frame:GetRegions() }) do
            if r.GetObjectType and r:GetObjectType() == "FontString" then
                local t = r:GetText()
                if t and t ~= "" then out[#out + 1] = t end
            end
        end
    end
    if depth > 0 and frame.GetChildren then
        for _, c in ipairs({ frame:GetChildren() }) do texts(c, depth - 1, out) end
    end
    return out
end

local function scrapeScroll(scroll, kind, seen, list)
    if not scroll or not scroll.buttons then return 0 end
    local bar = scroll.ScrollBar or scroll.scrollBar
    local maxv = 0
    if bar then local _, mx = bar:GetMinMaxValues(); maxv = mx or 0 end
    local step = math.max((scroll:GetHeight() or 200) * 0.6, 40)
    local v, added = 0, 0
    while true do
        if bar then bar:SetValue(v) end
        wait(0.35)
        for _, b in ipairs(scroll.buttons) do
            if b:IsShown() and (b.itemID or b.productID) then
                local key = tostring(b.productID or "") .. ":" .. tostring(b.itemID or "")
                if not seen[key] then
                    seen[key] = true
                    added = added + 1
                    local ok, row = pcall(function()
                        return {
                            kind = kind, itemID = b.itemID, spellID = b.spellID, productID = b.productID,
                            customizationID = b.customizationID, index = b:GetID(),
                            texts = texts(b, 2),
                            itemName = b.itemID and (GetItemInfo(b.itemID)) or nil,
                        }
                    end)
                    list[#list + 1] = ok and row or { kind = kind, itemID = b.itemID, productID = b.productID, error = tostring(row) }
                end
            end
        end
        if v >= maxv then break end
        v = math.min(v + step, maxv)
    end
    return added
end

local function run()
    local F = _G.CustomizationsStoreFrame
    local result = { time = date(), entries = {} }
    local cats = F.categoryButtons or {}
    for c, cb in ipairs(cats) do
        if cb:IsShown() then
            local cname = cb.Name and cb.Name:GetText() or ("cat" .. c)
            cb:Click()
            wait(1.8)
            local subs = {}
            for s, sb in ipairs(F.subCategoryButtons or {}) do
                if sb:IsShown() then subs[#subs + 1] = s end
            end
            if #subs == 0 then subs[1] = 0 end
            for _, s in ipairs(subs) do
                local sname = ""
                if s > 0 then
                    local sb = F.subCategoryButtons[s]
                    sname = sb.Name and sb.Name:GetText() or ("sub" .. s)
                    sb:Click()
                    wait(1.8)
                end
                local entry = { cat = c, sub = s, catName = cname, subName = sname, products = {} }
                local seen = {}
                -- NOTE: no pcall here: wait() yields, and Lua 5.1 cannot yield across pcall
                if F.RightPanel.ItemList:IsShown() then scrapeScroll(F.RightPanel.ItemList.Scroll, "item", seen, entry.products) end
                if F.RightPanel.ModelList:IsShown() then scrapeScroll(F.RightPanel.ModelList.Scroll, "model", seen, entry.products) end
                table.insert(result.entries, entry)
                say(string.format("%s / %s : %d", cname, sname, #entry.products))
            end
        end
    end
    -- second pass: fill item names after the item cache had time to load
    wait(3)
    for _, e in ipairs(result.entries) do
        for _, p in ipairs(e.products) do
            if p.itemID and not p.itemName then p.itemName = (GetItemInfo(p.itemID)) end
        end
    end
    SirusStoreDumpDB = result
    say("DONE. Close the store (Esc), then type /reload. Sub-categories: " .. #result.entries)
    SirusStoreDumpDone = true
    for i = 0, 4 do C_Timer_After_compat(i * 0.6, function() PlaySound("RaidWarning") end) end
end

f:SetScript("OnUpdate", function(self, dt)
    for i = #timers, 1, -1 do
        local tm = timers[i]
        tm.t = tm.t - dt
        if tm.t <= 0 then table.remove(timers, i); pcall(tm.fn) end
    end
    -- auto start: when the customizations store frame becomes visible and its category buttons exist
    if not autoDone and not co then
        local F = _G.CustomizationsStoreFrame
        if F and F.categoryButtons and #F.categoryButtons > 0 and F:IsVisible() then
            autoWait = autoWait + dt
            if autoWait > 3 then
                autoDone = true
                say("AUTO START. Do not click anything until you hear the alarm.")
                PlaySound("RaidWarning")
                co = coroutine.create(run)
            end
        else
            autoWait = 0
        end
    end
    if co and coroutine.status(co) == "suspended" then
        local ok, err = coroutine.resume(co, dt)
        if not ok then say("ERROR: " .. tostring(err)); co = nil end
    end
end)

SLASH_SSD1 = "/ssd"
local function diag()
    local names = { "CustomizationsStoreFrame", "CustomizationsCollectionFrame", "StoreFrame", "CustomStoreFrame", "CustomizationsFrame" }
    for _, n in ipairs(names) do
        local fr = _G[n]
        if fr then
            say(n .. ": exists, shown=" .. tostring(fr.IsShown and fr:IsShown()) .. ", visible=" .. tostring(fr.IsVisible and fr:IsVisible()) ..
                ", categoryButtons=" .. tostring(fr.categoryButtons and #fr.categoryButtons or "nil"))
        else
            say(n .. ": nil")
        end
    end
    -- list visible top-level frames whose names contain Store/Customiz
    local f2 = EnumerateFrames()
    local n = 0
    while f2 do
        local nm = f2.GetName and f2:GetName()
        if nm and (nm:find("Store") or nm:find("Customiz")) and not nm:find("Button") and not nm:find("Panel") and f2.IsVisible and f2:IsVisible() then
            n = n + 1
            if n <= 15 then say("visible frame: " .. nm) end
        end
        f2 = EnumerateFrames(f2)
    end
end
SlashCmdList["SSD"] = function(arg)
    if arg == "diag" then diag() return end
    if co and coroutine.status(co) ~= "dead" then say("already running") return end
    local F = _G.CustomizationsStoreFrame
    if not F or not F.categoryButtons or #F.categoryButtons == 0 then
        say("store frame not usable. Diagnostics:")
        diag()
        return
    end
    if not F:IsVisible() then say("warning: store frame is not visible; trying anyway") end
    say("START. Do not click anything until DONE.")
    co = coroutine.create(run)
end
