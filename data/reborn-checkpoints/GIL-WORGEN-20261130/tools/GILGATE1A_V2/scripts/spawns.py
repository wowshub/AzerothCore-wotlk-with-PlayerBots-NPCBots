# -*- coding: utf-8 -*-
"""Read only: delivered spawns near the passage, in the gate frame (s along the passage, t across it)."""
import re, glob, math, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
F = (math.cos(math.radians(225)), math.sin(math.radians(225)))
RT = (-F[1], F[0])
O = (-1785.0, 1333.0)
U = r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate'
files = [p for p in glob.glob(U + r'\0*\claudefix_*GIL*\*SQL*\*.sql') if re.search(r'GIL(1A_V2|2A_V4|2B_V1)', p) and 'check' not in p.lower() and 'undo' not in p.lower()]
total = 0
for p in files:
    for m in re.finditer(r"^\(@([go]) \+ (\d+), (\d+), 12654, (?:\d+, ){2,3}(-?[\d.]+), (-?[\d.]+), (-?[\d.]+),[^\n]*?'([^']*)'\)", open(p, encoding='utf-8').read(), re.M):
        total += 1
        x, y, z = float(m[4]), float(m[5]), float(m[6])
        s = (x - O[0]) * F[0] + (y - O[1]) * F[1]
        t = (x - O[0]) * RT[0] + (y - O[1]) * RT[1]
        if -5 < s < 75 and -30 < t < 75 and 10 < z < 30:
            print(m[1], m[3], 's %.1f t %.1f z %.1f' % (s, t, z), m[7])
print('files', len(files), 'spawns read', total)
