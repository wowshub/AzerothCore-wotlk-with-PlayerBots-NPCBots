# -*- coding: utf-8 -*-
"""ZEPH1 art: world map, loading screen and minimap tiles from the Forever files -> 3.3.5 textures under out/art."""
import struct, io, os, sys, hashlib, shutil, pickle
from PIL import Image, ImageDraw, ImageFilter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
F = r'D:\_zsdc\forever'
FW = J(F, 'work')
OUT = J(F, 'out', 'art')
DIR = 'ZephrasIsle'
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
from blp_dxt1 import dxt1_level
S = pickle.load(open(J(FW, 'zephras.survey.pkl'), 'rb'))
shutil.rmtree(OUT, ignore_errors=True)

# ---- world map: the original art is one 512 x 512 square. The original map region is 5562.5 x 3708.33 yards
# (3:2, as the 3.3.5 canvas 1002 x 668), so the square fills the full height, centred.
art = Image.open(J(FW, 'blp', '8128990.bin')).convert('RGB')
side = 668
fg = art.resize((side, side), Image.LANCZOS)
# sides: the art's own border colour, taken from a heavily blurred cover-size copy of its outer parts
bg = art.resize((1002, 1002), Image.LANCZOS).crop((0, 167, 1002, 835))
bg = bg.copy()
strip_l = fg.crop((0, 0, 24, side)).resize((167, side), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
strip_r = fg.crop((side - 24, 0, side, side)).resize((167, side), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
base = Image.new('RGB', (1002, 668))
base.paste(strip_l, (0, 0))
base.paste(strip_r, (1002 - 167, 0))
mask = Image.new('L', (side, side), 255)
d = ImageDraw.Draw(mask)
FEATHER = 28
for i in range(FEATHER):
    v = int(255 * i / FEATHER)
    d.line([(i, 0), (i, side)], fill=v)
    d.line([(side - 1 - i, 0), (side - 1 - i, side)], fill=v)
under = fg.resize((side, side)).filter(ImageFilter.GaussianBlur(8))
base.paste(under, (167, 0))
base.paste(fg, (167, 0), mask)
canvas = Image.new('RGBA', (1024, 768), (0, 0, 0, 0))
canvas.paste(base.convert('RGBA'), (0, 0))
d_ = J(OUT, 'Interface', 'WorldMap', DIR)
os.makedirs(d_)
for i in range(1, 13):
    x, y = ((i - 1) % 4) * 256, ((i - 1) // 4) * 256
    tile = canvas.crop((x, y, x + 256, y + 256))
    open(J(d_, '%s%d.blp' % (DIR, i)), 'wb').write(blp(tile))
base.save(J(FW, 'preview_worldmap.png'))
print('world map tiles', len(os.listdir(d_)))

# ---- loading screen
img = Image.open(J(FW, 'blp', '7950679.bin')).convert('RGBA')
ld = J(OUT, 'Interface', 'Glues', 'LoadingScreens')
os.makedirs(ld)
op = img.getchannel('A').point(lambda a: 255 if a > 128 else 0)
box = op.getbbox()
rgb = img.convert('RGB').crop(box)
for suffix, aspect, size in (('', 4 / 3, (1024, 1024)), ('Wide', 16 / 10, (2048, 1024))):
    cw = min(rgb.width, round(rgb.height * aspect))
    ch = min(rgb.height, round(cw / aspect))
    left, top = (rgb.width - cw) // 2, (rgb.height - ch) // 2
    cut = rgb.crop((left, top, left + cw, top + ch)).resize(size, Image.LANCZOS)
    open(J(ld, 'LoadScreen%s%s.blp' % (DIR, suffix)), 'wb').write(blp(cut, opaque=True))
    cut.resize((512, 384)).save(J(FW, 'preview_loading%s.png' % suffix))
    print('loading screen', suffix or 'normal', 'visible area', box, '->', size)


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
lines = ['dir: ' + DIR]
sizes, lost = set(), 0
for x, y, e in S['tiles']:
    if not e[7]:
        continue
    p = J(FW, 'raw', '%d.bin' % e[7])
    if not os.path.exists(p):
        lost += 1
        continue
    src = Image.open(io.BytesIO(open(p, 'rb').read()))
    sizes.add(src.size)
    name = hashlib.md5(('%s/map%d_%d' % (DIR, x, y)).encode()).hexdigest() + '.blp'
    open(J(md, name), 'wb').write(blp1(src.convert('RGB').resize((256, 256), Image.LANCZOS)))
    lines.append('%s%smap%02d_%02d.blp\t%s' % (DIR, B, x, y, name))
print('minimap', len(lines) - 1, 'missing', lost, 'source sizes', sizes)
open(J(F, 'out', 'md5translate_add.trs'), 'wb').write(('\r\n'.join(lines) + '\r\n').encode())
# contact picture of the minimap, to check orientation and gaps
xs = [t[0] for t in S['tiles']]
ys = [t[1] for t in S['tiles']]
sheet = Image.new('RGB', ((max(xs) - min(xs) + 1) * 96, (max(ys) - min(ys) + 1) * 96), (255, 0, 255))
for x, y, e in S['tiles']:
    if e[7]:
        sheet.paste(Image.open(J(FW, 'raw', '%d.bin' % e[7])).convert('RGB').resize((96, 96)), ((x - min(xs)) * 96, (y - min(ys)) * 96))
sheet.save(J(FW, 'preview_minimap.png'))
