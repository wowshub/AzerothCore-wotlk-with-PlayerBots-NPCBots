# -*- coding: utf-8 -*-
"""Run the batch 6 script in Lua 5.2 against stand-in objects."""
import sys
from lupa.lua52 import LuaRuntime

sys.stdout.reconfigure(encoding='utf-8')
L = LuaRuntime()
L.execute('''
GOSSIP, WORLD = {}, {}
function RegisterCreatureGossipEvent(e, ev, fn) GOSSIP[e] = GOSSIP[e] or {} GOSSIP[e][ev] = fn end
function GetPlayerByGUID(g) return WORLD[g] end
local function dist(a, b) return math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2) end
function Creature(entry, id, x, y)
  local c = {entry = entry, id = id, x = x or 0, y = y or 0, near = {}}
  function c:GetGUIDLow() return self.id end
  function c:GetDistance(o) return dist(self, o) end
  function c:MoveFollow(t) self.follow = t end
  function c:DespawnOrUnsummon(ms) self.despawn = ms end
  function c:RegisterEvent(fn, ms, n) assert(ms == 1000 and n == 0) self.events = fn end
  function c:RemoveEvents() self.events = nil end
  function c:GetNearestCreature(r, e) for _, o in ipairs(self.near) do if o.entry == e and dist(self, o) <= r then return o end end return nil end
  return c
end
function Player(id)
  local p = {id = id, x = 0, y = 0, map = 12654, status = {}, said = {}, credit = {}, closed = 0, menu = {}}
  function p:GetQuestStatus(q) return self.status[q] or 0 end
  function p:KilledMonsterCredit(e) self.credit[#self.credit + 1] = e end
  function p:SendAreaTriggerMessage(t) self.said[#self.said + 1] = t end
  function p:GossipComplete() self.closed = self.closed + 1 end
  function p:GossipClearMenu() self.menu = {} end
  function p:GossipMenuAddItem(icon, text, sender, intid) self.menu[#self.menu + 1] = {text, intid} end
  function p:GossipSendMenu(text, obj) self.sent = obj end
  function p:Teleport(map, x, y, z, o) self.moved = {map, x, y, z, o} end
  function p:GetGUID() return "guid" .. self.id end
  function p:GetGUIDLow() return self.id end
  function p:GetMapId() return self.map end
  WORLD[p:GetGUID()] = p
  return p
end
''')
L.execute(open(r'D:\_zsdc\gil\b6\sql\RebornGilneasMarsh.lua', encoding='utf-8').read())
g = L.globals()
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


L.execute('''
h = Creature(51589, 1, 0, 0)
lorna = Creature(36457, 2, 300, 0)
h.near = {lorna}
a, b = Player(1), Player(2)
GOSSIP[51589][1](1, a, h)
A1 = h.follow
a.status[14416], b.status[14416] = 3, 3
GOSSIP[51589][1](1, a, h)
A2 = {h.follow == a, h.events ~= nil}
GOSSIP[51589][1](1, b, h)
A3 = h.follow == a
tick = h.events
h.x, a.x = 150, 150
tick(1, 1000, 0, h)
A4 = {#a.credit, h.despawn}
h.x, a.x = 285, 285
tick(1, 1000, 0, h)
A5 = {#a.credit, a.credit[1], h.despawn, h.events}
h2 = Creature(51589, 3, 0, 0)
GOSSIP[51589][1](1, b, h2)
b.x = 400
h2.events(1, 1000, 0, h2)
A6 = {#b.credit, h2.despawn, h2.events}
b.x = 0
GOSSIP[51589][1](1, b, h2)
f = h2.events
for i = 1, 241 do if h2.events then f(1, 1000, 0, h2) end end
A7 = h2.events
GOSSIP[51589][1](1, b, h2)
b.map = 0
h2.events(1, 1000, 0, h2)
A8 = h2.events
GOSSIP[51589][1](1, b, h2)
WORLD["guid2"] = nil
h2.events(1, 1000, 0, h2)
A9 = h2.events
''')
check('horse ignores people without the quest', g.A1 is None)
check('horse follows its rider', g.A2[1] is True and g.A2[2] is True)
check('a led horse cannot be taken over', g.A3 is True)
check('no credit on the way', g.A4[1] == 0 and g.A4[2] is None)
check('credit beside Lorna, once, horse leaves', g.A5[1] == 1 and g.A5[2] == 36560 and g.A5[3] == 3000 and g.A5[4] is None)
check('left behind: released without credit', g.A6[1] == 0 and g.A6[2] == 0 and g.A6[3] is None)
check('time limit releases the horse', g.A7 is None)
check('leaving the map releases the horse', g.A8 is None)
check('logging out releases the horse', g.A9 is None)
L.execute('''
c = Creature(44928, 9)
p = Player(5)
GOSSIP[44928][1](1, p, c)
C1 = {#p.menu, p.closed}
p.status[24438] = 3
GOSSIP[44928][1](1, p, c)
C2 = {#p.menu, p.sent == c}
GOSSIP[44928][2](2, p, c, 0, 5)
C3 = {#p.credit, p.moved}
GOSSIP[44928][2](2, p, c, 0, 1)
C4 = {#p.credit, p.credit[1], p.moved[1], p.moved[2], p.moved[3], p.moved[4]}
''')
check('carriage unused without the quest', g.C1[1] == 0 and g.C1[2] == 1)
check('carriage offers to board', g.C2[1] == 1 and g.C2[2] is True)
check('unknown choice ignored', g.C3[1] == 0 and g.C3[2] is None)
check('boarding gives credit and lands beside the prince', g.C4[1] == 1 and g.C4[2] == 44928 and g.C4[3] == 12654 and abs(g.C4[4] + 2216.06) < 0.1 and abs(g.C4[6] - 12.3) < 0.1)
print('Lua 5.2 checks passed:', len(passed))
