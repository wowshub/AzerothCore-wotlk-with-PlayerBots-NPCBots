# -*- coding: utf-8 -*-
"""Read only: rows of the stock 3.3.5 base database for a few vehicle creatures, and the Teldrassil dock teleport."""
import re, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world' + '\\'
TOKEN = re.compile(r"'(?:[^'\\]|\\.|'')*'|[^,]+")


def rows(t, keys):
    s = open(D + t + '.sql', encoding='utf-8', errors='replace').read()
    head = s[s.index('CREATE TABLE'):s.index(') ENGINE')]
    cols = re.findall(r'^\s+`(\w+)`\s', head, re.M)
    out = []
    for line in s[s.index('INSERT INTO'):].split('\n'):
        line = line.strip()
        m = re.match(r'\((\d+),', line)
        if m and int(m.group(1)) in keys:
            vals = [v.strip() for v in TOKEN.findall(line.rstrip(',;')[1:-1])]
            out.append(dict(zip(cols, vals)))
    return out


K = {int(a) for a in sys.argv[1].split(',')}
for r in rows('creature_template', K):
    print('T', {k: v for k, v in r.items() if k in ('entry', 'name', 'minlevel', 'faction', 'npcflag', 'speed_walk', 'speed_run', 'speed_flight', 'unit_class', 'unit_flags', 'VehicleId', 'HealthModifier', 'flags_extra', 'AIName', 'ScriptName', 'exp', 'DamageModifier', 'type_flags', 'RegenHealth', 'mechanic_immune_mask', 'HoverHeight')})
for t in ('creature_template_spell', 'npc_spellclick_spells', 'creature_template_movement', 'creature_template_model', 'vehicle_template_accessory', 'creature_template_addon'):
    for r in rows(t, K):
        print(t, r)
s = open(D + 'game_tele.sql', encoding='utf-8', errors='replace').read()
for l in s.split('\n'):
    if re.search(r"'(RutTheran\w*|Rutheran\w*|Darnassus)'", l, re.I):
        print('tele', l.strip())
