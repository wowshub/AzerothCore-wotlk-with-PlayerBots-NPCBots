-- ACHV1A / TWCG3A：首领击杀横幅 + 副本完成提示。只看战斗记录里的死亡事件，不向服务器发任何东西。
-- 新副本移植时：在 DUNGEONS 里加一行(副本名、成就图标)，在 BOSSES 里加 [首领生物编号] = { "首领名", "副本名", 是否尾王 }
local DUNGEONS = {
    ["夺目谷"] = "Interface\\Icons\\RebornAch_BlindingVale",
    ["新月林地"] = "Interface\\Icons\\Achievement_Zone_Ashenvale_01",
    ["通往彼岸之路"] = "Interface\\Icons\\Achievement_SinisterLair_90020",
    ["审判庭地窖"] = "Interface\\Icons\\Achievement_InquisitorialDungeon_90010",
}
local BOSSES = {
    [243028] = { "光明众花", "夺目谷" },
    [244887] = { "圣光猎手伊库兹", "夺目谷" },
    [245912] = { "护光者鲁伊亚", "夺目谷" },
    [247676] = { "兹欧凯特", "夺目谷", true },
    [9280128] = { "看守者活根", "新月林地" },
    [9280129] = { "看守者树影", "新月林地" },
    [9280105] = { "“独眼”长老", "新月林地" },
    [9280106] = { "黑喉长老", "新月林地" },
    [9280107] = { "林地看护者恩格瑞斯", "新月林地" },
    [9280109] = { "守护者拉纳索斯", "新月林地" },
    [9280108] = { "高阶女祭司阿拉西娅", "新月林地" },
    [9280111] = { "欺诈者菲内克提斯", "新月林地" },
    [9280110] = { "拉克西斯大师", "新月林地", true },
    [162711] = { "暗影猎手穆扎", "通往彼岸之路" },
    [162715] = { "险恶之王德拉克玛斯", "通往彼岸之路" },
    [162988] = { "沃金恩", "通往彼岸之路" },
    [162716] = { "嵌合胚胎", "通往彼岸之路", true },
    [162700] = { "无情回响", "审判庭地窖" },
    [162703] = { "暗烛陛下", "审判庭地窖" },
    [162704] = { "欺诈者的显现", "审判庭地窖", true },
}
local FADE_IN, HOLD, FADE_OUT = 0.3, 4.5, 1.0
local DONE_DELAY, DONE_HOLD = 1.2, 7.0
local RUN_EXPIRES = 4 * 3600

local banner, doneBanner
local seen = {}
local runs = {} -- [副本名] = { killed = { [首领编号] = true }, last = 时间 }

local function Say(text)
    DEFAULT_CHAT_FRAME:AddMessage("|cffff4040首领横幅：|r" .. text)
end

local function Text(parent, size, r, g, b)
    local t = parent:CreateFontString(nil, "OVERLAY")
    t:SetFont(STANDARD_TEXT_FONT, size, "OUTLINE")
    t:SetWidth(320)
    t:SetTextColor(r, g, b)
    return t
end

-- 公共框体：delay 秒后淡入，停留 hold 秒，淡出后自己隐藏
local function Panel(name, height, offsetY, icon, iconSize)
    local f = CreateFrame("Frame", name, UIParent)
    f:SetWidth(430)
    f:SetHeight(height)
    f:SetPoint("TOP", UIParent, "TOP", 0, offsetY)
    f:SetFrameStrata("FULLSCREEN_DIALOG")
    f:SetToplevel(true)
    f:SetBackdrop({
        bgFile = "Interface\\DialogFrame\\UI-DialogBox-Background-Dark",
        edgeFile = "Interface\\DialogFrame\\UI-DialogBox-Gold-Border",
        tile = true, tileSize = 32, edgeSize = 32,
        insets = { left = 11, right = 12, top = 12, bottom = 11 },
    })
    f.icon = f:CreateTexture(nil, "ARTWORK")
    f.icon:SetTexture(icon)
    f.icon:SetWidth(iconSize)
    f.icon:SetHeight(iconSize)
    f.icon:SetPoint("LEFT", f, "LEFT", 26, 0)
    f.elapsed, f.hold = 0, HOLD
    f:SetScript("OnUpdate", function(self, delta)
        self.elapsed = self.elapsed + delta
        local t = self.elapsed
        if t < 0 then
            self:SetAlpha(0)
            return
        end
        if self.onAppear then
            local appear = self.onAppear
            self.onAppear = nil
            appear()
        end
        if t < FADE_IN then
            self:SetAlpha(t / FADE_IN)
        elseif t < FADE_IN + self.hold then
            self:SetAlpha(1)
        elseif t < FADE_IN + self.hold + FADE_OUT then
            self:SetAlpha(1 - (t - FADE_IN - self.hold) / FADE_OUT)
        else
            self:Hide()
        end
    end)
    f:Hide()
    return f
end

local function BuildBanner()
    local f = Panel("RebornBossBannerFrame", 92, -140, "Interface\\TargetingFrame\\UI-TargetingFrame-Skull", 52)
    f.title = Text(f, 14, 1, 0.82, 0)
    f.title:SetPoint("TOP", f, "TOP", 28, -22)
    f.name = Text(f, 24, 1, 1, 1)
    f.name:SetPoint("TOP", f.title, "BOTTOM", 0, -8)
    return f
end

local function BuildDone()
    local f = Panel("RebornDungeonDoneFrame", 118, -240, "Interface\\Icons\\INV_Misc_QuestionMark", 58)
    f.title = Text(f, 26, 1, 0.82, 0)
    f.title:SetPoint("TOP", f, "TOP", 30, -20)
    f.name = Text(f, 20, 1, 1, 1)
    f.name:SetPoint("TOP", f.title, "BOTTOM", 0, -8)
    f.detail = Text(f, 13, 0.6, 1, 0.6)
    f.detail:SetPoint("TOP", f.name, "BOTTOM", 0, -8)
    return f
end

local function Made(frame, builder)
    if frame then
        return frame
    end
    local ok, result = pcall(builder)
    if not ok then
        Say("界面创建失败 " .. tostring(result))
        return nil
    end
    return result
end

local function Start(frame, delay, hold)
    frame.elapsed, frame.hold = -delay, hold
    frame:SetAlpha(0)
    frame:Show()
    frame:Raise()
end

local function ShowBoss(boss)
    banner = Made(banner, BuildBanner)
    if not banner then
        return
    end
    banner.title:SetText(boss[2] .. (boss[3] and " · 最终首领已击杀" or " · 首领已击杀"))
    banner.name:SetText(boss[1])
    Start(banner, 0, HOLD)
    pcall(PlaySound, "igQuestListComplete")
end

local function ShowDone(dungeon, count, total)
    doneBanner = Made(doneBanner, BuildDone)
    if not doneBanner then
        return
    end
    doneBanner.icon:SetTexture(DUNGEONS[dungeon])
    doneBanner.title:SetText("副本完成")
    doneBanner.name:SetText(dungeon)
    doneBanner.detail:SetText(string.format("已击败首领 %d / %d", count, total))
    doneBanner.onAppear = function()
        pcall(PlaySoundFile, "Sound\\Interface\\LevelUp.wav")
        DEFAULT_CHAT_FRAME:AddMessage(string.format("|cffffd200副本完成：%s|r (已击败首领 %d / %d)", dungeon, count, total))
    end
    Start(doneBanner, DONE_DELAY, DONE_HOLD)
end

local function Total(dungeon)
    local n = 0
    for _, boss in pairs(BOSSES) do
        if boss[2] == dungeon then
            n = n + 1
        end
    end
    return n
end

-- 记一次首领击杀；返回本轮已击败数。同一首领再次死亡说明是新的一轮。
local function Record(entry, dungeon)
    local run = runs[dungeon]
    if not run or run.killed[entry] or time() - run.last > RUN_EXPIRES then
        run = { killed = {} }
        runs[dungeon] = run
    end
    run.killed[entry] = true
    run.last = time()
    local n = 0
    for _ in pairs(run.killed) do
        n = n + 1
    end
    return n
end

-- 3.3.5 的生物 GUID：0xF130 + 6 位编号 + 6 位序号
local function EntryOf(guid)
    if type(guid) ~= "string" then
        return nil
    end
    local kind = guid:sub(3, 6)
    if kind ~= "F130" and kind ~= "F150" then
        return nil
    end
    return tonumber(guid:sub(7, 12), 16)
end

local events = CreateFrame("Frame")
events:RegisterEvent("COMBAT_LOG_EVENT_UNFILTERED")
events:RegisterEvent("PLAYER_ENTERING_WORLD")
events:SetScript("OnEvent", function(self, event, timestamp, kind, srcGUID, srcName, srcFlags, dstGUID)
    if event == "PLAYER_ENTERING_WORLD" then
        seen = {}
        return
    end
    if kind ~= "UNIT_DIED" then
        return
    end
    local entry = EntryOf(dstGUID)
    local boss = BOSSES[entry or 0]
    if boss and not seen[dstGUID] then
        seen[dstGUID] = true
        local count = Record(entry, boss[2])
        ShowBoss(boss)
        if boss[3] then
            ShowDone(boss[2], count, Total(boss[2]))
            runs[boss[2]] = nil
        end
    end
end)

SLASH_REBORNBOSSBANNER1 = "/rbb"
SlashCmdList["REBORNBOSSBANNER"] = function(arg)
    local final = (arg == "1" and 247676) or (arg == "2" and 9280110) or (arg == "3" and 162716) or 162704
    local boss = BOSSES[final]
    ShowBoss(boss)
    ShowDone(boss[2], Total(boss[2]), Total(boss[2]))
end
