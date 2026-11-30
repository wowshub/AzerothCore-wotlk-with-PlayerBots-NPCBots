# -*- coding: utf-8 -*-
"""Extract the retail baked NPC textures batch 1 needs and put them next to the client's own bakes for comparison."""
import io, os, sys, csv, struct, subprocess, pickle, collections
from PIL import Image, ImageDraw

exec(open(r'D:\_zsdc\gil\b1\client_looks.py', encoding='utf-8').read().split("models = {")[0])
J = os.path.join
W = r'D:\_zsdc\gil\b1'
A = r'D:\_zsdc\wago_ach\data'
RAW = J(W, 'bake')
os.makedirs(RAW, exist_ok=True)
looks = pickle.load(open(J(W, 'looks.pkl'), 'rb'))
rex = {r['ID']: r for r in csv.DictReader(open(J(A, 'CreatureDisplayInfoExtra.csv'), encoding='utf-8-sig'))}
need = sorted({l['extra'] for l in looks if l['extra'] != '0'}, key=int)
res = {rex[e][k] for e in need for k in ('BakeMaterialResourcesID', 'HDBakeMaterialResourcesID') if rex.get(e) and rex[e][k] != '0'}
tfd = collections.defaultdict(list)
for r in csv.DictReader(open(J(A, 'TextureFileData.csv'), encoding='utf-8-sig')):
    if r['MaterialResourcesID'] in res:
        tfd[r['MaterialResourcesID']].append(int(r['FileDataID']))
files = sorted({f for v in tfd.values() for f in v})
lst = J(W, 'bake.lst')
open(lst, 'w', newline='\n').write(''.join('retail/%d.blp\n' % f for f in files if not os.path.exists(J(RAW, '%d.blp' % f))))
M = r'D:\_zsdc\gil\m'
subprocess.run([r'D:\_zsdc\home64f\w\build-x64\Release\RetailAssetProbe.exe', J(M, 'probe.ini'), '--extract-batch', lst, RAW], capture_output=True, cwd=M, timeout=300)
cells = []
for e in need:
    x = rex.get(e)
    if not x:
        print(e, 'not in retail extra table')
        continue
    info = []
    for k, lab in (('BakeMaterialResourcesID', 'SD'), ('HDBakeMaterialResourcesID', 'HD')):
        for f in tfd.get(x[k], [])[:1]:
            p = J(RAW, '%d.blp' % f)
            if os.path.exists(p):
                im = Image.open(p)
                info.append((lab, f, im.size, tuple(open(p, 'rb').read(12)[8:12])))
                if lab == 'SD' or not x['BakeMaterialResourcesID'] != '0':
                    cells.append(('retail %s %s' % (e, lab), im.convert('RGB')))
    who = sorted({(l['zh'] or l['name']) for l in looks if l['extra'] == e})
    print('extra %-6s race %-2s sex %s %s %s' % (e, x['DisplayRaceID'], x['DisplaySexID'], info, who))
# client bakes of the 400000 set for comparison
for d in (400204, 400212, 400224, 400186, 400021, 400028):
    r = cdi[d]
    ex = cdx[r[3]]
    name = s3(ex[-1])
    path = name if '\\' in name else 'Textures' + B + 'BakedNpcTextures' + B + name
    if not path.lower().endswith('.blp'):
        path += '.blp'
    c = carriers(path)
    if c:
        im = Image.open(io.BytesIO(c[-1][1]))
        cells.append(('client %d %s' % (d, name.split('\\')[-1][:18]), im.convert('RGB')))
        print('client', d, name, im.size, 'race', ex[1], 'sex', ex[2], 'fields', ex[:12], 'model', r[1], 'in', [a for a, _ in c])
    else:
        print('client', d, name, 'texture not found', 'race', ex[1], 'fields', ex)
W_, H = 256, 270
sheet = Image.new('RGB', (W_ * 6, H * ((len(cells) + 5) // 6)), (30, 30, 30))
d = ImageDraw.Draw(sheet)
for i, (lab, im) in enumerate(cells):
    x, y = (i % 6) * W_, (i // 6) * H
    t = im.copy()
    t.thumbnail((256, 256))
    sheet.paste(t, (x, y + 14))
    d.text((x + 2, y + 1), lab, fill=(255, 255, 0))
sheet.save(J(W, 'bakes.png'))
print('cells', len(cells))
