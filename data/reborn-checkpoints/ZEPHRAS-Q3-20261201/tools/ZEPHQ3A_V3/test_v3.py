# -*- coding: utf-8 -*-
"""Play the V2 scenes in Lua 5.1 against stand-ins: companions join, ambushes come one at a time, quests still finish."""
import io, sys
from lupa.lua51 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
old = open(r'D:\_zsdc\forever\q3\test_lua.py', encoding='utf-8').read()
stubs = old.split("lua.execute(r'''", 1)[1].split("''')", 1)[0]
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(stubs)
lua.execute(r'''
-- extra unit methods the new script uses; health is tracked so the numbers can be checked
local plain = {}
for _, e in ipairs({252475, 251968, 252383, 252476, 253284, 253590, 256635, 264712, 9251025, 259084}) do plain[#plain + 1] = npc[e] end
function extend(u)
  u.flags, u.faction, u.hp, u.maxhp, u.threat = u.flags or 768, u.faction or 35, u.hp or 200, u.maxhp or 200, u.threat or {}
  function u:SetUnitFlags(f) self.flags = f end
  function u:SetHomePosition(x, y, z, o) assert(x and y and z and o, 'home'); self.home = {x, y, z} end
  function u:SetFaction(f) self.faction = f end
  function u:GetMaxHealth() return self.maxhp end
  function u:GetHealth() return self.hp end
  function u:SetMaxHealth(v) self.maxhp = v end
  function u:SetHealth(v) self.hp = v end
  function u:AddThreat(v, n) self.threat[v.id] = (self.threat[v.id] or 0) + n end
  function u:GetVictim() if self.target and self.target.dead then self.target = nil end return self.target end
  local spawn = u.SpawnCreature
  function u:SpawnCreature(...) return extend(spawn(self, ...)) end
  return u
end
for _, u in ipairs(plain) do extend(u) end
extend(player)
''')
lua.execute(open(r'D:\_zsdc\forever\q3\v3\ZephrasBatch3.lua', encoding='utf-8').read())
lua.execute(r'''
local function alive(entry) local n = {} for _, c in ipairs(world) do if c.entry == entry and not c.dead and not c.gone then n[#n + 1] = c end end return n end
-- escort: Fillion fights, one beast at a time
player.status[92849] = 3
local f = npc[253284]
player.x, player.y, player.z = 2383, 1334, 669
f.x, f.y, f.z = 2383, 1334, 669
assert(choose(253284)); assert(f.faction == 250 and f.flags == 0 and f.maxhp == 1500, "armed")
local seen, most = 0, 0
for i = 1, 90 do
  player.x, player.y, player.z = f.x, f.y, f.z
  advance(1000)
  local foes = alive(256092)
  if #foes > most then most = #foes end
  if foes[1] then
    local c = foes[1]
    assert(c.target == f and c.threat[f.id] >= 200, "the beast goes for the scholar")
    assert(c.maxhp == 120, "weakened " .. c.maxhp)
    c.rounds = (c.rounds or 0) + 1
    if c.rounds >= 7 then c.dead = true; seen = seen + 1; f.target = nil end
  end
  if player.count[9251016] then break end
end
assert(seen == 2 and most == 1, "ambush " .. seen .. " at once " .. most)
assert(player.count[9251016] == 1, "escort done"); assert(math.abs(f.x - 2338) < 0.1 and math.abs(f.z - 666.95) < 0.1 and not f.gone, "ends on the ground and stays")
assert(f.faction == 35 and f.flags == 768, "disarmed")
local fire = 0 for _, s in ipairs(casts) do if s == 143 then fire = fire + 1 end end
assert(fire >= 3, "the scholar casts " .. fire)
-- falling ends the escort
advance(125000); f.gone = false; player.count[9251016] = nil
f.x, f.y, f.z = 2383, 1334, 669; player.x, player.y, player.z = 2383, 1334, 669
assert(choose(253284)); cev[253284][4](4, f); assert(f.gone, "death ends the escort")
f.gone = false; assert(choose(253284), "retry"); player.x = 2600; advance(3000)
-- assassins: one, then the second after the first falls
player.status[92643] = 3
player.x, player.y, player.z = 2796, 1114, 794; player.combat = false
advance(3000); local a = alive(254626); assert(#a == 1, "first only " .. #a); assert(a[1].maxhp == 130)
player.combat = true; advance(3000); assert(#alive(254626) == 1, "no second while fighting")
a[1].dead = true; player.combat = false; advance(2000); a = alive(254626); assert(#a == 1, "second after first")
a[1].dead = true; advance(5000); assert(#alive(254626) == 0, "only two")
player.x = 2778; advance(2000); assert(player.count[9251020] == 1, "traitor")
-- spires: both helpers fight the high priestess
player.status[93835] = 3
casts = {}
assert(choose(253590)); advance(14000)
local helpers = {} for _, c in ipairs(world) do if c.entry == 253812 or c.entry == 253813 then helpers[#helpers + 1] = c end end
assert(#helpers == 2 and helpers[1].faction == 250 and helpers[1].flags == 0 and helpers[1].maxhp == 2000, "helpers armed")
local boss = npc[264712]
boss.x, boss.y, boss.z = player.x, player.y, player.z; boss.combat = true
casts = {}; advance(8000)
local f1, b1 = 0, 0 for _, s in ipairs(casts) do if s == 143 then f1 = f1 + 1 elseif s == 529 then b1 = b1 + 1 end end
assert(f1 >= 2 and b1 >= 2, "helpers cast " .. f1 .. " " .. b1)
assert(boss.threat[helpers[1].id] > 0, "boss looks at the helper")
boss.GetPlayersInRange = function() return {player} end
cev[264712][4](4, boss); assert(player.count[9251018] == 1, "boss credit")
-- the rest as before
player.status[92709] = 3; assert(choose(252475)); advance(20000); assert(player.count[9251015] == 1)
player.status[94946] = 1; assert(choose(9251025)); assert(player.map == 0); assert(choose(259084)); assert(player.map == 12991)
print("ALL V3 SCENES PASSED")
''')
