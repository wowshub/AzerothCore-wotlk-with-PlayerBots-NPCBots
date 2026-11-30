# -*- coding: utf-8 -*-
"""Read only: density of the hostile worgen spawns as delivered, and what a minimum spacing would leave."""
import re, glob, math, io, sys, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate20261128'
F = [glob.glob(D + r'\claudefix_*GIL2A_V4*\*SQL*\02*.sql')[0], glob.glob(D + r'\claudefix_*GIL2B_V1*\*SQL*\02*.sql')[0]]
ROW = re.compile(r"^\(@g \+ (\d+), (\d+), 12654, (\d+), (\d+), (-?\d+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (\d+), (-?[\d.]+), (\d+), '([^']*)'\)", re.M)
WORGEN = (34884, 35118, 35456, 35457, 35916)
for f in F:
    s = open(f, encoding='utf-8').read()
    print('==', f[-40:], '| addon insert:', 'INSERT INTO `creature_addon`' in s)
    guids = {}
    for m in ROW.finditer(s):
        if int(m[2]) in WORGEN:
            guids[int(m[1])] = m
    ad = re.findall(r'^\(@g \+ (\d+), (\d+), (\d+),', s, re.M)
    print('worgen rows with addon:', sorted({int(a[0]) for a in ad if int(a[0]) in guids}))
    for e in sorted({int(m[2]) for m in guids.values()}):
        L = [(float(m[6]), float(m[7]), float(m[8]), int(m[4]), float(m[11])) for m in guids.values() if int(m[2]) == e]
        ground = [p for p in L if p[2] < 50]
        near = [sum(1 for q in guids.values() if int(q[4]) == p[3] and math.dist(p[:3], (float(q[6]), float(q[7]), float(q[8]))) <= 12) - 1 for p in ground]
        print(e, 'spawns', len(L), 'ground', len(ground), '| neighbours within 12 yd: mean %.1f max %d' % (sum(near) / max(1, len(near)), max(near or [0])), '| z range', (round(min(p[2] for p in L)), round(max(p[2] for p in L))))
    allg = [(float(m[6]), float(m[7]), float(m[8]), int(m[4]), int(m[2]), float(m[11]), int(m[1])) for m in guids.values() if float(m[8]) < 50]
    for gap in (8, 10, 12):
        keep = []
        for p in sorted(allg, key=lambda p: (p[5], p[6])):
            if all(not (q[3] == p[3] and math.dist(p[:3], q[:3]) < gap) for q in keep):
                keep.append(p)
        print('  spacing %d: ground worgen %d -> %d' % (gap, len(allg), len(keep)), dict(collections.Counter(p[4] for p in keep)))
for f in F:
    s = open(f, encoding='utf-8').read()
    for line in s.splitlines():
        if re.match(r'^\((35118|35456|35457|35916), ', line) and "'" in line and len(line) > 100:
            print(line[:300])
    m = re.search(r'INSERT INTO `creature_template` \(`entry`, `name`[^)]*\)', s)
    print(m[0])
