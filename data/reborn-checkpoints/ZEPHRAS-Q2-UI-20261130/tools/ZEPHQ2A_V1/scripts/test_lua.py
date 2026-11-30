# -*- coding: utf-8 -*-
"""Run the batch's server script against stand-ins: talk credits, the lesson, the eavesdropping and the last stand."""
import io, os, sys
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
W = r'D:\_zsdc\forever\q2'
L = LuaRuntime(unpack_returned_tuples=True)
L.execute('''
NOW, TIMERS, GOSSIP, EVENTS, WORLD, UNITS, NEXT = 0, {}, {}, {}, {}, {}, 100
function CreateLuaEvent(f, ms, n) TIMERS[#TIMERS+1] = {f = f, at = NOW + ms, every = ms, left = n} end
function GetPlayersInWorld() return WORLD end
function GetPlayerByGUID(g) for _, p in ipairs(WORLD) do if p.guid == g then return p end end end
function RegisterCreatureGossipEvent(e, ev, f) GOSSIP[e] = GOSSIP[e] or {} GOSSIP[e][ev] = f end
function RegisterCreatureEvent(e, ev, f) EVENTS[e] = EVENTS[e] or {} EVENTS[e][ev] = f end
local Map = {} function Map:GetWorldObject(g) return UNITS[g] end
function Unit(entry, x, y, z)
  NEXT = NEXT + 1
  local u = {guid = NEXT, entry = entry, x = x, y = y, z = z, said = {}, yelled = {}, dead = false, gone = false, ticks = nil, attack = nil, moved = {}, home = nil}
  UNITS[u.guid] = u
  function u:GetGUID() return self.guid end function u:GetX() return self.x end function u:GetY() return self.y end function u:GetZ() return self.z end function u:GetO() return 1 end
  function u:GetMapId() return 12991 end function u:GetMap() return Map end function u:GetAngle() return 0 end
  function u:SendUnitSay(t) self.said[#self.said+1] = t end function u:SendUnitYell(t) self.yelled[#self.yelled+1] = t end
  function u:IsDead() return self.dead end function u:DespawnOrUnsummon() self.gone = true UNITS[self.guid] = nil end
  function u:SetHomePosition(a, b, c, d) self.home = {a, b, c} end function u:MoveTo(i, a, b, c) self.moved[#self.moved+1] = {a, b, c} self.x, self.y, self.z = a, b, c end
  function u:SetWalk() end function u:AttackStart(t) self.attack = t end function u:GetVictim() return self.attack end
  function u:SpawnCreature(e, a, b, c, o, kind, ms) assert(kind == 3 and ms > 0) return Unit(e, a, b, c) end
  function u:RegisterEvent(f, ms, n) self.ticks = f end function u:RemoveEvents() self.ticks = nil end
  function u:GetPlayersInRange(r) local t = {} for _, p in ipairs(WORLD) do if math.abs(p.x - self.x) <= r and math.abs(p.y - self.y) <= r then t[#t+1] = p end end return t end
  function u:GetNearestCreature(r, e) for _, c in pairs(UNITS) do if c ~= self and c.entry == e and math.abs(c.x - self.x) <= r and math.abs(c.y - self.y) <= r then return c end end end
  return u
end
function Player()
  NEXT = NEXT + 1
  local p = {guid = NEXT, status = {}, count = {}, x = 0, y = 0, z = 0, credit = {}, menu = {}, quests = 0, msg = 0, stand = 0}
  function p:GetMapId() return 12991 end function p:IsAlive() return true end function p:GetGUIDLow() return self.guid end function p:GetGUID() return self.guid end
  function p:GetQuestStatus(q) return self.status[q] or 0 end
  function p:GetReqKillOrCastCurrentCount(q, e) return self.count[e] or 0 end
  function p:GetX() return self.x end function p:GetY() return self.y end function p:GetZ() return self.z end
  function p:SendAreaTriggerMessage() self.msg = self.msg + 1 end function p:SetStandState(s) self.stand = s end
  function p:KilledMonsterCredit(e) self.credit[#self.credit+1] = e self.count[e] = (self.count[e] or 0) + 1 if e == 9251013 then self.status[92528] = 1 end end
  function p:GetNearestCreature(r, e) for _, c in pairs(UNITS) do if c.entry == e and math.abs(c.x - self.x) <= r and math.abs(c.y - self.y) <= r then return c end end end
  function p:GossipClearMenu() self.menu = {} end function p:GossipAddQuests() self.quests = self.quests + 1 end
  function p:GossipMenuAddItem(a, t, s, id) self.menu[#self.menu+1] = id end function p:GossipSendMenu() end function p:GossipComplete() end
  return p
end
function Run(ms)
  local stop = NOW + ms
  while NOW < stop do
    NOW = NOW + 500
    local live = {}
    local old = TIMERS TIMERS = {}
    for _, t in ipairs(old) do
      if NOW >= t.at then
        t.f()
        if t.left == 0 then t.at = t.at + t.every live[#live+1] = t end
      else live[#live+1] = t end
    end
    for _, t in ipairs(TIMERS) do live[#live+1] = t end
    TIMERS = live
  end
end
''')
L.execute(open(os.path.join(W, 'out', 'lua', 'ZephrasBatch2.lua'), encoding='utf-8').read())
g = L.globals()
import pickle
B = pickle.load(open(os.path.join(W, 'built.pkl'), 'rb'))
g.IX, g.IY, g.IZ = B['inn']
L.execute('''
-- talk credits: once each, only with the quest
p = Player() WORLD = {p}
r = Unit(251903, 100, 100, 0) c = Unit(254089, 300, 300, 0)
p.x, p.y = 102, 101 Run(3000) A = #p.credit
p.status[93461] = 3 Run(3000) p.x, p.y = 301, 299 Run(3000) B = {#p.credit, p.credit[1], p.credit[2], #r.said, #c.said}
-- the lesson
p.status[92596] = 3 GOSSIP[251903][1](1, p, r) C = {#p.menu, p.quests}
GOSSIP[251903][2](2, p, r, 0, 1) D = p.stand
p.x, p.y = 101, 101 GOSSIP[251903][2](2, p, r, 0, 1) Run(20000) E = {#p.credit, p.credit[3], p.stand, #r.said}
-- eavesdropping
h = Unit(252076, IX, IY, IZ) a = Unit(252077, IX, IY - 3, IZ)
q = Player() WORLD = {q} q.status[92528] = 3 q.x, q.y, q.z = IX + 40, IY, IZ Run(3000) F = q.msg
q.x = IX + 8 Run(6000) q.x = IX + 9 Run(20000) G = {#q.credit, q.credit[1], #h.said, #a.said}
-- walking away loses it, coming back works
s = Player() WORLD = {s} s.status[92528] = 3 s.x, s.y, s.z = IX + 8, IY, IZ Run(2000) s.x = IX + 200 Run(20000) H = #s.credit
s.x = IX + 8 Run(30000) I = #s.credit
-- the last stand
m = Unit(252800, 1918, 1633, 650) w = Player() WORLD = {w} w.x, w.y = 1918, 1633
GOSSIP[252800][1](1, w, m) J = #w.menu
w.status[92693] = 3 GOSSIP[252800][1](1, w, m) K = #w.menu
GOSSIP[252800][2](2, w, m, 0, 1) L_ = {m.ticks ~= nil, #m.said}
GOSSIP[252800][1](1, w, m) M = #w.menu
for i = 1, 10 do m.ticks(0, 0, 0, m) end
foes = {} for _, u in pairs(UNITS) do if u.entry == 252863 or u.entry == 252802 then foes[#foes+1] = u end end
boss = nil for _, u in ipairs(foes) do if u.entry == 252863 then boss = u end end
hit = 0 for _, u in ipairs(foes) do if u.attack == w then hit = hit + 1 end end
N = {#foes, #boss.yelled, m.attack == boss, hit}
boss.dead = true EVENTS[252863][4](4, boss) O = {#w.credit, w.credit[1], m.ticks == nil, boss.gone, m.x}
EVENTS[252863][4](4, boss) P = #w.credit
left = 0 for _, u in pairs(UNITS) do if u.entry == 252802 then left = left + 1 end end Q = left
-- nobody there: called off
w.count = {} GOSSIP[252800][2](2, w, m, 0, 1) WORLD = {} for i = 1, 30 do if m.ticks then m.ticks(0, 0, 0, m) end end
n = 0 for _, u in pairs(UNITS) do if u.entry == 252863 and not u.dead then n = n + 1 end end R = {m.ticks == nil, n}
-- Alvarion
v = Unit(252448, 0, 0, 0) local quest = {} function quest:GetId() return 92679 end EVENTS[252448][31](31, w, v, quest) S = #v.said
''')
T = lambda name: list(g[name].values()) if hasattr(g[name], 'values') else g[name]
checks = [('no credit without the quest', T('A'), 0), ('one credit per character met', T('B'), [2, 251903, 254089, 1, 1]), ('lesson option offered', T('C'), [1, 1]),
          ('sits down', T('D'), 1), ('lesson gives one credit, stands up, four lines', T('E'), [3, 251903, 0, 5]), ('far from the inn nothing', T('F'), 0),
          ('eavesdrop credit once, both speak', T('G'), [1, 9251013, 2, 2]), ('walked away: no credit', T('H'), 0), ('came back: credit', T('I'), 1),
          ('no option without quest', T('J'), 0), ('option', T('K'), 1), ('started', T('L_'), [True, 1]), ('no second start', T('M'), 0), ('boss and three arrive and attack', T('N'), [4, 1, True, 3]),
          ('boss falls: credit once, home again', T('O'), [1, 252863, True, False, 1918]), ('no double credit', T('P'), 1), ('goons removed', T('Q'), 0),
          ('abandoned: called off', T('R'), [True, 0]), ('Alvarion speaks', T('S'), 1)]
bad = [(n, got, want) for n, got, want in checks if got != want]
for n, got, want in bad:
    print('FAIL', n, got, 'wanted', want)
assert not bad
print('script checks passed', len(checks))
