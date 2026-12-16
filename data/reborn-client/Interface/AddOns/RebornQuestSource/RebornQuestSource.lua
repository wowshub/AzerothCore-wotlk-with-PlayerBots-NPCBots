-- Marks quests that are not part of stock 3.3.5: a source icon in the quest log list
-- and tracker, and a source line under the title on every quest detail page.
local DATA = RebornQuestSourceData or { ids = {}, titles = {} }

-- list = colour on dark background, page = colour on parchment
local SOURCES = {
  ashes   = { zh = "亡灵战役", en = "Ashes of Lordaeron", list = "ffc77dff", page = "ff5b1a8b" },
  cata    = { zh = "大地的裂变任务", en = "Cataclysm", list = "ffff5040", page = "ff8f1500" },
  sl      = { zh = "暗影国度任务", en = "Shadowlands", list = "ff9fb4ff", page = "ff2b3a80" },
  midnight = { zh = "至暗之夜任务", en = "Midnight", list = "ffb48cff", page = "ff3b2170" },
  forever = { zh = "无限服(Forever)", en = "WoW Forever", list = "ff40ff90", page = "ff006b2d" },
  coa     = { zh = "CoA 任务", en = "Conquest of Azeroth", list = "ffff8c1a", page = "ff9a3d00" },
  turtle  = { zh = "乌龟服任务", en = "Turtle WoW", list = "ff20e0d0", page = "ff005f5a" },
  own     = { zh = "本服原创/自定义", en = "Server custom", list = "ffff6fa8", page = "ff8f1048" },
}
local ORDER = { "ashes", "cata", "sl", "midnight", "forever", "coa", "turtle", "own" }
for key, src in pairs(SOURCES) do src.icon = "Interface\\AddOns\\RebornQuestSource\\Textures\\" .. key end

local function chinese()
  local g = SoloAdventureGuideDB
  local lang = (RebornQuestSourceDB and RebornQuestSourceDB.lang)
    or (g and g.options and g.options.lang)
  return not (lang and string.find(string.lower(tostring(lang)), "^en"))
end

local function enabled() return not (RebornQuestSourceDB and RebornQuestSourceDB.off) end

local function sourceByIndex(index)
  if not index or index < 1 then return nil end
  local title, _, _, _, isHeader, _, _, _, questID = GetQuestLogTitle(index)
  if not title or isHeader then return nil end
  local key = (questID and DATA.ids[questID]) or nil
  return key and SOURCES[key], title
end

local function tag(src, size) return "|T" .. src.icon .. ":" .. size .. ":" .. size .. "|t" end

---------------------------------------------------------------- quest log list
local function updateList()
  local frame = QuestLogScrollFrame
  if not frame or not frame.buttons then return end
  local offset = HybridScrollFrame_GetOffset(frame)
  for i, button in ipairs(frame.buttons) do
    local src = enabled() and button:IsShown() and sourceByIndex(i + offset)
    local mark = button.rebornSourceMark
    if src then
      if not mark then
        mark = button:CreateTexture(nil, "OVERLAY")
        mark:SetWidth(14)
        mark:SetHeight(14)
        mark:SetPoint("LEFT", button, "LEFT", 6, 0)
        button.rebornSourceMark = mark
      end
      mark:SetTexture(src.icon)
      mark:Show()
    elseif mark then
      mark:Hide()
    end
  end
end

---------------------------------------------------------------- detail pages
local function updateDetail()
  local header = QuestInfoTitleHeader
  if not enabled() or not header or not header:IsShown() then return end
  local src
  if QuestInfoFrame and QuestInfoFrame.questLog then
    src = sourceByIndex(GetQuestLogSelection())
  else
    local title = GetTitleText and GetTitleText()
    local key = title and DATA.titles[title]
    src = key and SOURCES[key]
  end
  if not src then return end
  local text = header:GetText() or ""
  if string.find(text, "|c" .. src.page, 1, true) then return end
  local line = chinese() and ("新增任务 · 来源：" .. src.zh) or ("Added quest · " .. src.en)
  header:SetText(text .. "\n" .. tag(src, 16) .. " |c" .. src.page .. line .. "|r")
end

---------------------------------------------------------------- tracker
local function updateTracker()
  if not enabled() or not GetNumQuestWatches then return end
  local marked = {}
  for i = 1, GetNumQuestWatches() do
    local src, title = sourceByIndex(GetQuestIndexForWatch(i))
    if src then marked[title] = src end
  end
  for i = 1, 80 do
    local line = _G["WatchFrameLine" .. i]
    if line and line.text and line:IsShown() then
      local src = marked[line.text:GetText() or ""]
      if src then line.text:SetText(tag(src, 14) .. " " .. line.text:GetText()) end
    end
  end
end

---------------------------------------------------------------- setup
local reported
local function safe(fn)
  return function()
    local ok, err = pcall(fn)
    if not ok and not reported then
      reported = true
      DEFAULT_CHAT_FRAME:AddMessage("|cffff2020RebornQuestSource: " .. tostring(err) .. "|r")
    end
  end
end

local list, detail, tracker = safe(updateList), safe(updateDetail), safe(updateTracker)
if QuestLog_Update then hooksecurefunc("QuestLog_Update", list) end
-- scrolling calls the function stored on the scroll frame, not the global name
if QuestLogScrollFrame and QuestLogScrollFrame.update then hooksecurefunc(QuestLogScrollFrame, "update", list) end
if QuestInfo_Display then hooksecurefunc("QuestInfo_Display", detail) end
if WatchFrame_Update then hooksecurefunc("WatchFrame_Update", tracker) end

SLASH_REBORNQUESTSOURCE1 = "/qs"
SlashCmdList["REBORNQUESTSOURCE"] = function(msg)
  RebornQuestSourceDB = RebornQuestSourceDB or {}
  msg = string.lower(msg or "")
  if msg == "off" then RebornQuestSourceDB.off = true
  elseif msg == "on" then RebornQuestSourceDB.off = nil
  elseif msg == "cn" then RebornQuestSourceDB.lang = "zhCN"
  elseif msg == "en" then RebornQuestSourceDB.lang = "enUS"
  end
  local zh = chinese()
  DEFAULT_CHAT_FRAME:AddMessage(zh and "任务来源标记（/qs on|off|cn|en，改后重开任务日志）："
    or "Quest source marks (/qs on|off|cn|en, reopen the quest log to refresh):")
  for _, key in ipairs(ORDER) do
    local src = SOURCES[key]
    DEFAULT_CHAT_FRAME:AddMessage("  " .. tag(src, 14) .. " |c" .. src.list .. (zh and src.zh or src.en) .. "|r")
  end
end
