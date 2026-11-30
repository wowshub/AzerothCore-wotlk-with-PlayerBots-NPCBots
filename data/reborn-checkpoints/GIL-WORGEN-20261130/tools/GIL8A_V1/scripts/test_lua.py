# -*- coding: utf-8 -*-
"""Run the finale script in Lua 5.2 against stand-in objects."""
import sys, pickle
from lupa.lua52 import LuaRuntime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'D:\_zsdc\gil\b8')
PK = pickle.load(open(r'D:/_zsdc/gil/b8/sql.pkl', 'rb'))
sys.path.insert(0, r'D:\_zsdc\gil\b8')
exec(open(r'D:\_zsdc\gil\b8\floor.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
sq = PK['square']
land = walk(sq[0] + 9, sq[1] - 9)
assert any(abs(h - sq[2]) < 3 and c == 'M' for h, c in land), ('no floor at the square landing', land)
L = LuaRuntime(unpack_returned_tuples=True)
L.execute('''
GOSSIP, TIMERS, WORLD = {}, {}, {}
function RegisterCreatureGossipEvent(e, ev, fn) GOSSIP[e] = GOSSIP[e] or {} GOSSIP[e][ev] = fn end
function CreateLuaEvent(fn, ms, n) TIMERS[#TIMERS + 1] = fn end
function GetPlayersInWorld() return WORLD end
function Vehicle() local v = {gone = nil} function v:DespawnOrUnsummon(ms) self.gone = ms end return v end
function Player(id)
  local p = {id = id, status = {}, rewarded = {}, said = {}, credit = {}, menu = {}, x = 0, y = 0, z = 0, map = 12654, kills = 0, veh = false, aura = false, near = {}, yells = {}, events = {}, summoned = {}, quests = 0}
  function p:GetQuestStatus(q) return self.status[q] or 0 end
  function p:GetQuestRewardStatus(q) return self.rewarded[q] or false end
  function p:GetReqKillOrCastCurrentCount(q, e) assert(q == 24904 and e == 38331) return self.kills end
  function p:GetMapId() return self.map end
  function p:IsGM() return false end
  function p:IsAlive() return true end
  function p:GetGUIDLow() return self.id end
  function p:GetX() return self.x end
  function p:GetY() return self.y end
  function p:GetZ() return self.z end
  function p:IsOnVehicle() return self.veh end
  function p:HasAura(s) return self.aura end
  function p:AddAura(s, who) assert(s == 130 and who == self) self.aura = true end
  function p:GetNearestCreature(r, e) return self.near[e] end
  function p:SendAreaTriggerMessage(t) self.said[#self.said + 1] = t end
  function p:SendBroadcastMessage(t) end
  function p:Teleport(map, x, y, z, o) self.moved = {map, x, y, z, o} self.x, self.y, self.z = x, y, z self.veh = false end
  function p:KilledMonsterCredit(e) self.credit[#self.credit + 1] = e end
  function p:SpawnCreature(e, x, y, z, o, kind, ms)
    assert(kind == 3 and ms >= 30000)
    local who = self
    local c = {entry = e, guid = 100 + #self.summoned}
    function c:GetGUID() return self.guid end
    function c:SendUnitYell(t, lang) who.yells[#who.yells + 1] = {self.entry, t} end
    self.summoned[#self.summoned + 1] = c
    return c
  end
  function p:GetMap() local who = self return {GetWorldObject = function(_, g) for _, c in ipairs(who.summoned) do if c.guid == g then return c end end end} end
  function p:RegisterEvent(fn, ms, n) self.events[#self.events + 1] = {fn, ms, n} end
  function p:Run() local list = self.events self.events = {} for _, e in ipairs(list) do for i = 1, e[3] do e[1](1, e[2], e[3] - i + 1, self) end end end
  function p:GossipClearMenu() self.menu = {} end
  function p:GossipMenuAddItem(icon, text, sender, intid) self.menu[#self.menu + 1] = intid end
  function p:GossipSendMenu(text, obj) self.sent = obj end
  function p:GossipComplete() self.closed = true end
  function p:GossipAddQuests(obj) self.quests = self.quests + 1 end
  return p
end
function Tick() for _, f in ipairs(TIMERS) do f() end end
function Npc(map) local n = {} function n:GetMapId() return map end function n:IsQuestGiver() return true end return n end
''')
L.execute(open(r'D:\_zsdc\gil\b8\sql\RebornGilneasFinale.lua', encoding='utf-8').read())
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


g = L.globals()
g.SQ = L.table(*PK['square'][:3])
g.OV = L.table(*PK['over'][:3])
L.execute('''
p = Player(1) WORLD = {p}
p.status[24904] = 3
p.x, p.y, p.z = SQ[1] + 5, SQ[2], SQ[3]
Tick()
A = #p.events
p.kills = 1
Tick()
B = #p.events
Tick()
C = #p.events
p:Run()
D = {#p.credit, p.credit[1], #p.yells, #p.said}
p.status[24904] = 1
Tick()
E = #p.events
h = Player(2) WORLD = {h}
h.status[24902] = 3
h.x, h.y, h.z = OV[1] + 40, OV[2], OV[3]
Tick()
F = #h.events
h.x = OV[1] + 4
Tick()
h:Run()
G = {#h.credit, h.credit[1], #h.yells, #h.summoned}
k = Player(3) WORLD = {k}
GOSSIP[38553][1](1, k, Npc(12654))
H = #k.menu
k.status[24904] = 3
GOSSIP[38553][1](1, k, Npc(12654))
I = #k.menu
GOSSIP[38553][2](2, k, nil, 0, 2)
J = k.moved
GOSSIP[38553][2](2, k, nil, 0, 1)
K = k.moved ~= nil
k.kills = 1
GOSSIP[38553][2](2, k, nil, 0, 2)
M = k.moved
r = Player(4) WORLD = {r}
r.status[24920] = 3
bat = Vehicle()
r.near[9196501] = bat
r.veh = true
Tick() Tick()
N = {r.aura, r.moved == nil}
r.status[24920] = 1
for i = 1, 4 do Tick() end
O = {r.moved == nil, #r.said}
Tick()
P = {r.moved and r.moved[1], bat.gone}
Tick()
s = Player(5) WORLD = {s}
s.status[24681] = 3
tank = Vehicle() s.near[9196502] = tank s.veh = true
Tick()
s.status[24681] = 1
for i = 1, 8 do Tick() end
Q = {s.moved == nil, s.aura}
s.veh = false
Tick()
R = tank.gone
n = Player(6) WORLD = {n}
GOSSIP[36616][1](1, n, Npc(12654))
S1 = {#n.menu, n.quests}
GOSSIP[36616][2](2, n, nil, 0, 1)
T = n.moved
n.status[14434] = 1
GOSSIP[36616][1](1, n, Npc(12654))
U = #n.menu
GOSSIP[36616][1](1, n, Npc(1))
V = {#n.menu, n.quests}
GOSSIP[36616][2](2, n, nil, 0, 1)
W = n.moved
''')
check('no scene before the boss dies', g.A == 0)
check('battle scene starts once', g.B == 1 and g.C == 1)
check('battle gives its credit after the lines', list(g.D.values())[:2] == [1, 38854] and g.D[3] >= 3 and g.D[4] >= 2)
check('no second battle scene', g.E == 0)
check('hunt needs the overlook', g.F == 0)
check('hunt gives its credit and two actors speak', list(g.G.values()) == [1, 38469, 4, 2])
check('Krennan offers nothing without the quest', g.H == 0 and g.I == 1)
check('the square is refused before the boss dies', g.J is None and g.K)
check('the square after the boss', g.M[1] == 12654 and abs(g.M[2] - (PK['square'][0] + 9)) < .1)
check('slow fall on the bat, no return yet', g.N[1] and g.N[2])
check('bat returns after five seconds', g.O[1] and g.O[2] == 1 and g.P[1] == 12654 and g.P[2] == 1000)
check('thrower does not teleport or float', g.Q[1] and not g.Q[2])
check('left thrower goes back to its post', g.R == 5000)
check('no sailing without the quest', g.S1[1] == 0 and g.S1[2] == 1 and g.T is None)
check('sailing offered in Gilneas only', g.U == 1 and g.V[1] == 0 and g.V[2] == 3)
check('sail to the dock', g.W[1] == 1 and abs(g.W[2] - 8704.53) < .1)
print('%d checks passed' % len(passed))
