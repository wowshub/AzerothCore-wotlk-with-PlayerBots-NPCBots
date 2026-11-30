# -*- coding: utf-8 -*-
"""ZEPHQ1: stock stand-ins from the 3.3.5 base database: blood elf looks, class trainers, vendor lists, object looks."""
import io, os, re, sys, struct, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
CODE = os.path.join(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
SRV = os.path.join(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend', 'Data', 'dbc')
TOKEN = re.compile(r"'(?:[^'\\]|\\.|'')*'|[^,]+")


def table(t):
    s = open(os.path.join(CODE, t + '.sql'), encoding='utf-8', errors='replace').read()
    head = s[s.index('CREATE TABLE'):s.index(') ENGINE')]
    cols = re.findall(r'^\s+`(\w+)`\s', head, re.M)
    for line in s[s.index('INSERT INTO'):].split('\n'):
        line = line.strip()
        if line.startswith('(') and (line.endswith('),') or line.endswith(');')):
            v = [x.strip().strip("'") for x in TOKEN.findall(line[1:-2])]
            if len(v) == len(cols):
                yield dict(zip(cols, v))


ct = {int(r['entry']): r for r in table('creature_template')}
models = collections.defaultdict(list)
for r in table('creature_template_model'):
    models[int(r['CreatureID'])].append(int(r['CreatureDisplayID']))
b = open(os.path.join(SRV, 'CreatureDisplayInfo.dbc'), 'rb').read()
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
cdi = {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(n)}
b = open(os.path.join(SRV, 'CreatureDisplayInfoExtra.dbc'), 'rb').read()
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
cdx = {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(n)}
look = collections.defaultdict(list)
for e, r in ct.items():
    name = r['name']
    for d in models.get(e, []):
        if d in cdi and cdi[d][3] in cdx and cdx[cdi[d][3]][1] == 10:
            for kind, pat in (('ranger', r'Ranger|Farstrider'), ('wretched', r'Wretched'), ('citizen', r'Magist|Apprentice|Julia Sunstriker|Jesthenis|Eversong|Sunstrider|Silvermoon Citizen|Innkeeper|Merchant|Trainer')):
                if re.search(pat, name):
                    look[kind, cdx[cdi[d][3]][2]].append((d, e, name))
for k in sorted(look):
    print(k, len(look[k]), [(d, n) for d, e, n in look[k][:10]])
names = {'warrior': 'Delios Silverblade', 'paladin': 'Jesthenis Sunstriker', 'hunter': 'Ranger Sallina', 'rogue': 'Pathstalker Kariel', 'priest': 'Matron Arena', 'mage': 'Julia Sunstriker', 'warlock': 'Summoner Teli\'Larien'}
trainer = {int(r['CreatureId']): int(r['TrainerId']) for r in table('creature_default_trainer')}
for e in sorted(trainer):
    r = ct.get(e)
    if r and (r['name'] in names.values() or e in (911, 925, 895, 915, 375, 198, 459, 3597, 17089, 17212, 17204, 3036)):
        print('trainer', e, r['name'], r.get('subname'), 'trainer id', trainer[e])
want = collections.Counter()
for r in table('creature_default_trainer'):
    e = int(r['CreatureId'])
    s = ct.get(e, {}).get('subname', '')
    if s in ('Warrior Trainer', 'Paladin Trainer', 'Hunter Trainer', 'Rogue Trainer', 'Priest Trainer', 'Shaman Trainer', 'Mage Trainer', 'Warlock Trainer', 'Druid Trainer'):
        want[s, int(r['TrainerId'])] += 1
for k, c in sorted(want.items(), key=lambda t: (t[0][0], -t[1])):
    print('  class', k, c)
vend = collections.defaultdict(list)
for r in table('npc_vendor'):
    if int(r['entry']) in (152, 151, 1213, 78, 6374, 829, 1257, 74, 54, 58, 3590, 836):
        vend[int(r['entry'])].append(int(r['item']))
for e, v in vend.items():
    print('vendor', e, ct.get(e, {}).get('name'), ct.get(e, {}).get('subname'), len(v), v[:14])
qt = {int(r['ID']): r for r in table('quest_template') if int(r['ID']) in (21, 33, 5261, 18, 54, 62, 76, 239)}
for i, r in qt.items():
    print('quest', i, r.get('LogTitle'), 'choice', [r.get('RewardChoiceItemID%d' % k) for k in range(1, 7) if r.get('RewardChoiceItemID%d' % k) not in ('0', None)],
          'given', [r.get('RewardItem%d' % k) for k in range(1, 5) if r.get('RewardItem%d' % k) not in ('0', None)])
g = open(os.path.join(SRV, 'GameObjectDisplayInfo.dbc'), 'rb').read()
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', g)
st = g[20 + n * rs:]
for i in range(n):
    d, off = struct.unpack_from('<II', g, 20 + i * rs)
    p = st[off:st.find(b'\0', off)].decode('latin1')
    if d < 9000 and re.search(r'crystal|leyline|ley_line|arcane.*node|mana.*crystal', p, re.I) and re.search(r'northrend|expansion01|bloodelf|nightelf|arcane|crystal0|blue', p, re.I):
        print('go', d, p)
