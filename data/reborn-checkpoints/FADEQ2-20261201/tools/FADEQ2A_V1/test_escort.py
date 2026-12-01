# -*- coding: utf-8 -*-
"""Play the island escort in Lua 5.1 against stand-ins."""
import io, sys, pickle
from lupa.lua51 import LuaRuntime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
old = open(r'D:\_zsdc\forever\q3\test_lua.py', encoding='utf-8').read()
stubs = old.split("lua.execute(r'''", 1)[1].split("''')", 1)[0]
ext = open(r'D:\_zsdc\forever\q3\v3\test_v3.py', encoding='utf-8').read()
ext = ext[ext.index('function extend(u)'):ext.index('for _, u in ipairs(plain) do extend(u) end')]
D = pickle.load(open(r'D:\_zsdc\fading\q2\built.pkl', 'rb'))
start = D['walk'][0]
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(stubs)
lua.execute(ext)
lua.execute(r'''
extend(player)
worker = extend(npc[253284]); worker.entry = 9270022; npc[9270022] = worker
function quest(id) return {GetId = function() return id end} end
''')
lua.execute(open(r'D:\_zsdc\fading\q2\out\lua\RebornFadingIsle.lua', encoding='utf-8').read())
lua.execute(r'''
local X, Y, Z = %f, %f, %f
local function alive() local n = {} for _, c in ipairs(world) do if c.entry == 9270111 and not c.dead and not c.gone then n[#n + 1] = c end end return n end
worker.x, worker.y, worker.z = X, Y, Z; player.x, player.y, player.z, player.map = X, Y, Z, 907
gossip[9270022][1](1, player, worker); assert(#player.menu == 0, "no option without the quest")
player.status[927017] = 3
cev[9270022][31](31, player, worker, quest(927017))
assert(worker.faction == 250 and worker.flags == 0 and worker.maxhp == 700, "armed at accept")
local seen, most = 0, 0
for i = 1, 150 do
  player.x, player.y, player.z = worker.x, worker.y, worker.z
  advance(1000)
  local f = alive()
  if #f > most then most = #f end
  if f[1] then
    assert(f[1].target == worker and f[1].threat[worker.id] >= 200 and f[1].maxhp == 120, "foe on the worker, weakened")
    f[1].rounds = (f[1].rounds or 0) + 1
    if f[1].rounds >= 7 then f[1].dead = true; seen = seen + 1; worker.target = nil end
  end
  if player.count[9270121] then break end
end
assert(seen == 2 and most == 1, "ambushes " .. seen .. " at once " .. most)
assert(player.count[9270121] == 1, "credit")
assert(worker.faction == 35 and worker.flags == 768 and not worker.gone, "disarmed, still standing")
advance(65000); assert(worker.gone and worker.back, "returns to the cage")
-- walking away fails it; the cage option restarts it; falling ends it
player.count[9270121] = nil; worker.gone = false; worker.x, worker.y, worker.z = X, Y, Z; player.x = X
assert(choose(9270022)); player.x = X + 200; advance(3000); assert(worker.gone, "abandoned")
worker.gone = false; player.x = X; assert(choose(9270022), "retry")
cev[9270022][4](4, worker); assert(worker.gone, "death ends it")
print("ALL ESCORT SCENES PASSED, fire casts", #casts)
''' % tuple(start))
