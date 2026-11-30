# -*- coding: utf-8 -*-
"""Read only: for every Gilneas creature we ship, compare race/sex/model of our displays (live server tables) with the retail look."""
import io, os, sys, re, glob, struct, csv, pickle, collections

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join
S = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'


def table(n):
    b = open(J(S, n), 'rb').read()
    _, c, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    sb = b[20 + c * rs:]
    return {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(c)}, lambda o: sb[o:sb.index(b'\0', o)].decode('utf-8', 'replace')


cdi, cs = table('CreatureDisplayInfo.dbc')
md, ms = table('CreatureModelData.dbc')
ex, xs = table('CreatureDisplayInfoExtra.dbc')


def ours(d):
    r = cdi.get(d)
    if not r:
        return ('missing', None, None, '')
    model = ms(md[r[1]][2]).split('\\')[-1] if r[1] in md else '?'
    x = ex.get(r[3])
    return (model, x and x[1], x and x[2], x and xs(x[20]) or cs(r[6]))


rows = lambda n: {r['ID']: r for r in csv.DictReader(open(r'D:\_zsdc\wago_ach\data\%s.csv' % n, encoding='utf-8-sig'))}
rd_, rx = rows('CreatureDisplayInfo'), rows('CreatureDisplayInfoExtra')


def retail(d):
    r = rd_.get(str(d))
    if not r:
        return (None, None)
    x = rx.get(r['ExtendedDisplayInfoID'])
    return (x and int(x['DisplayRaceID']), x and int(x['DisplaySexID']))


# retail displays per creature, from every batch extract
want = collections.defaultdict(list)
for p in glob.glob(r'D:\_zsdc\gil\*\data.pkl') + glob.glob(r'D:\_zsdc\gil\*.pkl'):
    try:
        D = pickle.load(open(p, 'rb'))
        for m in D['world']['creature_template_model']:
            if int(m['CreatureDisplayID']) not in want[int(m['CreatureID'])]:
                want[int(m['CreatureID'])].append(int(m['CreatureDisplayID']))
    except Exception:
        pass
shown = collections.OrderedDict()
files = sorted(glob.glob(r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate2026112[6-9]\*阶段GIL*\*\*.sql'), key=os.path.getmtime)
for p in files:
    if re.search(r'undo|撤销|check', p):
        continue
    s = open(p, encoding='utf-8', errors='replace').read()
    stage = re.search(r'阶段([A-Z0-9]+)', p).group(1)
    a = s.find('INSERT INTO `creature_template_model`')
    while a >= 0:
        cols = re.findall(r'`(\w+)`', s[a:s.find('VALUES', a)])[1:]
        body = s[a:s.find(';\n', a)]
        for t in re.findall(r'^\((.*?)\),?$', body, re.M):
            v = dict(zip(cols, [x.strip() for x in t.split(',')]))
            e = int(v['CreatureID'])
            if e not in shown or shown[e][0] != stage:
                shown[e] = (stage, [])
            shown[e][1].append(int(v['CreatureDisplayID']))
        a = s.find('INSERT INTO `creature_template_model`', a + 10)
names = {}
for p in files:
    s = open(p, encoding='utf-8', errors='replace').read()
    a = s.find('INSERT INTO `creature_template_locale`')
    for e, n in re.findall(r"^\((\d+), 'zhCN', '((?:[^']|'')*)'", s[a:s.find(';\n', a)] if a >= 0 else '', re.M):
        names[int(e)] = n
print('creatures with a model row', len(shown), '| retail displays known for', sum(1 for e in shown if e in want))
bad = []
for e, (stage, ds) in shown.items():
    rl = [retail(d) for d in want.get(e, [])]
    for d in ds:
        model, race, sex, tex = ours(d)
        wraces = {r for r, _ in rl if r}
        wsex = {s_ for r, s_ in rl if r}
        flag = ''
        if model == 'missing':
            flag = 'MISSING'
        elif wraces:
            if race is None:
                flag = 'retail is a character look, ours is a creature model' if 'worgen' not in model.lower() else ''
            elif race not in wraces:
                flag = 'RACE %s != retail %s' % (race, sorted(wraces))
            elif sex not in wsex:
                flag = 'SEX %s != retail %s' % (sex, sorted(wsex))
        if flag:
            bad.append((stage, e, names.get(e, ''), d, model, race, sex, want.get(e), flag))
for b in bad:
    print(b)
print('flagged', len(bad))
print('\nbatch 5 stock picks:')
for d in (1738, 1737, 1739, 1648, 1666, 2855, 21956, 21957, 21958, 21746, 1692, 3330, 80, 257, 338, 5554, 24812, 23884, 1590, 1588, 2858, 4618):
    print(d, ours(d))
