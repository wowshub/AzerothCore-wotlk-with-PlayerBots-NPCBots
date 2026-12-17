-- WHTAL7A: original CoA art, original packed node layout and original scoped view logic.
local M,D,O,Art=RebornWHTalents,RebornWHTalentData,RebornWHOriginalUI,RebornWHOriginalArt
local frame,canvas,home,treeView,header,status,language,search,save,cancel,reset,refresh,back,homeRefresh
local plans,wardrobe,recommend,collection,chooseSpec
local selected=10
local layoutBusy=false
local learnedIDs={[11218]={9005082},[7588]={9005080},[29150]={9005078},[34592]={9005079},[6413]={9005077},[34538]={9005067,9005076},[7451]={9005068},[6415]={9005069,9005070},[6457]={9005071},[7424]={9005073},[7097]={9005161},[29950]={9005160},[7569]={9005169},[7584]={9005174},[29947]={9005255},[29949]={9005259},[7633]={9005260},[9580]={9005262},[9751]={9005264},[7594]={9005265},[7592]={9005266},[7585]={9005267},[7589]={9005269},[7595]={9005271},[7597]={9005272},[4550]={9005274},[7587]={9005275},[7630]={9005277},[29904]={9005279},[7583]={9005280},[4317]={9005281},[12852]={9005282},[6618]={9005284},[34541]={9005224},[34547]={9005226},[34544]={9005228},[6625]={9005230},[4319]={9005232},[7605]={9005234},[7604]={9005236},[11393]={9005238},[5393]={9005239},[34546]={9005240},[7553]={9005241},[7571]={9005243},[7064]={9005245},[7574]={9005247},[7061]={9005249,9005250},[7596]={9005251},[30661]={9005252,9005253},[7074]={9005254},[30851]={9005212,9005213},[29951]={9005214,9005215},[7598]={9005216},[12546]={9005217},[4589]={9005218},[7577]={9005199},[7586]={9005206},[4552]={9005219},[30853]={9005220,9005221},[31213]={9005222},[7579]={9005223},[29988]={9005178},[6614]={9005193},[7575]={9005185},[6610]={9005194},[29953]={9005195},[7063]={9005196},[6613]={9005197,9005198}}
-- WHSKILL7A V2: hidden passives are not in the client spellbook, and an active with spell ranks may only
-- report a higher rank than the first one. Neither case means the talent failed.
local passiveNodes={[6610]=true,[29953]=true,[7063]=true,[6613]=true,[30851]=true,[29951]=true,[7598]=true,[12546]=true,[4589]=true,[4552]=true,[30853]=true,[31213]=true,[7579]=true,[9580]=true,[9751]=true,[7594]=true,[7592]=true,[7585]=true,[7589]=true,[7595]=true,[7597]=true,[4550]=true,[7587]=true,[7630]=true,[29904]=true,[7583]=true,[4317]=true,[12852]=true,[6618]=true,[34541]=true,[34547]=true,[34544]=true,[6625]=true,[4319]=true,[7605]=true,[7604]=true,[11393]=true,[5393]=true,[34546]=true,[7553]=true,[7571]=true,[7064]=true,[7574]=true,[7061]=true,[7596]=true,[30661]=true,[7074]=true}
local rankedIDs={[7097]={9005161,9005167},[7569]={9005169,9005173},[29988]={9005178,9005184},[7575]={9005185,9005191},[7577]={9005199,9005204},[7586]={9005206,9005211}}
local function Learned(id)
 local rank=M.Rank(id,false);local ids=learnedIDs[id];if rank<=0 or not ids then return false end
 if passiveNodes[id]then return true end
 if type(IsSpellKnown)~="function"then return false end
 local range=rankedIDs[id]
 if range then for spell=range[1],range[2]do if IsSpellKnown(spell)then return true end end;return false end
 return ids[rank]and IsSpellKnown(ids[rank])or false
end
local cards,treeButtons={},{}
local function DB()RebornWHTalentUI=RebornWHTalentUI or {};return RebornWHTalentUI end
local function Zh()local v=DB().lang;if not v and DungeonClearDB then v=DungeonClearDB.lang end;return v~="en"end
local function T(z,e)if Zh()then return z else return e end end
local function Name(n)return Zh()and n.nameZh or n.name end
local function Atlas(texture,key)
 local v=assert(Art[key],key);texture:SetTexture(v[1]);texture:SetTexCoord(v[4],v[5],v[6],v[7]);texture:SetVertexColor(1,1,1,1)
end
local function Text(parent,size)
 local f=parent:CreateFontString(nil,"OVERLAY","GameFontNormal");f:SetFont(STANDARD_TEXT_FONT,size or 12,"OUTLINE");return f
end
local function Texture(parent,key,w,h)
 local t=parent:CreateTexture(nil,"ARTWORK");if key then Atlas(t,key)end
 if w then t:SetWidth(w);t:SetHeight(h)end;return t
end
local function Guard(stage,fn)
 local ok,e=pcall(fn);if not ok then DEFAULT_CHAT_FRAME:AddMessage("|cffff3333WHTAL7A "..stage..": "..tostring(e).."|r")end;return ok
end
local function Button(parent,label,w,fn)
 local b=CreateFrame("Button",nil,parent,"UIPanelButtonTemplate");b:SetWidth(w);b:SetHeight(25);b:SetText(label)
 b:SetScript("OnClick",function()Guard("click",fn)end);return b
end
local function Enable(b,yes)if yes then b:Enable()else b:Disable()end end
local function SavePoint(f,key)local p,_,rp,x,y=f:GetPoint(1);if p and rp then DB()[key]={p,rp,x,y}end end
local function RestorePoint(f,key,x,y)
 local v=DB()[key];f:ClearAllPoints()
 if type(v)=="table"and type(v[1])=="string"and type(v[2])=="string"and type(v[3])=="number"and type(v[4])=="number"then
  if pcall(f.SetPoint,f,v[1],UIParent,v[2],v[3],v[4])then return end
 end
 f:SetPoint("CENTER",UIParent,"CENTER",x,y)
end
local messages={offline={"尚未同步；点击刷新","Not synchronized; click Refresh"},pending={"等待服务端确认…","Waiting for server…"},ok={"已同步","Synchronized"},saved={"加点已保存；正在核对技能学习","Saved; verifying learned spells"},reset={"已完整洗点，扣除10金币","Reset complete; charged 10 gold"},draft={"草稿尚未生效，请保存或撤销","Draft has no effect; Save or Cancel"},cancelled={"已撤销草稿","Draft cancelled"},schema={"服务端组件尚未安装完整，暂不能加点","Server components are incomplete; purchases disabled"},database={"保存未确认；请刷新核对，不要重复提交","Database result not confirmed; refresh before retrying"},uncertain={"事务结果待恢复，请重连核对","Receipt recovery required; reconnect"},timeout={"服务端未响应，请刷新核对","No response; refresh to confirm state"},stale={"状态或报价已变化，请刷新","State or quote changed; refresh"},invalid={"等级或点数不满足，已保存点须完整洗点","Invalid level/budget; saved ranks require a full reset"},money={"金币不足，未洗点","Not enough gold; no reset"},unsafe={"战斗、死亡、施法、载具或飞行时不能修改","Cannot edit in combat, while dead, casting, in a vehicle or flying"},busy={"已有操作处理中","An operation is already pending"},quote={"请确认10金币完整洗点","Confirm a full 10-gold reset"},spec={"专精已激活","Specialization activated"}}
local function Tip(button)
 local n=button.node;if not n then return end
 GameTooltip:SetOwner(button,"ANCHOR_RIGHT");GameTooltip:SetText(Name(n),1,1,1)
 if Zh()and n.nameZh~=n.name then GameTooltip:AddLine(n.name,1,.82,0)end
 if n.id==34538 then GameTooltip:AddLine(T("暴击率提高3%/6%，最高两级。二级替换一级，不叠加。","Increases critical strike chance by 3%/6%. Rank 2 replaces rank 1; they do not stack."),1,.82,0,true)
 elseif n.id==29150 then GameTooltip:AddLine(T("主动冲刺：按移动方向腾跃，无方向键时向前。基础距离15码乘移动速度倍率，消耗15怒气，冷却12秒，公共冷却1.5秒；定身时不能使用。","Active dash: follows movement input; forward while stationary. Base distance15 yards times run-speed rate, 15 Rage, 12-second cooldown and1.5-second GCD. Cannot be used while rooted."),1,.82,0,true)
 elseif n.id==11218 then GameTooltip:AddLine(T("先投入9点其它通用天赋。使涌动药剂、黑暗药剂和巫血药剂的持续时间延长5秒；不改伤害与冷却。","Requires9 prior common points. Surging, Dark and Witchblood Tonics last5 seconds longer; no damage or cooldown change."),1,.82,0,true)
 elseif n.id==7588 then GameTooltip:AddLine(T("先投入9点通用天赋。成功使用腾跃后恢复5%最大法力；仅对本人腾跃生效，失败施放、登录和刷新不会恢复法力。","Requires9 prior common points. A successful Vault restores5% maximum mana. No reward on failed casts, login or refresh."),1,.82,0,true)
 elseif n.id==34592 then GameTooltip:AddLine(T("腾跃距离额外增加3码；只强化本人腾跃，不影响其它技能。","Adds3 yards to your Vault distance; no effect on other abilities."),1,.82,0,true)
 elseif n.id==6413 then GameTooltip:AddLine(T("主动药剂：解除自身诅咒效果，魔法伤害降低60%，持续10秒；冷却120秒，与其它猎巫者药剂互斥。保存学习后从技能书拖到动作条使用。","Active tonic: removes curses from you and reduces Magic damage taken by 60% for 10 seconds. 120-second cooldown; only one Witch Hunter tonic may be active. Save, then drag it from your spellbook to cast."),1,.82,0,true)
 elseif n.id==7451 then GameTooltip:AddLine(T("受到的疾病效果持续时间缩短30%。","Reduces the duration of disease effects on you by 30%."),1,.82,0,true)
 elseif n.id==7424 then
        GameTooltip:AddLine(T("夜间18:00–06:00敏捷提高4%；白天06:00–18:00近战、远程和施法急速提高3%。按服务器当地时间自动切换，1AE，最高一级。","At night (18:00–06:00), Agility increases by 4%. By day (06:00–18:00), melee, ranged and spell haste increase by 3%. Uses realm-local time. 1 AE; one rank."),1,.82,0,true)
    elseif n.id==6457 then
        GameTooltip:AddLine(T("你造成有效伤害的暴击恢复10点怒气和5%最大法力值，每3秒最多触发一次。1AE，最高一级。","Your damaging critical strikes restore 10 Rage and 5% maximum Mana, at most once every 3 seconds. 1 AE; one rank."),1,.82,0,true)
    elseif n.id==7097 and n.cap>0 then GameTooltip:AddLine(T("主动 · 30怒气 · 需要单手武器。用主手和副手武器打击敌人，各造成武器伤害外加暗影伤害（等级1为10点，等级7为120点，另加暗影法强15%），并按实际伤害的25%治疗自己。","Active, 30 Rage, one-handed weapon. Strike with both weapons for weapon damage plus Shadow damage (10 at rank 1, 120 at rank 7, plus 15% Shadow spell power). Heals you for 25% of the damage done."),1,.82,0,true)
    elseif n.id==29950 and n.cap>0 then GameTooltip:AddLine(T("主动 · 30%基础法力 · 冷却2分钟。需要身上有“罪焰”。对周围所有敌人造成291-348点火焰伤害（另加攻击强度15%）并使其昏迷，打断非玩家目标的施法。","Active, 30% base mana, 2 min cooldown. Requires Sinful Flames. Deals 291-348 Fire damage (plus 15% attack power) to all nearby enemies, stuns them and interrupts non-player casts."),1,.82,0,true)
    elseif n.id==7569 and n.cap>0 then GameTooltip:AddLine(T("主动 · 7%基础法力 · 冷却6秒 · 需要双手武器。打击敌人，造成100%武器伤害外加暗影伤害（等级1为26-28点，等级5为253-277点，另加招架等级），并按实际伤害的100%治疗自己。","Active, 7% base mana, 6 sec cooldown, two-handed weapon. 100% weapon damage plus Shadow damage (26-28 at rank 1, 253-277 at rank 5, plus your parry rating). Heals you for 100% of the damage done."),1,.82,0,true)
    elseif n.id==7584 and n.cap>0 then GameTooltip:AddLine(T("主动 · 28%基础法力 · 冷却3分钟。把周围所有敌人拉到身边，造成暗影伤害（另加攻击强度15%和暗影法强55%）并嘲讽它们。","Active, 28% base mana, 3 min cooldown. Pulls all nearby enemies to you, deals Shadow damage (plus 15% attack power and 55% Shadow spell power) and taunts them."),1,.82,0,true)
    elseif n.id==29988 and n.cap>0 then GameTooltip:AddLine(T("主动 · 40怒气 · 需要单手武器（17级起）。打击敌人及附近敌人，最多6个，造成武器伤害外加神圣伤害（等级1为25点，等级7为246点）。","Active, 40 Rage, one-handed weapon (from 17). Weapon damage plus Holy damage to up to 6 enemies."),1,.82,0,true)
    elseif n.id==6614 and n.cap>0 then GameTooltip:AddLine(T("主动 · 冷却2分钟。10秒内火焰伤害提高30%，暴击伤害提高20%。与其他药剂互斥。","Active, 2 min cooldown. +30% Fire damage and +20% critical damage for 10 sec. Only one tonic at a time."),1,.82,0,true)
    elseif n.id==7575 and n.cap>0 then GameTooltip:AddLine(T("主动 · 8%基础法力 · 冷却10秒（17级起）。10秒内每2秒对周围敌人造成暗影伤害（等级1为每次10点起，最高等级130点起），每次获得5怒气。","Active, 8% base mana, 10 sec cooldown (from 17). Shadow damage around you every 2 sec for 10 sec, +5 Rage per tick."),1,.82,0,true)
    elseif n.id==6610 and n.cap>0 then GameTooltip:AddLine(T("被动。近战急速提高15%。","Passive. +15% melee haste."),1,.82,0,true)
    elseif n.id==29953 and n.cap>0 then GameTooltip:AddLine(T("被动。敏捷提高6%。","Passive. +6% Agility."),1,.82,0,true)
    elseif n.id==7063 and n.cap>0 then GameTooltip:AddLine(T("被动。精准提高10点。","Passive. +10 expertise."),1,.82,0,true)
    elseif n.id==6613 and n.cap>0 then GameTooltip:AddLine(T("被动。敏捷、招架几率、躲闪几率提高：1级2%，2级3%。","Passive. Agility, parry and dodge: 2% at rank 1, 3% at rank 2."),1,.82,0,true)
    elseif n.id==30851 and n.cap>0 then GameTooltip:AddLine(T("被动。火焰伤害提高：1级5%，2级10%。","Passive. Fire damage +5% / +10%."),1,.82,0,true)
    elseif n.id==29951 and n.cap>0 then GameTooltip:AddLine(T("被动。副手伤害提高20%/40%，命中几率提高3%/6%。","Passive. Off-hand damage +20%/40%, hit chance +3%/6%."),1,.82,0,true)
    elseif n.id==7598 and n.cap>0 then GameTooltip:AddLine(T("被动。黄昏之刃伤害提高15%。","Passive. Dusk Blade damage +15%."),1,.82,0,true)
    elseif n.id==12546 and n.cap>0 then GameTooltip:AddLine(T("被动。火把投掷伤害提高100%。","Passive. Torchlight damage +100%."),1,.82,0,true)
    elseif n.id==4589 and n.cap>0 then GameTooltip:AddLine(T("被动。40码内队友近战与远程急速提高10%；你对亡灵和恶魔伤害提高10%。","Passive. +10% melee and ranged haste to group within 40 yd; +10% damage to Undead and Demons."),1,.82,0,true)
    elseif n.id==7577 and n.cap>0 then GameTooltip:AddLine(T("主动 · 35怒气 · 冷却30秒（27级起）。对周围最多10个敌人造成暗影伤害（等级1为51-57点，最高等级215-235点，另加攻击强度20%和暗影法术强度50%），并恢复20%最大生命值。","Active, 35 Rage, 30 sec (from 27). Shadow damage to up to 10 enemies and heals 20% max health."),1,.82,0,true)
    elseif n.id==7586 and n.cap>0 then GameTooltip:AddLine(T("主动 · 40怒气 · 需要双手武器（17级起）。躲闪、招架或格挡后可用，横扫面前最多8个敌人，造成武器伤害外加暗影伤害（等级1为29点，最高等级303点）。","Active, 40 Rage, two-handed weapon (from 17). Usable after dodge, parry or block; cleaves up to 8 enemies."),1,.82,0,true)
    elseif n.id==4552 and n.cap>0 then GameTooltip:AddLine(T("被动（20级）。招架等级增加敏捷的40%，躲闪等级增加智力的25%。","Passive (20). Parry rating +40% of Agility, dodge rating +25% of Intellect."),1,.82,0,true)
    elseif n.id==30853 and n.cap>0 then GameTooltip:AddLine(T("被动。1级：剑柄重击伤害提高25%，并额外打击附近1个敌人。 2级：剑柄重击伤害提高50%，并额外打击附近2个敌人。","Passive. Pommel Smash +25%/50% damage and hits extra enemies."),1,.82,0,true)
    elseif n.id==31213 and n.cap>0 then GameTooltip:AddLine(T("被动。黑王进军持续期间护甲提高15%。","Passive. +15% armor during March of the Black King."),1,.82,0,true)
    elseif n.id==7579 and n.cap>0 then GameTooltip:AddLine(T("被动。卫击不耗怒气；黑王进军伤害提高25%。","Passive. Guard Strike costs no Rage; March damage +25%."),1,.82,0,true)
    elseif n.id==34541 and n.cap>0 then GameTooltip:AddLine(T("被动。造成火焰伤害后，火把投掷和黄昏之刃伤害提高2%，持续5秒，最多叠加10层。","Passive. Talent Dawn"),1,.82,0,true)
    elseif n.id==34547 and n.cap>0 then GameTooltip:AddLine(T("被动。造成物理伤害后，钉刑和黎明之刃伤害提高2%，持续5秒，最多叠加10层。","Passive. Talent Dusk"),1,.82,0,true)
    elseif n.id==34544 and n.cap>0 then GameTooltip:AddLine(T("被动。施放净化之刃后，近战急速提高10%，持续10秒。","Passive. Talent Searing Hilt"),1,.82,0,true)
    elseif n.id==6625 and n.cap>0 then GameTooltip:AddLine(T("被动。罪焰造成伤害时攻击速度提高2%，持续6秒，最多叠加12层（不刷新持续时间）；施放烈焰药剂会重置火把投掷的冷却。","Passive. Talent Torch the Wicked!"),1,.82,0,true)
    elseif n.id==4319 and n.cap>0 then GameTooltip:AddLine(T("被动。施放净化之刃或烈焰审判后8秒内，钉刑无视目标的生命值限制。","Passive. Talent Heartstopper"),1,.82,0,true)
    elseif n.id==7605 and n.cap>0 then GameTooltip:AddLine(T("被动。黄昏之刃造成伤害时有15%几率使下一次净化之刃不消耗法力，使用时有25%几率保留该效果。","Passive. Talent Lightbringer"),1,.82,0,true)
    elseif n.id==7604 and n.cap>0 then GameTooltip:AddLine(T("被动。主手自动攻击叠加纯洁（你对其火焰和神圣伤害每层提高2%），副手叠加邪恶（暗影和物理伤害每层提高2%），各最多6层，持续3秒；火把投掷引爆层数，造成约1030点额外伤害（另加攻击强度45%、暗影法术强度25%）。","Passive. Talent Purity & Wickedness"),1,.82,0,true)
    elseif n.id==11393 and n.cap>0 then GameTooltip:AddLine(T("被动。追猎的减速持续时间延长2秒。","Passive. Talent Evil Never Sleeps"),1,.82,0,true)
    elseif n.id==5393 and n.cap>0 then GameTooltip:AddLine(T("被动。追猎的法力消耗降低15%，并额外生成15点怒气。","Passive. Talent The Hunt Continues"),1,.82,0,true)
    elseif n.id==34546 and n.cap>0 then GameTooltip:AddLine(T("被动。火把投掷可触发罪焰的后续攻击次数增加5次。","Passive. Talent Sin Eater"),1,.82,0,true)
    elseif n.id==7553 and n.cap>0 then GameTooltip:AddLine(T("被动。装备双手武器时，自动攻击有25%几率触发不死之握，吸取10点起的生命（随等级提高，另加暗影法术强度的15%和攻击强度的10%）。","Passive. Talent Grasp of the Undying"),1,.82,0,true)
    elseif n.id==7571 and n.cap>0 then GameTooltip:AddLine(T("被动。招架时恢复已损失生命和怒气的5%;夜触之刃伤害提高10%。","Passive. Talent Dark Riposte"),1,.82,0,true)
    elseif n.id==7064 and n.cap>0 then GameTooltip:AddLine(T("被动。施放夜触之刃后获得护盾4秒，吸收182点起的伤害（随等级提高，另加耐力的200%和攻击强度的10%）。","Passive. Talent Noctis Protection"),1,.82,0,true)
    elseif n.id==7574 and n.cap>0 then GameTooltip:AddLine(T("被动。直接技能伤害对敌人施加暗影烙印，持续12秒，每3秒造成7-8点暗影伤害。","Passive. Talent Shadow Brand"),1,.82,0,true)
    elseif n.id==7061 and n.cap>0 then GameTooltip:AddLine(T("被动。1级：暗影烙印和黎明之刃伤害提高20%；命中等级提高，数值为敏捷的3%。 2级：暗影烙印和黎明之刃伤害提高40%；命中等级提高，数值为敏捷的6%。","Passive. Talent Shadow Order"),1,.82,0,true)
    elseif n.id==7596 and n.cap>0 then GameTooltip:AddLine(T("被动。物理直接暴击使团队获得回复（每5秒恢复1%最大法力值，持续15秒）；黎明之刃对亡灵和恶魔必定暴击。","Passive. Talent Foresight"),1,.82,0,true)
    elseif n.id==30661 and n.cap>0 then GameTooltip:AddLine(T("被动。1级：暗影暴击几率和暗影伤害提高4%，精准提高5点。 2级：暗影暴击几率和暗影伤害提高8%，精准提高10点。","Passive. Talent Secret Society"),1,.82,0,true)
    elseif n.id==7074 and n.cap>0 then GameTooltip:AddLine(T("被动。钉刑伤害提高30%,消耗降低30%;钉刑暴击返还一半消耗。","Passive. Talent Hatred & Vitriol"),1,.82,0,true)
    elseif n.id==29947 and n.cap>0 then GameTooltip:AddLine(T("主动 · 冷却45秒 · 需要双手武器。诅咒敌人9秒，每3秒造成80点起的暗影伤害（随等级提高，另加暗影法术强度19.2%、攻击强度14.6%）；自己8秒内受到的伤害降低20%；期间下一次亵渎恢复15%生命和法力。","Active: Knight's Seal"),1,.82,0,true)
    elseif n.id==29949 and n.cap>0 then GameTooltip:AddLine(T("主动 · 冷却2分钟。给自己一层护盾，吸收3255点伤害（另加耐力的700%和攻击强度的41%）；12秒内队友受到伤害的25%转移给你；生命值低于20%时效果中断。","Active: Gaze of the Black Knight"),1,.82,0,true)
    elseif n.id==7633 and n.cap>0 then GameTooltip:AddLine(T("主动。在原地放置一个巫术神像，持续30秒，每2.5秒驱散20码内队友的恐惧、昏睡和魅惑效果。","Active: Witching Idol"),1,.82,0,true)
    elseif n.id==9580 and n.cap>0 then GameTooltip:AddLine(T("被动。躲闪、招架、格挡或自动攻击造成伤害时，有40%几率使下一次黎明之刃免费且伤害提高25%，持续15秒。","Passive: Dawn Knight"),1,.82,0,true)
    elseif n.id==9751 and n.cap>0 then GameTooltip:AddLine(T("被动。亵渎有15%几率重置夜触之刃的冷却。","Passive: Wicked Intent"),1,.82,0,true)
    elseif n.id==7594 and n.cap>0 then GameTooltip:AddLine(T("被动。对带有暗影烙印的敌人，夜触之刃和不死之握伤害提高20%。","Passive: Wide Swings"),1,.82,0,true)
    elseif n.id==7592 and n.cap>0 then GameTooltip:AddLine(T("被动。夜触之刃会消耗目标身上的暗影烙印，本次伤害提高50%。","Passive: Night King"),1,.82,0,true)
    elseif n.id==7585 and n.cap>0 then GameTooltip:AddLine(T("被动。黎明之刃会打上暗影烙印,并在3秒内每秒造成其伤害20%的暗影伤害(剩余部分累加)。","Passive: Destroyer of Evil"),1,.82,0,true)
    elseif n.id==7589 and n.cap>0 then GameTooltip:AddLine(T("被动。生命值低于75%时，黎明之刃使夜触之刃暴击几率提高40%，持续10秒。","Passive: Undying"),1,.82,0,true)
    elseif n.id==7595 and n.cap>0 then GameTooltip:AddLine(T("被动。装备提供的护甲提高100%。","Passive: Dark Chivalry"),1,.82,0,true)
    elseif n.id==7597 and n.cap>0 then GameTooltip:AddLine(T("被动。黎明之刃造成伤害时提高生命值上限，数值为最近3次伤害的15%之和，持续8秒。","Passive: Blade of the Misbegotten"),1,.82,0,true)
    elseif n.id==4550 and n.cap>0 then GameTooltip:AddLine(T("被动。额外获得耐力，数值为敏捷的100%。","Passive: Dark Power"),1,.82,0,true)
    elseif n.id==7587 and n.cap>0 then GameTooltip:AddLine(T("被动。受到致命伤害时免除该次伤害，恢复50%生命，并在6秒内使夜触之刃伤害提高50%。2分钟一次。","Passive: Clinch Fighting"),1,.82,0,true)
    elseif n.id==7630 and n.cap>0 then GameTooltip:AddLine(T("被动 · 需要双手武器。剑柄重击有20%几率、亵渎必定触发暗影风暴：对周围敌人造成280点暗影伤害（另加暗影法术强度24%、攻击强度8%）并治疗自己，最多为生命上限的25%。","Passive: Shadowstorm"),1,.82,0,true)
    elseif n.id==29904 and n.cap>0 then GameTooltip:AddLine(T("被动。亵渎后恢复10点生命（另加攻击强度10%和暗影法术强度20%）；每击中一个带暗影烙印的敌人，再恢复1%最大生命值。","Passive: Dark Juggernaut"),1,.82,0,true)
    elseif n.id==7583 and n.cap>0 then GameTooltip:AddLine(T("被动。目标身上每层剑柄重击使黎明之刃伤害提高10%。","Passive: Bulwark of Darkness"),1,.82,0,true)
    elseif n.id==4317 and n.cap>0 then GameTooltip:AddLine(T("被动。火焰法术强度提高，数值为敏捷的50%；攻击强度提高，数值为智力的100%。","Passive: Malice"),1,.82,0,true)
    elseif n.id==12852 and n.cap>0 then GameTooltip:AddLine(T("被动。黎明之刃额外造成其伤害100%的火焰持续伤害(剩余部分累加)。","Passive: Interrogator"),1,.82,0,true)
    elseif n.id==6618 and n.cap>0 then GameTooltip:AddLine(T("被动。惩恶打击有25%几率再打一次；身上有罪焰时几率为35%。","Passive: Flames of the Sinned"),1,.82,0,true)
    elseif n.id==6415 and n.cap>0 then GameTooltip:AddLine(T("每级物理伤害提高3%，招架几率额外提高3个百分点；两级共6%。原无招架资格时同时启用原生基础招架。","Each rank increases Physical damage by 3% and parry chance by 3 percentage points; two ranks grant 6%. Native base parry is enabled if previously unavailable."),1,.82,0,true)
 else GameTooltip:AddLine(T("此节点尚未接入本面板加点，不可购买；已通过等级获得的技能不受影响。","This node is not connected to talent allocation yet. Level-granted abilities are unaffected."),1,.65,0,true)end
 if n.cap>0 then
  local saved=M.Rank(n.id,false);local draft=M.Rank(n.id,true)
  if saved>0 then
   if Learned(n.id)then GameTooltip:AddLine((n.id==6413 or n.id==29150 or n.id==7097 or n.id==29950 or n.id==7569 or n.id==7584 or n.id==29988 or n.id==6614 or n.id==7575 or n.id==7577 or n.id==7586 or n.id==29947 or n.id==29949 or n.id==7633)and T("已学习 · 主动技能，请从技能书拖到动作条使用","Learned · Active; drag from the spellbook to cast")or T("已学习 · 被动技能，无需主动施放","Learned · Passive; no manual cast required"),.25,1,.25,true)
   else GameTooltip:AddLine(T("已保存，但尚未确认学习；请安装匹配服务端并重登核对","Saved, but learning is not confirmed. Install matching server files and relog."),1,.55,.1,true)end
  elseif draft>0 then GameTooltip:AddLine(T("未保存草稿；此时尚未学习","Unsaved draft; not learned yet"),1,.82,.2,true)
  else GameTooltip:AddLine(T("尚未学习；加点后需要保存","Not learned; add a point, then Save"),.75,.75,.75,true)end
  if n.tab==87 then GameTooltip:AddLine(T("通用天赋：四个专精共用此左树，不随浏览页改变","Common talent: the left tree is shared by all four specializations."),.7,.9,1,true)end
 end
 GameTooltip:AddLine(T("所需等级 ","Required level ")..n.level.."  AE "..n.ae.." / TE "..n.te,1,1,1)
 if M.loaded and n.cap>0 and M.Rank(n.id,true)<n.cap and not M.CanAdd(n.id)then
  local ae,te=0,0;for id,rank in pairs(M.work)do local info=M.byID[id]or{};ae=ae+rank*(info.ae or 0);te=te+rank*(info.te or 0)end
  if (n.te or 0)>0 and te+n.te>M.te then GameTooltip:AddLine(T("专精点(TE)已用完：先撤销草稿中的点，或付费重置方案。","Out of TE points: undo a draft rank or reset the plan."),1,.3,.3,true)
  elseif (n.ae or 0)>0 and ae+n.ae>M.ae then GameTooltip:AddLine(T("通用点(AE)已用完：先撤销草稿中的点，或付费重置方案。","Out of AE points: undo a draft rank or reset the plan."),1,.3,.3,true)end
 end
 if (n.needAE>0 or n.needTE>0)and n.id~=29950 and n.id~=7584 and n.id~=6610 and n.id~=6614 and n.id~=12546 and n.id~=4589 and n.id~=7577 and n.id~=7579 and n.id~=30853 and n.id~=31213 and n.id~=29947 and n.id~=29949 and n.id~=7633 and n.id~=9751 and n.id~=7592 and n.id~=7585 and n.id~=7589 and n.id~=7597 and n.id~=7587 and n.id~=7630 and n.id~=29904 and n.id~=7583 and n.id~=6618 and n.id~=34541 and n.id~=34547 and n.id~=34544 and n.id~=6625 and n.id~=7605 and n.id~=7604 and n.id~=11393 and n.id~=5393 and n.id~=34546 and n.id~=7571 and n.id~=7064 and n.id~=7596 and n.id~=30661 and n.id~=7074 then GameTooltip:AddLine(T("原版树投入门槛：","Original tree investment: ")..n.needAE.." AE / "..n.needTE.." TE",1,1,1,true)end
 if n.cap>0 then
  GameTooltip:AddLine(T("已保存 ","Saved ")..M.Rank(n.id,false).." / "..n.max..T("；草稿 ","; Draft ")..M.Rank(n.id,true),1,1,1)
  GameTooltip:AddLine(T("左键增加；右键撤销本节点未保存点数。已保存点需10金币完整洗点。","Left click adds; right click removes an unsaved rank. Saved ranks require a full 10-gold reset."),.7,.9,1,true)
 end
 if button.group and #button.group>1 then
  GameTooltip:AddLine(T("原版选择节点：","Original choice entries: "),1,.82,0)
  for _,other in ipairs(button.group)do GameTooltip:AddLine(Name(other),.8,.8,.8,true)end
 end
 GameTooltip:Show()
end
local function SpecName(id)
 for _,s in ipairs(O.specs)do if s.id==id then return Zh()and s.zh or s.Name end end
 return T("未选择","none")
end
local function Shape(n)if n.shape=="SpendCircle"then return"circle"elseif n.shape=="SpendHex"then return"choice"else return"square"end end
local function Paint(b)
 local n=b.node;local rank=M.Rank(n.id,true);local state="gray"
 if n.cap>0 then if rank>0 then state="yellow"elseif M.CanAdd(n.id)then state="green"end end
 Atlas(b.border,"talents-node-"..(b.group and #b.group>1 and"choice"or Shape(n)).."-"..state)
 b.icon:SetTexture(n.uiIcon or n.icon);b.icon:SetDesaturated(n.cap==0);b.icon:SetAlpha(n.cap>0 and 1 or .62)
 local saved=M.Rank(n.id,false);local draft=rank~=saved
 b.rank:SetText((n.cap>0 and rank or "—").."/"..n.max..(draft and " *"or""))
 if n.cap==0 then b.rank:SetTextColor(.72,.72,.72)
 elseif draft then b.rank:SetTextColor(1,.65,.15)
 elseif Learned(n.id)then b.rank:SetTextColor(n.tab==87 and 1 or .25,n.tab==87 and .9 or 1,n.tab==87 and .55 or .25)
 else b.rank:SetTextColor(.75,.85,.75)end
 local query=search and search:GetText():lower()or""
 if query~=""then local match=Name(n):lower():find(query,1,true)or n.name:lower():find(query,1,true);b:SetAlpha(match and 1 or .18)else b:SetAlpha(1)end
 if GameTooltip:IsShown()and GameTooltip:GetOwner()==b then Tip(b)end
end
local function BuildTree(parent,tab,x)
 local tree=CreateFrame("Frame",nil,parent);tree:SetPoint("TOPLEFT",parent,"TOPLEFT",x,-110);tree:SetWidth(512);tree:SetHeight(512)
 tree.Label=Text(tree,21);tree.Label:SetPoint("TOP",tree,"TOPLEFT",200,66)
 tree.Points=Text(tree,18);tree.Points:SetPoint("TOP",tree,"TOPLEFT",200,39);tree.Points:SetTextColor(.25,1,.15)
 local lines=tree:CreateTexture(nil,"BACKGROUND");lines:SetPoint("TOPLEFT");lines:SetWidth(512);lines:SetHeight(512);lines:SetTexture("Interface\\RebornWitchHunter\\TalentUI\\Connections"..tab)
 if tab~=87 then local passive=tree:CreateTexture(nil,"BACKGROUND");passive:SetPoint("CENTER",tree,"TOPLEFT",465,-220);passive:SetWidth(74);passive:SetHeight(480);Atlas(passive,"ca-passive-bg")end
 local groups={};local order={}
 for _,n in ipairs(D.nodes)do if n.tab==tab then local key=n.x..":"..n.y
  if not groups[key]then groups[key]={};order[#order+1]=key end;groups[key][#groups[key]+1]=n
 end end
 for _,key in ipairs(order)do
  local group=groups[key];local n=group[1];for _,v in ipairs(group)do if v.cap>n.cap then n=v end end
  local b=CreateFrame("Button",nil,tree);b:SetWidth(44);b:SetHeight(44);b.group=group;b.node=n
  if n.x==10 and tab~=87 then b:SetPoint("CENTER",tree,"TOPLEFT",465,-46-n.y*41)else b:SetPoint("CENTER",tree,"TOPLEFT",24+n.x*44,-24-n.y*44)end
  b.icon=b:CreateTexture(nil,"ARTWORK");b.icon:SetWidth(38);b.icon:SetHeight(38);b.icon:SetPoint("CENTER")
  b.border=b:CreateTexture(nil,"OVERLAY");b.border:SetWidth(n.shape=="SpendHex"and 50 or 44);b.border:SetHeight(44);b.border:SetPoint("CENTER")
  b.rankPlate=b:CreateTexture(nil,"ARTWORK");b.rankPlate:SetTexture(0,0,0,.78);b.rankPlate:SetWidth(46);b.rankPlate:SetHeight(18);b.rankPlate:SetPoint("BOTTOM",b,"BOTTOM",0,-3)
  b.rank=Text(b,14);b.rank:SetPoint("CENTER",b.rankPlate,"CENTER",0,0)
  if b.rank.SetShadowColor then b.rank:SetShadowColor(0,0,0,1);b.rank:SetShadowOffset(1,-1)end
  b:RegisterForClicks("LeftButtonUp","RightButtonUp");b:SetScript("OnEnter",Tip);b:SetScript("OnLeave",function()GameTooltip:Hide()end)
  b:SetScript("OnClick",function(self,mouse)Guard("node",function()if mouse=="RightButton"then M.Undo(self.node.id)else M.Toggle(self.node.id)end end)end)
  treeButtons[#treeButtons+1]=b;Paint(b)
 end
 return tree
end
local Render,ShowTree,ShowHome,UpdateCardVisual
local function BuildCard(parent)
 local card=CreateFrame("Frame",nil,parent);cards[#cards+1]=card
 card.Picture=Texture(card,nil,280,169);card.Picture:SetPoint("TOP",card,"TOP",0,-20)
 card.PictureBorder=Texture(card,"spec-thumbnailborder-off",292,184);card.PictureBorder:SetPoint("CENTER",card.Picture,"CENTER",0,0)
 card.Name=Text(card,20);card.Name:SetPoint("TOP",card,"TOP",0,-214)
 card.RoleIcon=Texture(card,nil,27,27);card.RoleIcon:SetPoint("TOPLEFT",card,"TOPLEFT",36,-250)
 card.Role=Text(card,13);card.Role:SetPoint("LEFT",card.RoleIcon,"RIGHT",5,0)
 card.Complexity=Text(card,12);card.Complexity:SetPoint("TOP",card,"TOP",0,-313)
 card.Description=Text(card,13);card.Description:SetPoint("TOP",card,"TOP",0,-343);card.Description:SetWidth(238);card.Description:SetHeight(102);card.Description:SetJustifyH("CENTER")
 card.Stats=Text(card,13);card.Stats:SetPoint("TOP",card,"TOP",0,-450)
 card.SampleTitle=Text(card,12);card.SampleTitle:SetPoint("TOP",card,"TOP",0,-518)
 card.Samples={}
 for i=1,3 do local b=CreateFrame("Button",nil,card);b:SetWidth(44);b:SetHeight(44);b:SetPoint("TOP",card,"TOP",(i-2)*58,-545)
  b.icon=Texture(b,nil,35,35);b.icon:SetPoint("CENTER");b.border=Texture(b,"talents-node-circle-yellow",45,45);b.border:SetPoint("CENTER")
  b:SetScript("OnEnter",Tip);b:SetScript("OnLeave",function()GameTooltip:Hide()end);card.Samples[i]=b
 end
 card.ActiveLabel=Text(card,13);card.ActiveLabel:SetPoint("TOP",card,"TOP",0,-598);card.ActiveLabel:SetTextColor(.25,1,.25)
 card.glows={}
 local function Glow(key,x,w,alpha,blend,flip)
  local g=card:CreateTexture(nil,"BORDER");g:SetPoint("TOPLEFT",card,"TOPLEFT",x,0);g:SetWidth(w);g:SetHeight(666);Atlas(g,key)
  if flip then local v=Art[key];g:SetTexCoord(v[5],v[4],v[6],v[7])end
  g:SetAlpha(alpha);g:SetBlendMode(blend);g:Hide();card.glows[#card.glows+1]=g
 end
 Glow("spec-selected-background1",0,322.5,.1,"ADD");Glow("spec-selected-background1",0,322.5,.1,"MOD")
 for side=1,2 do if(side==1 and #cards>1)or(side==2 and #cards<4)then for layer=2,5 do Glow("spec-selected-background"..layer,side==1 and 3.5 or 29.5,289,layer==3 and .1 or 1,"ADD",side==2)end end end
 card.View=Button(card,"",180,function()ShowTree(card.spec.id)end);card.View:SetPoint("BOTTOM",card,"BOTTOM",0,24)
 card.Divider=Texture(card,"spec-columndivider",7,666);card.Divider:SetPoint("RIGHT",card,"RIGHT",0,0)
 function card:SetSpecInfo(s,width,height,first,last)
  self.spec=s;self:SetWidth(width);self:SetHeight(height);Atlas(self.Picture,"spec-thumbnail-witchhunter-"..s.Spec:lower())
  for i,sample in ipairs(s.sampleDetails or{})do
   local n=M.byID[sample.node]or{id=sample.spell,name=sample.name,nameZh=sample.name,cap=0,max=1,level=10,ae=0,te=0,needAE=0,needTE=0}
   self.Samples[i].node=n;self.Samples[i].icon:SetTexture(sample.icon)
  end
 end
 function card:SetDividerShown(yes)if yes then self.Divider:Show()else self.Divider:Hide()end end
 function card:GetSpecID()return self.spec.id end
 function card:UpdateVisualState()if UpdateCardVisual then UpdateCardVisual(self)end end
 return card
end
UpdateCardVisual=function(card)
 local browsing=DB().previewSpec==card.spec.id
 for _,g in ipairs(card.glows)do if browsing then g:Show()else g:Hide()end end
 Atlas(card.PictureBorder,browsing and"spec-thumbnailborder-on"or"spec-thumbnailborder-off")
 card.ActiveLabel:SetText(M.spec==card.spec.id and T("当前专精","Active specialization")or browsing and T("已选择浏览","Selected for browsing")or"")
end
local function CardText(card)
 local s=card.spec;card.Name:SetText(Zh()and s.zh or s.Name)
 local role=s.Role=="tank"and T("坦克","Tank")or s.Role=="melee"and T("近战伤害输出","Melee Damage Dealer")or T("远程伤害输出","Ranged Damage Dealer")
 Atlas(card.RoleIcon,"ui-lfg-roleicon-"..(s.Role=="tank"and"tank"or s.Role=="melee"and"dps"or"rangeddps"));card.Role:SetText(role);card.Role:SetTextColor(s.Role=="tank"and .3 or .9,s.Role=="tank"and .6 or .12,s.Role=="tank"and 1 or .1)
 local difficulty={Normal="普通",Medium="中等",Intermediate="中等",Advanced="进阶"}
 card.Complexity:SetText(T("复杂度：","Complexity: ")..(Zh()and(difficulty[s.Difficulty]or s.Difficulty)or s.Difficulty));card.Description:SetText(Zh()and s.descriptionZh or s.description);card.Complexity:SetTextColor(.25,1,.25);card.Stats:SetTextColor(1,1,1)
 card.Stats:SetText(s.Role=="tank"and T("敏捷 · 耐力 · 锁甲","Agility · Stamina · Mail Armor")or T("敏捷 · 锁甲","Agility · Mail Armor"))
 card.SampleTitle:SetText(T("示例技能","Sample Spells"));card.View:SetText(T("查看此专精天赋","View this talent tree"));UpdateCardVisual(card)
end
ShowHome=function()GameTooltip:Hide();home:Show();treeView:Hide();back:SetText(T("返回天赋树","Return to tree"));Render()end
ShowTree=function(id)
 GameTooltip:Hide();selected=id;DB().previewSpec=id;home:Hide();treeView:Show();O.SelectSpec(treeView,id,Atlas);back:SetText(T("更换浏览专精","Browse specializations"));Render()
end
Render=function()
 if not frame then return end
 header:SetText(T("飞升 · 猎巫者天赋","Ascension · Witch Hunter Talents"));language:SetText(Zh()and"EN"or"中文")
 if frame.layout then frame.layout:SetText(T("重置布局","Reset layout"))end
 if plans then
  plans.title:SetText(T("可用方案","Available plans"));plans.rename:SetText(T("方案改名","Rename build"))
  for i,row in ipairs(plans.rows)do
   row.title:SetText(T("方案：","Build: ")..i)
   row.state:SetText(i==1 and (M.loaded and T("当前方案 · 专精：","Current build · spec: ")..SpecName(M.spec)or T("等待服务器同步","Waiting for server"))or T("预留 · 尚未开放","Reserved · unavailable"))
   row.state:SetTextColor(i==1 and .2 or 1,i==1 and 1 or .2,.2);row.selected:SetAlpha(i==1 and M.loaded and .4 or 0)
  end
  plans.activate:SetText(T("免费切换方案","Switch build"));plans.discard:SetText(T("撤销草稿","Discard draft"));Enable(plans.discard,M.loaded and not M.pending and M.Dirty())
  plans.equipmentLabel:SetText(T("关联套装衣柜","Linked wardrobe"));plans.equipment:SetText(T("未关联衣柜","No wardrobe linked"))
  plans.wardrobe:SetText(T("打开套装衣柜","Open wardrobe"));plans.equip:SetText(T("穿戴关联衣柜","Equip linked wardrobe"));plans.query:SetText(T("刷新服务器状态","Refresh server state"))
  treeView.builds:SetText(T("查找推荐方案（待开放）","Find premade builds (unavailable)"));treeView.planToggle:SetText(T("切换已保存方案","Saved plans"));wardrobe:SetText(T("套装衣柜","Wardrobe"));recommend:SetText(T("天赋推荐","Recommendations"));collection:SetText(T("返回天赋收藏面板","Talent collections"));chooseSpec:SetText(M.spec==selected and T("当前专精","Active spec")or T("激活此专精","Activate this spec"))
  Enable(chooseSpec,M.loaded and not M.pending and M.spec~=nil and M.spec~=selected and M.level>=10)
 end
 if homeRefresh then homeRefresh:SetText(T("刷新","Refresh"))end
 for _,card in ipairs(cards)do CardText(card)end
 local s;for _,v in ipairs(O.specs)do if v.id==selected then s=v end end
 treeView.ClassTree.Label:SetText(T("猎巫者 · 通用","WITCH HUNTER · COMMON"));treeView.SpecTree.Label:SetText(s and(Zh()and s.zh or s.Name:upper())or"")
 treeView.ClassTree.Points:SetText(T("AE 剩余：","AE remaining: ")..math.max(0,M.ae-M.SpentDraft()).." / "..M.ae);treeView.ClassTree.Points:SetTextColor(1,.9,.55)
 local teUsed=0;for id,rank in pairs(M.work)do teUsed=teUsed+rank*((M.byID[id]or{}).te or 0)end;treeView.SpecTree.Points:SetText(T("TE 剩余：","TE remaining: ")..math.max(0,M.te-teUsed).." / "..M.te)
 local msg=messages[M.message]or messages.offline;status:SetText(T(msg[1],msg[2])..T(" · 当前专精："," · Spec: ")..SpecName(M.spec))
 if M.loaded and M.SavedCount()>0 then local saved,known=0,0;for id in pairs(learnedIDs)do if M.Rank(id,false)>0 then saved=saved+1;if Learned(id)then known=known+1 end end end;status:SetText(status:GetText()..T(" · 已保存/已学："," · Saved/learned: ")..saved.."/"..known)end
 if M.loaded and not M.active and M.SavedCount()>0 then status:SetText(status:GetText()..T(" · 等级不足，效果暂停"," · Effects suspended at this level"))end
 save:SetText(T("保存加点","Save Changes"));cancel:SetText(T("撤销草稿","Cancel Draft"));reset:SetText(T("付费重置方案（10金）","Reset plan (10g)"));refresh:SetText(T("刷新","Refresh"))
 back:SetText(T("浏览天赋树","Browse talent trees"))
 Enable(save,M.loaded and not M.pending and M.Dirty()and M.SpentDraft()<=M.ae);Enable(cancel,not M.pending and M.Dirty());Enable(reset,M.loaded and not M.pending and M.SavedCount()>0);Enable(refresh,not M.pending)
 for _,b in ipairs(treeButtons)do Paint(b)end
end
local function Scale(value)
 local maximum=math.min(1.3,(UIParent:GetWidth()-20)/frame:GetWidth(),(UIParent:GetHeight()-20)/frame:GetHeight());value=math.max(.35,math.min(maximum,value));frame:SetScale(value);DB().scale=value
 frame:SetMaxResize(math.max(1000,(UIParent:GetWidth()-20)/value),math.max(600,(UIParent:GetHeight()-20)/value));SavePoint(frame,"point")
end
local function Layout()
 if layoutBusy then return end;layoutBusy=true
 -- The original card canvas has a fixed aspect. Trim stale saved height instead of leaving a black void.
 local scale=(frame:GetWidth()-4)/1290;local height=34+666*scale
 if math.abs(frame:GetHeight()-height)>1 then frame:SetHeight(height)end
 canvas:SetScale(scale);canvas:ClearAllPoints();canvas:SetPoint("TOP",frame,"TOP",0,-30/scale)
 DB().width=frame:GetWidth();DB().height=frame:GetHeight();status:SetWidth(220)
 layoutBusy=false
end
local function ResetLayout()
 DB().point=nil;DB().width=1294;DB().height=730;frame:SetWidth(1294);frame:SetHeight(730);RestorePoint(frame,"point",0,0);Scale(1);Layout();Render()
end

-- WHFIX1A: WD-style locations, with honest single-plan capability boundaries.
local function Notice(z,e) if DEFAULT_CHAT_FRAME then DEFAULT_CHAT_FRAME:AddMessage(T(z,e))end end
local function Wardrobe()
 local v=RebornEquipmentVault
 if v and type(v.Toggle)=="function"then v.Toggle()else Notice("套装衣柜插件尚未加载","Equipment Vault is not loaded")end
end
local function Unavailable(b,z,e)
 b:Disable();b:EnableMouse(true)
 b:SetScript("OnEnter",function(self)GameTooltip:SetOwner(self,"ANCHOR_TOP");GameTooltip:SetText(T(z,e));GameTooltip:Show()end)
 b:SetScript("OnLeave",function()GameTooltip:Hide()end)
end
local function BuildPlans()
 treeView.builds=Button(treeView,"",235,function()end);treeView.builds:SetHeight(22);treeView.builds:SetPoint("BOTTOMLEFT",treeView,"BOTTOMLEFT",15,7)
 Unavailable(treeView.builds,"猎巫者推荐方案尚未配置","Recommended builds are not configured")

 plans=CreateFrame("Frame",nil,treeView);plans:SetWidth(278);plans:SetHeight(592);plans:SetPoint("BOTTOMLEFT",treeView,"BOTTOMLEFT",12,72);plans:SetFrameLevel(treeView:GetFrameLevel()+20);plans:EnableMouse(true)
 plans:SetBackdrop({bgFile="Interface\\DialogFrame\\UI-DialogBox-Background",edgeFile="Interface\\Tooltips\\UI-Tooltip-Border",edgeSize=16,insets={left=4,right=4,top=4,bottom=4}})
 local function Label(parent,size,x,y,width)
  local f=Text(parent,size);f:SetPoint("TOPLEFT",parent,"TOPLEFT",x,y);f:SetWidth(width or 235);f:SetJustifyH("LEFT");return f
 end
 plans.title=Label(plans,12,14,-12)
 plans.rename=Button(plans,"",74,function()end);plans.rename:SetHeight(20);plans.rename:SetPoint("TOPLEFT",plans,"TOPLEFT",163,-10)
 Unavailable(plans.rename,"猎巫者服务器方案改名尚未接入","Server build renaming is not integrated")
 local close=CreateFrame("Button",nil,plans,"UIPanelCloseButton");close:SetPoint("TOPRIGHT",plans,"TOPRIGHT",3,3);close:SetScript("OnClick",function()plans:Hide()end)
 plans.rows={}
 for i=1,10 do
  local row=CreateFrame("Button",nil,plans);row:SetWidth(252);row:SetHeight(37);row:SetPoint("TOPLEFT",plans,"TOPLEFT",12,-34-(i-1)*38)
  row:SetBackdrop({bgFile="Interface\\Buttons\\WHITE8X8",edgeFile="Interface\\Tooltips\\UI-Tooltip-Border",edgeSize=10});row:SetBackdropColor(.07,.07,.07,.9)
  row.selected=row:CreateTexture(nil,"BACKGROUND");row.selected:SetAllPoints(row);row.selected:SetTexture(1,.75,.05,1);row.selected:SetAlpha(0)
  row.title=Label(row,11,10,-4);row.state=Label(row,11,10,-20);plans.rows[i]=row
  Unavailable(row,i==1 and "当前服务器仅有方案1"or"猎巫者的服务器多方案尚未开发",i==1 and"Only server plan 1 exists"or"Additional server builds are not implemented")
 end
 plans.activate=Button(plans,"",120,function()end);plans.activate:SetHeight(24);plans.activate:SetPoint("TOPLEFT",plans,"TOPLEFT",14,-423)
 Unavailable(plans.activate,"当前只有一个服务器方案，无需切换","There is only one server build")
 plans.discard=Button(plans,"",120,M.CancelDraft);plans.discard:SetHeight(24);plans.discard:SetPoint("TOPLEFT",plans,"TOPLEFT",143,-423)
 plans.equipmentLabel=Label(plans,11,14,-459)
 plans.equipment=Button(plans,"",223,function()end);plans.equipment:SetHeight(22);plans.equipment:SetPoint("TOPLEFT",plans,"TOPLEFT",22,-478)
 Unavailable(plans.equipment,"猎巫者方案与衣柜的服务器关联尚未接入","Server wardrobe linking is not integrated for Witch Hunter")
 plans.wardrobe=Button(plans,"",120,Wardrobe);plans.wardrobe:SetHeight(24);plans.wardrobe:SetPoint("TOPLEFT",plans,"TOPLEFT",14,-520)
 plans.equip=Button(plans,"",120,function()end);plans.equip:SetHeight(24);plans.equip:SetPoint("TOPLEFT",plans,"TOPLEFT",143,-520)
 Unavailable(plans.equip,"尚无关联衣柜，不能穿戴关联套装","No linked wardrobe is available")
 plans.query=Button(plans,"",249,M.Query);plans.query:SetHeight(24);plans.query:SetPoint("TOPLEFT",plans,"TOPLEFT",14,-557)
 plans:Hide()
end
local function Build()
 frame=CreateFrame("Frame","RebornWHTalentFrame",UIParent);frame:SetWidth(math.max(1000,DB().width or 1294));frame:SetHeight(math.max(600,DB().height or 730));frame:SetFrameStrata("DIALOG");frame:SetClampedToScreen(true);frame:SetMovable(true);frame:SetResizable(true);frame:SetMinResize(1000,600);frame:EnableMouse(true);frame:RegisterForDrag("LeftButton")
 -- Match the existing Witch Doctor shell; original CoA cards and tree art stay intact.
 frame:SetBackdrop({edgeFile="Interface\\Tooltips\\UI-Tooltip-Border",edgeSize=16})
 local shell=frame:CreateTexture(nil,"BACKGROUND");shell:SetAllPoints(frame);shell:SetTexture(.025,.025,.025,1)
 local titlebar=frame:CreateTexture(nil,"ARTWORK");titlebar:SetPoint("TOPLEFT",frame,"TOPLEFT",5,-4);titlebar:SetPoint("BOTTOMRIGHT",frame,"TOPRIGHT",-5,-27);titlebar:SetTexture(.07,.07,.07,1)
 frame:SetScript("OnDragStart",function(self)self:StartMoving()end);frame:SetScript("OnDragStop",function(self)self:StopMovingOrSizing();SavePoint(self,"point")end);frame:SetScript("OnHide",function()GameTooltip:Hide()end)
 tinsert(UISpecialFrames,"RebornWHTalentFrame")
 header=Text(frame,14);header:SetPoint("TOP",frame,"TOP",0,-10)
 -- A texture on the root was hidden by the canvas's child frames. Put the full badge above them.
 local badge=CreateFrame("Frame","RebornWHTalentPortrait",frame);badge:SetWidth(64);badge:SetHeight(64);badge:SetPoint("TOPLEFT",frame,"TOPLEFT",-16,16);badge:SetFrameLevel(frame:GetFrameLevel()+30);badge:EnableMouse(false)
 local portrait=Texture(badge,"class-round-witchhunter",64,64);portrait:SetAllPoints(badge);portrait:SetDrawLayer("OVERLAY")
 frame.portraitFrame=badge
 local close=CreateFrame("Button",nil,frame,"UIPanelCloseButton");close:SetPoint("TOPRIGHT",frame,"TOPRIGHT",-3,-3)
 language=Button(frame,"EN",42,function()DB().lang=Zh()and"en"or"zh";Render()end);language:SetPoint("TOPRIGHT",frame,"TOPRIGHT",-110,-5)
 Button(frame,"−",24,function()Scale(frame:GetScale()-.05)end):SetPoint("TOPRIGHT",frame,"TOPRIGHT",-77,-5);Button(frame,"+",24,function()Scale(frame:GetScale()+.05)end):SetPoint("TOPRIGHT",frame,"TOPRIGHT",-50,-5)
 canvas=CreateFrame("Frame",nil,frame);canvas:SetWidth(1290);canvas:SetHeight(666)
 home=CreateFrame("Frame",nil,canvas);home:SetWidth(1290);home:SetHeight(666);home:SetPoint("TOPLEFT");home.Background=Texture(home);home.Background:SetAllPoints(home)
 O.BuildHome(home,BuildCard,Atlas)
 treeView=CreateFrame("Frame",nil,canvas);treeView:SetWidth(1290);treeView:SetHeight(666);treeView:SetPoint("TOPLEFT")
 treeView.Background1=treeView:CreateTexture(nil,"BACKGROUND");treeView.Background1:SetAllPoints(treeView)
 treeView.Background3=treeView:CreateTexture(nil,"BACKGROUND");treeView.Background3:SetAllPoints(treeView);treeView.Background3:SetAlpha(0)
 treeView.ClassTree=BuildTree(treeView,87,128);treeView.SpecTree=BuildTree(treeView,39,760)
 local specTrees={[39]=treeView.SpecTree,[40]=BuildTree(treeView,40,760),[41]=BuildTree(treeView,41,760),[94]=BuildTree(treeView,94,760)}
 for _,tree in pairs(specTrees)do tree:Hide()end
 -- The unchanged original SetSpecID calls this private compatibility entry point.
 treeView.SpecTree.SetClassTab=function(_,class,tab)
  for id,tree in pairs(specTrees)do if id==tab then tree:Show();treeView.SpecTree=tree else tree:Hide()end end
 end
 for _,tree in pairs(specTrees)do tree.SetClassTab=treeView.SpecTree.SetClassTab end
 local bottom=Texture(treeView,"talents-background-bottombar",1290,66);bottom:SetPoint("BOTTOMLEFT")
 back=Button(treeView,"",180,function()if home:IsShown()then ShowTree(selected)else ShowHome()end end);back:SetHeight(22);back:SetPoint("BOTTOMRIGHT",treeView,"BOTTOMRIGHT",-12,10)
 search=CreateFrame("EditBox",nil,treeView,"InputBoxTemplate");search:SetAutoFocus(false);search:SetWidth(310);search:SetHeight(22);search:SetMaxLetters(80);search:SetPoint("BOTTOM",treeView,"BOTTOM",0,38)
 search:SetScript("OnTextChanged",function()if status then Render()end end);search:SetScript("OnEscapePressed",function(self)self:ClearFocus()end);search:SetScript("OnEnterPressed",function(self)self:ClearFocus()end)
 save=Button(treeView,"",180,M.Save);save:SetHeight(22);save:SetPoint("BOTTOM",treeView,"BOTTOM",0,10)
 cancel=Button(treeView,"",105,M.CancelDraft);cancel:SetPoint("LEFT",save,"RIGHT",8,0);cancel:Hide()
 reset=Button(treeView,"",180,M.Quote);reset:SetHeight(22);reset:SetPoint("BOTTOMRIGHT",treeView,"BOTTOMRIGHT",-12,36)
 refresh=Button(treeView,"",70,M.Query);refresh:SetPoint("RIGHT",reset,"LEFT",-8,0);refresh:Hide()
 BuildPlans()
 local planToggle=Button(treeView,"",235,function()if plans:IsShown()then plans:Hide()else plans:Show()end end);planToggle:SetHeight(23);planToggle:SetPoint("BOTTOMLEFT",treeView,"BOTTOMLEFT",15,36);treeView.planToggle=planToggle
 wardrobe=Button(treeView,"",115,Wardrobe);wardrobe:SetWidth(95);wardrobe:SetHeight(22);wardrobe:SetPoint("BOTTOMLEFT",treeView,"BOTTOMLEFT",275,7)
 collection=Button(frame,"",180,function()end);collection:SetPoint("TOPRIGHT",frame,"TOPRIGHT",-165,-5)
 recommend=Button(frame,"",110,function()end);recommend:SetPoint("RIGHT",collection,"LEFT",-8,0)
 Unavailable(collection,"猎巫者收藏尚未接入；不会打开其它职业的收藏","Witch Hunter collections are not integrated; no other class is opened")
 Unavailable(recommend,"猎巫者天赋推荐尚未配置","Witch Hunter recommendations are not configured")
 chooseSpec=Button(treeView,"",165,function()M.SetSpec(selected)end);chooseSpec:SetWidth(150);chooseSpec:SetHeight(22);chooseSpec:SetPoint("TOPRIGHT",treeView,"TOPRIGHT",-54,-43)
 chooseSpec:SetScript("OnEnter",function(self)GameTooltip:SetOwner(self,"ANCHOR_TOP");GameTooltip:SetText(T("激活当前浏览的专精","Activate the specialization shown"));GameTooltip:AddLine(T("10级起，脱战可免费切换。专精天赋树的节点和专精技能本版还没有接入。","Level 10+, free out of combat. Specialization tree nodes and spec abilities are not connected yet."),1,.82,0,true);GameTooltip:Show()end)
 chooseSpec:SetScript("OnLeave",function()GameTooltip:Hide()end)
 status=Text(treeView,10);status:SetPoint("BOTTOMRIGHT",treeView,"BOTTOMRIGHT",-210,12);status:SetWidth(220);status:SetJustifyH("RIGHT")
 local layout=Button(frame,T("重置布局","Reset layout"),105,ResetLayout);layout:SetPoint("TOPLEFT",frame,"TOPLEFT",74,-5);frame.layout=layout
 -- Dedicated home refresh remains usable before any server storage is installed.
 homeRefresh=Button(home,T("刷新","Refresh"),80,M.Query);homeRefresh:SetPoint("TOPRIGHT",home,"TOPRIGHT",-10,-4)
 local resize=CreateFrame("Button",nil,frame);resize:SetWidth(24);resize:SetHeight(24);resize:SetPoint("BOTTOMRIGHT",frame,"BOTTOMRIGHT",-3,3);resize:SetFrameLevel(frame:GetFrameLevel()+60);resize:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
 resize:SetScript("OnMouseDown",function()frame:StartSizing("BOTTOMRIGHT")end);resize:SetScript("OnMouseUp",function()frame:StopMovingOrSizing();DB().width=frame:GetWidth();DB().height=frame:GetHeight();Scale(frame:GetScale());Layout()end)
 frame:SetScript("OnSizeChanged",function()if status then Layout()end end)
 selected=DB().previewSpec or 10;local valid=false;for _,s in ipairs(O.specs)do if s.id==selected then valid=true end end;if not valid then selected=10 end
 O.SelectSpec(treeView,selected,Atlas);treeView:Hide();home:Show();RestorePoint(frame,"point",0,0);Layout();Scale(DB().scale or 1);Render();frame:Hide()
end
function M.Open()
 if not M.IsHunter()then return end
 Guard("open",function()if not frame then Build()end;frame:Show();frame:Raise();if frame.portraitFrame then frame.portraitFrame:SetFrameLevel(frame:GetFrameLevel()+30)end;Render();if not M.pending then M.Query()end end)
end
M.changed=function()if frame then Guard("refresh",Render)end end
StaticPopupDialogs["REBORN_WH_TALENT_RESET"]={text="",button1="",button2="",timeout=0,whileDead=false,hideOnEscape=true,preferredIndex=3,OnAccept=function(self,data)M.ConfirmQuote(data or self.data)end,OnHide=function(self)self:SetFrameStrata("DIALOG")end}
M.onQuote=function(q)
 if not frame or not frame:IsShown()then return end
 local d=StaticPopupDialogs["REBORN_WH_TALENT_RESET"];d.text=T("花费10金币，完整清空已保存的通用天赋？","Spend 10 gold to reset the saved common allocation?");d.button1=T("确定（10金币）","Confirm (10g)");d.button2=T("取消","Cancel")
 local p=StaticPopup_Show("REBORN_WH_TALENT_RESET",nil,nil,q);if p then p.data=q;p:SetFrameStrata("TOOLTIP");p:Raise()end
end
SLASH_REBORNWHTALENTS1="/wht";SlashCmdList.REBORNWHTALENTS=M.Open
-- Keep /wht as a diagnostic shortcut; the visible entry is the shared Ascension button.
function M.TogglePanel()
 if not M.IsHunter()then return end
 if frame and frame:IsShown()then frame:Hide()else M.Open()end
end
-- Hot-reload safety only. No standalone launcher is created by this version.
if RebornWHTalentOpenButton then RebornWHTalentOpenButton:Hide();RebornWHTalentOpenButton:SetScript("OnClick",nil)end

local learnedEvents=CreateFrame("Frame");learnedEvents:RegisterEvent("SPELLS_CHANGED");learnedEvents:RegisterEvent("PLAYER_ENTERING_WORLD")
learnedEvents:SetScript("OnEvent",function()if frame and frame:IsShown()then Guard("learned",Render)end end)
