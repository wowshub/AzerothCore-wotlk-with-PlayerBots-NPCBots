-- WHSPEC1A: GM test panel. Every action is a stock server command, so the server checks GM rights.
local LINES={{9200,"通用天赋","Talents"},{9201,"弩枪手","Boltslinger"},{9202,"猎犬大师","Houndmaster"},{9203,"审判者","Inquisition"},{9204,"黑骑士","Black Knight"}}
local SPECS={{10,"弩枪手","Boltslinger"},{11,"猎犬大师","Houndmaster"},{12,"审判者","Inquisition"},{97,"黑骑士","Black Knight"}}
local DUMMIES={{32666,60},{32667,70},{31144,80},{31146,83}}
local PAGE=12
local frame,exportFrame,line,page=nil,nil,9201,1
local rows,binds,tabs,specButtons={},{},{},{}
local Refresh

local function DB()
 RebornWHTestDB=RebornWHTestDB or {}
 RebornWHTestDB.marks=RebornWHTestDB.marks or {}
 return RebornWHTestDB
end
local function Zh()
 local v=DB().lang
 if not v and DungeonClearDB then v=DungeonClearDB.lang end
 return v~="en"
end
local function T(z,e) if Zh() then return z end return e end
local function Say(text) DEFAULT_CHAT_FRAME:AddMessage("|cffffcc00[WH Test]|r "..text) end
local function Guard(stage,fn)
 local ok,err=pcall(fn)
 if not ok then DEFAULT_CHAT_FRAME:AddMessage("|cffff3333WHTEST "..stage..": "..tostring(err).."|r") end
end
local function Marks()
 local key=(UnitName("player") or "?").."-"..(GetRealmName() or "?")
 local all=DB().marks
 all[key]=all[key] or {}
 return all[key]
end
local function Command(text) SendChatMessage(text,"SAY") end
-- .cooldown / .modify / .learn act on the selected player and fail with a creature selected.
local function SelfCommand(text)
 if UnitExists("target") and not UnitIsUnit("target","player") then
  Say(T("请先按 Esc 取消目标，再点这个按钮","Press Esc to clear your target first"));return
 end
 Command(text)
end
local function SetLevel(n)
 n=tonumber(n)
 if not n or n<1 or n>255 then Say(T("等级要在 1 到 255 之间","Level must be 1-255"));return end
 Command(".character level "..UnitName("player").." "..math.floor(n))
end

local function Label(parent,size,z,e)
 local f=parent:CreateFontString(nil,"OVERLAY","GameFontNormal")
 f:SetFont(STANDARD_TEXT_FONT,size,"OUTLINE")
 if z then binds[#binds+1]={f,z,e} end
 return f
end
local function Button(parent,z,e,width,x,y,fn)
 local b=CreateFrame("Button",nil,parent,"UIPanelButtonTemplate")
 b:SetWidth(width);b:SetHeight(22);b:SetPoint("TOPLEFT",parent,"TOPLEFT",x,y)
 b:SetScript("OnClick",function() Guard("click",fn) end)
 if z then binds[#binds+1]={b,z,e} end
 return b
end
local function Backdrop(f)
 f:SetBackdrop({bgFile="Interface\\DialogFrame\\UI-DialogBox-Background",edgeFile="Interface\\Tooltips\\UI-Tooltip-Border",tile=true,tileSize=32,edgeSize=16,insets={left=4,right=4,top=4,bottom=4}})
end

local function Report()
 local marks,out=Marks(),{"WHSPEC1A "..(UnitName("player") or "?").." level "..UnitLevel("player")}
 for _,group in ipairs(LINES) do
  for _,entry in ipairs(RebornWHTestSpells[group[1]] or {}) do
   local mark=marks[entry[1]]
   if mark then
    local name,rank=GetSpellInfo(entry[1])
    out[#out+1]=(mark=="pass" and "PASS " or "FAIL ")..entry[1].." "..(name or "?").." "..(rank or "").." ["..group[2].."]"
   end
  end
 end
 if #out==1 then out[#out+1]=T("还没有记录","nothing marked yet") end
 return table.concat(out,"\n")
end
local function ShowReport()
 if not exportFrame then
  exportFrame=CreateFrame("Frame","RebornWHTestExport",UIParent)
  exportFrame:SetWidth(520);exportFrame:SetHeight(360);exportFrame:SetPoint("CENTER")
  exportFrame:SetFrameStrata("FULLSCREEN_DIALOG");Backdrop(exportFrame);exportFrame:EnableMouse(true)
  local close=CreateFrame("Button",nil,exportFrame,"UIPanelCloseButton");close:SetPoint("TOPRIGHT",-3,-3)
  local tip=Label(exportFrame,12,"按 Ctrl+A 全选，Ctrl+C 复制","Ctrl+A to select, Ctrl+C to copy");tip:SetPoint("TOPLEFT",14,-12)
  local scroll=CreateFrame("ScrollFrame","RebornWHTestExportScroll",exportFrame,"UIPanelScrollFrameTemplate")
  scroll:SetPoint("TOPLEFT",14,-34);scroll:SetPoint("BOTTOMRIGHT",-34,14)
  local box=CreateFrame("EditBox",nil,scroll)
  box:SetMultiLine(true);box:SetAutoFocus(false);box:SetWidth(460);box:SetHeight(300);box:SetFontObject(ChatFontNormal)
  box:SetScript("OnEscapePressed",function() exportFrame:Hide() end)
  scroll:SetScrollChild(box);exportFrame.box=box
  tinsert(UISpecialFrames,"RebornWHTestExport")
 end
 exportFrame:Show();exportFrame:Raise();exportFrame.box:SetText(Report());exportFrame.box:HighlightText();exportFrame.box:SetFocus()
end

Refresh=function()
 if not frame then return end
 for _,b in ipairs(binds) do b[1]:SetText(T(b[2],b[3])) end
 frame.language:SetText(Zh() and "EN" or "中文")
 for _,tab in ipairs(tabs) do
  tab:SetText(T(tab.group[2],tab.group[3]))
  if tab.group[1]==line then tab:LockHighlight() else tab:UnlockHighlight() end
 end
 local model=RebornWHTalents
 for _,b in ipairs(specButtons) do
  b:SetText((model and model.spec==b.spec[1] and "* " or "")..T(b.spec[2],b.spec[3]))
  if model and model.loaded and not model.pending and model.spec~=nil then b:Enable() else b:Disable() end
 end
 local list=RebornWHTestSpells[line] or {}
 local pages=math.max(1,math.ceil(#list/PAGE))
 page=math.max(1,math.min(page,pages))
 frame.page:SetText(page.." / "..pages)
 local marks=Marks()
 for i,row in ipairs(rows) do
  local entry=list[(page-1)*PAGE+i]
  if entry then
   local id=entry[1]
   local name,rank,icon=GetSpellInfo(id)
   row.id=id;row:Show()
   row.icon:SetTexture(icon or "Interface\\Icons\\INV_Misc_QuestionMark")
   row.name:SetText((name or ("#"..id))..((rank and rank~="") and (" ("..rank..")") or ""))
   row.level:SetText(entry[2]>0 and (T("需要 ","req ")..entry[2]) or "")
   if IsSpellKnown(id) then row.state:SetText(T("已学","known"));row.state:SetTextColor(.3,1,.3)
   else row.state:SetText(T("未学","unknown"));row.state:SetTextColor(.6,.6,.6) end
   local mark=marks[id]
   row.pass:SetText(mark=="pass" and T("[通过]","[PASS]") or T("通过","Pass"))
   row.fail:SetText(mark=="fail" and T("[失败]","[FAIL]") or T("失败","Fail"))
   -- Talent spells come from the talent panel; learning them by hand would lock that panel.
   if line==9200 then row.learn:Hide() else
    row.learn:Show();row.learn:SetText(IsSpellKnown(id) and T("遗忘","Unlearn") or T("学会","Learn"))
   end
  else row.id=nil;row:Hide() end
 end
end

local function Mark(row,value)
 if not row.id then return end
 local marks=Marks()
 if marks[row.id]==value then marks[row.id]=nil else marks[row.id]=value end
 Refresh()
end
local function Save()
 local point,_,relative,x,y=frame:GetPoint(1)
 DB().point={point,relative,x,y};DB().scale=frame:GetScale()
end
local function Place()
 frame:ClearAllPoints();frame:SetScale(DB().scale or 1)
 local p=DB().point
 if p then frame:SetPoint(p[1],UIParent,p[2],p[3],p[4]) else frame:SetPoint("CENTER") end
end

local function Build()
 frame=CreateFrame("Frame","RebornWHTestFrame",UIParent)
 frame:SetWidth(780);frame:SetHeight(470);frame:SetFrameStrata("HIGH");frame:SetToplevel(true)
 Backdrop(frame);frame:EnableMouse(true);frame:SetMovable(true);frame:SetClampedToScreen(true);frame:RegisterForDrag("LeftButton")
 frame:SetScript("OnDragStart",function(self) self:StartMoving() end)
 frame:SetScript("OnDragStop",function(self) self:StopMovingOrSizing();Save() end)
 tinsert(UISpecialFrames,"RebornWHTestFrame")
 local title=Label(frame,14,"猎巫者测试面板（GM）","Witch Hunter Test Panel (GM)");title:SetPoint("TOP",0,-12)
 local close=CreateFrame("Button",nil,frame,"UIPanelCloseButton");close:SetPoint("TOPRIGHT",-3,-3)
 frame.language=Button(frame,nil,nil,44,696,-8,function() DB().lang=Zh() and "en" or "zh";Refresh() end)

 local head=Label(frame,12,"设置等级","Set level");head:SetPoint("TOPLEFT",16,-40)
 local levels={10,20,30,40,60,80}
 for i,n in ipairs(levels) do
  local b=Button(frame,nil,nil,58,16+((i-1)%3)*62,-58-math.floor((i-1)/3)*25,function() SetLevel(n) end);b:SetText(tostring(n))
 end
 local input=CreateFrame("EditBox","RebornWHTestLevel",frame,"InputBoxTemplate")
 input:SetWidth(60);input:SetHeight(20);input:SetPoint("TOPLEFT",24,-112);input:SetAutoFocus(false);input:SetNumeric(true);input:SetMaxLetters(3)
 input:SetScript("OnEnterPressed",function(self) Guard("level",function() SetLevel(self:GetText()) end);self:ClearFocus() end)
 input:SetScript("OnEscapePressed",function(self) self:ClearFocus() end)
 Button(frame,"应用","Apply",90,108,-111,function() SetLevel(input:GetText()) end)

 Button(frame,"清冷却","Reset cooldowns",92,16,-140,function() SelfCommand(".cooldown") end)
 Button(frame,"回满怒气","Full rage",92,110,-140,function() SelfCommand(".modify rage 100") end)
 Button(frame,"脱离战斗","Stop combat",92,16,-165,function() Command(".combatstop "..UnitName("player")) end)
 Button(frame,"复活","Revive",92,110,-165,function() SelfCommand(".revive") end)
 Button(frame,"加10金","Add 10g",92,16,-190,function() SelfCommand(".modify money 100000") end)
 Button(frame,"天赋面板","Talent panel",92,110,-190,function()
  if RebornWHTalents and RebornWHTalents.Open then RebornWHTalents.Open() else Say(T("天赋插件未加载","Talent addon not loaded")) end
 end)

 local dummy=Label(frame,12,"召唤训练木桩","Spawn a training dummy");dummy:SetPoint("TOPLEFT",16,-222)
 for i,d in ipairs(DUMMIES) do
  local b=Button(frame,nil,nil,45,16+(i-1)*47,-240,function() Command(".npc add temp "..d[1]) end);b:SetText(tostring(d[2]))
 end

 local spec=Label(frame,12,"激活专精（* 为当前）","Activate spec (* = current)");spec:SetPoint("TOPLEFT",16,-274)
 for i,s in ipairs(SPECS) do
  local b=Button(frame,nil,nil,92,16+((i-1)%2)*94,-292-math.floor((i-1)/2)*25,function()
   if RebornWHTalents and RebornWHTalents.SetSpec then RebornWHTalents.SetSpec(s[1]) end
  end)
  b.spec=s;specButtons[#specButtons+1]=b
 end
 Button(frame,"同步专精状态","Sync spec state",186,16,-343,function()
  if RebornWHTalents and RebornWHTalents.Query then RebornWHTalents.Query() end
 end)
 Button(frame,"导出测试记录","Export results",186,16,-380,ShowReport)

 for i,group in ipairs(LINES) do
  local tab=Button(frame,nil,nil,106,218+(i-1)*108,-38,function() line=group[1];page=1;Refresh() end)
  tab.group=group;tabs[#tabs+1]=tab
 end
 for i=1,PAGE do
  local row=CreateFrame("Frame",nil,frame)
  row:SetWidth(548);row:SetHeight(28);row:SetPoint("TOPLEFT",216,-66-(i-1)*29);row:EnableMouse(true)
  row.icon=row:CreateTexture(nil,"ARTWORK");row.icon:SetWidth(24);row.icon:SetHeight(24);row.icon:SetPoint("LEFT",2,0)
  row.name=Label(row,12);row.name:SetPoint("LEFT",32,0);row.name:SetWidth(212);row.name:SetHeight(14);row.name:SetJustifyH("LEFT")
  row.level=Label(row,11);row.level:SetPoint("LEFT",248,0)
  row.state=Label(row,11);row.state:SetPoint("LEFT",308,0)
  row.learn=Button(row,nil,nil,62,356,-3,function()
   if row.id then SelfCommand((IsSpellKnown(row.id) and ".unlearn " or ".learn ")..row.id) end
  end)
  row.pass=Button(row,nil,nil,62,420,-3,function() Mark(row,"pass") end)
  row.fail=Button(row,nil,nil,62,484,-3,function() Mark(row,"fail") end)
  row:SetScript("OnEnter",function(self)
   if self.id then GameTooltip:SetOwner(self,"ANCHOR_LEFT");GameTooltip:SetHyperlink("spell:"..self.id);GameTooltip:Show() end
  end)
  row:SetScript("OnLeave",function() GameTooltip:Hide() end)
  rows[i]=row
 end
 Button(frame,"上一页","Prev",80,400,-420,function() page=page-1;Refresh() end)
 frame.page=Label(frame,12);frame.page:SetPoint("TOPLEFT",496,-425)
 Button(frame,"下一页","Next",80,540,-420,function() page=page+1;Refresh() end)

 local grip=CreateFrame("Button",nil,frame);grip:SetWidth(16);grip:SetHeight(16);grip:SetPoint("BOTTOMRIGHT",-5,5)
 grip:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
 -- Fixed layout: resizing scales the whole window from its top-left corner.
 grip:SetScript("OnMouseDown",function()
  local left,top,old=frame:GetLeft(),frame:GetTop(),frame:GetScale()
  grip:SetScript("OnUpdate",function()
   local x=GetCursorPosition()/UIParent:GetEffectiveScale()
   local scale=math.max(.6,math.min(1.5,(x-left*old)/frame:GetWidth()))
   frame:SetScale(scale);frame:ClearAllPoints();frame:SetPoint("TOPLEFT",UIParent,"BOTTOMLEFT",left*old/scale,top*old/scale)
  end)
 end)
 grip:SetScript("OnMouseUp",function() grip:SetScript("OnUpdate",nil);Save() end)
 grip:SetScript("OnDoubleClick",function() grip:SetScript("OnUpdate",nil);DB().scale=1;DB().point=nil;Place() end)

 local events=CreateFrame("Frame",nil,frame)
 events:RegisterEvent("SPELLS_CHANGED");events:RegisterEvent("PLAYER_LEVEL_UP");events:RegisterEvent("CHAT_MSG_SYSTEM")
 events:SetScript("OnEvent",function() if frame:IsShown() then Guard("event",Refresh) end end)
 -- Spec replies arrive through the talent model; repaint a few times a second while open.
 local elapsed=0
 frame:SetScript("OnUpdate",function(_,dt) elapsed=elapsed+dt;if elapsed>.5 then elapsed=0;Guard("tick",Refresh) end end)
 Place();frame:Hide()
end

local function Toggle()
 Guard("open",function()
  if not frame then Build() end
  if frame:IsShown() then frame:Hide();return end
  frame:Show();Refresh()
  if RebornWHTalents and RebornWHTalents.Query then RebornWHTalents.Query() end
 end)
end
SLASH_REBORNWHTEST1="/whtest"
SlashCmdList.REBORNWHTEST=Toggle
