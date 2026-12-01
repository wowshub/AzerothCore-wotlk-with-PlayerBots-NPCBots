# -*- coding: utf-8 -*-
"""Feed the banner addon combat log events in a stubbed Lua 5.1 client."""
import io, sys, re
from lupa.lua51 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute('''
frames={} chat={} sounds=0 files={} now=1000
local function widget()
    local w={shown=true,scripts={},events={}}
    setmetatable(w,{__index=function(_,k) return function() end end})
    function w:SetScript(n,f) self.scripts[n]=f end
    function w:RegisterEvent(e) self.events[e]=true end
    function w:CreateTexture() local t=widget(); function t:SetTexture(p) self.path=p end; return t end
    function w:CreateFontString() local t=widget(); function t:SetText(s) self.text=s end; return t end
    function w:Show() self.shown=true end
    function w:Hide() self.shown=false end
    function w:SetAlpha(a) assert(a>=0 and a<=1,"alpha "..a); self.alpha=a end
    return w
end
function CreateFrame(kind,name) local f=widget(); f.name_=name; frames[#frames+1]=f; if name then _G[name]=f end return f end
UIParent={} STANDARD_TEXT_FONT="x" SlashCmdList={}
DEFAULT_CHAT_FRAME={AddMessage=function(_,m) chat[#chat+1]=m end}
function PlaySound() sounds=sounds+1 end
function PlaySoundFile(p) files[#files+1]=p end
function time() return now end
''')
lua.execute(open(r'D:\_zsdc\tw\banner\RebornBossBanner\RebornBossBanner.lua', encoding='utf-8').read())
lua.execute('''
ev=frames[1]
assert(ev.events.COMBAT_LOG_EVENT_UNFILTERED)
function log(kind,guid) ev.scripts.OnEvent(ev,"COMBAT_LOG_EVENT_UNFILTERED",1,kind,"0x0","a",0,guid,"b",0) end
function guid(entry,n,kind) return string.format("0x%s%06X%06X",kind or "F130",entry,n) end
function run(f) for i=1,400 do f.scripts.OnUpdate(f,0.05); if not f.shown then return i*0.05 end end error("did not hide") end
assert(#guid(9280110,1)==18, guid(9280110,1))
log("UNIT_DIED",guid(9280100,1)); log("SPELL_DAMAGE",guid(9280110,1)); log("UNIT_DIED","0x0000000000000012"); log("UNIT_DIED",guid(9280110,1,"F140"))
assert(#frames==1,"nothing should show for trash, damage, players or pets")
-- every boss of the grove, the final one last
for _,e in ipairs({9280128,9280129,9280105,9280106,9280107,9280109,9280108,9280111}) do
    log("UNIT_DIED",guid(e,7))
    local b=RebornBossBannerFrame
    assert(b.shown); print(b.title.text.." | "..b.name.text); assert(not RebornDungeonDoneFrame)
end
log("UNIT_DIED",guid(9280110,7))
local d=RebornDungeonDoneFrame
assert(d and d.shown); print(RebornBossBannerFrame.title.text.." | "..RebornBossBannerFrame.name.text)
print(d.title.text.." | "..d.name.text.." | "..d.detail.text.." | "..d.icon.path)
assert(d.detail.text:find("9 / 9"))
d.scripts.OnUpdate(d,0.5); assert(d.alpha==0 and #files==0, "completion waits before appearing")
d.scripts.OnUpdate(d,1.0); assert(#files==1 and #chat==1)
d.scripts.OnUpdate(d,0.1); assert(#files==1 and #chat==1, "sound and chat once")
print("done banner hides after", run(d)); run(RebornBossBannerFrame)
local before=sounds; log("UNIT_DIED",guid(9280110,7)); assert(sounds==before and not d.shown,"same corpse twice")
-- a second run: only the final boss seen -> 1 / 9
log("UNIT_DIED",guid(9280110,8)); assert(d.shown and d.detail.text:find("1 / 9"), d.detail.text)
-- leaving and re-entering keeps the progress of a run
log("UNIT_DIED",guid(9280128,9)); ev.scripts.OnEvent(ev,"PLAYER_ENTERING_WORLD"); log("UNIT_DIED",guid(9280129,9)); log("UNIT_DIED",guid(9280110,9))
assert(d.detail.text:find("3 / 9"), d.detail.text)
-- the same boss again means a new run; an old run expires
log("UNIT_DIED",guid(9280128,10)); log("UNIT_DIED",guid(9280129,10)); log("UNIT_DIED",guid(9280128,11)); log("UNIT_DIED",guid(9280110,11))
assert(d.detail.text:find("2 / 9"), d.detail.text)
log("UNIT_DIED",guid(9280129,12)); now=now+5*3600; log("UNIT_DIED",guid(9280110,12)); assert(d.detail.text:find("1 / 9"), d.detail.text)
-- Blinding Vale still works
for _,e in ipairs({243028,244887,245912,247676}) do log("UNIT_DIED",guid(e,3)) end
print(d.name.text.." | "..d.detail.text.." | "..d.icon.path); assert(d.detail.text:find("4 / 4"))
run(d); SlashCmdList.REBORNBOSSBANNER(""); assert(d.shown and d.name.text~="" ); print("/rbb ->", d.name.text); SlashCmdList.REBORNBOSSBANNER("1"); print("/rbb 1 ->", d.name.text)
for _,m in ipairs(chat) do assert(not m:find("失败"), m) end
print("ALL BANNER CHECKS PASSED, frames", #frames)
''')
