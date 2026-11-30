# -*- coding: utf-8 -*-
"""Run the batch 7 script in Lua 5.2 against stand-in objects."""
import sys
from lupa.lua52 import LuaRuntime

sys.stdout.reconfigure(encoding='utf-8')
L = LuaRuntime()
L.execute('''
GOSSIP = {}
function RegisterCreatureGossipEvent(e, ev, fn) GOSSIP[e] = GOSSIP[e] or {} GOSSIP[e][ev] = fn end
function Player()
  local p = {status = 0, done = false, said = {}, closed = 0, menu = {}}
  function p:GetQuestStatus(q) assert(q == 24677) return self.status end
  function p:GetQuestRewardStatus(q) assert(q == 24677) return self.done end
  function p:SendAreaTriggerMessage(t) self.said[#self.said + 1] = t end
  function p:GossipComplete() self.closed = self.closed + 1 end
  function p:GossipClearMenu() self.menu = {} end
  function p:GossipMenuAddItem(icon, text, sender, intid) self.menu[#self.menu + 1] = {text, intid} end
  function p:GossipSendMenu(text, obj) self.sent = obj end
  function p:Teleport(map, x, y, z, o) self.moved = {map, x, y, z, o} end
  return p
end
''')
L.execute(open(r'D:\_zsdc\gil\b7\sql\RebornGilneasTaldoren.lua', encoding='utf-8').read())
g = L.globals()
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


L.execute('''
h = {}
p = Player()
GOSSIP[38764][1](1, p, h)
A = {#p.menu, p.closed, #p.said}
GOSSIP[38764][2](2, p, h, 0, 1)
B = p.moved
p.status = 1
GOSSIP[38764][1](1, p, h)
C = {#p.menu, p.sent == h}
GOSSIP[38764][2](2, p, h, 0, 9)
D = p.moved
GOSSIP[38764][2](2, p, h, 0, 1)
E = p.moved
q = Player()
q.done = true
GOSSIP[38764][1](1, q, h)
F = #q.menu
''')
check('no horse before the quest, with a message', g.A[1] == 0 and g.A[2] == 1 and g.A[3] == 1)
check('forged choice without the quest ignored', g.B is None)
check('ride offered once the quest is taken', g.C[1] == 1 and g.C[2] is True)
check('unknown choice ignored', g.D is None)
check('ride lands at the outpost', g.E[1] == 12654 and abs(g.E[2] + 1362.11) < 0.1 and abs(g.E[4] - 35.8) < 0.1)
check('ride stays available after the quest', g.F == 1)
print('Lua 5.2 checks passed:', len(passed))
