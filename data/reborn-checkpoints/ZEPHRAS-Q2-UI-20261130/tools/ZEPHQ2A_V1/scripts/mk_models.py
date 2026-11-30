# -*- coding: utf-8 -*-
"""Derive q2/models.py from batch 1's model importer (only the lists differ)."""
s = open(r'D:\_zsdc\forever\q1\models.py', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a))
    s = s.replace(a, b)


rep(u'"""ZEPHQ1 creature models', u'"""ZEPHQ2 creature models')
rep(r"W = r'D:\_zsdc\forever\q1'", r"W = r'D:\_zsdc\forever\q2'")
a = s.index("L = pickle.load(open(J(W, 'looks.pkl')")
b = s.index("STATE = J(W, 'state.pkl')")
s = s[:a] + r'''P = pickle.load(open(J(W, 'region.pkl'), 'rb'))
S = pickle.load(open(J(W, 'sel.pkl'), 'rb'))
M1 = pickle.load(open(r'D:\_zsdc\forever\q1\models.pkl', 'rb'))
B1 = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
#   looks shown by a stock display instead: the crab with a new skin, two small pets
SUB = {139449, 144905, 136594}
looks = {}
for e in S['keep']:
    if e in S['own1']:
        continue
    for d, sc in P['md'][e][:4]:
        v = P['looks'].get(d)
        if v and not v['extra'] and d > 32000 and d not in SUB and d not in B1['display']:
            looks[d] = v
#   model file -> short folder/file name used in the client (new in this batch)
NAMES = {1721534: 'Construct', 2029316: 'Flutterfly', 5789476: 'Skyhopper', 7581774: 'Shriekling', 7581788: 'Sprite', 7581792: 'Lightning', 7704354: 'GaleSteed',
         7704356: 'SwiftSteed', 7749919: 'Prideclaw', 7749924: 'Cloudrunner', 7811194: 'Galestrider', 7926156: 'Vortex'}
FOLDER = dict(M1['names'])
FOLDER.update(NAMES)
assert {v['fid'] for v in looks.values()} <= set(FOLDER), {v['fid'] for v in looks.values()} - set(FOLDER)
assert not set(NAMES) & set(M1['names'])
''' + s[b:]
rep("lst = J(FW, 'list_q1.txt')", "lst = J(FW, 'list_q2.txt')")
rep("tex = {t for v in looks.values() for t in v['tex'] if t}", "tex = {t for v in looks.values() for t in v['tex'] if t and t not in M1['texname']}")
rep("""texname = {}
for d, v in looks.items():
    for t in v['tex']:
        if t and t not in texname:
            n = NAMES[v['fid']]""", """texname = dict(M1['texname'])
for d, v in sorted(looks.items()):
    for t in v['tex']:
        if t and t not in texname:
            n = FOLDER[v['fid']]""")
rep("names += ['Creature/Zephras%s/%s.blp' % (NAMES[looks[d]['fid']], texname[t]) for d, v in looks.items() for t in v['tex'] if t]",
    "names += ['Creature/Zephras%s/%s.blp' % (FOLDER[v['fid']], texname[t]) for d, v in looks.items() for t in v['tex'] if t and t not in M1['texname']]")
rep("""    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]""", """    lo = [min((p[k] for p in pts), default=-0.5) for k in range(3)]
    hi = [max((p[k] for p in pts), default=0.5) for k in range(3)]
    print('%-12s vertices %d' % (name, nv))""")
rep("pickle.dump(dict(looks=looks, info=info, names=NAMES,", "allinfo = dict(M1['info'])\nallinfo.update(info)\npickle.dump(dict(looks=looks, info=allinfo, names=NAMES, folder=FOLDER,")
open(r'D:\_zsdc\forever\q2\models.py', 'w', encoding='utf-8').write(s)
print('written')
