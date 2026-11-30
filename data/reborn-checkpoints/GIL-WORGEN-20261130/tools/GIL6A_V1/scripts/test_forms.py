# -*- coding: utf-8 -*-
"""Run the two forms script in Lua 5.2 against stand-in players and a stand-in table."""
import io, sys, re
from lupa.lua52 import LuaRuntime

sys.stdout.reconfigure(encoding='utf-8')
L = LuaRuntime()
L.execute('''
PLAYERS, EVENTS, TICK, DB, SQL = {}, {}, nil, {}, {}
function GetPlayersInWorld() return PLAYERS end
function RegisterPlayerEvent(ev, fn) EVENTS[ev] = fn end
function CreateLuaEvent(fn, ms, n) assert(ms == 1000 and n == 0) TICK = fn end
function CharDBQuery(q) local id = tonumber(q:match("`guid` = (%d+)$")) assert(id, q) local v = DB[id] if v == nil then return nil end return {GetUInt32 = function() return v end} end
function CharDBExecute(q) local id, v = q:match("VALUES %((%d+), (%d)%)$") assert(id, q) DB[tonumber(id)] = tonumber(v) SQL[#SQL + 1] = q end
function Player(id, race, gender)
  local p = {id = id, race = race or 124, gender = gender or 0, map = 12654, level = 1, native = 1001240 + (gender or 0), spells = {}, rewarded = {}, status = {}, said = {}, combat = false}
  p.display = p.native
  function p:GetGUIDLow() return self.id end
  function p:GetRace() return self.race end
  function p:GetGender() return self.gender end
  function p:GetMapId() return self.map end
  function p:GetLevel() return self.level end
  function p:GetDisplayId() return self.display end
  function p:GetNativeDisplayId() return self.native end
  function p:SetDisplayId(d) self.display = d end
  function p:DeMorph() self.display = self.native end
  function p:HasSpell(s) return self.spells[s] == true end
  function p:LearnSpell(s) self.spells[s] = true end
  function p:GetQuestRewardStatus(q) return self.rewarded[q] == true end
  function p:GetQuestStatus(q) return self.status[q] or 0 end
  function p:SendAreaTriggerMessage(t) self.said[#self.said + 1] = t end
  p.chat = 0
  function p:SendBroadcastMessage(t) self.chat = self.chat + 1 end
  return p
end
function Cast(entry) return {GetEntry = function() return entry end} end
''')
L.execute(open(r'D:\_zsdc\gil\b6\RebornWorgenForms.lua', encoding='utf-8').read())
g = L.globals()
tick, login, cast, combat = g.TICK, g.EVENTS[3], g.EVENTS[5], g.EVENTS[33]
passed = []


def check(name, cond):
    assert cond, name
    passed.append(name)


m, f, other = g.Player(1, 124, 0), g.Player(2, 124, 1), g.Player(3, 16, 0)
g.PLAYERS = L.table(m, f, other)
tick()
check('newborn in Gilneas looks human (male and female)', m.display == 712007 and f.display == 4618)
check('another worgen race is untouched', other.display == other.native)
old = g.Player(4)
old.level, old.map = 40, 0
vis = g.Player(5)
vis.level = 40
g.PLAYERS = L.table(old, vis)
tick()
check('existing characters elsewhere or above level 15 keep their worgen look', old.display == old.native and vis.display == vis.native)
g.PLAYERS = L.table(m)
m.map = 0
tick()
check('leaving Gilneas before the bite shows the own look again', m.display == m.native)
m.map = 12654
tick()
m.status[14375] = 3
tick()
check('bitten: worgen, told once', m.display == m.native and len(m.said) == 1)
tick()
check('no second message', len(m.said) == 1)
m.rewarded[14375] = True
tick()
g.DB[1] = None
login(3, m)
m.display = m.native
m.rewarded[14313] = True
tick()
check('quest 14313 teaches the spell, starts as worgen', m.spells[68996] is True and m.display == m.native and len(m.said) == 2)
check('both notices also appear in the chat window', m.chat == 2)
g.DB[1] = 0
login(3, m)
cast(5, m, g.Cast(133))
check('other spells ignored', m.display == m.native)
cast(5, m, g.Cast(68996))
check('toggle to human and saved', m.display == 712007 and g.DB[1] == 1)
tick()
check('stays human', m.display == 712007)
cast(5, m, g.Cast(68996))
check('toggle back and saved', m.display == m.native and g.DB[1] == 0)
cast(5, m, g.Cast(68996))
combat(33, m, None)
check('combat forces worgen and saves it', m.display == m.native and g.DB[1] == 0)
tick()
check('stays worgen after the fight', m.display == m.native)
cast(5, m, g.Cast(68996))
m.display = 2281
tick()
check('a shapeshift look is left alone', m.display == 2281)
m.display = m.native
tick()
check('after the shapeshift the human look returns', m.display == 712007)
m.display = m.native
m.map = 0
login(3, m)
tick()
check('relog on another map: saved human look restored', m.display == 712007)
gm = g.Player(9)
gm.level, gm.map = 80, 0
gm.spells[68996] = True
g.PLAYERS = L.table(gm)
cast(5, gm, g.Cast(68996))
check('a character that was taught the spell can toggle without the quest', gm.display == 712007)
combat(33, other, None)
cast(5, other, g.Cast(68996))
check('other races never saved', g.DB[3] is None)
print('Lua 5.2 checks passed:', len(passed))
