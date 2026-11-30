# -*- coding: utf-8 -*-
"""Run the batch 5 script in Lua 5.2 against stand-in objects."""
import io, sys
from lupa.lua52 import LuaRuntime

sys.stdout.reconfigure(encoding='utf-8')
L = LuaRuntime()
L.execute('''
NOW = 1000
os.time = function() return NOW end
GOSSIP, CREATURE, OBJECT, WORLD = {}, {}, {}, {}
function RegisterCreatureGossipEvent(e, ev, fn) GOSSIP[e] = GOSSIP[e] or {} GOSSIP[e][ev] = fn end
function RegisterCreatureEvent(e, ev, fn) CREATURE[e] = CREATURE[e] or {} CREATURE[e][ev] = fn end
function RegisterGameObjectEvent(e, ev, fn) assert(ev == 14) OBJECT[e] = fn end
function GetPlayerByGUID(g) return WORLD[g] end
local function dist(a, b) return math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2) end
SPAWNED = {}
function Creature(entry, id, x, y)
  local c = {entry = entry, id = id, x = x or 0, y = y or 0, hp = 600, alive = true, said = {}, events = nil, despawn = nil, follow = nil, stand = 3, near = {}, players = {}, target = nil}
  function c:GetGUIDLow() return self.id end
  function c:IsAlive() return self.alive end
  function c:GetMaxHealth() return 600 end
  function c:SetHealth(h) self.hp = h end
  function c:GetDistance(o) return dist(self, o) end
  function c:GetX() return self.x end
  function c:GetY() return self.y end
  function c:GetZ() return 0 end
  function c:SendUnitSay(t, lang) assert(lang == 0) self.said[#self.said + 1] = t end
  function c:SendUnitYell(t, lang) assert(lang == 0) self.said[#self.said + 1] = t end
  function c:MoveFollow(t, d, a) self.follow = t end
  function c:DespawnOrUnsummon(ms) self.despawn = ms end
  function c:SetStandState(s) self.stand = s end
  function c:RegisterEvent(fn, ms, n) assert(ms == 1000 and n == 0) self.events = fn end
  function c:RemoveEvents() self.events = nil end
  function c:GetNearestCreature(r, e) for _, o in ipairs(self.near) do if o.entry == e and dist(self, o) <= r and o.alive then return o end end return nil end
  function c:GetPlayersInRange(r) local t = {} for _, p in ipairs(self.players) do if dist(self, p) <= r then t[#t + 1] = p end end return t end
  function c:SpawnCreature(e, x, y, z, o, kind, timer) assert(kind == 4 and timer >= 15000) local n = Creature(e, 900 + #SPAWNED, x, y) SPAWNED[#SPAWNED + 1] = n self.near[#self.near + 1] = n return n end
  function c:AttackStart(t) self.target = t end
  return c
end
function Player(id)
  local p = {id = id, x = 0, y = 0, map = 12654, status = {}, said = {}, credit = {}, closed = 0, menu = {}, sent = nil, moved = nil, around = {}, dealt = {}}
  function p:GetQuestStatus(q) return self.status[q] or 0 end
  function p:KilledMonsterCredit(e) self.credit[#self.credit + 1] = e end
  function p:SendAreaTriggerMessage(t) self.said[#self.said + 1] = t end
  function p:GossipComplete() self.closed = self.closed + 1 end
  function p:GossipClearMenu() self.menu = {} end
  function p:GossipMenuAddItem(icon, text, sender, intid) self.menu[#self.menu + 1] = {text, intid} end
  function p:GossipSendMenu(text, obj) self.sent = {text, obj} end
  function p:Teleport(map, x, y, z, o) self.moved = {map, x, y, z, o} end
  function p:GetCreaturesInRange(r, e) local t = {} for _, o in ipairs(self.around) do if o.entry == e and o.alive and dist(self, o) <= r then t[#t + 1] = o end end return t end
  function p:GetDistance(o) return dist(self, o) end
  function p:DealDamage(t, n, loss) assert(loss == false and t.hp == 600) self.dealt[#self.dealt + 1] = {t.id, n} if n >= t.hp then t.alive = false end end
  function p:GetGUID() return "guid" .. self.id end
  function p:GetGUIDLow() return self.id end
  function p:GetMapId() return self.map end
  WORLD[p:GetGUID()] = p
  return p
end
''')
L.execute(open(r'D:\_zsdc\gil\b5\sql\RebornGilneasShore.lua', encoding='utf-8').read())
g = L.globals()
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


L.execute('''
-- kegs
p = Player(1)
a1, a2 = Creature(36231, 1, 30, 0), Creature(36231, 2, 12, 0)
a1.hp = 10
p.around = {a1, a2}
OBJECT[9196403](14, Creature(0, 5), p)
R1 = #p.dealt
p.status[14348] = 3
OBJECT[9196403](14, Creature(0, 5), p)
R2 = {#p.dealt, p.dealt[1][1], a2.alive, a1.alive}
OBJECT[9196403](14, Creature(0, 5), p)
R3 = {#p.dealt, p.dealt[2][1], a1.alive, #p.credit}
OBJECT[9196403](14, Creature(0, 5), p)
R4 = {#p.dealt, p.said[#p.said]}
''')
check('keg without the quest does nothing', g.R1 == 0)
check('keg blows up the nearest abomination', g.R2[1] == 1 and g.R2[2] == 2 and g.R2[3] is False and g.R2[4] is True)
check('a damaged abomination is healed first so the kill counts, credit comes from the engine', g.R3[1] == 2 and g.R3[2] == 1 and g.R3[3] is False and g.R3[4] == 0)
check('no abomination left: message only', g.R4[1] == 2 and '没有' in g.R4[2])
L.execute('''
k = Creature(36288, 7)
q = Player(2)
GOSSIP[36288][1](1, q, k)
K1 = {#q.credit, q.closed, k.despawn}
q.status[14368] = 3
GOSSIP[36288][1](1, q, k)
K2 = {#q.credit, q.credit[1], k.despawn, k.follow == q}
''')
check('child without quest', g.K1[1] == 0 and g.K1[2] == 1 and g.K1[3] is None)
check('child rescued, follows and leaves', g.K2[1] == 1 and g.K2[2] == 36288 and g.K2[3] == 6000 and g.K2[4] is True)
check('all three children registered', all(g.GOSSIP[e] for e in (36287, 36288, 36289)))
L.execute('''
s = Player(3)
cat = Creature(36283, 9)
GOSSIP[36283][1](1, s, cat)
S1 = {#s.menu, s.closed}
s.status[14382] = 3
GOSSIP[36283][1](1, s, cat)
S2 = {#s.menu, s.sent[1], s.sent[2] == cat}
GOSSIP[36283][2](2, s, cat, 0, 2)
S3 = s.moved
s.moved = nil
GOSSIP[36283][2](2, s, cat, 0, 7)
S4 = s.moved
''')
check('catapult unused without the quest', g.S1[1] == 0 and g.S1[2] == 1)
check('catapult offers both ships', g.S2[1] == 2 and g.S2[2] == 1 and g.S2[3] is True)
check('second choice lands on the second ship', g.S3[1] == 12654 and abs(g.S3[2] + 2214.8) < 0.1 and abs(g.S3[4] - 15.1) < 0.1)
check('unknown choice ignored', g.S4 is None)
L.execute('''
t = Creature(36312, 20)
h = Player(4)
t.players = {h}
CREATURE[36312][1](1, t, h)
T1 = #SPAWNED
h.status[14386] = 3
CREATURE[36312][1](1, t, h)
T2 = {#SPAWNED, SPAWNED[1].entry, SPAWNED[1].target == t}
CREATURE[36312][1](1, t, h)
T3 = #SPAWNED
NOW = NOW + 61
CREATURE[36312][1](1, t, h)
T4 = #SPAWNED
CREATURE[36312][4](4, t, nil)
T5 = {#h.credit, h.credit[1]}
''')
check('no mastiffs for someone without the quest', g.T1 == 0)
check('four mastiffs attack the ranger', g.T2[1] == 4 and g.T2[2] == 36405 and g.T2[3] is True)
check('no second pack within a minute, again later', g.T3 == 4 and g.T4 == 8)
check('ranger death counts for quest holders nearby', g.T5[1] == 1 and g.T5[2] == 36312)
L.execute('''
SPAWNED = {}
w = Creature(36440, 30, 0, 0)
prince = Creature(36451, 31, 200, 0)
w.near = {prince}
m, other = Player(5), Player(6)
GOSSIP[36440][1](1, m, w)
W1 = {w.follow, w.stand}
m.status[14395], other.status[14395] = 3, 3
GOSSIP[36440][1](1, m, w)
W2 = {w.follow == m, w.stand, w.events ~= nil}
GOSSIP[36440][1](1, other, w)
W3 = w.follow == m
tick = w.events
w.x, m.x = 100, 100
tick(1, 1000, 0, w)
W4 = {#m.credit, w.despawn}
w.x, m.x = 190, 190
tick(1, 1000, 0, w)
W5 = {#m.credit, m.credit[1], w.despawn, w.events}
-- walks too far away
w2 = Creature(36440, 32, 0, 0)
GOSSIP[36440][1](1, other, w2)
other.x = 500
w2.events(1, 1000, 0, w2)
W6 = {#other.credit, w2.despawn, w2.events}
GOSSIP[36440][1](1, other, w2)
W7 = w2.events ~= nil
-- logs out
WORLD["guid6"] = nil
w2.events(1, 1000, 0, w2)
W8 = w2.events
''')
check('watchman ignores people without the quest', g.W1[1] is None and g.W1[2] == 3)
check('watchman gets up and follows', g.W2[1] is True and g.W2[2] == 0 and g.W2[3] is True)
check('a watchman already being helped cannot be taken', g.W3 is True)
check('no credit on the way', g.W4[1] == 0 and g.W4[2] is None)
check('credit beside the prince, once, then leaves', g.W5[1] == 1 and g.W5[2] == 36440 and g.W5[3] == 4000 and g.W5[4] is None)
check('left behind: returns without credit and can be taken again', g.W6[1] == 0 and g.W6[2] == 0 and g.W6[3] is None and g.W7 is True)
check('helper logs out: watchman released', g.W8 is None)
L.execute('''
SPAWNED = {}
c = Creature(36459, 40, -2102.9, 2333.4)
o = Player(7)
o.x, o.y = -2103, 2333
GOSSIP[36459][1](1, o, c)
C1 = #SPAWNED
o.status[14401] = 3
GOSSIP[36459][1](1, o, c)
C2 = {#SPAWNED, SPAWNED[1].entry, SPAWNED[1].target == o, #o.credit}
GOSSIP[36459][1](1, o, c)
C3 = {#SPAWNED, #o.credit}
SPAWNED[1].alive = false
SPAWNED[1].players = {o}
CREATURE[36461][4](4, SPAWNED[1], o)
GOSSIP[36459][1](1, o, c)
C4 = {#o.credit, o.credit[1], c.despawn}
''')
check('cat without the quest', g.C1 == 0)
check('first grab: Lucius ambushes', g.C2[1] == 1 and g.C2[2] == 36461 and g.C2[3] is True and g.C2[4] == 0)
check('only one Lucius', g.C3[1] == 1 and g.C3[2] == 0)
check('after Lucius dies the cat can be taken', g.C4[1] == 1 and g.C4[2] == 36459 and g.C4[3] == 2000)
print('Lua 5.2 checks passed:', len(passed))
