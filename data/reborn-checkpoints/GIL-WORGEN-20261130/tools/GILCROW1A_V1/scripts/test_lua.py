# -*- coding: utf-8 -*-
"""Run the crow script in Lua 5.2 against stand-in creature and player objects."""
import io, sys, math
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
L = LuaRuntime()
L.execute('''
NOW = 1000
os.time = function() return NOW end
REG, LOG, TIMERS, FLOCKLIST, BLOCK = {}, {}, {}, {}, 0
function RegisterCreatureEvent(entry, ev, fn) REG[#REG + 1] = {entry, ev, fn} end
local function note(...) LOG[#LOG + 1] = {...} end
function Crow(id, x, y, z, alive)
  local c = {id = id, x = x, y = y, z = z, alive = alive ~= false, los = 0}
  function c:GetGUIDLow() return self.id end
  function c:GetX() return self.x end
  function c:GetY() return self.y end
  function c:GetZ() return self.z end
  function c:IsAlive() return self.alive end
  function c:GetMapId() return self.map or 12654 end
  function c:IsWithinLoS(tx, ty, tz) self.los = self.los + 1 return self.los > BLOCK end
  function c:GetCreaturesInRange(r, e) assert(r == 8 and e == 50260) return FLOCKLIST end
  function c:RegisterEvent(fn, delay, n) assert(delay >= 80 and delay <= 600 and n == 1) TIMERS[#TIMERS + 1] = {fn, self} end
  for _, m in ipairs({'EmoteState', 'SetStandState', 'SetDisableGravity', 'SetSpeed', 'MoveTo', 'DespawnOrUnsummon'}) do
    c[m] = function(self, ...) note(m, self.id, ...) end
  end
  return c
end
function Player(x, y, z, alive)
  local p = {x = x, y = y, z = z, alive = alive ~= false}
  function p:ToPlayer() return self end
  function p:IsAlive() return self.alive end
  function p:GetX() return self.x end
  function p:GetY() return self.y end
  function p:GetZ() return self.z end
  return p
end
NPC = {ToPlayer = function() return nil end}
''')
L.execute(open(r'D:\_zsdc\gil\crow\RebornGilneasCrows.lua', encoding='utf-8').read())
g = L.globals()
assert len(g.REG) == 1 and (g.REG[1][1], g.REG[1][2]) == (50260, 27)
see = g.REG[1][3]
passed = []


def log():
    out = [list(g.LOG[i].values()) for i in range(1, len(g.LOG) + 1)]
    L.execute('LOG, TIMERS, FLOCKLIST, BLOCK = {}, {}, {}, 0')
    return out


def check(name, cond):
    assert cond, name
    passed.append(name)


see(27, g.Crow(1, 0, 0, 20), g.Player(10.5, 0, 20))
check('player just outside 10 yd: stays', not log())
see(27, g.Crow(2, 0, 0, 20), g.Player(3, 0, 29))
check('player far above: stays', not log())
see(27, g.Crow(3, 0, 0, 20), g.NPC)
check('creature walking by: stays', not log())
see(27, g.Crow(4, 0, 0, 20), g.Player(3, 0, 20, False))
check('dead player: stays', not log())
see(27, g.Crow(5, 0, 0, 20, False), g.Player(3, 0, 20))
check('dead crow: nothing', not log())
c = g.Crow(6, 0, 0, 20)
see(27, c, g.Player(5, 0, 20))
out = log()
names = [o[0] for o in out]
check('takeoff order', names == ['EmoteState', 'SetStandState', 'SetDisableGravity', 'SetSpeed', 'SetSpeed', 'MoveTo', 'DespawnOrUnsummon'])
mv = out[5]
check('flies away from the player and up', mv[3] < -15 and mv[5] == 38 and mv[6] is False and abs(math.hypot(mv[3], mv[4]) - 28) < 0.01)
check('stand, gravity off, emote cleared, gone after 3 s', out[0][2] == 0 and out[1][2] == 0 and out[2][2] is True and out[6][2] == 3000)
see(27, c, g.Player(5, 0, 20))
check('already flying: ignored', not log())
g.NOW += 31
see(27, c, g.Player(5, 0, 20))
check('after 30 s the same id may fly again', len(log()) == 7)
for _ in range(200):
    g.NOW += 31
    see(27, c, g.Player(0, -6, 20))
    check('away within the random spread', log()[5][4] > 15)
L.execute('BLOCK = 3')
see(27, g.Crow(7, 0, 0, 20), g.Player(5, 0, 20))
mv = log()[5]
check('walls ahead: takes the 4th direction', abs(math.hypot(mv[3], mv[4]) - 28) < 0.01 and mv[5] == 38)
L.execute('BLOCK = 99')
see(27, g.Crow(8, 0, 0, 20), g.Player(5, 0, 20))
mv = log()[5]
check('boxed in: straight up', (mv[3], mv[4], mv[5]) == (0, 0, 38))
lead, mate = g.Crow(9, 0, 0, 20), g.Crow(10, 3, 0, 20)
L.globals().FLOCKLIST = L.table(lead, mate)
see(27, lead, g.Player(5, 0, 20))
check('flock: the neighbour is scheduled once, itself is not', len(g.TIMERS) == 1)
fn, who = g.TIMERS[1][1], g.TIMERS[1][2]
L.execute('LOG = {}')
fn(1, 100, 1, who)
out = log()
check('flock: the neighbour takes off', len(out) == 7 and out[0][1] == 10)
fn(1, 100, 1, who)
check('flock: a second timer does nothing', not log())
other = g.Crow(11, 0, 0, 20)
other.map = 0
see(27, other, g.Player(5, 0, 20))
check('other map: ignored', not log())
print('Lua 5.2 checks passed:', len(passed))
