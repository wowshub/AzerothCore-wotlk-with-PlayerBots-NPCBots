# -*- coding: utf-8 -*-
"""TWCG2A: Crescent Grove content pass. Converts the Turtle WoW server data (tortoise-wow) to AzerothCore.
Writes SQL, client/server tables and the boss list for the world map into D:/_zsdc/tw/out4 (no live file touched)."""
import io, os, sys, re, struct, math, hashlib, shutil, collections, pickle, json

sys.path.insert(0, r'D:\_zsdc\tw')
from tsql import table
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
exec(open(r'D:\_zsdc\tw\zh.py', encoding='utf-8').read())
J = os.path.join
SCR = r'C:\Users\BEYOUR~1\AppData\Local\Temp\claude\13e62b1f4c6e9545\fa9c3502-2dde-4655-88f8-81f729475152\scratchpad\ext_tw'
CORE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world'
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
OUT = r'D:\_zsdc\tw\out4'
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
LOG = []


def log(*a):
    s = u' '.join(u'%s' % (x,) for x in a)
    LOG.append(s)
    print(s)


def tw(name):
    return table(J(SCR, 'tw_world_%s.sql' % name), name)[1]


def core(name):
    return table(J(CORE, name + '.sql'), name)[1]


def newest(rows, key='entry'):
    out = {}
    for r in rows:
        k = r[key]
        if k not in out or (r.get('patch') or 0) >= (out[k].get('patch') or 0):
            out[k] = r
    return out


def dbc(b):
    magic, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    assert magic == b'WDBC' and len(b) == 20 + n * rs + ss
    return n, nf, rs, ss


# ---------------------------------------------------------------- data
TM = newest(tw('creature_template'))
CR = [r for r in tw('creature') if r['map'] == 802]
assert len(CR) == 459
OUTSIDE = [91285, 92223]
OUT_SPAWN = [r for r in tw('creature') if r['id'] in OUTSIDE and r['map'] == 1]
assert len(OUT_SPAWN) == 2
IDS = sorted({r['id'] for r in CR})
IT = newest(tw('item_template'))
QT = newest(tw('quest_template'))
SPELLLIST = {r['entry']: r for r in tw('creature_spells')}
LOOT = {k: collections.defaultdict(list) for k in ('creature', 'reference', 'gameobject', 'skinning', 'pickpocketing')}
for k in LOOT:
    for r in tw(k + '_loot_template'):
        LOOT[k][r['entry']].append(r)
BASE_IT = {r['entry']: r for r in core('item_template')}
BASE_CT = {r['entry'] for r in core('creature_template')}
STATS = {(r['level'], r['class']): r for r in core('creature_classlevelstats')}
spd = open(J(SRV, 'Spell.dbc'), 'rb').read()
n, nf, rs, ss = dbc(spd)
SPELLS = {struct.unpack_from('<I', spd, 20 + i * rs)[0] for i in range(n)}

# ---------------------------------------------------------------- id maps
assert 883 in IDS and 883 in BASE_CT
CID = {e: (883 if e == 883 else 9280000 + (e - 92000)) for e in IDS}
CID[91285], CID[92223] = 9280901, 9280902
assert len(set(CID.values())) == len(CID)
QUESTS = [40089, 40090, 40091, 40145, 40146, 40147, 40326]
QID = {q: 9240000 + q - 40000 for q in QUESTS}
PORT_ITEMS = [60176, 60177, 60178, 60179, 60180, 60181, 60182, 60183, 60213, 60214, 60215, 60216, 60258, 60446, 60472,
              61552, 61553, 61554, 61555] + list(range(83200, 83233))
for q in QUESTS:
    s = QT[q].get('SrcItemId')
    if s and s not in BASE_IT and s not in PORT_ITEMS:
        PORT_ITEMS.append(s)
        log('quest', q, 'needs source item', s, IT[s]['name'])
IID = {i: 9200000 + i for i in PORT_ITEMS}
STRONGBOX = 9290001
norm = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())


def item_ref(i):
    """our entry for a Turtle item id, or None when it is not brought over"""
    if i in IID:
        return IID[i]
    if i in BASE_IT and i in IT and norm(BASE_IT[i]['name']) == norm(IT[i]['name']):
        return i
    return None


def q(v):
    if v is None:
        return 'NULL'
    if isinstance(v, float):
        return ('%.6f' % v).rstrip('0').rstrip('.') or '0'
    if isinstance(v, int):
        return str(v)
    return "'" + v.replace('\\', '\\\\').replace("'", "''").replace('\r', '').replace('\n', '\\n') + "'"


def insert(tbl, cols, rows):
    if not rows:
        return ''
    head = 'INSERT INTO `%s` (%s) VALUES\n' % (tbl, ', '.join('`%s`' % c for c in cols))
    out = []
    for k in range(0, len(rows), 200):
        out.append(head + ',\n'.join('(' + ', '.join(r[i] if isinstance(r[i], Raw) else q(r[i]) for i in range(len(cols))) + ')' for r in rows[k:k + 200]) + ';\n')
    return ''.join(out)


class Raw(str):
    pass


def ids(v):
    return ', '.join(str(x) for x in sorted(v))


SQL = []
add = SQL.append

# ---------------------------------------------------------------- items
STATCOLS = ['stat_type%d' % i for i in range(1, 11)] + ['stat_value%d' % i for i in range(1, 11)]
SPELL_SWAP = {57158: 32102, 13679: 0}          # glyph id collision -> 'Mana Regen 5%'; missing haste spell -> rating
DISPLAY_FIX = {83227: 16528}                    # Turtle row shows a dagger for a robe
icols = ['entry', 'class', 'subclass', 'SoundOverrideSubclass', 'name', 'displayid', 'Quality', 'Flags', 'BuyCount', 'BuyPrice', 'SellPrice',
         'InventoryType', 'AllowableClass', 'AllowableRace', 'ItemLevel', 'RequiredLevel', 'maxcount', 'stackable'] + STATCOLS + [
             'dmg_min1', 'dmg_max1', 'dmg_type1', 'dmg_min2', 'dmg_max2', 'dmg_type2', 'armor', 'block', 'holy_res', 'fire_res', 'nature_res',
             'frost_res', 'shadow_res', 'arcane_res', 'delay', 'ammo_type', 'RangedModRange'] + [
                 c % i for i in range(1, 6) for c in ('spellid_%d', 'spelltrigger_%d', 'spellcharges_%d', 'spellppmRate_%d', 'spellcooldown_%d', 'spellcategory_%d', 'spellcategorycooldown_%d')] + [
                     'bonding', 'description', 'startquest', 'Material', 'sheath', 'MaxDurability', 'DisenchantID', 'RequiredDisenchantSkill']
irows, CLIENT_ITEMS = [], []
for i in PORT_ITEMS:
    r = IT[i]
    stats = [(r.get('stat_type%d' % k) or 0, r.get('stat_value%d' % k) or 0) for k in range(1, 11)]
    stats = [s for s in stats if s[1]]
    spells = []
    for k in range(1, 6):
        sid = r.get('spellid_%d' % k) or 0
        if sid == 13679:
            stats.append((36, 6))          # 1% haste at this level, as haste rating
        sid = SPELL_SWAP.get(sid, sid)
        if sid:
            assert sid in SPELLS, (i, sid)
            spells.append([sid, r.get('spelltrigger_%d' % k) or 0, r.get('spellcharges_%d' % k) or 0, float(r.get('spellppmrate_%d' % k) or 0),
                           r.get('spellcooldown_%d' % k) if r.get('spellcooldown_%d' % k) is not None else -1, r.get('spellcategory_%d' % k) or 0,
                           r.get('spellcategorycooldown_%d' % k) if r.get('spellcategorycooldown_%d' % k) is not None else -1])
    stats += [(0, 0)] * (10 - len(stats))
    spells += [[0, 0, 0, 0.0, -1, 0, -1]] * (5 - len(spells))
    disp = DISPLAY_FIX.get(i, r['display_id'])
    nm = u'%s %s' % (r['name'].replace("\\'", "'"), ITEM[i]) if i in ITEM else r['name']
    dis = r.get('disenchant_id') or 0
    src = r.get('start_quest') or 0
    row = [IID[i], r['class'], r.get('subclass') or 0, -1, nm, disp, r.get('quality') or 0, (r.get('flags') or 0) & 0x800, r.get('buy_count') or 1,
           r.get('buy_price') or 0, r.get('sell_price') or 0, r.get('inventory_type') or 0,
           -1 if r.get('allowable_class') in (None, -1, 32767) else r['allowable_class'], -1, r.get('item_level') or 1, r.get('required_level') or 0,
           r.get('max_count') or 0, r.get('stackable') or 1] + [s[0] for s in stats] + [s[1] for s in stats] + [
               float(r.get('dmg_min1') or 0), float(r.get('dmg_max1') or 0), r.get('dmg_type1') or 0, float(r.get('dmg_min2') or 0), float(r.get('dmg_max2') or 0), r.get('dmg_type2') or 0,
               r.get('armor') or 0, r.get('block') or 0, r.get('holy_res') or 0, r.get('fire_res') or 0, r.get('nature_res') or 0, r.get('frost_res') or 0, r.get('shadow_res') or 0,
               r.get('arcane_res') or 0, r.get('delay') or 0, r.get('ammo_type') or 0, float(r.get('range_mod') or 0)] + [x for s in spells for x in s] + [
                   r.get('bonding') or 0, (r.get('description') or '').strip('"'), QID.get(src, 0), r.get('material') or 0, r.get('sheath') or 0, r.get('max_durability') or 0,
                   dis, 1 if dis else -1]
    irows.append(row)
    CLIENT_ITEMS.append((IID[i], r['class'], r.get('subclass') or 0, -1, r.get('material') or 0, disp, r.get('inventory_type') or 0, r.get('sheath') or 0))
add('DELETE FROM `item_template` WHERE `entry` IN (%s);\n' % ids(IID.values()))
add(insert('item_template', icols, irows))

# ---------------------------------------------------------------- loot (creature, reference, skinning, pickpocket, strongbox)
LCOLS = ['Entry', 'Item', 'Reference', 'Chance', 'QuestRequired', 'LootMode', 'GroupId', 'MinCount', 'MaxCount', 'Comment']
REFS = {}
dropped = collections.Counter()


def convert(rows, entry, note):
    out, seen = [], set()
    for r in rows:
        ch, mc = r['ChanceOrQuestChance'], r['mincountOrRef']
        grp = r['groupid']
        if mc < 0:
            ref = ref_id(-mc)
            if ref is None:
                continue
            key = (ref, grp)
            if key in seen:
                continue
            seen.add(key)
            out.append([entry, ref, ref, float(abs(ch)), 0, 1, grp, 1, max(1, r['maxcount']), note])
        else:
            it = item_ref(r['item'])
            if it is None:
                dropped[r['item']] += 1
                continue
            quest = 1 if ch < 0 else 0
            g = 0 if quest else grp
            if (it, g) in seen:
                continue
            seen.add((it, g))
            out.append([entry, it, 0, float(abs(ch)), quest, 1, g, max(1, mc), max(max(1, mc), r['maxcount']), note])
    return out


def ref_id(tw_ref):
    if tw_ref not in REFS:
        REFS[tw_ref] = None
        rows = convert(LOOT['reference'].get(tw_ref, []), 9280000 + tw_ref, 'TWCG2A reference %d' % tw_ref)
        if rows:
            REFS[tw_ref] = rows
        else:
            return None
    return 9280000 + tw_ref if REFS[tw_ref] else None


CLOOT, SKIN, PICK = [], [], []
LOOTID, SKINID, PICKID = {}, {}, {}
for e in IDS:
    t = TM[e]
    if e == 883:
        continue
    for field, kind, dest, idmap in (('loot_id', 'creature', CLOOT, LOOTID), ('skinning_loot_id', 'skinning', SKIN, SKINID), ('pickpocket_loot_id', 'pickpocketing', PICK, PICKID)):
        lid = t.get(field)
        if not lid or e == 92133 and field == 'loot_id':          # the friendly ghost keeps no loot
            continue
        rows = convert(LOOT[kind].get(lid, []), CID[e], 'TWCG2A %s' % t['name'])
        if rows:
            dest.extend(rows)
            idmap[e] = CID[e]
RROWS = [r for v in REFS.values() if v for r in v]
BOX = convert(LOOT['gameobject'].get(2010860, []), STRONGBOX, "TWCG2A Kalanar's Strongbox")
assert BOX and all(r[4] == 1 for r in BOX)
log('loot rows: creature', len(CLOOT), 'reference', len(RROWS), 'in', sum(1 for v in REFS.values() if v), 'tables, skinning', len(SKIN), 'pickpocket', len(PICK))
log('loot items left out (Turtle-only shop/jewelcrafting/world items):', len(dropped), sorted(IT[i]['name'] for i in dropped if i in IT)[:12], '...')
allref = [9280000 + k for k in REFS]
for tbl, rows, entries in (('creature_loot_template', CLOOT, CID.values()), ('skinning_loot_template', SKIN, CID.values()),
                           ('pickpocketing_loot_template', PICK, CID.values()), ('reference_loot_template', RROWS, allref), ('gameobject_loot_template', BOX, [STRONGBOX])):
    add('DELETE FROM `%s` WHERE `Entry` IN (%s);\n' % (tbl, ids(e for e in entries if e != 883)))
    add(insert(tbl, LCOLS, rows))

# ---------------------------------------------------------------- immunities
masks = sorted({TM[e]['mechanic_immune_mask'] for e in IDS if TM[e]['mechanic_immune_mask']})
IMM = {m: 9290000 + k for k, m in enumerate(masks, 1)}
add('DELETE FROM `creature_immunities` WHERE `ID` IN (%s);\n' % ids(IMM.values()))
add(insert('creature_immunities', ['ID', 'SchoolMask', 'DispelTypeMask', 'MechanicsMask', 'Effects', 'Auras', 'ImmuneAoE', 'ImmuneChain', 'Comment'],
           [[IMM[m], 0, 0, m << 1, '', '', 0, 0, 'TWCG2A Crescent Grove'] for m in masks]))

# ---------------------------------------------------------------- creature templates
tcols = ['entry', 'name', 'subname', 'gossip_menu_id', 'minlevel', 'maxlevel', 'exp', 'faction', 'npcflag', 'speed_walk', 'speed_run', 'detection_range',
         'rank', 'dmgschool', 'DamageModifier', 'BaseAttackTime', 'RangeAttackTime', 'unit_class', 'unit_flags', 'type', 'lootid', 'pickpocketloot', 'skinloot',
         'mingold', 'maxgold', 'AIName', 'MovementType', 'HealthModifier', 'ManaModifier', 'ArmorModifier', 'ExperienceModifier', 'RegenHealth',
         'CreatureImmunitiesId', 'flags_extra', 'ScriptName']
trows, models, equips, taddon = [], [], [], []
EQ = newest(tw('creature_equip_template'))
HAS_EQUIP = set()
WITH_AI = set()
STRENGTH = []
HP_CAL, DMG_CAL = 0.92, 0.40
templates = [e for e in IDS if e != 883] + OUTSIDE
SMART_LISTS = {e for e in IDS if e != 883 and (TM[e]['spell_list_id'] in SPELLLIST or e in YELL)}
for e in templates:
    t = TM[e]
    lo, hi, uc = t['level_min'], t['level_max'], t['unit_class'] or 1
    base = [STATS[l, uc] for l in (lo, hi)]
    hp = (t['health_min'] + t['health_max']) / 2.0
    hm = hp / (sum(b['basehp0'] for b in base) / 2.0)
    mana = ((t.get('mana_min') or 0) + (t.get('mana_max') or 0)) / 2.0
    bmana = sum(b['basemana'] for b in base) / 2.0
    mm = mana / bmana if bmana and mana else 1.0
    ar = (t['armor'] or 0) / (sum(b['basearmor'] for b in base) / 2.0)
    att = t.get('base_attack_time') or 2000
    ap = t.get('attack_power') or 0
    swing = ((t['dmg_min'] + t['dmg_max']) / 2.0 + ap / 14.0 * att / 1000.0) * (t.get('dmg_multiplier') or 1)
    dbase = sum(b['damage_base'] for b in base) / 2.0
    dap = sum(b['attackpower'] for b in base) / 2.0
    dm = swing / ((1.25 * dbase + dap / 14.0) * att / 1000.0)
    # calibration: for the same stock monsters in Razorfen Kraul / Downs, Gnomeregan and Scarlet Monastery this server's
    # core hits for 0.39-0.42 of the Turtle database value and has 0.83-0.96 of its health
    hm, dm = hm * HP_CAL, dm * DMG_CAL
    swing, hp = swing * DMG_CAL, hp * HP_CAL
    outside = e in OUTSIDE
    if outside:
        hm, dm, ar = 3.0, 1.0, 1.0
    STRENGTH.append((e, t['name'], lo, hi, int(hp), int(round(swing)), att, round(hm, 3), round(dm, 3), round(ar, 3)))
    assert 0 < hm < 60 and 0 < dm < 60, (e, hm, dm)
    name = u'%s %s' % (t['name'].replace("\\'", "'"), NPC[e])
    ai = 'SmartAI' if e in SMART_LISTS else ''
    friendly_ghost = e in (92130, 92132)
    mt = t.get('movement_type') or 0
    trows.append([CID[e], name, (t.get('subname') or None), 0, lo, hi, 0, 35 if e == 91285 else t['faction'], 3 if outside else 0,
                  float(t.get('speed_walk') or 1), float(t.get('speed_run') or 1.14286), float(t.get('detection_range') or 20), 0 if outside else t['rank'], t.get('dmg_school') or 0,
                  dm, att, t.get('ranged_attack_time') or 2000, uc, 2 if outside else (t.get('unit_flags') or 0), t.get('type') or 0,
                  LOOTID.get(e, 0), PICKID.get(e, 0), SKINID.get(e, 0), t.get('gold_min') or 0, t.get('gold_max') or 0, ai, 0 if outside else mt,
                  hm, mm, ar, float(t.get('xp_multiplier') if t.get('xp_multiplier') is not None else 1), 1,
                  IMM.get(t['mechanic_immune_mask'], 0), 2 if friendly_ghost or outside else 0, ''])
    disp = [t.get('display_id%d' % k) for k in range(1, 5) if t.get('display_id%d' % k)]
    for idx, d in enumerate(disp):
        models.append([CID[e], idx, d, float(t.get('scale') or 1) or 1.0, 1.0])
    eq = t.get('equipment_id')
    if eq and eq in EQ:
        x = EQ[eq]
        items = [x.get(k) or 0 for k in ('equipentry1', 'equipentry2', 'equipentry3')] if 'equipentry1' in x else [x.get(k) or 0 for k in [c for c in x if c != 'entry' and c != 'patch'][:3]]
        items = [i if i in BASE_IT else 0 for i in items]
        if any(items):
            equips.append([CID[e], 1] + items)
            HAS_EQUIP.add(e)
    auras = str(t.get('auras') or '').strip()
    if auras and auras != 'None':
        assert all(int(a) in SPELLS for a in auras.split()), auras
        taddon.append([CID[e], auras])
own = [CID[e] for e in templates]
log('strength (entry, level, health, average hit, swing ms -> modifiers):')
for s in STRENGTH:
    log('  ', s)
add('DELETE FROM `creature_template` WHERE `entry` IN (%s);\n' % ids(own))
add(insert('creature_template', tcols, trows))
add('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);\n' % ids(own))
add(insert('creature_template_model', ['CreatureID', 'Idx', 'CreatureDisplayID', 'DisplayScale', 'Probability'], models))
add('DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%s);\n' % ids(own))
add(insert('creature_equip_template', ['CreatureID', 'ID', 'ItemID1', 'ItemID2', 'ItemID3'], equips))
add('DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);\n' % ids(own))
add(insert('creature_template_addon', ['entry', 'auras'], taddon))
ghost_deer = None

# ---------------------------------------------------------------- abilities (SmartAI) and lines
HEAL = {939: 80, 9839: 90, 14900: 80, 8941: 70}                          # spell -> cast when a friend is below this %
SELF = {8269, 18968, 9128, 11939, 13877, 11554}
POINTS = {6780: (145, 0, 0), 8941: (404, 40, 0), 9053: (63, 0, 0), 9839: (81, 0, 0), 11428: (0, 59, 0), 11778: (44, 0, 0),
          16583: (108, 0, 0), 25298: (495, 0, 0), 15667: (1, 0, 0)}
SUBST = {9907: 770, 15579: 19642}                                         # missing here -> the same ability under our id
MANA = {12745, 11981}
scols = ['entryorguid', 'source_type', 'id', 'link', 'event_type', 'event_phase_mask', 'event_chance', 'event_flags', 'event_param1', 'event_param2',
         'event_param3', 'event_param4', 'event_param5', 'event_param6', 'action_type', 'action_param1', 'action_param2', 'action_param3', 'action_param4',
         'action_param5', 'action_param6', 'target_type', 'target_param1', 'target_param2', 'target_param3', 'target_param4', 'target_x', 'target_y', 'target_z', 'target_o', 'comment']
srows, texts = [], []
count = collections.Counter()
for e in IDS:
    if e not in SMART_LISTS:
        continue
    t = TM[e]
    n_ = 0

    def row(ev, evp, act, actp, target, comment, flags=0, chance=100):
        global n_
        evp = list(evp) + [0] * (6 - len(evp))
        actp = list(actp) + [0] * (6 - len(actp))
        srows.append([CID[e], 0, len([r for r in srows if r[0] == CID[e]]), 0, ev, 0, chance, flags] + evp + [act] + actp + [target, 0, 0, 0, 0, 0.0, 0.0, 0.0, 0.0,
                                                                                                                     (u'TWCG2A %s - %s' % (t['name'], comment))[:250]])

    lst = SPELLLIST.get(t['spell_list_id'])
    for k in range(1, 9):
        if not lst or not lst.get('spellId_%d' % k):
            continue
        sid = lst['spellId_%d' % k]
        prob = lst.get('probability_%d' % k) or 100
        tgt = lst.get('castTarget_%d' % k) or 0
        cf = lst.get('castFlags_%d' % k) or 0
        i1, i2 = (lst.get('delayInitialMin_%d' % k) or 0) * 1000, (lst.get('delayInitialMax_%d' % k) or 0) * 1000
        r1, r2 = (lst.get('delayRepeatMin_%d' % k) or 0) * 1000, (lst.get('delayRepeatMax_%d' % k) or 0) * 1000
        i2, r2 = max(i1, i2), max(r1, r2)
        once = r2 == 0
        use = SUBST.get(sid, sid)
        assert use in SPELLS, (sid, use)
        flags = 0
        if cf & 0x01:
            flags |= 0x001
        if cf & 0x02:
            flags |= 0x002
        if cf & 0x20:
            flags |= 0x020
        if cf & 0x08:
            flags |= 0x040          # stay at range while the spell can be cast
        if use in MANA:
            flags |= 0x100
        bp = POINTS.get(sid)
        act, actp = (218, [use, flags] + list(bp)) if bp else (11, [use, flags])
        if sid in HEAL:
            row(74, [i1, i2, r1, r2, HEAL[sid], 40], act, actp, 7, 'heal %d' % use, 1 if once else 0, prob)
        else:
            if sid in SELF:
                target = 1
            else:
                target = {0: 2, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 15: 1, 17: 1}[tgt]
            row(0, [i1, i2, r1, r2], act, actp, target, 'cast %d' % use, 1 if once else 0, prob)
        count['ability'] += 1
    if e in YELL:
        names_ = {0: 'aggro', 1: 'death', 2: 'half health'}
        for g, (en, zh_) in sorted(YELL[e].items()):
            texts.append([CID[e], g, 0, u'%s\n%s' % (en, zh_), 14, 0, 100.0, 0, 0, 0, 0, 0, u'TWCG2A %s %s' % (t['name'], names_[g])])
            ev, evp, fl = {0: (4, [], 0), 1: (6, [], 0), 2: (2, [0, 50, 0, 0], 1)}[g]
            row(ev, evp, 1, [g], 1, names_[g] + ' line', fl)
add('DELETE FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` IN (%s);\n' % ids(own))
add(insert('smart_scripts', scols, srows))
add('DELETE FROM `creature_text` WHERE `CreatureID` IN (%s);\n' % ids(own))
add(insert('creature_text', ['CreatureID', 'GroupID', 'ID', 'Text', 'Type', 'Language', 'Probability', 'Emote', 'Duration', 'Sound', 'BroadcastTextId', 'TextRange', 'comment'], texts))
log('ability rows', count['ability'], 'smart rows', len(srows), 'lines', len(texts), 'creatures with scripts', len(SMART_LISTS))

# ---------------------------------------------------------------- spawns
spawns = sorted(CR, key=lambda r: r['guid']) + sorted(OUT_SPAWN, key=lambda r: r['id'])
add("SELECT COALESCE(MAX(`guid`), 0) INTO @c FROM `creature` WHERE `guid` < @spawn_limit AND NOT (`id1` IN (%s) AND `map` IN (1, 802));\n" % ids(set(CID.values())))
add("SELECT IF(@c + %d + 10000 < @spawn_limit, 'creature guid base OK', 'ABORT: no guid room, do not continue') AS creature_guid_check, @c AS creature_max;\n" % len(spawns))
mine = '`id1` IN (%s) AND `map` IN (1, 802)' % ids(v for v in set(CID.values()) if v != 883) + ' OR (`id1` = 883 AND `map` = 802)'
add('DELETE `a` FROM `creature_addon` `a` JOIN `creature` `c` ON `c`.`guid` = `a`.`guid` WHERE (`c`.%s);\n' % mine.replace(' OR (', ' OR (`c`.').replace(' AND `map`', ' AND `c`.`map`'))
add('DELETE FROM `creature` WHERE %s;\n' % mine)
ccols = ['guid', 'id1', 'map', 'spawnMask', 'phaseMask', 'equipment_id', 'position_x', 'position_y', 'position_z', 'orientation', 'spawntimesecs', 'wander_distance', 'curhealth', 'curmana', 'MovementType']
move = collections.defaultdict(list)
for r in tw('creature_movement'):
    move[r['id']].append(r)
addon_tw = {r['guid']: r for r in tw('creature_addon')}
crow, caddon, wps = [], [], []
paths = 0
for k, r in enumerate(spawns, 1):
    e = r['id']
    wd = float(r.get('wander_distance') or 0)
    mt = r.get('movement_type') or 0
    pts = sorted(move.get(r['guid'], []), key=lambda x: x['point'])
    if mt == 2 and pts:
        paths += 1
        path = 92800000 + paths
        caddon.append([Raw('@c + %d' % k), path, str(TM[e].get('auras') or '').replace('None', '')])
        for p_ in pts:
            wps.append([path, p_['point'], float(p_['position_x']), float(p_['position_y']), float(p_['position_z']), p_.get('waittime') or 0, 0])
    elif mt == 2:
        mt = 0
    if mt == 1 and wd <= 0:
        mt = 0
    if e in OUTSIDE:
        mt, wd = 0, 0.0
    crow.append([Raw('@c + %d' % k), CID[e], r['map'], 1, 1, 1 if e in HAS_EQUIP else 0, float(r['position_x']), float(r['position_y']), float(r['position_z']),
                 float(r['orientation']), r.get('spawntimesecsmin') or 7200, wd if mt == 1 else 0.0, 1, 0, mt])
add(insert('creature', ccols, crow))
if paths:
    add('DELETE FROM `waypoint_data` WHERE `id` BETWEEN 92800001 AND 92800099;\n')
    add(insert('waypoint_data', ['id', 'point', 'position_x', 'position_y', 'position_z', 'delay', 'move_type'], wps))
    add(insert('creature_addon', ['guid', 'path_id', 'auras'], caddon))
log('creature spawns', len(crow), 'waypoint paths', paths)

# ---------------------------------------------------------------- objects: strongbox and herbs
GO = [r for r in tw('gameobject') if r['map'] == 802 and r['id'] in (1621, 2041, 2010860)]
add('DELETE FROM `gameobject_template` WHERE `entry` = %d;\n' % STRONGBOX)
add(insert('gameobject_template', ['entry', 'type', 'displayId', 'name', 'size', 'Data0', 'Data1', 'Data2', 'Data3'],
           [[STRONGBOX, 3, 259, u"Kalanar's Strongbox 卡拉纳的保险箱", 1.0, 43, STRONGBOX, 0, 1]]))
add("DELETE FROM `gameobject` WHERE `Comment` LIKE 'TWCG2A %';\n")
add("SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;\n")
add("SELECT IF(@o + %d + 10000 < @spawn_limit, 'object guid base OK', 'ABORT: no guid room, do not continue') AS object_guid_check, @o AS object_max;\n" % len(GO))
gcols = ['guid', 'id', 'map', 'spawnMask', 'phaseMask', 'position_x', 'position_y', 'position_z', 'orientation', 'rotation0', 'rotation1', 'rotation2', 'rotation3', 'spawntimesecs', 'animprogress', 'state', 'Comment']
grow = []
for k, r in enumerate(sorted(GO, key=lambda r: r['guid']), 1):
    o = float(r['orientation'])
    grow.append([Raw('@o + %d' % k), STRONGBOX if r['id'] == 2010860 else r['id'], 802, 1, 1, float(r['position_x']), float(r['position_y']), float(r['position_z']), o,
                 0.0, 0.0, math.sin(o / 2), math.cos(o / 2), max(300, r.get('spawntimesecsmin') or 300), 100, 1, 'TWCG2A %s' % r['id']])
add(insert('gameobject', gcols, grow))
log('objects', len(grow))

# ---------------------------------------------------------------- quests
qx = open(J(SRV, 'QuestXP.dbc'), 'rb').read()
n, nf, rs, ss = dbc(qx)
QXP = {struct.unpack_from('<I', qx, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, qx, 20 + i * rs)[1:] for i in range(n)}
qrel = {k: tw(k) for k in ('creature_questrelation', 'creature_involvedrelation')}
NPCQ = dict(CID)
NPCQ.update({4218: 4218, 11720: 11720, 11749: 11749})
qcols = ['ID', 'QuestType', 'QuestLevel', 'MinLevel', 'QuestSortID', 'QuestInfoID', 'AllowableRaces', 'RewardXPDifficulty', 'RewardMoney', 'Flags', 'StartItem',
         'RewardItem1', 'RewardAmount1'] + [c % i for i in range(1, 7) for c in ('RewardChoiceItemID%d', 'RewardChoiceItemQuantity%d')] + [
             'RewardFactionID1', 'RewardFactionValue1', 'RewardFactionOverride1', 'LogTitle', 'LogDescription', 'QuestDescription', 'QuestCompletionLog',
             'RequiredNpcOrGo1', 'RequiredNpcOrGoCount1'] + [c % i for i in range(1, 3) for c in ('RequiredItemId%d', 'RequiredItemCount%d')]
qrows, qaddon, qoffer, qreq, starters, enders = [], [], [], [], [], []
clean = lambda s: (s or '').replace("\\'", "'").replace('\\"', '"')
for qn in QUESTS:
    t = QT[qn]
    lvl = t['QuestLevel']
    xp = t.get('RewXP') or 0
    diff = min(range(len(QXP[lvl])), key=lambda d: abs(QXP[lvl][d] - xp)) if xp else 0
    title, obj, det, prog, done = QUEST[qn]
    en_title, en_obj, en_det = clean(t['Title']), clean(t['Objectives']), clean(t['Details'])
    ch = [(IID.get(t.get('RewChoiceItemId%d' % i)), t.get('RewChoiceItemCount%d' % i)) for i in range(1, 7)]
    ch = [(a, b) for a, b in ch if t and a] + [(0, 0)] * 6
    fixed = t.get('RewItemId1')
    if fixed:
        assert fixed in IID, (qn, fixed)
    kill = t.get('ReqCreatureOrGOId1') or 0
    req = [(IID[t['ReqItemId%d' % i]], t['ReqItemCount%d' % i]) if t.get('ReqItemId%d' % i) else (0, 0) for i in range(1, 3)]
    assert not t.get('ReqItemId3') and not t.get('ReqCreatureOrGOId2')
    faction, value = t.get('RewRepFaction1') or 0, t.get('RewRepValue1') or 0
    src = t.get('SrcItemId') or 0
    src = item_ref(src) or 0
    qrows.append([QID[qn], 2, lvl, t['MinLevel'] or (lvl - 4), 16110, t.get('Type') or 0, 0, diff, max(0, t.get('RewOrReqMoney') or 0), (t.get('QuestFlags') or 0) & 8, src,
                  IID.get(fixed, 0), 1 if fixed else 0] + [x for p_ in ch[:6] for x in p_] + [
                      faction, 0, value * 100, u'%s %s' % (title, en_title), u'%s\n%s' % (obj, en_obj), u'%s\n\n%s' % (det, en_det), u'回去复命 Return',
                      CID[kill] if kill else 0, t.get('ReqCreatureOrGOCount1') or 0] + [x for p_ in req for x in p_])
    prev = t.get('PrevQuestId') or 0
    qaddon.append([QID[qn], QID.get(prev, 0), 0])
    qoffer.append([QID[qn], u'%s\n\n%s' % (done, clean(t.get('OfferRewardText')))])
    qreq.append([QID[qn], u'%s\n%s' % (prog, clean(t.get('RequestItemsText')))])
    s = [NPCQ[r['id']] for r in qrel['creature_questrelation'] if r['quest'] == qn]
    f = [NPCQ[r['id']] for r in qrel['creature_involvedrelation'] if r['quest'] == qn]
    assert len(s) == 1 and len(f) == 1, (qn, s, f)
    starters.append([s[0], QID[qn]])
    enders.append([f[0], QID[qn]])
    log('quest', QID[qn], en_title, 'level', lvl, 'xp', xp, '->', QXP[lvl][diff], 'giver', s[0], 'ender', f[0], 'prev', QID.get(prev, 0))
for tbl in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    add('DELETE FROM `%s` WHERE `ID` IN (%s);\n' % (tbl, ids(QID.values())))
add(insert('quest_template', qcols, qrows))
add(insert('quest_template_addon', ['ID', 'PrevQuestID', 'SpecialFlags'], qaddon))
add(insert('quest_offer_reward', ['ID', 'RewardText'], qoffer))
add(insert('quest_request_items', ['ID', 'CompletionText'], qreq))
add('DELETE FROM `creature_queststarter` WHERE `quest` IN (%s);\n' % ids(QID.values()))
add(insert('creature_queststarter', ['id', 'quest'], starters))
add('DELETE FROM `creature_questender` WHERE `quest` IN (%s);\n' % ids(QID.values()))
add(insert('creature_questender', ['id', 'quest'], enders))
add('UPDATE `creature_template` SET `npcflag` = `npcflag` | 2 WHERE `entry` IN (4218, 11720, 11749);\n')

# ---------------------------------------------------------------- level gate, bigger portal, box trigger over the whole cave mouth
GATE = (1689.8, -1272.7)
BOXSIZE = (5.0, 20.0, 14.0)
TRIG_Z = 166.0
add("DELETE FROM `dungeon_access_template` WHERE `map_id` = 802;\n")
add("SELECT COALESCE(MAX(`id`), 0) + 1 INTO @d FROM `dungeon_access_template`;\n")
add("INSERT INTO `dungeon_access_template` (`id`, `map_id`, `difficulty`, `min_level`, `max_level`, `min_avg_item_level`, `comment`) VALUES (@d, 802, 0, 32, 0, 0, 'Crescent Grove (TWCG2A)');\n")
add("UPDATE `areatrigger` SET `x` = %s, `y` = %s, `z` = %s, `radius` = 0, `length` = %s, `width` = %s, `height` = %s, `orientation` = 0 WHERE `entry` = 9402;\n" % (q(GATE[0]), q(GATE[1]), q(TRIG_Z), q(BOXSIZE[0]), q(BOXSIZE[1]), q(BOXSIZE[2])))
add("UPDATE `gameobject_template` SET `size` = 1.7 WHERE `entry` = 9128610;\n")
add("UPDATE `gameobject` SET `position_x` = %s, `position_y` = %s, `position_z` = 161.8, `orientation` = 3.14159, `rotation2` = 1, `rotation3` = 0 WHERE `id` = 9128610 AND `Comment` = 'TWCG1A portal entrance';\n" % (q(GATE[0]), q(GATE[1])))

head = (u'-- TWCG2A V1 (2026-11-30, Claude) - candidate. Crescent Grove content: monsters, boss abilities, loot, quests, level 32 gate,\n'
        u'-- bigger entrance portal. Needs TWCG1A (V1 + V3). Stop worldserver, run on the WORLD database, start again. Safe to run twice.\n'
        u'SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;\n')
tail = (u'SELECT (SELECT COUNT(*) FROM `creature` WHERE `map` = 802) AS grove_spawns_must_be_%d,\n'
        u'       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s)) AS templates_must_be_%d,\n'
        u'       (SELECT COUNT(*) FROM `item_template` WHERE `entry` IN (%s)) AS items_must_be_%d,\n'
        u'       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s)) AS quests_must_be_%d,\n'
        u'       (SELECT COUNT(*) FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` IN (%s)) AS scripts_must_be_%d,\n'
        u'       (SELECT COUNT(*) FROM `areatrigger` WHERE `entry` = 9402 AND `width` = 20) AS doorway_must_be_1;\n') % (
            len(CR), ids(own), len(own), ids(IID.values()), len(IID), ids(QID.values()), len(QID), ids(own), len(srows))
SQLTEXT = head + ''.join(SQL) + tail
open(J(OUT, '01_world_twcg2a_v1.sql'), 'wb').write(SQLTEXT.encode('utf-8'))

undo = [u'-- TWCG2A V1 undo. Stop worldserver, run on the WORLD database. Removes the content and restores the V3 doorway.\nSET NAMES utf8mb4;\n']
u = undo.append
u('DELETE `a` FROM `creature_addon` `a` JOIN `creature` `c` ON `c`.`guid` = `a`.`guid` WHERE (`c`.%s);\n' % mine.replace(' OR (', ' OR (`c`.').replace(' AND `map`', ' AND `c`.`map`'))
u('DELETE FROM `creature` WHERE %s;\n' % mine)
u('DELETE FROM `waypoint_data` WHERE `id` BETWEEN 92800001 AND 92800099;\n')
for tbl, col, v in (('creature_template', 'entry', own), ('creature_template_model', 'CreatureID', own), ('creature_equip_template', 'CreatureID', own),
                    ('creature_template_addon', 'entry', own), ('creature_text', 'CreatureID', own), ('creature_immunities', 'ID', IMM.values()),
                    ('item_template', 'entry', IID.values()), ('creature_loot_template', 'Entry', own), ('skinning_loot_template', 'Entry', own),
                    ('pickpocketing_loot_template', 'Entry', own), ('reference_loot_template', 'Entry', allref), ('gameobject_loot_template', 'Entry', [STRONGBOX]),
                    ('gameobject_template', 'entry', [STRONGBOX]), ('quest_template', 'ID', QID.values()), ('quest_template_addon', 'ID', QID.values()),
                    ('quest_offer_reward', 'ID', QID.values()), ('quest_request_items', 'ID', QID.values()), ('creature_queststarter', 'quest', QID.values()),
                    ('creature_questender', 'quest', QID.values())):
    u('DELETE FROM `%s` WHERE `%s` IN (%s);\n' % (tbl, col, ids(v)))
u('DELETE FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` IN (%s);\n' % ids(own))
u("DELETE FROM `gameobject` WHERE `Comment` LIKE 'TWCG2A %';\n")
u("DELETE FROM `dungeon_access_template` WHERE `map_id` = 802;\n")
u("UPDATE `areatrigger` SET `x` = 1689.78, `y` = -1272.15, `z` = 161.678, `radius` = 3.5, `length` = 0, `width` = 0, `height` = 0 WHERE `entry` = 9402;\n")
u("UPDATE `gameobject_template` SET `size` = 1 WHERE `entry` = 9128610;\n")
u("UPDATE `gameobject` SET `position_x` = 1689.78, `position_y` = -1272.15, `position_z` = 161.678, `orientation` = 2.96471, `rotation2` = 0.996092, `rotation3` = 0.088326 WHERE `id` = 9128610 AND `Comment` = 'TWCG1A portal entrance';\n")
u('-- npcflag 2 added to 4218, 11720, 11749 is left in place (they are quest givers in stock data).\n')
open(J(OUT, '02_undo_world_twcg2a_v1.sql'), 'wb').write(''.join(undo).encode('utf-8'))

# ---------------------------------------------------------------- DBC: Item (server and client), AreaTrigger (client)


def add_items(raw):
    n, nf, rs, ss = dbc(raw)
    assert nf == 8 and rs == 32
    have = {struct.unpack_from('<I', raw, 20 + i * rs)[0] for i in range(n)}
    assert not have & set(IID.values()), 'item ids already present'
    rows = b''.join(struct.pack('<IIIiIIII', *r) for r in CLIENT_ITEMS)
    new = struct.pack('<4sIIII', b'WDBC', n + len(CLIENT_ITEMS), nf, rs, ss) + raw[20:20 + n * rs] + rows + raw[20 + n * rs:]
    dbc(new)
    return new


sitem = open(J(SRV, 'Item.dbc'), 'rb').read()
ci = dict(carriers('DBFilesClient' + B + 'Item.dbc'))
citem = ci['Patch-XA.mpq']
cat = dict(carriers('DBFilesClient' + B + 'AreaTrigger.dbc'))['Patch-X.mpq']
assert hashlib.sha256(cat).hexdigest()[:16] == '8b95cab3a7535c18', 'live trigger table is not the V4 output'
n, nf, rs, ss = dbc(cat)
nat = bytearray(cat)
hit = 0
for i in range(n):
    o = 20 + i * rs
    if struct.unpack_from('<I', cat, o)[0] == 9402:
        struct.pack_into('<8f', nat, o + 8, GATE[0], GATE[1], TRIG_Z, 0.0, BOXSIZE[0], BOXSIZE[1], BOXSIZE[2], 0.0)
        hit += 1
assert hit == 1 and sum(cat[20 + i * rs:20 + (i + 1) * rs] != bytes(nat)[20 + i * rs:20 + (i + 1) * rs] for i in range(n)) == 1
zitem = open(J(SRV, 'zhCN', 'Item.dbc'), 'rb').read()
TABLES = {'client_xa_Item.dbc': (citem, add_items(citem)), 'server_Item.dbc': (sitem, add_items(sitem)), 'server_zhCN_Item.dbc': (zitem, add_items(zitem)), 'client_x_AreaTrigger.dbc': (cat, bytes(nat))}
for k, (a, b) in TABLES.items():
    open(J(OUT, k), 'wb').write(b)
    open(J(OUT, 'old_' + k), 'wb').write(a)
    log(k, hashlib.sha256(a).hexdigest()[:16], '->', hashlib.sha256(b).hexdigest()[:16])

# ---------------------------------------------------------------- boss list on the M map (YssBossLoot)
ADD = r'C:\000ref\WarcraftXL试装_client\Interface\AddOns\YssBossLoot\Data\RebornDungeons.lua'
old_lua = open(ADD, 'rb').read()
assert b'Crescent Grove' not in old_lua
LEFT, RIGHT, TOP, BOTTOM = 1207.7, -1435.5, 883.0, -868.2
BOSSES = [(92128, u'Warden Liferoot'), (92129, u'Warden Treeshade'), (92105, u"Elder 'One Eye'"), (92106, u'Elder Blackmaw'), (92107, u'Grovetender Engryss'),
          (92109, u'Keeper Ranathos'), (92108, u"High Priestess A'lathea"), (92111, u'Fenektis the Deceiver'), (92110, u'Master Raxxieth')]
pos, loot = [], []
for e, en in BOSSES:
    s = [r for r in CR if r['id'] == e]
    assert len(s) >= 1, en
    fx = (LEFT - s[0]['position_y']) / (LEFT - RIGHT)
    fy = (TOP - s[0]['position_x']) / (TOP - BOTTOM)
    assert 0 < fx < 1 and 0 < fy < 1, (en, fx, fy)
    pos.append((en, int(round(fx * 10000)), int(round(fy * 10000))))
    drops = collections.OrderedDict()
    for r in LOOT['creature'][TM[e]['loot_id']]:
        ch, mc = r['ChanceOrQuestChance'], r['mincountOrRef']
        if mc < 0:
            rows = LOOT['reference'].get(-mc, [])
            zero = [x for x in rows if x['ChanceOrQuestChance'] == 0 and item_ref(x['item'])]
            for x in rows:
                it = item_ref(x['item']) if x['mincountOrRef'] > 0 else None
                if it and x['item'] in IID and IT[x['item']]['class'] in (2, 4):
                    drops[it] = abs(x['ChanceOrQuestChance']) * abs(ch) / 100.0
        else:
            it = item_ref(r['item'])
            if it and r['item'] in IID and IT[r['item']]['class'] in (2, 4):
                drops[it] = abs(ch)
    assert drops, en
    loot.append((en, u','.join(u'%d:%d' % (i, max(1, int(round(c * 100)))) for i, c in drops.items())))
    log('M map', en, pos[-1][1:], 'items', len(drops))
lua = [u'', u'-- TWCG2A (2026-11-30, Claude): Turtle WoW dungeons on the map boss list. Generated.', u'do',
       u'\tlocal name = "Crescent Grove"', u'\tlocal ext = "乌龟服副本"', u'\tif not YssBossLoot.MapLevels.Dungeon[ext] then',
       u'\t\ttable.insert(YssBossLoot.Ext, ext)', u'\t\tYssBossLoot.MapLevels.Dungeon[ext] = {}', u'\tend',
       u'\tYssBossLoot.MapLevels.Dungeon[ext][name] = "32|38"', u'\tYssBossLoot.IDs.Dungeon[name] = 1265', u'\tYssBossLoot.IDs.rDungeon[1265] = name',
       u"\tYssBossLoot.IDs.type[1265] = 'Dungeon'", u'\tYssBossLoot.Levels.Dungeon[name] = 0', u'\tYssBossLoot.Bosses.Dungeon[name] = {']
for en, x, y in pos:
    lua.append(u'\t\t["%s"] = "0:%d:%d",' % (en, x, y))
lua += [u'\t}', u'\tlocal zh = YssBossLoot.ZoneZhCN', u'\tif zh then zh[name] = "新月林地" end', u'\tlocal bz = YssBossLoot.BossZhCN', u'\tif bz then']
for e, en in BOSSES:
    lua.append(u'\t\tbz["%s"] = "%s"' % (en, NPC[e]))
lua += [u'\tend', u'\tlocal data = LibStub("LibInstanceLootData_data-1.0.01", true)', u'\tif data and data.Loot and data.Loot.Dungeon then',
        u'\t\tdata.Loot.Dungeon[name] = {', u'\t\t\t["SortedBossList"] = "%s|",' % u'|'.join(en for _, en in BOSSES)]
for en, s in loot:
    lua.append(u'\t\t\t["%s"] = "1@%s",' % (en, s))
lua += [u'\t\t}', u'\tend', u'end', u'']
nl = b'\r\n' if b'\r\n' in old_lua else b'\n'
new_lua = old_lua.rstrip(b'\r\n') + nl + nl.join(x.encode('utf-8') for x in lua)
open(J(OUT, 'RebornDungeons.lua'), 'wb').write(new_lua)
open(J(OUT, 'old_RebornDungeons.lua'), 'wb').write(old_lua)
log('RebornDungeons.lua', hashlib.sha256(old_lua).hexdigest()[:16], '->', hashlib.sha256(new_lua).hexdigest()[:16])

pickle.dump({'CID': CID, 'IID': IID, 'QID': QID, 'own': own, 'allref': allref, 'IMM': IMM, 'STRONGBOX': STRONGBOX,
             'displays': sorted({m[2] for m in models}), 'spawns': len(CR), 'srows': len(srows), 'dropped': dict(dropped)}, open(J(OUT, 'meta.pkl'), 'wb'))
open(J(OUT, 'build.log'), 'wb').write((u'\n'.join(LOG) + u'\n').encode('utf-8'))
