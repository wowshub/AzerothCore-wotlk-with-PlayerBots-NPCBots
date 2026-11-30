# -*- coding: utf-8 -*-
"""Run the prison rooftop script in Lua 5.2 against stand-in players."""
import io, sys
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
L = LuaRuntime()
L.execute('''
PLAYERS, EVENTS = {}, {}
function GetPlayersInWorld() return PLAYERS end
function CreateLuaEvent(fn, ms, n) EVENTS[#EVENTS + 1] = {fn, ms, n} end
function Player(id)
  local p = {id = id, map = 12654, x = -1680, y = 1442, z = 52.3, alive = true, status = 3, credit = {}, said = {}, spawned = {}, around = 0}
  function p:GetGUIDLow() return self.id end
  function p:GetMapId() return self.map end
  function p:IsAlive() return self.alive end
  function p:GetX() return self.x end
  function p:GetY() return self.y end
  function p:GetZ() return self.z end
  function p:GetQuestStatus(q) assert(q == 14154) return self.status end
  function p:KilledMonsterCredit(e) self.credit[#self.credit + 1] = e end
  function p:SendAreaTriggerMessage(t) self.said[#self.said + 1] = t end
  function p:GetCreaturesInRange(r, e)
    assert(e == 35456)
    local t = {}
    for i = 1, self.around do t[i] = {IsAlive = function() return true end} end
    return t
  end
  function p:SpawnCreature(e, x, y, z, o, kind, ms)
    assert(e == 35456 and kind == 4 and ms == 20000 and z > 48 and o)
    local c = {x = x, y = y, target = nil}
    function c:AttackStart(t) self.target = t end
    self.spawned[#self.spawned + 1] = c
    return c
  end
  return p
end
''')
L.execute(open(r'D:\_zsdc\gil\b3\sql\RebornGilneasPrison.lua', encoding='utf-8').read())
g = L.globals()
assert len(g.EVENTS) == 1 and (g.EVENTS[1][2], g.EVENTS[1][3]) == (1000, 0)
tick = g.EVENTS[1][1]
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


def run(n):
    for _ in range(n):
        tick()


p = g.Player(1)
g.PLAYERS = L.table(p)
run(1)
check('first second: message and a wave of two that attacks', len(p.said) == 1 and len(p.spawned) == 2 and p.spawned[1].target.id == 1)
check('the two runts use different spots', (p.spawned[1].x, p.spawned[1].y) != (p.spawned[2].x, p.spawned[2].y))
run(118)
check('no credit before 120 s', len(p.credit) == 0)
run(1)
check('credit at 120 s', list(p.credit.values()) == [9214154])
check('a wave every 10 s: 12 waves', len(p.spawned) == 24)
run(60)
check('credit only once, waves continue for the kills', len(p.credit) == 1 and len(p.spawned) == 36)
check('progress messages at 30/60/90 plus start and done', len(p.said) == 5)
p.status = 1
run(15)
check('quest complete: waves stop', len(p.spawned) == 36)
a = g.Player(2)
g.PLAYERS = L.table(a)
run(50)
a.z = 20
run(1)
check('left the roof: told once', len(a.said) == 3)
n = len(a.spawned)
run(30)
check('away from the roof: nothing', len(a.spawned) == n and len(a.said) == 3)
a.z = 52.3
run(119)
check('timer restarted', len(a.credit) == 0)
run(1)
check('then credit', len(a.credit) == 1)
a.alive = False
run(1)
a.alive = True
b4 = len(a.said)
run(130)
check('death after credit: no repeated credit or messages', len(a.credit) == 1 and len(a.said) == b4)
a.status = 0
run(1)
a.status = 3
run(120)
check('abandoned and taken again: new credit', len(a.credit) == 2)
c = g.Player(3)
c.around = 6
g.PLAYERS = L.table(c)
run(40)
check('enough runts alive: no new wave', len(c.spawned) == 0)
c.around = 5
c.status = 3
run(10)
check('one place left: one runt per wave', len(c.spawned) == 1)
o = g.Player(4)
o.status = 0
f = g.Player(5)
f.x = -1760
m = g.Player(6)
m.map = 0
g.PLAYERS = L.table(o, f, m)
run(20)
check('no quest, too far, other map: nothing', all(len(q.spawned) == 0 and len(q.said) == 0 for q in (o, f, m)))
print('Lua 5.2 checks passed:', len(passed))
