# -*- coding: utf-8 -*-
"""Read only: Vehicle.dbc carriers and row 139, and how many worgen stand where the guns can reach."""
import io, os, sys, struct, re, math, glob

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
J = os.path.join
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
for ar_, blob in carriers('DBFilesClient' + B + 'Vehicle.dbc'):
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', blob)
    rows = {struct.unpack_from('<I', blob, 20 + i * rs)[0]: blob[20 + i * rs:20 + (i + 1) * rs] for i in range(n)}
    r = rows.get(139)
    print('client', ar_, 'rows', n, 'fields', nf, 'max', max(rows), r and [round(v, 3) for v in struct.unpack_from('<5f', r, 8)])
for sub in ('', 'zhCN'):
    p = J(SRV, sub, 'Vehicle.dbc')
    if os.path.exists(p):
        b = open(p, 'rb').read()
        _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
        ids = [struct.unpack_from('<I', b, 20 + i * rs)[0] for i in range(n)]
        i = ids.index(139)
        print('server', sub or '-', 'rows', n, 'fields', nf, 'max', max(ids), 'fields1-8', struct.unpack_from('<I', b, 20 + i * rs + 4)[0], [round(v, 3) for v in struct.unpack_from('<4f', b, 20 + i * rs + 8)])
DAY = r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate20261129'
S = ''.join(open(glob.glob(J(DAY, p, '*', '02*.sql'))[0], encoding='utf-8').read() for p in (u'claudefix_*GIL4A_V1_*', u'claudefix_*GILCANNON1A_V1_*'))
guns = [(float(a), float(b), float(c), float(o)) for a, b, c, o in re.findall(r"\(@g \+ \d+, 9196400, 12654, 1, 1, 0, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), ([\d.]+),", S)]
st = [(float(a), float(b), float(c)) for a, b, c in re.findall(r"\(@g \+ \d+, 35229, 12654, 1, 1, \d, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+),", S)]
print('guns', [(round(g[0]), round(g[1]), round(g[2], 1), round(math.degrees(g[3]))) for g in guns])
print('stalker spawns in the two packages', len(st))


def front(p, g, half):
    d = math.hypot(p[0] - g[0], p[1] - g[1])
    a = math.atan2(p[1] - g[1], p[0] - g[0]) - g[3]
    return d, abs(math.atan2(math.sin(a), math.cos(a))) <= half


for lo, hi in ((8, 30), (30, 50), (50, 66), (66, 90)):
    c = [p for p in st if any(lo <= front(p, g, math.radians(60))[0] < hi and front(p, g, math.radians(60))[1] for g in guns)]
    c_all = [p for p in st if lo <= min(math.dist(p[:2], g[:2]) for g in guns) < hi]
    print('distance %2d-%2d: in front (±60°) %d | any direction %d' % (lo, hi, len(c), len(c_all)))
