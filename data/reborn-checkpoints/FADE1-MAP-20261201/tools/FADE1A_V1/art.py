# -*- coding: utf-8 -*-
"""World map (parchment, drawn from the terrain, stock frame and paper) and minimap tiles with the translation list."""
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
from make_worldmap import blp

R = pickle.load(open(J(W, 'rows.pkl'), 'rb'))
left, right, top, bottom = R['bounds']
S = pickle.load(open(r'D:\_zsdc\coamap\isle.pkl', 'rb'))
W_, H_ = 1002, 668
rng = np.random.default_rng(11)
PARCH = r'D:\_zsdc\forever\work\parch'
frame_src = np.asarray(Image.open(J(PARCH, 'Teldrassil.png')).convert('RGB'), np.float32)
land_src = np.asarray(Image.open(J(PARCH, 'Mulgore.png')).convert('RGB'), np.float32)
C = 1600.0 / 3 / 16
# height and water level sampled on the map picture
grid = np.full((513 * 2, 513 * 2), 0.0)
height = np.full((H_, W_), -50.0, np.float32)
water = np.zeros((H_, W_), np.float32)
chunks_ = S['chunks']
ys, xs = np.mgrid[0:H_, 0:W_]
X = top - (ys + .5) / H_ * (top - bottom)
Y = left - (xs + .5) / W_ * (left - right)
row = (32 * 16 - X / C)
col = (32 * 16 - Y / C)
ri, ci = row.astype(int), col.astype(int)
for py in range(H_):
    for px in range(W_):
        c = chunks_.get((ri[py, px], ci[py, px]))
        if not c:
            continue
        area, g, level = c
        fv, fu = (row[py, px] - ri[py, px]) * 8, (col[py, px] - ci[py, px]) * 8
        a, b = min(int(fu), 7), min(int(fv), 7)
        fu, fv = fu - a, fv - b
        height[py, px] = g[b][a] * (1 - fu) * (1 - fv) + g[b][a + 1] * fu * (1 - fv) + g[b + 1][a] * (1 - fu) * fv + g[b + 1][a + 1] * fu * fv
        water[py, px] = level if level is not None else 0.0
img_ = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
blur = lambda a, r: np.asarray(img_(a).filter(ImageFilter.GaussianBlur(r)), np.float32)
land = (height > water - 0.3).astype(np.float32)
land = np.asarray(img_(land * 255).filter(ImageFilter.MedianFilter(3)), np.float32) / 255.0


def quilt(src, box, w, h, size=120, step=72):
    out = np.zeros((h + size, w + size, 3), np.float32)
    weight = np.zeros((h + size, w + size, 1), np.float32)
    ramp = np.minimum(np.arange(size) + 1, np.arange(size)[::-1] + 1).astype(np.float32)
    ramp = np.minimum(1.0, ramp / (size - step))
    soft = np.outer(ramp, ramp)[..., None]
    x0, y0, x1, y1 = box
    for y in range(0, h, step):
        for x in range(0, w, step):
            px, py = rng.integers(x0, x1 - size), rng.integers(y0, y1 - size)
            piece = src[py:py + size, px:px + size]
            if rng.random() < .5:
                piece = piece[:, ::-1]
            out[y:y + size, x:x + size] += piece * soft
            weight[y:y + size, x:x + size] += soft
    return (out / np.maximum(weight, 1e-6))[:h, :w]


def cloud(cells, amp):
    small = Image.fromarray((rng.random((cells * 2 // 3 + 1, cells)) * 255).astype(np.uint8))
    return ((np.asarray(small.resize((W_, H_), Image.BICUBIC), np.float32) - 128) / 128 * amp)[..., None]


samples = np.concatenate([frame_src[y0:y1, x0:x1].reshape(-1, 3) for x0, y0, x1, y1 in ((40, 520, 300, 640), (760, 330, 960, 560), (40, 220, 190, 420))])
tone = np.median(samples, axis=0) * .55 + np.array([112, 128, 136], np.float32) * .45
sea = tone + cloud(7, 16) * np.array([1.0, .8, .45], np.float32) + cloud(19, 7) + cloud(70, 4) + ((rng.random((H_, W_)) - .5) * 9)[..., None]
yy = np.arange(H_, dtype=np.float32)[:, None]
sea = sea + (np.sin(yy * 2 * np.pi / 5.0) * 2.6)[..., None]
inside = Image.new('L', (W_, H_), 0)
ImageDraw.Draw(inside).rounded_rectangle([36, 30, W_ - 36, H_ - 30], radius=36, fill=255)
inside = np.asarray(inside.filter(ImageFilter.GaussianBlur(15)), np.float32)[..., None] / 255.0
back = frame_src[:H_, :W_] * (1 - inside) + sea * inside
paper = quilt(land_src, (330, 140, 620, 520), W_, H_)
paper = paper * .75 + blur(paper, 10) * .25
# tints by height, light hill shading
h = np.clip(height - np.maximum(water, 0), 0, None)
stops = [(0, (214, 192, 130)), (12, (160, 164, 96)), (120, (132, 150, 86)), (260, (150, 138, 90)), (420, (160, 128, 96)), (650, (186, 168, 150)), (1000, (238, 232, 224))]
tint = np.zeros((H_, W_, 3), np.float32)
for k in range(3):
    tint[..., k] = np.interp(h, [s[0] for s in stops], [s[1][k] for s in stops])
smooth = blur((height + 200) * 0.2, 1.2) * 5 - 200
gy, gx = np.gradient(height.astype(np.float32))
gy, gx = blur(gy * 6 + 128, 1.0) - 128, blur(gx * 6 + 128, 1.0) - 128
shade = np.clip(1 + (gx + gy) / 6 * 0.035, .68, 1.28)[..., None]
ground = (paper * .45 + tint * .55) * shade
soft = np.asarray(img_(land * 255).filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255.0
glow = np.asarray(img_(land * 255).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255.0
shallow = np.clip((height - water + 60) / 60, 0, 1) * (1 - land)
shallow = (blur(shallow * 255, 3) / 255.0)[..., None]
out = back * (1 - shallow * .45 * inside) + np.array([160, 178, 168], np.float32) * (shallow * .45 * inside)
out = out * (1 - glow * .35) + np.array([178, 178, 156], np.float32) * (glow * .35)
rim = np.clip(np.asarray(img_(land * 255).filter(ImageFilter.MaxFilter(3)), np.float32) / 255.0 - land, 0, 1)
rim = np.asarray(img_(rim * 255).filter(ImageFilter.GaussianBlur(.5)), np.float32)[..., None] / 255.0
out = out * (1 - soft) + ground * soft
out = out * (1 - rim * .85) + np.array([92, 62, 30], np.float32) * (rim * .85)
base = img_(out)
# area names on the picture (the map has no hover overlays)
draw = ImageDraw.Draw(base)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 15)
title = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 34)
placed = []
tele = {}
text = open(r'D:\_zsdc\coamap\up\rev_20261026_00_coa_ascension_zone_teleports.sql', encoding='utf-8').read()
import re
for m in re.finditer(r"\(\d+, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), 907, '(\w+)'\)", text):
    tele[m.group(5).lower()] = (float(m.group(1)), float(m.group(2)))
english = {r['id']: r['name'] for r in S['result']}
order = [10194, 10189, 10191, 10186, 10187, 10180, 10181, 10188, 10182, 10166, 10170, 10165, 10164, 10172, 10173, 10175, 10174, 10192, 10171, 10190, 10185, 10183, 10184, 10168, 10169, 10193, 10111]
for a in order:
    key = re.sub(r'[^a-z]', '', english[a].lower())
    key = {'fastfusecompanyoutskirts': 'fastfurecompanyoutskirts'}.get(key, key)
    r = next(x for x in S['result'] if x['id'] == a)
    wx, wy = tele.get(key, (r['px'], r['py'])) if a != 10111 else (r['px'], r['py'])
    cx = (left - wy) / (left - right) * W_
    cy = (top - wx) / (top - bottom) * H_
    label = R['AZH'][a][0]
    bw = draw.textbbox((0, 0), label, font=font)[2]
    for dx, dy in ((-bw / 2, -9), (-bw / 2, 8), (-bw / 2, -26), (10, -9), (-bw - 10, -9), (-bw / 2, 24), (-bw / 2, -42), (14, 12), (-bw - 14, 12), (14, -30), (-bw - 14, -30)):
        box = (cx + dx, cy + dy, cx + dx + bw, cy + dy + 18)
        if all(box[2] < p[0] or box[0] > p[2] or box[3] < p[1] or box[1] > p[3] for p in placed) and 20 < box[0] and box[2] < W_ - 20:
            placed.append(box)
            for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1)):
                draw.text((box[0] + ox, box[1] + oy - 2), label, font=font, fill=(236, 218, 170))
            draw.text((box[0], box[1] - 2), label, font=font, fill=(62, 36, 14))
            break
    else:
        print('no room for label', label)
tw = draw.textbbox((0, 0), u'消逝群岛', font=title)[2]
for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
    draw.text((70 + ox, H_ - 100 + oy), u'消逝群岛', font=title, fill=(236, 218, 170))
draw.text((70, H_ - 100), u'消逝群岛', font=title, fill=(78, 44, 12))
base.save(J(W, 'worldmap_preview.png'))
canvas = Image.new('RGBA', (1024, 768), (0, 0, 0, 0))
canvas.paste(base.convert('RGBA'), (0, 0))
wm = J(OUT, 'art', 'Interface', 'WorldMap', ART)
shutil.rmtree(J(OUT, 'art'), ignore_errors=True)
os.makedirs(wm)
assert not find(ours, B.join(['Interface', 'WorldMap', ART, ART + '1.blp']))[0]
for i in range(1, 13):
    x, y = ((i - 1) % 4) * 256, ((i - 1) // 4) * 256
    save(J(wm, '%s%d.blp' % (ART, i)), blp(canvas.crop((x, y, x + 256, y + 256))))
print('world map tiles', len(os.listdir(wm)), 'labels', len(placed))
# minimap: the island entries of the donor list appended to the list our client uses now
_, trs = get(coa, 'textures' + B + 'Minimap' + B + 'md5translate.trs')
donor_lines = None
for a_, h_ in coa:
    d = read(h_, 'textures' + B + 'Minimap' + B + 'md5translate.trs')
    if d and b'azzararchipelago' in d.lower():
        donor_lines = [l for l in d.decode('latin1').splitlines() if l.lower().startswith(DIR.lower() + B)]
        donor_arch = (a_, h_)
        break
where, mine = get(ours, 'textures' + B + 'Minimap' + B + 'md5translate.trs')
assert DIR.lower().encode() not in mine.lower()
low = mine.decode('latin1').lower()
add = []
for line in donor_lines:
    key, target = line.split('\t')
    p = 'textures' + B + 'Minimap' + B + target.strip()
    data = get(coa, p)[1]
    assert data, p
    assert not find(ours, p)[0] and ('\t' + target.strip().lower() + '\r') not in low, ('minimap name taken', target)
    save(J(OUT, 'art', p), data)
    add.append(line)
nl = b'\r\n'
new = mine + (b'' if mine.endswith(b'\n') else nl) + (u'dir: %s' % DIR).encode() + nl + b''.join(l.encode('latin1') + nl for l in add)
save(J(OUT, 'art', 'textures', 'Minimap', 'md5translate.trs'), new)
save(J(OUT, 'undo_art', 'textures', 'Minimap', 'md5translate.trs'), mine)
print('minimap tiles', len(add), 'list from', where, sha(mine)[:12], '->', sha(new)[:12])
pickle.dump(dict(trs_in=sha(mine), trs_out=sha(new), trs_home=where), open(J(W, 'art.pkl'), 'wb'))
