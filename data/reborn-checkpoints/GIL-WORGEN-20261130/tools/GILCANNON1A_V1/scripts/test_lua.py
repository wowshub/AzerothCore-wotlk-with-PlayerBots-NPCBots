# -*- coding: utf-8 -*-
"""Run the batch 4 script in Lua 5.2 against stand-in objects."""
import io, sys
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
L = LuaRuntime()
L.execute('''
NOW = 500
os.time = function() return NOW end
GOSSIP, CREATURE, OBJECT = {}, {}, {}
function RegisterCreatureGossipEvent(e, ev, fn) GOSSIP[e] = {ev, fn} end
function RegisterCreatureEvent(e, ev, fn) CREATURE[e] = {ev, fn} end
function RegisterGameObjectEvent(e, ev, fn) OBJECT[e] = {ev, fn} end
function Player()
  local p = {status = {}, said = {}, credit = {}, closed = 0, timers = {}, moved = nil, killed = {}}
  function p:GetQuestStatus(q) return self.status[q] or 0 end
  function p:KilledMonsterCredit(e) self.credit[#self.credit + 1] = e end
  function p:SendAreaTriggerMessage(t) self.said[#self.said + 1] = t end
  function p:GossipComplete() self.closed = self.closed + 1 end
  function p:RegisterEvent(fn, ms, n) assert(ms == 3000 and n == 1) self.timers[#self.timers + 1] = fn end
  function p:Teleport(map, x, y, z, o) self.moved = {map, x, y, z, o} end
  function p:Kill(t, loss) assert(loss == false) t.alive = false self.killed[#self.killed + 1] = t.d end
  return p
end
function Worgen(d, alive) local w = {d = d, alive = alive ~= false} function w:IsAlive() return self.alive end return w end
function Cannon(id, list)
  local c = {id = id, list = list}
  function c:GetGUIDLow() return self.id end
  function c:GetCreaturesInRange(r, e) assert(r == 45 and e == 35229) local t = {} for i, v in ipairs(self.list) do t[i] = v end return t end
  function c:GetDistance(w) return w.d end
  return c
end
function Quest(i) return {GetId = function() return i end} end
''')
L.execute(open(r'D:\_zsdc\gil\cannon\sql\RebornGilneasDusk.lua', encoding='utf-8').read())
g = L.globals()
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


check('two hooks, no object hook left', g.GOSSIP[35753][1] == 1 and g.CREATURE[35566][1] == 31 and g.OBJECT[9196400] is None)
hello, accept = g.GOSSIP[35753][2], g.CREATURE[35566][2]
p = g.Player()
r = hello(1, p, None)
check('Krennan without the quest: window closed, nothing else, handler returns nothing', p.closed == 1 and len(p.credit) == 0 and r is None)
p.status[14293] = 3
hello(1, p, None)
check('Krennan with the quest: rescue credit', list(p.credit.values()) == [35753] and len(p.said) == 1)
p.status[14293] = 1
hello(1, p, None)
check('already complete: no second credit', len(p.credit) == 1)
a = g.Player()
accept(31, a, None, g.Quest(14222))
check('another quest of the same giver: nothing', len(a.timers) == 0 and len(a.said) == 0)
accept(31, a, None, g.Quest(14375))
check('bitten: message and one timer', len(a.timers) == 1 and len(a.said) == 1 and a.moved is None)
a.timers[1](1, 3000, 1, a)
m = list(a.moved.values())
check('wakes beside the king in Duskhaven', m[0] == 12654 and abs(m[1] + 1823) < 1 and abs(m[2] - 2291.8) < 1 and abs(m[3] - 42.4) < 0.5)
print('Lua 5.2 checks passed:', len(passed))
