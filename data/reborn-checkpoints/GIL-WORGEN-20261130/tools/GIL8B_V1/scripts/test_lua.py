# -*- coding: utf-8 -*-
"""Run the assault script against a small stand-in world: the whole march, fighting, waiting, the end and resets."""
import sys
from lupa.lua52 import LuaRuntime

sys.stdout.reconfigure(encoding='utf-8')
L = LuaRuntime(unpack_returned_tuples=True)
L.execute('''
GOSSIP, CEV, WORLD, NEXT = {}, {}, {}, 0
function RegisterCreatureGossipEvent(e, ev, fn) GOSSIP[e] = GOSSIP[e] or {} GOSSIP[e][ev] = fn end
function RegisterCreatureEvent(e, ev, fn) CEV[e] = CEV[e] or {} CEV[e][ev] = fn end
local function dist(ax, ay, az, bx, by, bz) return math.sqrt((ax-bx)^2 + (ay-by)^2 + (az-bz)^2) end
PLAYERS = {}
function Creature(entry, x, y, z)
  NEXT = NEXT + 1
  local c = {entry = entry, guid = NEXT, x = x, y = y, z = z, dead = false, combat = false, victim = nil, goal = nil, gone = nil, events = {}, yells = {}, home = nil, hp = 3}
  WORLD[NEXT] = c
  function c:GetGUID() return self.guid end
  function c:GetX() return self.x end function c:GetY() return self.y end function c:GetZ() return self.z end function c:GetO() return 0 end
  function c:GetMapId() return 12654 end
  function c:IsDead() return self.dead end
  function c:IsInCombat() return self.combat end
  function c:GetVictim() return self.victim end
  function c:AttackStart(t) self.victim = t self.combat = true end
  function c:SetWalk() end
  function c:SetHomePosition(x, y, z, o) self.home = {x, y, z} end
  function c:MoveTo(id, x, y, z, path) assert(path == true) self.goal = {x, y, z} end
  function c:SendUnitYell(t) self.yells[#self.yells + 1] = t end
  function c:DespawnOrUnsummon(ms) self.gone = ms end
  function c:RemoveEvents() self.events = {} end
  function c:RegisterEvent(fn, ms, n) assert(ms == 1000 and n == 0) self.events[#self.events + 1] = fn end
  function c:GetDistance(o) return dist(self.x, self.y, self.z, o.x, o.y, o.z) end
  function c:GetMap() return {GetWorldObject = function(_, g) local o = WORLD[g] if o and not o.gone then return o end end} end
  function c:SpawnCreature(e, x, y, z, o, kind, ms) assert((e == 9196512 and kind == 8) or (e == 9196511 and kind == 4 and ms == 180000), kind) return Creature(e, x, y, z) end
  function c:GetNearestCreature(range, e, hostile, dead)
    local best, bd
    for _, o in pairs(WORLD) do
      if o.entry == e and not o.dead and not o.gone and o ~= self then
        local d = dist(self.x, self.y, self.z, o.x, o.y, o.z)
        if d <= range and (not bd or d < bd) then best, bd = o, d end
      end
    end
    return best
  end
  function c:GetPlayersInRange(r) local t = {} for _, p in ipairs(PLAYERS) do if dist(self.x, self.y, self.z, p.x, p.y, p.z) <= r then t[#t+1] = p end end return t end
  function c:GetNearestGameObject(r, e) assert(e == 195578) return GATE end
  return c
end
function Player()
  local p = {x = 0, y = 0, z = 0, status = 3, menu = {}, said = 0, credit = 0, kills = 0}
  function p:GetQuestStatus(q) assert(q == 24904) return self.status end
  function p:GossipClearMenu() self.menu = {} end
  function p:GossipMenuAddItem(i, t, s, id) self.menu[#self.menu+1] = id end
  function p:GossipSendMenu(t, o) end
  function p:GossipComplete() end
  function p:SendAreaTriggerMessage(t) self.said = self.said + 1 end
  function p:GetReqKillOrCastCurrentCount() return self.kills end
  function p:KilledMonsterCredit(e) self.credit = self.credit + 1 self.kills = 1 end
  return p
end
''')
src = open(r'D:\_zsdc\gil\b8b\sql\RebornGilneasAssault.lua', encoding='utf-8').read()
L.execute(src)
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


L.execute('''
GATE = {guid = 9999, state = 1}
function GATE:SetGoState(s) self.state = s end
function GATE:GetGUID() return self.guid end
WORLD[9999] = GATE
liam = Creature(38218, -1408.7, 1260.0, 36.6)
boss = Creature(38331, -1704.2, 1417.5, 21.9)
p = Player() p.x, p.y, p.z = liam.x, liam.y, liam.z
PLAYERS = {p}
GOSSIP[38218][1](1, p, liam)
A = #p.menu
p.status = 0
GOSSIP[38218][1](1, p, liam)
B = #p.menu
p.status = 3
GOSSIP[38218][2](2, p, liam, 0, 1)
soldiers = 0
for _, o in pairs(WORLD) do if o.entry == 9196512 then soldiers = soldiers + 1 end end
GOSSIP[38218][1](1, p, liam)
C = {GATE.state, soldiers, #liam.events, #p.menu, p.said}
tick = liam.events[1]
waited, fought, waves, ticks = 0, 0, 0, 0
-- one step of the world: moves finish, attacked foes die after a few ticks, the player follows
function Step(follow)
  ticks = ticks + 1
  tick(1, 1000, 0, liam)
  local anyfight = false
  for _, o in pairs(WORLD) do
    if o.victim then
      anyfight = true
      local v = o.victim
      v.hp = v.hp - 0.5
      if v.hp <= 0 then
        v.dead = true v.victim = nil v.combat = false
        if v.entry == 38331 and CEV[38331] then CEV[38331][4](4, v, o) end
      end
    end
  end
  for _, o in pairs(WORLD) do
    if o.victim and o.victim.dead then o.victim = nil o.combat = false end
    if not o.combat and o.goal and not o.gone then o.x, o.y, o.z = o.goal[1], o.goal[2], o.goal[3] end
  end
  if anyfight then fought = fought + 1 end
  if follow then p.x, p.y, p.z = liam.x, liam.y, liam.z end
end
-- the player stays behind: the prince must wait
local start = {liam.x, liam.y}
for i = 1, 30 do Step(false) end
D = {liam:GetDistance(p), #liam.yells}
for i = 1, 900 do
  Step(true)
  if liam.yells[#liam.yells]:find("FOR GILNEAS!!!", 1, true) and not arrivedAt then arrivedAt = ticks E = {liam.x, liam.y, liam.z} break end
end
foes = 0 dead = 0
for _, o in pairs(WORLD) do if o.entry == 9196511 then foes = foes + 1 if o.dead then dead = dead + 1 end end end
F = {foes, dead, boss.dead, p.credit, fought}
for i = 1, 160 do if #liam.events > 0 then Step(true) end end
left = 0
for _, o in pairs(WORLD) do if (o.entry == 9196512 or o.entry == 9196511) and not o.gone then left = left + 1 end end
G = {GATE.state, left, liam.gone, liam.home[1], #liam.events}
-- a second run can start afterwards; the prince dying cleans up without despawning him again
liam2 = Creature(38218, -1408.7, 1260.0, 36.6)
p.x, p.y, p.z = liam2.x, liam2.y, liam2.z
GOSSIP[38218][2](2, p, liam2, 0, 1)
H = {GATE.state, #liam2.events}
CEV[38218][4](4, liam2)
I = {GATE.state, liam2.gone == nil}
GOSSIP[38218][1](1, p, liam2)
J2 = #p.menu
-- nobody around: the march gives up
GOSSIP[38218][2](2, p, liam2, 0, 1)
PLAYERS = {}
t2 = liam2.events[#liam2.events]
for i = 1, 100 do if liam2.gone == nil then t2(1, 1000, 0, liam2) end end
K = {liam2.gone, GATE.state}
''')
g = L.globals()
check('menu only with the quest', g.A == 1 and g.B == 0)
check('start opens the gate, summons ten, one march', list(g.C.values()) == [0, 10, 1, 0, 1])
check('waits for a player left behind and calls', g.D[1] > 40 and g.D[1] < 80 and g.D[2] >= 2)
check('reaches the cathedral square', g.arrivedAt is not None and abs(g.E[1] + 1678.1) < 5 and abs(g.E[2] - 1611.8) < 5)
print('foes', g.F[1], 'dead', g.F[2], 'fight ticks', g.F[5], 'boss', g.F[3], 'credit', g.F[4])
check('defender waves spawned and beaten', g.F[1] == 40 and g.F[2] >= 30)
check('boss falls and the player gets one credit', g.F[3] and g.F[4] == 1)
check('there was fighting on the way', g.F[5] > 20)
check('afterwards: gate shut, everyone gone, prince sent home', list(g.G.values())[:3] == [1, 0, 500] and abs(g.G[4] + 1408.7) < .1 and g.G[5] == 0)
check('can run again', list(g.H.values()) == [0, 1])
check('prince falls: gate shut, no second despawn', list(g.I.values()) == [1, True])
check('menu back after the fall', g.J2 == 1)
check('gives up when nobody is near', g.K[1] == 500 and g.K[2] == 1)
print('arrived after %d ticks' % g.arrivedAt)
print('%d checks passed' % len(passed))
