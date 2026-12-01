# -*- coding: utf-8 -*-
"""ZEPHQ3A V2: from the installed script, make the companions fight and bring the ambushes one at a time, weaker."""
import io

p = r'D:\_zsdc\forever\q3\v2\ZephrasBatch3.lua'
s = io.open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
s = s.replace('\r\n', '\n')
assert 'V2:' not in s


def sub(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


sub('-- above the Shrine of Akir, and the skycutter to Stormwind.\n', '''-- above the Shrine of Akir, and the skycutter to Stormwind.
-- V2: the people you walk with fight beside you; ambushes come one at a time and weaker.
''')
sub('local ambushed = {}              -- player guid -> assassins already sent\n', '''local ambushed = {}              -- player guid -> the assassins sent so far

-- companions in a fight: faction 250 is friendly to players and fought by monsters
local FIGHTER, FRIEND, UNTOUCHABLE = 250, 35, 768
local FIREBALL, BOLT = 143, 529
local function Arm(npc, health)
    npc:SetUnitFlags(0)
    npc:SetFaction(FIGHTER)
    npc:SetMaxHealth(health)
    npc:SetHealth(health)
end
local function Disarm(npc)
    npc:SetFaction(FRIEND)
    npc:SetUnitFlags(UNTOUCHABLE)
    npc:SetHealth(npc:GetMaxHealth())
end
local function Weaken(c, part)
    local health = math.max(1, math.floor(c:GetMaxHealth() * part))
    c:SetMaxHealth(health)
    c:SetHealth(health)
end
-- the companion hits the foe and keeps it looking at himself
local function Help(npc, foe, spell, now)
    if not npc:GetVictim() then
        npc:AttackStart(foe)
    end
    if now then
        npc:CastSpell(foe, spell, true)
    end
    foe:AddThreat(npc, 60)
end
''')
sub('''    escort = nil
    npc:RemoveEvents()
    if won then''', '''    escort = nil
    npc:RemoveEvents()
    Disarm(npc)
    if won then''')
sub('''    for _, guid in ipairs(escort.foes) do
        local c = Object(npc, guid)
        if c and not c:IsDead() then
            return                                      -- he waits until the shrieklings are down
        end
    end
    if npc:IsInCombat() then
        return
    end''', '''    local strike = escort.t % 3 == 0
    for _, guid in ipairs(escort.foes) do
        local c = Object(npc, guid)
        if c and not c:IsDead() then
            Help(npc, c, FIREBALL, strike)              -- he fights, and walks on when they are down
            return
        end
    end
    if player:IsInCombat() or npc:IsInCombat() then
        local foe = npc:GetVictim() or npc:GetNearestCreature(20, SHRIEKLING, 0, 1)
        if foe and foe:IsInCombat() then
            Help(npc, foe, FIREBALL, strike)
        end
        return
    end
    if npc:GetHealth() < npc:GetMaxHealth() then
        npc:SetHealth(npc:GetMaxHealth())
    end''')
sub('''        if escort.step == 2 and not escort.ambush then
            escort.ambush = true
            npc:SendUnitSay("上面！尖啸幼兽！", 0)
            for _, off in ipairs({ { 6, 4 }, { -5, 6 } }) do
                local c = npc:SpawnCreature(SHRIEKLING, aim[1] + off[1], aim[2] + off[2], aim[3] + 2, 0, TIMED, 120000)
                if c then
                    escort.foes[#escort.foes + 1] = c:GetGUID()
                    c:AttackStart(player)
                end
            end
        end''', '''        local off = AMBUSH[escort.step]                  -- one at a time: at the second and the third stop
        if off and not escort.sprung[escort.step] then
            escort.sprung[escort.step] = true
            npc:SendUnitSay(escort.step == 2 and "上面！尖啸幼兽！" or "又来一只！我来缠住它！", 0)
            local c = npc:SpawnCreature(SHRIEKLING, aim[1] + off[1], aim[2] + off[2], aim[3] + 2, 0, TIMED, 120000)
            if c then
                Weaken(c, 0.6)
                escort.foes[#escort.foes + 1] = c:GetGUID()
                c:AttackStart(npc)
                c:AddThreat(npc, 200)
                npc:AttackStart(c)
                return
            end
        end''')
sub('local function EscortTick(_, _, _, npc)', '''local AMBUSH = { [2] = { 6, 4 }, [3] = { -5, 6 } }
local function EscortTick(_, _, _, npc)''')
sub('''        escort = { t = 0, step = 1, foes = {}, player = p:GetGUID() }
        npc:SendUnitSay("太好了……我走得动，你在前面看着点。", 0)''', '''        escort = { t = 0, step = 1, foes = {}, sprung = {}, player = p:GetGUID() }
        Arm(npc, 1500)
        npc:SendUnitSay("太好了……我走得动。遇上野兽，我和你一起打。", 0)''')
sub('-- The Turncoat: the house, the assassins outside it, the body', '''-- if the beasts still bring him down, the escort ends and can be taken again
RegisterCreatureEvent(FILLION, 4, function(_, npc)
    if escort then
        EndEscort(npc, false)
    end
end)

-- The Turncoat: the house, the assassins outside it, the body''')
sub('''                    if not ambushed[player:GetGUIDLow()] then
                        ambushed[player:GetGUIDLow()] = true
                        for _, off in ipairs({ { 9, 3 }, { 8, -5 } }) do
                            local c = player:SpawnCreature(ASSASSIN, HOUSE[1] + off[1], HOUSE[2] + off[2], player:GetZ() + 0.5, 0, TIMED, 90000)
                            if c then
                                c:AttackStart(player)
                            end
                        end
                    end
                end''', '''                    if not ambushed[player:GetGUIDLow()] then
                        ambushed[player:GetGUIDLow()] = { sent = 0 }
                    end
                end
                local gang = ambushed[player:GetGUIDLow()]
                if gang and gang.sent < #DOORS and not player:IsInCombat() then
                    local last = gang.last and player:GetMap():GetWorldObject(gang.last)
                    if not last or last:IsDead() then          -- the second one waits for the first to fall
                        gang.sent = gang.sent + 1
                        local off = DOORS[gang.sent]
                        local c = player:SpawnCreature(ASSASSIN, HOUSE[1] + off[1], HOUSE[2] + off[2], player:GetZ() + 0.5, 0, TIMED, 90000)
                        if c then
                            Weaken(c, 0.65)
                            gang.last = c:GetGUID()
                            c:AttackStart(player)
                        end
                    end
                end''')
sub('local function Watch()', '''local DOORS = { { 9, 3 }, { 8, -5 } }
local function Watch()''')
sub('''            if not who:GetNearestCreature(40, HELP_E) then
                who:SpawnCreature(HELP_E, SPIRE[1] + 3, SPIRE[2] + 3, SPIRE[3], SPIRE[4], TIMED, 90000)
                who:SpawnCreature(HELP_A, SPIRE[1] + 3, SPIRE[2] - 3, SPIRE[3], SPIRE[4], TIMED, 90000)
            end''', '''            if not who:GetNearestCreature(40, HELP_E) then
                Companion(who:SpawnCreature(HELP_E, SPIRE[1] + 3, SPIRE[2] + 3, SPIRE[3], SPIRE[4], TIMED, 600000), FIREBALL)
                Companion(who:SpawnCreature(HELP_A, SPIRE[1] + 3, SPIRE[2] - 3, SPIRE[3], SPIRE[4], TIMED, 600000), BOLT)
            end''')
sub('Menu(SANCTUM, {', '''-- a helper joins as soon as someone is fighting the high priestess
local function Companion(npc, spell)
    if not npc then
        return
    end
    Arm(npc, 2000)
    npc:RegisterEvent(function(_, _, _, c)
        local boss = c:GetNearestCreature(60, LORTHUNA, 0, 1)
        if boss and boss:IsInCombat() then
            Help(c, boss, spell, true)
        elseif c:GetHealth() < c:GetMaxHealth() then
            c:SetHealth(c:GetMaxHealth())
        end
    end, 2500, 0)
end
Menu(SANCTUM, {''')
io.open(p, 'w', encoding='utf-8', newline='').write(s.replace('\n', nl))
print('edited', len(s), repr(nl))
