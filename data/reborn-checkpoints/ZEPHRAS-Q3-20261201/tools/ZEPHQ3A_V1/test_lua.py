# -*- coding: utf-8 -*-
"""Run the batch three script in Lua 5.1 against stand-ins and play every scene through."""
import io, sys
from lupa.lua51 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(r'''
gossip, events, cev, spawned, clock = {}, {}, {}, {}, 0
timers = {}
function RegisterCreatureGossipEvent(e, ev, f) gossip[e] = gossip[e] or {}; gossip[e][ev] = f end
function RegisterCreatureEvent(e, ev, f) cev[e] = cev[e] or {}; cev[e][ev] = f end
function CreateLuaEvent(f, delay, n) timers[#timers + 1] = {f = f, at = clock + delay, every = delay, n = n} end
function advance(ms)
  local stop = clock + ms
  while clock < stop do
    clock = clock + 250
    local k = 1
    while k <= #timers do
      local t = timers[k]
      if t.at <= clock then
        t.f()
        if t.n == 1 then table.remove(timers, k) else t.at = clock + t.every; k = k + 1 end
      else k = k + 1 end
    end
    for _, u in ipairs(spawned) do
      local list = {}
      for _, e in ipairs(u.ev or {}) do list[#list + 1] = e end
      for _, e in ipairs(list) do
        if e.at <= clock and not e.dead then
          e.at = clock + e.every
          if e.n == 1 then e.dead = true end
          e.f(1, e.every, 0, u)
        end
      end
    end
  end
end
local nextid = 0
local function unit(entry, x, y, z)
  nextid = nextid + 1
  local u = {entry = entry, x = x or 0, y = y or 0, z = z or 0, o = 0, id = nextid, said = {}, dead = false, moving = false}
  function u:GetX() return self.x end function u:GetY() return self.y end function u:GetZ() return self.z end function u:GetO() return self.o end
  function u:GetGUID() return self.id end function u:GetGUIDLow() return self.id end
  function u:SendUnitSay(t) self.said[#self.said + 1] = t; chat[#chat + 1] = t end
  function u:SendUnitYell(t) chat[#chat + 1] = t end
  function u:SetWalk() end
  function u:MoveTo(i, x, y, z) self.x, self.y, self.z = x, y, z end
  function u:IsInCombat() return self.combat or false end
  function u:IsDead() return self.dead end
  function u:IsAlive() return not self.dead end
  function u:RegisterEvent(f, every, n) self.ev = self.ev or {}; self.ev[#self.ev + 1] = {f = f, every = every, n = n, at = clock + every}; local found = false; for _, s in ipairs(spawned) do if s == self then found = true end end; if not found then spawned[#spawned + 1] = self end end
  function u:RemoveEvents() for _, e in ipairs(self.ev or {}) do e.dead = true end self.ev = {} end
  function u:DespawnOrUnsummon() self.gone = true end
  function u:Respawn() self.back = true end
  function u:AttackStart(v) self.target = v end
  function u:CastSpell(v, s) casts[#casts + 1] = s end
  function u:IsCasting() return false end
  function u:GetVictim() return self.target end
  function u:SpawnCreature(e, x, y, z) local c = unit(e, x, y, z); world[#world + 1] = c; return c end
  function u:GetNearestCreature(range, e) for _, c in ipairs(world) do if c.entry == e and not c.gone then return c end end return nil end
  function u:GetMap() return {GetWorldObject = function(_, g) for _, c in ipairs(world) do if c.id == g then return c end end end} end
  return u
end
chat, casts, world = {}, {}, {}
npc = {}
for _, e in ipairs({252475, 251968, 252383, 252476, 253284, 253590, 256635, 264712, 9251025, 259084}) do npc[e] = unit(e, 0, 0, 0); world[#world + 1] = npc[e] end
player = unit(0, 0, 0, 0)
player.map, player.status, player.count, player.menu, player.msgs = 12991, {}, {}, {}, {}
function player:GetMapId() return self.map end
function player:GetQuestStatus(q) return self.status[q] or 0 end
function player:GetReqKillOrCastCurrentCount(q, c) return self.count[c] or 0 end
function player:KilledMonsterCredit(c) self.count[c] = (self.count[c] or 0) + 1 end
function player:GossipClearMenu() self.menu = {} end
function player:GossipAddQuests() end
function player:GossipMenuAddItem(icon, text, s, k) self.menu[#self.menu + 1] = {text, k} end
function player:GossipSendMenu() end
function player:GossipComplete() end
function player:SendAreaTriggerMessage(t) self.msgs[#self.msgs + 1] = t end
function player:Teleport(m, x, y, z, o) self.map, self.x, self.y, self.z = m, x, y, z end
function GetPlayersInWorld() return {player} end
function GetPlayerByGUID(g) if g == player.id then return player end end
function choose(e, k)
  gossip[e][1](1, player, npc[e])
  local m = player.menu[k or 1]
  if not m then return false end
  gossip[e][2](1, player, npc[e], 0, m[2])
  return true
end
function PlayersNear() return {player} end
''')
lua.execute(open(r'D:\_zsdc\forever\q3\out\lua\ZephrasBatch3.lua', encoding='utf-8').read())
lua.execute(r'''
-- nothing offered without the quests
for e in pairs(gossip) do gossip[e][1](1, player, npc[e]); if e ~= 256635 then assert(#player.menu == 0, "menu without quest " .. e) end end
-- A Grand Adventure
player.status[92709] = 3
assert(choose(252475)); advance(20000); assert(player.count[9251015] == 1, "listen"); assert(not choose(252475), "offered twice")
-- Desperate Times: Valennia only after both sides
player.status[92640] = 3
assert(not choose(252383)); assert(choose(251968)); assert(choose(252475)); assert(choose(252383))
assert(player.count[9251022] == 1 and player.count[9251023] == 1 and player.count[9251024] == 1, "recruit")
-- crystal
player.status[94568] = 3
assert(choose(252476)); advance(30000); assert(player.count[9251021] == 1, "crystal")
-- escort
player.status[92849] = 3
local f = npc[253284]
player.x, player.y, player.z = 2383, 1334, 669
f.x, f.y, f.z = 2383, 1334, 669
assert(choose(253284)); assert(player.count[9251017] == 1)
assert(not choose(253284), "second escort while running")
local ambush = 0
for i = 1, 60 do
  player.x, player.y, player.z = f.x, f.y, f.z
  advance(1000)
  for _, c in ipairs(world) do if c.entry == 256092 and not c.dead then ambush = ambush + 1; c.dead = true end end
  if player.count[9251016] then break end
end
assert(ambush == 2 and player.count[9251016] == 1, "escort " .. ambush)
advance(125000); assert(f.gone and f.back, "returns home")
-- walking away fails the escort and it can be taken again
player.count[9251016] = nil
f.gone, f.x, f.y, f.z = false, 2383, 1334, 669
player.x, player.y, player.z = 2383, 1334, 669
assert(choose(253284)); player.x = 2600; advance(3000); assert(f.gone, "abandoned escort ends")
f.gone = false; player.x = 2383; assert(choose(253284), "retry")
player.x = 2600; advance(3000)
-- turncoat house
player.status[92643] = 3
player.x, player.y, player.z = 2777 + 20, 1114, 794
player.combat = false
advance(2000); assert(player.count[9251019] == 1, "house")
local n = 0; for _, c in ipairs(world) do if c.entry == 254626 then n = n + 1 end end; assert(n == 2, "assassins " .. n)
player.x = 2778; advance(2000); assert(player.count[9251020] == 1, "traitor"); advance(3000)
local m = 0; for _, c in ipairs(world) do if c.entry == 254626 then m = m + 1 end end; assert(m == 2, "assassins once")
-- spires
player.status[93835] = 3
assert(choose(253590)); assert(player.z > 1100, "teleported up"); advance(14000)
local boss = npc[264712]
boss.target = player
cev[264712][1](1, boss); boss.GetPlayersInRange = function() return {player} end
advance(31000); assert(#casts >= 5, "boss casts " .. #casts)
cev[264712][4](1, boss); assert(player.count[9251018] == 1, "boss credit")
assert(choose(256635)); assert(player.z < 700, "back to Valanaar")
-- ship
player.status[94946] = 1
assert(choose(9251025)); assert(player.map == 0 and player.x < -8000, "stormwind")
assert(choose(259084)); assert(player.map == 12991, "return")
player.status[94946] = 6; assert(choose(9251025), "ship still sails after the quest")
print("lines spoken", #chat, "messages", #player.msgs)
print("ALL SCENES PASSED")
''')
