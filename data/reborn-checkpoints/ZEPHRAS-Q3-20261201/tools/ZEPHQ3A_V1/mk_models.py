# -*- coding: utf-8 -*-
"""Derive q3/models.py from batch two's model importer (only the lists differ)."""
s = open(r'D:\_zsdc\forever\q2\models.py', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a))
    s = s.replace(a, b)


rep(u'"""ZEPHQ2 creature models', u'"""ZEPHQ3 creature models')
rep(r"W = r'D:\_zsdc\forever\q2'", r"W = r'D:\_zsdc\forever\q3'")
a = s.index("M1 = pickle.load(open(r'D:\\_zsdc\\forever\\q1\\models.pkl', 'rb'))")
b = s.index("STATE = J(W, 'state.pkl')")
s = s[:a] + r'''M1 = pickle.load(open(r'D:\_zsdc\forever\q2\models.pkl', 'rb'))        # everything batches one and two brought
B1 = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
B2 = pickle.load(open(r'D:\_zsdc\forever\q2\built.pkl', 'rb'))
HAVE_LOOKS = dict(B1['display'])
HAVE_LOOKS.update(B2['display'])
SUB = {139449, 144905, 136594}
looks = {}
for e in S['own']:
    for d, sc in P['md'][e][:4]:
        v = P['looks'].get(d)
        if v and not v['extra'] and d > 32000 and d not in SUB and d not in HAVE_LOOKS:
            looks[d] = v
NAMES = {662865: 'Shrieker', 2180560: 'WindHollow', 7749920: 'DruidCat', 7749917: 'DruidBear', 7581777: 'DruidCrow', 4687804: 'UrsaSpirit'}
NAMES = {f: n for f, n in NAMES.items() if any(v['fid'] == f for v in looks.values())}
FOLDER = dict(M1['folder'])
FOLDER.update(NAMES)
assert {v['fid'] for v in looks.values()} <= set(FOLDER), {v['fid'] for v in looks.values()} - set(FOLDER)
assert not set(NAMES) & set(M1['folder'])
print('new looks', len(looks), 'new models', NAMES)
''' + s[b:]
rep("lst = J(FW, 'list_q2.txt')", "lst = J(FW, 'list_q3.txt')")
rep("names += ['Creature/Zephras%s/%s.blp' % (FOLDER[v['fid']], texname[t]) for d, v in looks.items() for t in v['tex'] if t and t not in M1['texname']]",
    "names += ['Creature/Zephras%s/%s.blp' % (FOLDER[v['fid']], texname[t]) for d, v in looks.items() for t in v['tex'] if t and t not in M1['texname']]")
open(r'D:\_zsdc\forever\q3\models.py', 'w', encoding='utf-8').write(s)
print('written')
