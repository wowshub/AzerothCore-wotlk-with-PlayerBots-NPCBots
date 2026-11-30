# -*- coding: utf-8 -*-
"""Run RebornGilneas.lua in a stubbed state: scene switching, bot companions, GM, leaving the map, the door."""
import io, sys
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute('''
players={} timer=nil doorHook=nil startup=nil
function CreateLuaEvent(f,ms,n) assert(ms==1000 and n==0); timer=f end
function GetPlayersInWorld() return players end
function GetPlayerByGUID(g) for _,p in ipairs(players) do if p.id==g then return p end end end
function RegisterGameObjectEvent(e,ev,f) assert(e==195327 and ev==14); assert(not doorHook,"registered twice"); doorHook=f end
function RegisterServerEvent(ev,f) assert(ev==14); startup=f end
function mk(id,o)
    local p={id=id,map=o.map or 12654,gm=o.gm,status=o.status or {},done=o.done or {},phase=1,set=0,group=o.group}
    function p:GetGUIDLow() return self.id end
    function p:GetMapId() return self.map end
    function p:IsGM() return self.gm==true end
    function p:GetQuestStatus(q) return self.status[q] or 0 end
    function p:GetQuestRewardStatus(q) return self.done[q]==true end
    function p:GetPhaseMask() return self.phase end
    function p:SetPhaseMask(m,u) self.phase=m; self.set=self.set+1 end
    function p:GetGroup() return self.group end
    function p:GetLocation() return 10,20,30,0 end
    function p:SpawnCreature(e,x,y,z,o,t,ms) assert(e==34851 and t==3 and ms==8000); self.spawned={x=x,y=y,z=z}
        local c={}; function c:SendUnitSay(s) self.said=s end; function c:MoveTo(i,x,y,z) self.moved=true end; self.citizen=c; return c end
    return p
end
''')
lua.execute(open(r'D:\_zsdc\gil\b1\RebornGilneas.lua', encoding='utf-8').read())
lua.execute('''
assert(timer and doorHook and startup)
startup()                                   -- must not register a second time
local fresh=mk(1,{})
local started=mk(2,{status={[14091]=1,[14078]=0},done={[14078]=true}})
local veteran=mk(3,{done={[14091]=true,[14078]=true}})
local gm=mk(4,{gm=true})
local away=mk(5,{map=0})
local group={GetLeaderGUID=function() return 3 end}
local bot=mk(6,{group=group})
local friend=mk(7,{group=group,status={[14078]=1}})
players={fresh,started,veteran,gm,away,bot,friend}
timer()
assert(fresh.phase==3, "new character sees the opening")
assert(started.phase==5 and veteran.phase==5, "after 14091 the attack")
assert(gm.phase==1 and gm.set==0 and away.phase==1 and away.set==0)
assert(bot.phase==5, "bot without quest history follows the leader")
assert(friend.phase==3, "a real player with own progress keeps it")
local n=fresh.set; timer(); assert(fresh.set==n, "no repeated updates")
fresh.status[14091]=1; timer(); assert(fresh.phase==5)
veteran.map=0; timer(); assert(veteran.phase==1, "leaving the map restores the normal phase")
-- door
local door={GetLocation=function() return 14,20,30 end}
local p=mk(8,{status={[14098]=3}})
local r=doorHook(14,door,p); assert(r==nil, "must not block the object's own quest credit")
assert(p.spawned and p.citizen.said and p.citizen.moved)
local q=mk(9,{}); doorHook(14,door,q); assert(not q.spawned, "only while the quest is running")
print("ALL SCENE AND DOOR CHECKS PASSED")
''')
