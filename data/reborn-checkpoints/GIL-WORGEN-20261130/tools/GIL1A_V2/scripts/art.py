# -*- coding: utf-8 -*-
"""GIL1A art: world maps (zone + city), loading screen and minimap tiles from the local retail data -> 3.3.5 files."""
import struct, io, os, sys, csv, subprocess, hashlib, glob, pickle, shutil, collections
from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
W = r'D:\_zsdc\gil'
RAW = J(W, 'blpraw')
OUT = J(W, 'art')
M = J(W, 'm')
PROBE = r'D:\_zsdc\home64f\w\build-x64\Release\RetailAssetProbe.exe'
G = r'D:\_zsdc\wago69587'
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
from blp_dxt1 import dxt1_level
C = pickle.load(open(J(W, 'closure654.pkl'), 'rb'))
os.makedirs(RAW, exist_ok=True)
shutil.rmtree(OUT, ignore_errors=True)
tl = list(csv.DictReader(open(J(G, 'UiMapArtTile.csv'), encoding='utf-8-sig')))
MAPS_ART = {'RetailGilneas': '184', 'RetailGilneasCity': '207'}
art = {n: {int(r['RowIndex']) * 4 + int(r['ColIndex']) + 1: int(r['FileDataID']) for r in tl if r['UiMapArtID'] == a and r['LayerIndex'] == '0'} for n, a in MAPS_ART.items()}
LOAD = (1498773, 1498772)           # wide, narrow
mini = [(x, y, e[7]) for x, y, e in C['tiles'] if e[7]]
want = sorted({f for v in art.values() for f in v.values()} | set(LOAD) | {f for _, _, f in mini})
todo = [f for f in want if not os.path.exists(J(RAW, '%d.blp' % f))]
for i in range(0, len(todo), 200):
    lst = J(W, 'blp.lst')
    open(lst, 'w', newline='\n').write(''.join('retail/%d.blp\n' % f for f in todo[i:i + 200]))
    r = subprocess.run([PROBE, J(M, 'probe.ini'), '--extract-batch', lst, RAW], capture_output=True, text=True, errors='replace', cwd=M)
    bad = [l for l in (r.stdout + r.stderr).splitlines() if l and not l.startswith('ok ')]
    if bad:
        print('  problems', bad[:4])
print('art files', len(want), 'present', sum(os.path.exists(J(RAW, '%d.blp' % f)) for f in want), '| minimap tiles', len(mini))
raw = lambda f: open(J(RAW, '%d.blp' % f), 'rb').read()
img = lambda f: Image.open(J(RAW, '%d.blp' % f))


def outside_opaque(data, i):
    im = Image.open(io.BytesIO(data)).convert('RGBA')
    k = im.width / 256.0
    x0, y0 = ((i - 1) % 4) * 256, ((i - 1) // 4) * 256
    a = im.getchannel('A').load()
    return sum(1 for y in range(im.height) for x in range(im.width) if not (x0 + (x + .5) / k < 1002 and y0 + (y + .5) / k < 668) and a[x, y] > 16)


A = r'D:\_zsdc\wago_ach\data'
ov = [r for r in csv.DictReader(open(J(A, 'WorldMapOverlay.csv'), encoding='utf-8-sig'))]
ovt = collections.defaultdict(list)
for r in csv.DictReader(open(J(A, 'WorldMapOverlayTile.csv'), encoding='utf-8-sig')):
    if r['LayerIndex'] == '0':
        ovt[r['WorldMapOverlayID']].append((int(r['RowIndex']), int(r['ColIndex']), int(r['FileDataID'])))


def extract(ids):
    todo = [f for f in ids if not os.path.exists(J(RAW, '%d.blp' % f))]
    for i in range(0, len(todo), 200):
        lst = J(W, 'blp.lst')
        open(lst, 'w', newline='\n').write(''.join('retail/%d.blp\n' % f for f in todo[i:i + 200]))
        subprocess.run([PROBE, J(M, 'probe.ini'), '--extract-batch', lst, RAW], capture_output=True, cwd=M)


for name, tiles in art.items():
    assert sorted(tiles) == list(range(1, 13)), name
    d = J(OUT, 'Interface', 'WorldMap', name)
    os.makedirs(d)
    canvas = Image.new('RGBA', (1024, 768), (0, 0, 0, 0))
    for i in range(1, 13):
        canvas.paste(img(tiles[i]).convert('RGBA'), (((i - 1) % 4) * 256, ((i - 1) // 4) * 256))
    mine = [r for r in ov if r['UiMapArtID'] == MAPS_ART[name] and ovt.get(r['ID'])]
    extract([f for r in mine for _, _, f in ovt[r['ID']]])
    lost = 0
    for r in sorted(mine, key=lambda r: int(r['ID'])):
        ox, oy, ow, oh = (int(r[k]) for k in ('OffsetX', 'OffsetY', 'TextureWidth', 'TextureHeight'))
        piece = Image.new('RGBA', (ow, oh), (0, 0, 0, 0))
        for row, col, f in ovt[r['ID']]:
            if not os.path.exists(J(RAW, '%d.blp' % f)):
                lost += 1
                continue
            piece.paste(img(f).convert('RGBA'), (col * 256, row * 256))
        layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        layer.paste(piece, (ox, oy))
        canvas.alpha_composite(layer)
    px = canvas.load()
    for y in range(768):
        for x in range(1024):
            if not (x < 1002 and y < 668):
                px[x, y] = px[x, y][:3] + (0,)
    for i in range(1, 13):
        x, y = ((i - 1) % 4) * 256, ((i - 1) // 4) * 256
        data = blp(canvas.crop((x, y, x + 256, y + 256)))
        assert outside_opaque(data, i) == 0
        open(J(d, '%s%d.blp' % (name, i)), 'wb').write(data)
    back = Image.new('RGBA', (1024, 768), (255, 0, 255, 255))
    back.alpha_composite(canvas)
    back.convert('RGB').save(J(W, 'preview_%s.png' % name))
    print(name, 'explored overlays', len(mine), 'missing pieces', lost)

ld = J(OUT, 'Interface', 'Glues', 'LoadingScreens')
os.makedirs(ld)
for suffix, fid, aspect, size in (('', LOAD[1], 4 / 3, (1024, 1024)), ('Wide', LOAD[0], 16 / 10, (2048, 1024))):
    im = img(fid).convert('RGBA')
    op = im.getchannel('A').point(lambda a: 255 if a > 128 else 0)
    cov = Image.composite(im.convert('L'), Image.new('L', im.size, 0), op)
    rgb = im.convert('RGB').crop(cov.point(lambda v: 255 if v > 12 else 0).getbbox())
    cw = min(rgb.width, round(rgb.height * aspect))
    ch = min(rgb.height, round(cw / aspect))
    left, top = (rgb.width - cw) // 2, (rgb.height - ch) // 2
    cut = rgb.crop((left, top, left + cw, top + ch)).resize(size, Image.LANCZOS)
    open(J(ld, 'LoadScreenRetailGilneas%s.blp' % suffix), 'wb').write(blp(cut, opaque=True))
    cut.resize((512, 384)).save(J(W, 'preview_loading%s.png' % suffix))
    print('loading screen', suffix or 'normal', 'source', im.size, '->', size)


def blp1(image):
    out = bytearray(148 + 1024)
    out[0:4] = b'BLP2'
    struct.pack_into('<I', out, 4, 1)
    out[8:12] = bytes((2, 0, 0, 1))
    struct.pack_into('<II', out, 12, image.width, image.height)
    level = image
    for mip in range(16):
        data = dxt1_level(level)
        struct.pack_into('<I', out, 20 + mip * 4, len(out))
        struct.pack_into('<I', out, 84 + mip * 4, len(data))
        out += data
        if level.size == (1, 1):
            break
        level = level.resize((max(1, level.width // 2), max(1, level.height // 2)), Image.BOX)
    return bytes(out)


md = J(OUT, 'textures', 'Minimap')
os.makedirs(md)
lines = ['dir: RetailGilneas']
sizes = set()
for x, y, f in mini:
    src = img(f)
    sizes.add(src.size)
    data = blp1(src.convert('RGB').resize((256, 256), Image.LANCZOS))
    name = hashlib.md5(('RetailGilneas/map%d_%d' % (x, y)).encode()).hexdigest() + '.blp'
    open(J(md, name), 'wb').write(data)
    lines.append('RetailGilneas%smap%02d_%02d.blp\t%s' % (B, x, y, name))
print('minimap', len(lines) - 1, 'source sizes', sizes)
open(J(W, 'md5translate_add.trs'), 'wb').write(('\r\n'.join(lines) + '\r\n').encode())
print('art done')
