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
L.execute(open(r'D:\_zsdc\gil\b4\sql\RebornGilneasDusk.lua', encoding='utf-8').read())
g = L.globals()
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


check('three hooks', g.GOSSIP[35753][1] == 1 and g.CREATURE[35566][1] == 31 and g.OBJECT[9196400][1] == 14)
hello, accept, use = g.GOSSIP[35753][2], g.CREATURE[35566][2], g.OBJECT[9196400][2]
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
c = g.Cannon(1, L.table(g.Worgen(30), g.Worgen(5), g.Worgen(12, False), g.Worgen(40), g.Worgen(8), g.Worgen(25), g.Worgen(44), g.Worgen(10)))
s = g.Player()
use(14, c, s)
check('no quest: the cannon does nothing', len(s.killed) == 0 and len(s.said) == 0)
s.status[14218] = 3
r = use(14, c, s)
check('fires at the five nearest living worgen and lets the object work', list(s.killed.values()) == [5, 8, 10, 25, 30] and r is None)
use(14, c, s)
check('reloading', len(s.killed) == 5 and len(s.said) == 2)
g.NOW += 10
use(14, c, s)
check('ten seconds later: the rest', list(s.killed.values())[5:] == [40, 44])
g.NOW += 10
use(14, c, s)
check('nothing in range: told, no reload spent', len(s.killed) == 7 and len(s.said) == 4)
c2 = g.Cannon(2, L.table(g.Worgen(3)))
use(14, c2, s)
check('another cannon has its own reload', len(s.killed) == 8)
print('Lua 5.2 checks passed:', len(passed))
