# -*- coding: utf-8 -*-
"""Run RebornGilneasClass.lua in a stubbed state."""
import io, sys, pickle
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute('''
players={} timer=nil
function CreateLuaEvent(f,ms,n) assert(ms==1000 and n==0 and not timer); timer=f end
function GetPlayersInWorld() return players end
function mk(map,status,known)
    local p={map=map,status=status or {},known=known or {},learned={}}
    function p:GetMapId() return self.map end
    function p:GetQuestStatus(q) return self.status[q] or 0 end
    function p:HasSpell(s) return self.known[s]==true end
    function p:LearnSpell(s) self.known[s]=true; self.learned[#self.learned+1]=s end
    return p
end
''')
lua.execute(open(r'D:\_zsdc\gil\b2\RebornGilneasClass.lua', encoding='utf-8').read())
spec = pickle.load(open(r'D:\_zsdc\gil\b2\sql.pkl', 'rb'))['spec']
lessons = {q: s['obj'][1][0] for q, s in spec.items() if s['obj']}
assert len(lessons) == 7
for q, spell in lessons.items():
    lua.execute('''
players={mk(12654,{[%d]=3}), mk(12654,{[%d]=1}), mk(0,{[%d]=3}), mk(12654,{[%d]=3},{[%d]=true}), mk(12654,{})}
timer() timer()
assert(#players[1].learned==1 and players[1].learned[1]==%d, "lesson %d teaches its skill once")
for i=2,5 do assert(#players[i].learned==0, "player "..i.." must learn nothing") end
''' % (q, q, q, q, spell, spell, q))
print('lessons taught as the SQL expects:', lessons)
print('ALL CLASS LESSON CHECKS PASSED')
