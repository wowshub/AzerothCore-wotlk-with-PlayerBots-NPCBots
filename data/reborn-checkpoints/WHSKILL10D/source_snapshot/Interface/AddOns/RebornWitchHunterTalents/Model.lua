-- WHTAL9A: a local draft is never a learned talent. Only a matching server reply commits it.
-- WHBASE1A: a local draft is never a learned talent. Only a matching server reply commits it.
-- Builds are {nodeId=rank}; the bit layout comes from NodeLayout.lua (generated from nodes.csv).
RebornWHTalents = {loaded=false,pending=false,revision=0,saved={},work={},level=0,ae=0,te=0,active=false,message="offline"}
local M,D,L = RebornWHTalents,RebornWHTalentData,RebornWHNodeLayout
M.byID={}; for _,n in ipairs(D.nodes) do M.byID[n.id]=n end
local node={}; for _,n in ipairs(L.nodes) do node[n.id]=n end
M.byID[29150].nameZh="腾跃";M.byID[34592].nameZh="夜行步伐";M.byID[6413].nameZh="巫血药剂"
M.byID[7588].nameZh="谋略家";M.byID[11218].nameZh="黑暗之魂"
M.byID[7097].nameZh="黄昏之刃";M.byID[29950].nameZh="猎暗者提灯";M.byID[7569].nameZh="夜触之刃";M.byID[7584].nameZh="黑暗锁链"
M.byID[29988].nameZh="惩恶打击";M.byID[6614].nameZh="烈焰药剂";M.byID[7575].nameZh="黑王进军";M.byID[6610].nameZh="神圣狂热";M.byID[29953].nameZh="灵活战士";M.byID[7063].nameZh="精炼战士";M.byID[6613].nameZh="黑暗苦修";
M.byID[30851].nameZh="烈焰布道";M.byID[29951].nameZh="阴郁憎恨";M.byID[7598].nameZh="暗林守护者";M.byID[12546].nameZh="罪人";M.byID[4589].nameZh="狩猎怪物";M.byID[7577].nameZh="巫祸";M.byID[7586].nameZh="亵渎";M.byID[4552].nameZh="暮色骑士";M.byID[30853].nameZh="破防者";M.byID[31213].nameZh="无怨无悔";M.byID[7579].nameZh="黑色守卫";
M.byID[34541].nameZh="黎明";M.byID[34547].nameZh="黄昏";M.byID[34544].nameZh="灼热剑柄";M.byID[6625].nameZh="焚尽恶徒";M.byID[4319].nameZh="止息之心";M.byID[7605].nameZh="光明使者";M.byID[7604].nameZh="纯洁与邪恶";M.byID[11393].nameZh="邪恶不眠";M.byID[5393].nameZh="追猎不止";M.byID[34546].nameZh="噬罪者";M.byID[7553].nameZh="不死之握";M.byID[7571].nameZh="黑暗还击";M.byID[7064].nameZh="夜幕庇护";M.byID[7574].nameZh="暗影烙印";M.byID[7061].nameZh="暗影教团";M.byID[7596].nameZh="先见之明";M.byID[30661].nameZh="秘密结社";M.byID[7074].nameZh="憎恨与刻毒";
M.byID[29947].nameZh="骑士封印";M.byID[29949].nameZh="黑骑士凝视";M.byID[7633].nameZh="巫术神像";M.byID[9580].nameZh="黎明骑士";M.byID[9751].nameZh="邪恶意图";M.byID[7594].nameZh="横扫千军";M.byID[7592].nameZh="暗夜之王";M.byID[7585].nameZh="邪恶毁灭者";M.byID[7589].nameZh="不死之身";M.byID[7595].nameZh="黑暗骑士道";M.byID[7597].nameZh="孽种之刃";M.byID[4550].nameZh="黑暗之力";M.byID[7587].nameZh="贴身缠斗";M.byID[7630].nameZh="暗影风暴";M.byID[29904].nameZh="黑暗主宰";M.byID[7583].nameZh="黑暗壁垒";M.byID[4317].nameZh="恶意";M.byID[12852].nameZh="审问者";M.byID[6618].nameZh="罪人之焰";
M.byID[7577].level=27;M.byID[7586].level=17
M.byID[29988].level=17;M.byID[7575].level=17
M.byID[7097].level=13;M.byID[7569].level=15;M.byID[7584].level=25
local function SetCaps(open) for _,n in ipairs(L.nodes) do if M.byID[n.id] then M.byID[n.id].cap=open and n.cap or 0 end end end
SetCaps(false)
local digits="0123456789abcdef"
function M.Encode(build)
    local nibble={}; for i=0,L.hexSize-1 do nibble[i]=0 end
    for _,n in ipairs(L.nodes) do
        local rank=build[n.id] or 0
        for b=0,n.width-1 do
            if math.floor(rank/2^b)%2==1 then local pos=n.offset+b;local k=math.floor(pos/4);nibble[k]=nibble[k]+2^(pos%4) end
        end
    end
    local out={}; for i=L.hexSize-1,0,-1 do out[#out+1]=digits:sub(nibble[i]+1,nibble[i]+1) end
    return table.concat(out)
end
function M.Decode(hex)
    if type(hex)~="string" or #hex~=L.hexSize or hex:find("[^0-9a-f]") then return nil end
    local build={}
    for _,n in ipairs(L.nodes) do
        local rank=0
        for b=0,n.width-1 do
            local pos=n.offset+b;local k=L.hexSize-math.floor(pos/4)
            local v=tonumber(hex:sub(k,k),16)
            if math.floor(v/2^(pos%4))%2==1 then rank=rank+2^b end
        end
        if rank>n.maximum then return nil end
        if rank>0 then build[n.id]=rank end
    end
    return build
end
local function Copy(t) local r={}; for k,v in pairs(t) do r[k]=v end; return r end
local function Total(t) local n=0; for _,v in pairs(t) do n=n+v end; return n end
local function Cost(build,field) local n=0; for id,rank in pairs(build) do n=n+rank*((M.byID[id] or {})[field] or 0) end; return n end
local function Same(a,b) for k,v in pairs(a) do if b[k]~=v then return false end end; for k,v in pairs(b) do if a[k]~=v then return false end end; return true end
-- every picked talent still meets its "points spent elsewhere" requirement
local function Gates(build)
    local ae,te=Cost(build,"ae"),Cost(build,"te")
    for id,rank in pairs(build) do
        local n,info=node[id],M.byID[id]
        if not n or rank>n.cap then return false end
        if n.needAE>0 and ae-rank*(info.ae or 0)<n.needAE then return false end
        if n.needTE>0 and te-rank*(info.te or 0)<n.needTE then return false end
    end
    return true
end
local nonce=math.floor((GetTime()*1000)%1000000000)
local function Changed() if M.changed then M.changed() end end
function M.IsHunter() local _,token=UnitClass("player");return token=="WITCHHUNTER" end
function M.GUID() local g=UnitGUID("player");return type(g)=="string" and tonumber(g:sub(-8),16) or nil end
function M.Rank(id,draft) return (draft and M.work or M.saved)[id] or 0 end
function M.SavedCount() return Total(M.saved) end
function M.SpentDraft() return Cost(M.work,"ae") end
function M.Dirty() return not Same(M.work,M.saved) end
function M.CanAdd(id)
    local n,info=M.byID[id],node[id]
    if not (M.loaded and not M.pending and n and info and n.cap>0 and M.level>=n.level and M.Rank(id,true)<n.cap) then return false end
    local build=Copy(M.work);build[id]=(build[id] or 0)+1
    return Cost(build,"ae")<=M.ae and Cost(build,"te")<=M.te and Gates(build)
end
function M.Toggle(id)
    if not node[id] or not M.loaded or M.pending then return end
    if M.CanAdd(id) then M.work[id]=M.Rank(id,true)+1
    elseif M.Rank(id,true)>M.Rank(id,false) then M.Undo(id);return
    else return end
    M.message="draft";Changed()
end
function M.CancelDraft() if not M.pending then M.work=Copy(M.saved);M.message="cancelled";Changed() end end
function M.Undo(id)
    if M.loaded and not M.pending and M.Rank(id,true)>M.Rank(id,false) then
        local rank=M.Rank(id,true)-1;M.work[id]=rank>0 and rank or nil;M.message="draft";Changed()
    end
end
local function Request(kind,args)
    if not M.IsHunter() or M.pending then return end
    nonce=nonce%1999999999+1
    M.pending=true;M.nonce=nonce;M.kind=kind;M.sent=GetTime()
    M.message="pending";Changed()
    SendChatMessage(".whtalent "..kind.." "..nonce..(args and " "..args or ""),"SAY")
end
function M.Query() Request("state") end
-- WHSPEC1A: nil = the server has not reported a specialization (old server); 0 = none chosen.
function M.SetSpec(id)
    if not M.loaded or M.pending or M.spec==nil or M.spec==id then return end
    if InCombatLockdown() then M.message="unsafe";Changed();return end
    Request("spec",M.revision.." "..id)
end
function M.Save()
    if not M.loaded or M.pending or not M.Dirty() then return end
    if InCombatLockdown() then M.message="unsafe";Changed();return end
    if not Gates(M.work) or Cost(M.work,"ae")>M.ae or Cost(M.work,"te")>M.te then M.message="invalid";Changed();return end
    Request("save",M.revision.." 0 "..M.Encode(M.work))
end
function M.Quote()
    if M.loaded and not M.pending and M.SavedCount()>0 then Request("quote",tostring(M.revision)) end
end
function M.ConfirmQuote(q)
    if type(q)~="table" or not M.loaded or M.pending or q.revision~=M.revision or q.token~=M.quoteToken then
        M.message="stale";Changed();return
    end
    M.quoteToken=nil;Request("reset",q.revision.." "..q.token)
end
function M.Handle(msg)
    if type(msg)~="string" or not M.pending or not M.IsHunter() then return false end
    local sg,sv=msg:match("^WHS1|(%d+)|(%d+)$")
    if sv then
        if tonumber(sg)==M.GUID() then M.spec=tonumber(sv) end
        return true
    end
    local n,g,r,layout,hex,l,ae,te,active,loaded,gold,token,status=msg:match("^WHB1|(%d+)|(%d+)|(%d+)|(%x+)|(%x+)|(%d+)|(%d+)|(%d+)|([01])|([01])|(%d+)|(%d+)|([a-z]+)$")
    if not status then return false end
    n,g,r,l,ae,te,gold,token=tonumber(n),tonumber(g),tonumber(r),tonumber(l),tonumber(ae),tonumber(te),tonumber(gold),tonumber(token)
    local build=layout==L.hash and M.Decode(hex)
    if n~=M.nonce or g~=M.GUID() or r<M.revision or r>=2000000000 or not build or l>255 or l<1 or gold~=10 or token>2000000000 then return false end
    local budget=D.budget[tostring(math.min(80,l))]
    if not budget or ae~=budget[1] or te~=budget[2] then return false end
    local oldRev,oldSaved,oldWork,kind=M.revision,M.saved,M.work,M.kind
    M.pending=false;M.nonce=nil;M.kind=nil;M.revision=r;M.saved=build;M.level=l;M.ae=ae;M.te=te
    SetCaps(true)
    M.loaded=loaded=="1";M.active=active=="1";M.gold=gold;M.message=status
    if status=="saved" or status=="reset" or status=="stale" or r~=oldRev or not Same(build,oldSaved) then M.work=Copy(build)
    elseif kind=="state" or status=="database" then M.work=oldWork else M.work=Copy(build) end
    if not M.loaded then M.work=Copy(build) end
    Changed()
    if status=="quote" and token>0 then
        M.quoteToken=token
        if M.onQuote then M.onQuote({revision=r,token=token,gold=gold}) end
    end
    return true
end
local listener=CreateFrame("Frame")
listener:RegisterEvent("CHAT_MSG_SYSTEM");listener:RegisterEvent("PLAYER_LOGIN")
listener:SetScript("OnEvent",function(_,event,msg)
    if event=="PLAYER_LOGIN" then
        M.loaded=false;M.pending=false;M.spec=nil;M.revision=0;M.saved={};M.work={};M.quoteToken=nil;SetCaps(false);M.message="offline";Changed()
    else M.Handle(msg) end
end)
listener:SetScript("OnUpdate",function()
    if M.pending and GetTime()-M.sent>10 then
        M.pending=false;M.loaded=false;M.nonce=nil;M.quoteToken=nil;M.message="timeout";Changed()
    end
end)
ChatFrame_AddMessageEventFilter("CHAT_MSG_SYSTEM",function(_,_,msg) return type(msg)=="string" and (msg:match("^WHB1|")~=nil or msg:match("^WHS1|%d+|%d+$")~=nil) end)
