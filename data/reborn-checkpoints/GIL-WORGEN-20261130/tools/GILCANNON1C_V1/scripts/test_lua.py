# -*- coding: utf-8 -*-
"""Run the impact script in Lua 5.2 against stand-in objects."""
import io, sys
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
L = LuaRuntime()
L.execute('''
HOOK, PLAYERS = {}, {}
function RegisterSpellEvent(id, ev, fn) HOOK[#HOOK + 1] = {id, ev, fn} end
function GetPlayerByGUID(g) return PLAYERS[g] end
function Player(left)
  local p = {status = 3, left = left, killed = {}, credit = 0, said = {}}
  function p:GetQuestStatus(q) assert(q == 14218) return self.status end
  function p:Kill(t, loss) assert(loss == false) t.alive = false self.killed[#self.killed + 1] = t.n end
  function p:KilledMonsterCredit(e) assert(e == 35229) self.credit = self.credit + 1 if self.credit >= self.left then self.status = 1 end end
  function p:SendAreaTriggerMessage(t) self.said[#self.said + 1] = t end
  return p
end
function Worgen(n, x, y, z, alive)
  local w = {n = n, x = x, y = y, z = z, alive = alive ~= false}
  function w:IsAlive() return self.alive end
  function w:GetX() return self.x end
  function w:GetY() return self.y end
  function w:GetZ() return self.z end
  return w
end
function Cannon(entry, owner, list)
  local c = {entry = entry, owner = owner, list = list, timers = {}}
  function c:GetEntry() return self.entry end
  function c:GetCharmerGUID() return self.owner end
  function c:GetX() return 0 end
  function c:GetY() return 0 end
  function c:RegisterEvent(fn, ms, n) assert(n == 1) self.timers[#self.timers + 1] = {fn, ms} end
  function c:GetCreaturesInRange(r, e) assert(r == 200 and (e == 35229 or e == 35627)) local t = {} for i, v in ipairs(self.list) do if (v.entry or 35229) == e then t[#t + 1] = v end end return t end
  return c
end
function Spell(x, y, z) return {GetTargetDest = function() if x == nil then return end return x, y, z end} end
''')
L.execute(open(r'D:\_zsdc\gil\cannon3\sql\RebornGilneasCannon.lua', encoding='utf-8').read())
g = L.globals()
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


check('one hook on the cannon shot, on cast', len(g.HOOK) == 1 and g.HOOK[1][1] == 52435 and g.HOOK[1][2] == 2)
fire = g.HOOK[1][3]
worgen = L.table(g.Worgen(1, 40, 0, 22), g.Worgen(2, 53, 0, 22), g.Worgen(3, 56, 0, 22), g.Worgen(4, 40, 13, 22), g.Worgen(5, 40, 0, 40), g.Worgen(6, 41, 1, 22, False))
p = g.Player(25)
g.PLAYERS['a'] = p
other = g.Cannon(28833, 'a', worgen)
fire(2, other, g.Spell(40, 0, 22), False)
check('the death knight cannon is left alone', len(other.timers) == 0)
c = g.Cannon(9196400, 'a', worgen)
fire(2, c, g.Spell(None, None, None), False)
check('no impact point: nothing', len(c.timers) == 0)
fire(2, c, g.Spell(40, 0, 22), False)
check('judged after the flight time (40 yd at 35 yd/s + 0.6 s)', len(c.timers) == 1 and c.timers[1][2] == int(40 / 35 * 1000) + 600 and p.credit == 0)
c.timers[1][1](1, 0, 1, c)
check('living worgen within 14 yd and level are counted, each once', sorted(p.killed.values()) == [1, 2, 4] and p.credit == 3 and len(p.said) == 1)
c.timers[1][1](1, 0, 1, c)
check('already dead ones are not counted again', p.credit == 3 and len(p.said) == 1)
q = g.Player(2)
g.PLAYERS['b'] = q
c2 = g.Cannon(9196400, 'b', L.table(g.Worgen(1, 10, 0, 22), g.Worgen(2, 11, 0, 22), g.Worgen(3, 12, 0, 22)))
fire(2, c2, g.Spell(10, 0, 22), False)
c2.timers[1][1](1, 0, 1, c2)
check('stops when the quest is complete', q.credit == 2 and len(q.killed) == 2)
r = g.Player(25)
r.status = 0
g.PLAYERS['c'] = r
c3 = g.Cannon(9196400, 'c', L.table(g.Worgen(1, 10, 0, 22)))
fire(2, c3, g.Spell(10, 0, 22), False)
c3.timers[1][1](1, 0, 1, c3)
check('without the quest: nothing', r.credit == 0 and len(r.killed) == 0)
c4 = g.Cannon(9196400, 'gone', L.table(g.Worgen(1, 10, 0, 22)))
fire(2, c4, g.Spell(10, 0, 22), False)
c4.timers[1][1](1, 0, 1, c4)
check('player left: no error', True)
c5 = g.Cannon(9196400, None, L.table())
fire(2, c5, g.Spell(10, 0, 22), False)
check('nobody on the gun: no timer', len(c5.timers) == 0)
f = g.Player(25)
g.PLAYERS['f'] = f
near_ = g.Worgen(7, 12, 0, 22)
near_.entry = 35627
c6 = g.Cannon(9196400, 'f', L.table(g.Worgen(8, 10, 0, 22), near_))
fire(2, c6, g.Spell(10, 0, 22), False)
c6.timers[1][1](1, 0, 1, c6)
check('a Frenzied Stalker near the impact counts as well', sorted(f.killed.values()) == [7, 8] and f.credit == 2)
print('Lua 5.2 checks passed:', len(passed))
