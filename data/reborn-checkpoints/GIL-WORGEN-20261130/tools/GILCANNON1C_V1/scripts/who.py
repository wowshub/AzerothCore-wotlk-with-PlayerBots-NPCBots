# -*- coding: utf-8 -*-
"""Read only: which kind of worgen stands in front of each gun."""
import io, sys, re, math, glob, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
DAY = r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate20261129'
S = ''.join(open(glob.glob(J(DAY, p, '*', '02*.sql'))[0], encoding='utf-8').read() for p in (u'claudefix_*GIL4A_V1_*', u'claudefix_*GILCANNON1A_V1_*'))
guns = [(float(a), float(b), float(c), float(o)) for a, b, c, o in re.findall(r"\(@g \+ \d+, 9196400, 12654, 1, 1, 0, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), ([\d.]+),", S)]
W = [(int(e), float(x), float(y), float(z)) for e, x, y, z in re.findall(r"\(@g \+ \d+, (35229|35627|35463), 12654, 1, 1, \d, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+),", S)]
NAMES = {35229: u'血牙猎手(本任务)', 35627: u'狂暴猎手(下下个任务)', 35463: u'潜伏者'}
for n, g in enumerate(guns, 1):
    print(u'炮 %d (%.0f, %.0f) 朝向 %d 度' % (n, g[0], g[1], math.degrees(g[3])))
    for hi in (30, 50, 66):
        c = {}
        for e, x, y, z in W:
            d = math.hypot(x - g[0], y - g[1])
            a = math.atan2(y - g[1], x - g[0]) - g[3]
            if d <= hi and abs(math.atan2(math.sin(a), math.cos(a))) <= math.radians(60):
                c[e] = c.get(e, 0) + 1
        print(u'   %d 码内(前方±60度): %s' % (hi, u'，'.join(u'%s %d' % (NAMES[e], v) for e, v in sorted(c.items()))))
near = sorted((min(math.hypot(x - g[0], y - g[1]) for g in guns), e) for e, x, y, z in W)[:14]
print(u'离炮最近的 14 只:', [(round(d), u'本任务' if e == 35229 else e) for d, e in near])
