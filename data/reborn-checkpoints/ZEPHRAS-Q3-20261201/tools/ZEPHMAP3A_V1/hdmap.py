# -*- coding: utf-8 -*-
"""ZEPHMAP3A: the Zephras Isle world map at twice the resolution, painted from the isle's own minimap tiles.
Base tiles and sub-area pictures keep their names, places and soft shapes; only the pictures get sharper."""
import io, os, sys, struct, hashlib, shutil, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
from make_worldmap import blp
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
W3 = r'D:\_zsdc\forever\q3'
OUTM = J(W3, 'hdmap')
shutil.rmtree(OUTM, ignore_errors=True)
os.makedirs(OUTM)
DIR = 'ZephrasIsle'
WM = 'Interface' + B + 'WorldMap' + B + DIR + B
LEFT, RIGHT, TOP, BOTTOM = 4231.25, -1331.25, 4956.25, 1247.92
K = 2
W_, H_ = 1002 * K, 668 * K
T = 1600.0 / 3
S = W_ / (LEFT - RIGHT)
rng = np.random.default_rng(5)


def one(name):
    c = carriers(name)
    assert c, name
    return c[-1] if len(c) == 1 else next((x for x in c if x[0].lower() == 'patch-zc.mpq'), c[-1])


tex = lambda name: Image.open(io.BytesIO(one(name)[1])).convert('RGBA')
# ---- minimap composite
trs = next(d for a, d in carriers('textures' + B + 'Minimap' + B + 'md5translate.trs') if a.lower() == 'patch-zc.mpq')
names = {}
for line in trs.decode('latin1').splitlines():
    if line.lower().startswith(DIR.lower() + B) and '\t' in line:
        key, target = line.split('\t')
        tail = key.split(B)[-1].lower()
        if tail.startswith('map') and tail.count('_') == 1:
            xx, yy = tail[3:-4].split('_')
            names[int(xx), int(yy)] = target.strip()
print('minimap tiles', len(names))
mini = Image.new('RGB', (W_, H_), (40, 80, 110))
size = int(round(T * S)) + 1
for (xx, yy), target in names.items():
    c = carriers('textures' + B + 'Minimap' + B + target)
    if not c:
        continue
    im = Image.open(io.BytesIO(c[-1][1])).convert('RGB').resize((size, size), Image.LANCZOS)
    mini.paste(im, (int(round((LEFT - (32 - xx) * T) * S)), int(round((TOP - (32 - yy) * T) * S))))
mini.save(J(OUTM, 'minimap_composite.png'))
# ---- the current pictures: base, sub-area rows
base = Image.new('RGBA', (1024, 768))
for i in range(1, 13):
    base.paste(tex(WM + '%s%d.blp' % (DIR, i)), (((i - 1) % 4) * 256, ((i - 1) // 4) * 256))
base = base.crop((0, 0, 1002, 668))
odbc = dict(carriers('DBFilesClient' + B + 'WorldMapOverlay.dbc'))['Patch-X.mpq']
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', odbc)
st = odbc[20 + n * rs:]
over = []
for i in range(n):
    r = struct.unpack_from('<%dI' % nf, odbc, 20 + i * rs)
    if r[1] == 20440:
        name = st[r[8]:st.find(b'\0', r[8])].decode()
        over.append((name, r[9], r[10], r[11], r[12]))
print('sub-area pictures', len(over))


def pow2(v):
    p = 16
    while p < v:
        p *= 2
    return p


old = {}
union = Image.new('L', (1002, 668), 0)
for name, w, h, ox, oy in over:
    pic = Image.new('RGBA', (w, h))
    k_ = 0
    for j in range((h + 255) // 256):
        for k in range((w + 255) // 256):
            k_ += 1
            part = tex(WM + '%s%d.blp' % (name, k_))
            tw, th = min(256, w - k * 256), min(256, h - j * 256)
            assert part.size == (pow2(tw), pow2(th)), ('already replaced?', name, part.size)
            pic.paste(part.crop((0, 0, tw, th)), (k * 256, j * 256))
    old[name] = pic
    layer = Image.new('L', (1002, 668), 0)
    layer.paste(pic.getchannel('A'), (ox, oy))
    union = ImageChops.lighter(union, layer)
# ---- the painted land
up = lambda im: im.resize((W_, H_), Image.BICUBIC)
F32 = lambda im: np.asarray(im, np.float32)
as_l = lambda a: Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
blur = lambda a, r: F32(as_l(a).filter(ImageFilter.GaussianBlur(r))) / 255.0
m = F32(mini)


def pyramid_fill(img, known):
    """give every unknown pixel the colour of what is known around it, coarse to fine"""
    levels = [(img * known[..., None], known.astype(np.float32))]
    while min(levels[-1][1].shape) > 3:
        c, w = levels[-1]
        hh, ww = w.shape[0] // 2 * 2, w.shape[1] // 2 * 2
        c, w = c[:hh, :ww], w[:hh, :ww]
        c = (c[0::2, 0::2] + c[1::2, 0::2] + c[0::2, 1::2] + c[1::2, 1::2]) / 4
        w = (w[0::2, 0::2] + w[1::2, 0::2] + w[0::2, 1::2] + w[1::2, 1::2]) / 4
        levels.append((c, w))
    c, w = levels[-1]
    col = c / np.maximum(w, 1e-6)[..., None]
    for c, w in levels[-2::-1]:
        h, wd = w.shape
        up_ = np.dstack([np.asarray(Image.fromarray(col[..., k].astype(np.float32), 'F').resize((wd, h), Image.BILINEAR)) for k in range(col.shape[2])])
        a_ = np.clip(w * 4, 0, 1)[..., None]
        col = c / np.maximum(w, 1e-6)[..., None] * a_ + up_ * (1 - a_)
    return np.where(known[..., None], img, col).astype(np.float32)


tiled = np.zeros((H_, W_), bool)
for (xx, yy) in names:
    x0, y0 = int(round((LEFT - (32 - xx) * T) * S)), int(round((TOP - (32 - yy) * T) * S))
    tiled[max(0, y0):max(0, y0 + size), max(0, x0):max(0, x0 + size)] = True
# the minimap is pure black where there is nothing; flood that from the edge, what is left is the isle
cand = ((m.max(axis=2) < 9) | ~tiled)
small = Image.fromarray((cand * 255).astype(np.uint8)).resize((W_ // 2, H_ // 2), Image.NEAREST)
pad = Image.new('L', (W_ // 2 + 2, H_ // 2 + 2), 255)
pad.paste(small, (1, 1))
ImageDraw.floodfill(pad, (0, 0), 128, thresh=0)
void = pad.crop((1, 1, W_ // 2 + 1, H_ // 2 + 1)).point(lambda v: 255 if v == 128 else 0)
solid_im = ImageChops.invert(void).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
solid_im = solid_im.resize((W_, H_), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.1))
land = np.clip((F32(solid_im) / 255.0 - .5) * 1.7 + .5, 0, 1)
land[~tiled] = 0
# only what belongs to the isle itself: the loose anchors and the far docks with their smoke stay off the map
near = union.resize((W_ // 2, H_ // 2), Image.BICUBIC).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(7))
ImageDraw.Draw(near).rectangle([562, 540, 630, 604], fill=255)          # the landing stones below the south pier
ring = Image.new('L', (W_ // 2 + 2, H_ // 2 + 2), 0)
ring.paste(near, (1, 1))
ImageDraw.floodfill(ring, (0, 0), 128, thresh=0)                        # lakes are inside: only what the edge reaches is out
reach_im = ring.crop((1, 1, W_ // 2 + 1, H_ // 2 + 1)).point(lambda v: 0 if v == 128 else 255)
reach = F32(reach_im.resize((W_, H_), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))) / 255.0
land = np.minimum(land, np.clip(reach * 1.4 - .1, 0, 1))
# black holes inside the isle take the colour around them
m = pyramid_fill(m, (m.max(axis=2) >= 9))
mini = Image.fromarray(np.clip(m, 0, 255).astype(np.uint8))
opened = Image.fromarray(((land > .4) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(13))
land = np.minimum(land, F32(opened.filter(ImageFilter.GaussianBlur(1))) / 255.0)          # no loose crumbs
# the lowest stones hang below every sub-area rectangle: end the south pier in a ragged rock edge above them
wob = F32(Image.fromarray((rng.random((1, W_ // 14 + 2)) * 255).astype(np.uint8)).resize((W_ + 28, 1), Image.BICUBIC))[0, :W_] / 255.0
gy, gx = np.mgrid[0:H_, 0:W_]
land[(gx > 1132) & (gx < 1300) & (gy > 1134 + wob[None, :] * 14)] = 0
L3 = land[..., None]
# lakes and rivers: dark and bluish
lum0 = m @ np.array([.3, .59, .11], np.float32)
wet = ((m[..., 2] > m[..., 0] * 1.12) & (m[..., 2] > m[..., 1] * .98) & (lum0 < 62) & (blur(land, 8) > .985))
wet_im = Image.fromarray((wet * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
water = F32(wet_im) / 255.0
shore = np.clip(water - blur(water, 7) * water + 0, 0, 1)
# smooth the speckle of the minimap, lift the shadows, hold the snow back
smooth = mini.filter(ImageFilter.MedianFilter(3))
a = F32(smooth) / 255.0
lum = a @ np.array([.3, .59, .11], np.float32)
lifted = np.power(np.clip(lum, 0, 1), .70)
lifted = np.where(lifted > .66, .66 + (lifted - .66) * .55, lifted)
a = a * (lifted / np.maximum(lum, .004))[..., None]
grey1 = (a @ np.array([.3, .59, .11], np.float32))[..., None]
a = grey1 + (a - grey1) * 1.10
# local contrast, then crisp edges
base_l = blur(np.clip(grey1[..., 0], 0, 1), 12)
a = a + ((grey1[..., 0] - base_l) * .28)[..., None]
pimg = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.6, percent=90, threshold=2))
pa = F32(pimg)
warm = pa * np.array([1.07, 1.01, .88], np.float32) + np.array([12, 7, -2], np.float32)
noise = lambda r, cell: F32(Image.fromarray((rng.random((H_ // cell + 2, W_ // cell + 2)) * 255).astype(np.uint8)).resize((W_ + cell * 2, H_ + cell * 2), Image.BICUBIC).filter(ImageFilter.GaussianBlur(r)))[:H_, :W_] - 128.0
grain = noise(.7, 1)
mottle = noise(6, 48) * .6 + noise(2, 12) * .4
warm = warm + (grain * .05 + mottle * .05)[..., None]
# water in the painted map: clear teal with a pale shore
wcol = np.array([72, 112, 120], np.float32) + (mottle * .14)[..., None] + ((lum0 - 30) * .30)[..., None]
rim_w = np.clip((water - blur(water, 5)) * 2.4, 0, 1)[..., None]
wcol = wcol * (1 - rim_w * .7) + np.array([168, 196, 184], np.float32) * (rim_w * .7)
warm = warm * (1 - water[..., None]) + wcol * water[..., None]
# the sky around the isle (current base picture) and the shadow of a floating rock
raw = F32(up(base.convert('RGB')).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=1)))
drawn = np.maximum(F32(up(union)) / 255.0, land)
oi = Image.fromarray(((drawn > .15) * 255).astype(np.uint8)).resize((W_ // 2, H_ // 2), Image.BILINEAR).point(lambda v: 255 if v > 90 else 0)
ring = Image.new('L', (W_ // 2 + 2, H_ // 2 + 2), 0)
ring.paste(oi.filter(ImageFilter.MaxFilter(33)), (1, 1))
ImageDraw.floodfill(ring, (0, 0), 128, thresh=0)
oi = ring.crop((1, 1, W_ // 2 + 1, H_ // 2 + 1)).point(lambda v: 0 if v == 128 else 255).resize((W_, H_), Image.BILINEAR)
hole = blur(F32(oi) / 255.0, 9)
clean = pyramid_fill(raw, (hole < .02) & (raw[..., 2] > raw[..., 0] * .80))          # sky colours only, not the frame
clean = clean + ((grain * .07 + mottle * .10) * np.clip(hole * 1.5, 0, 1))[..., None]
back = raw * (1 - hole[..., None]) + clean * hole[..., None] + (grain * .03)[..., None]
shadow = blur(np.roll(np.roll(land, 22, axis=0), 16, axis=1), 12)[..., None]
glow = blur((land > .5).astype(np.float32), 9)[..., None]
sky = back * (1 - glow * .35) + np.array([196, 204, 188], np.float32) * (glow * .35)
sky = sky * (1 - shadow * .38 * (1 - L3)) + np.array([44, 52, 52], np.float32) * (shadow * .38 * (1 - L3))
# unexplored land: old parchment with the isle drawn on it in brown ink
g = np.clip(grey1[..., 0], 0, 1)
g1, g2, g3 = blur(g, .8), blur(g, 3.2), blur(g, 15)
ink = np.clip((g2 - g1 - .006) * 12.0, 0, 1)
ink = np.maximum(ink, np.clip((np.abs(g1 - blur(g, 1.8)) - .02) * 6.0, 0, 1) * .6)
relief = np.clip((blur(g, 2.0) - g3) * 2.2, -1, 1)
paper = np.array([196, 171, 120], np.float32) + (mottle * .30 + grain * .09)[..., None]
paper = paper + (np.clip(relief, 0, 1) * 38)[..., None] * np.array([1.0, .95, .78], np.float32)
paper = paper - (np.clip(-relief, 0, 1) * 86)[..., None] * np.array([.80, 1.0, 1.1], np.float32)
inkcol = np.array([92, 60, 30], np.float32)
sketch = paper * (1 - (ink * .82)[..., None]) + inkcol * (ink * .82)[..., None]
# woods get a darker wash so they read as woods
green = np.clip((m[..., 1] - m[..., 2]) / 22.0, 0, 1) * np.clip((m[..., 1] - m[..., 0] * .92) / 8.0, 0, 1)
green = blur(green * land, 3.0)
sketch = sketch * (1 - (green * .24)[..., None]) + np.array([128, 112, 62], np.float32) * (green * .24)[..., None]
wsk = np.array([158, 156, 132], np.float32) + (mottle * .18 + grain * .06)[..., None]
bank = np.clip((water - blur(water, 3)) * 3.0, 0, 1)[..., None]
wsk = wsk * (1 - bank * .85) + inkcol * (bank * .85)
sketch = sketch * (1 - water[..., None]) + wsk * water[..., None]
# the coast: inner shading and an ink line
inner = np.clip((1 - blur((land > .5).astype(np.float32), 11)) * 2.0, 0, 1) * land
sketch = sketch - (inner * 34)[..., None] * np.array([.7, 1.0, 1.2], np.float32)
warm = warm - (inner * 14)[..., None]
solid = Image.fromarray(((land > .5) * 255).astype(np.uint8))
edge = F32(ImageChops.difference(solid.filter(ImageFilter.MaxFilter(5)), solid).filter(ImageFilter.GaussianBlur(.8)))[..., None] / 255.0
line = np.array([66, 44, 22], np.float32)
unexplored = sky * (1 - L3) + sketch * L3
unexplored = unexplored * (1 - edge * .85) + line * (edge * .85)
explored = sky * (1 - L3) + warm * L3
explored = explored * (1 - edge * .6) + line * (edge * .6)
as_img = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
unexplored, explored = as_img(unexplored), as_img(explored)
unexplored.save(J(OUTM, 'unexplored.png'))
explored.save(J(OUTM, 'explored.png'))
# ---- textures
files = {}
full = unexplored.convert('RGBA')
# land and water that no sub-area picture reached would stay fogged for ever: let each picture grow into
# the gaps beside it, inside its own rectangle (so no table has to change)
isle = np.asarray(Image.fromarray(((land > .5) * 255).astype(np.uint8)).resize((1002, 668), Image.BILINEAR).point(lambda v: 255 if v > 100 else 0).filter(ImageFilter.MaxFilter(7))) > 0
grown = {name: np.array(old[name].getchannel('A')) for name, w, h, ox, oy in over}
covered = np.zeros((668, 1002), bool)
for name, w, h, ox, oy in over:
    covered[oy:oy + h, ox:ox + w] |= grown[name][:668 - oy, :1002 - ox] > 200
before = int((isle & ~covered).sum())
for step in range(200):
    added = 0
    for name, w, h, ox, oy in over:
        a = grown[name]
        vh, vw = min(h, 668 - oy), min(w, 1002 - ox)
        s_ = a[:vh, :vw] > 200
        d = s_.copy()
        d[1:] |= s_[:-1]
        d[:-1] |= s_[1:]
        d[:, 1:] |= s_[:, :-1]
        d[:, :-1] |= s_[:, 1:]
        new = d & isle[oy:oy + vh, ox:ox + vw] & ~covered[oy:oy + vh, ox:ox + vw]
        if new.any():
            a[:vh, :vw][new] = 255
            covered[oy:oy + vh, ox:ox + vw] |= new
            added += int(new.sum())
    if not added:
        break
print('isle pixels no picture covered:', before, '-> left', int((isle & ~covered).sum()))
for name, w, h, ox, oy in over:
    a = grown[name]
    vh, vw = min(h, 668 - oy), min(w, 1002 - ox)
    part = a[:vh, :vw]
    inner_ = isle[oy:oy + vh, ox:ox + vw]
    part[(part > 200) & inner_] = 255          # no half-transparent seams inside the isle
    wide = np.asarray(Image.fromarray(((part > 200) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    part[wide & inner_] = 255                  # neighbours overlap by two pixels
# what lies outside every rectangle (the lowest landing stones) is painted on the base itself
left = Image.fromarray(((isle & ~covered) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).resize((W_, H_), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5))
unexplored = Image.composite(explored, unexplored, left)
unexplored.save(J(OUTM, 'unexplored.png'))
full = unexplored.convert('RGBA')
canvas = Image.new('RGBA', (1024 * K, 768 * K), (0, 0, 0, 0))
canvas.paste(full, (0, 0))
for i in range(1, 13):
    x, y = ((i - 1) % 4) * 256 * K, ((i - 1) // 4) * 256 * K
    files['%s%d.blp' % (DIR, i)] = blp(canvas.crop((x, y, x + 256 * K, y + 256 * K)))
for name, w, h, ox, oy in over:
    alpha = Image.fromarray(grown[name]).filter(ImageFilter.GaussianBlur(.6)).resize((w * K, h * K), Image.BICUBIC)
    pic = explored.crop((ox * K, oy * K, (ox + w) * K, (oy + h) * K)).convert('RGBA')
    if pic.size != (w * K, h * K):
        pic = pic.resize((w * K, h * K))
    pic.putalpha(alpha)
    full.alpha_composite(pic, (ox * K, oy * K))
    k_ = 0
    for j in range((h + 255) // 256):
        for k in range((w + 255) // 256):
            k_ += 1
            tw, th = min(256, w - k * 256), min(256, h - j * 256)
            cv = Image.new('RGBA', (pow2(tw) * K, pow2(th) * K), (0, 0, 0, 0))
            cv.paste(pic.crop((k * 256 * K, j * 256 * K, (k * 256 + tw) * K, (j * 256 + th) * K)), (0, 0))
            files['%s%d.blp' % (name, k_)] = blp(cv)
full.convert('RGB').save(J(OUTM, 'all.png'))
os.makedirs(J(OUTM, 'files'))
os.makedirs(J(OUTM, 'undo'))
for name, data in files.items():
    open(J(OUTM, 'files', name), 'wb').write(data)
    where, cur = one(WM + name)
    assert where.lower() == 'patch-zc.mpq', (name, where)
    open(J(OUTM, 'undo', name), 'wb').write(cur)
    check = Image.open(io.BytesIO(data))
    assert check.size == tuple(v * K for v in Image.open(io.BytesIO(cur)).size), name
print('textures', len(files), 'MB %.1f' % (sum(map(len, files.values())) / 1e6))
# side by side with what the client shows now: fogged above, all explored below
cur_all = base.convert('RGBA')
for name, w, h, ox, oy in over:
    cur_all.alpha_composite(old[name], (ox, oy))
half = lambda im: im.convert('RGB').resize((1002, 668), Image.LANCZOS)
side = Image.new('RGB', (2012, 1346), (255, 220, 0))
for (x, y), im in (((0, 0), up(base.convert('RGB'))), ((1010, 0), unexplored), ((0, 678), up(cur_all.convert('RGB'))), ((1010, 678), full)):
    side.paste(half(im), (x, y))
side.save(J(OUTM, 'compare.png'))
side = Image.new('RGB', (1508, 640), (255, 220, 0))
side.paste(up(cur_all.convert('RGB')).crop((700, 330, 1450, 970)), (0, 0))
side.paste(full.convert('RGB').crop((700, 330, 1450, 970)), (758, 0))
side.save(J(OUTM, 'compare_zoom.png'))
