# -*- coding: utf-8 -*-
"""ZEPH1: height picture of the converted tiles in world coordinates (north up, west left) and the height range.
python terrain.py <name> <wdt>  ->  work/<name>_height.png , work/<name>_height.pkl"""
import glob, os, sys, struct, pickle
from PIL import Image

J = os.path.join
W = r'D:\_zsdc\forever\work'
NAME, WDT = sys.argv[1], sys.argv[2]
T = 1600.0 / 3
PX = 4                      # samples per chunk side
cells = {}
water = {}
for p in glob.glob(J(W, 'converted', 'retail_%s_*.adt' % WDT)):
    tx, ty = [int(v) for v in os.path.basename(p)[:-4].split('_')[-2:]]
    d = open(p, 'rb').read()
    o = 0
    while o + 8 <= len(d):
        t = d[o:o + 4][::-1]
        n = struct.unpack_from('<I', d, o + 4)[0]
        if t == b'MCNK':
            ix, iy = struct.unpack_from('<II', d, o + 8 + 4)
            base = struct.unpack_from('<f', d, o + 8 + 0x70)[0]
            vo = struct.unpack_from('<I', d, o + 8 + 0x14)[0]
            if d[o + vo:o + vo + 4] == b'TVCM':
                h = struct.unpack_from('<145f', d, o + vo + 8)
                for j in range(PX):
                    for i in range(PX):
                        v = h[(j * 8 // PX) * 17 + (i * 8 // PX)]
                        cells[((tx * 16 + ix) * PX + i, (ty * 16 + iy) * PX + j)] = base + v
        o += 8 + n
xs = [k[0] for k in cells]
ys = [k[1] for k in cells]
zs = sorted(cells.values())
x0, y0 = min(xs), min(ys)
print('samples', len(cells), 'z min/5%/50%/95%/max', [round(zs[int(q * (len(zs) - 1))], 1) for q in (0, .05, .5, .95, 1)])
im = Image.new('RGB', (max(xs) - x0 + 1, max(ys) - y0 + 1), (20, 20, 60))
lo, hi = zs[int(.02 * len(zs))], zs[-1]
for (x, y), z in cells.items():
    g = int(40 + 215 * max(0, min(1, (z - lo) / (hi - lo))))
    im.putpixel((x - x0, y - y0), (g, g, g))
im.resize((im.width * 800 // im.height, 800)).save(J(W, NAME + '_height.png'))
step = T / 16 / PX
# image column grows to the east: world Y = 32T - column*step ; row grows to the south: world X = 32T - row*step
box = dict(Ymax=32 * T - min(xs) * step, Ymin=32 * T - (max(xs) + 1) * step, Xmax=32 * T - min(ys) * step, Xmin=32 * T - (max(ys) + 1) * step)
print('world box', {k: round(v, 1) for k, v in box.items()})
pickle.dump(dict(cells=cells, box=box, step=step, org=(min(xs), min(ys))), open(J(W, NAME + '_height.pkl'), 'wb'))
