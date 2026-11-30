# -*- coding: utf-8 -*-
"""ZEPHFOG2A look: a stock-style parchment map for Zephras Isle. Frame and sea from the stock Teldrassil base art,
land parchment from the stock Mulgore base art, mountains and rivers taken from the isle's own art.
Writes work/parch/{unexplored,explored,start}.png and parch.pkl (land mask)."""
import io, os, sys, pickle, collections
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
F = r'D:\_zsdc\forever'
FW = J(F, 'work')
P = J(FW, 'parch')
W_, H_ = 1002, 668
rng = np.random.default_rng(7)
img = lambda p: np.asarray(Image.open(p).convert('RGB'), dtype=np.float32)
frame_src = img(J(P, 'Teldrassil.png'))
land_src = img(J(P, 'Mulgore.png'))
art = Image.open(J(FW, 'blp', '8128990.bin')).convert('RGB').resize((H_, H_), Image.LANCZOS)
colour = np.zeros((H_, W_, 3), np.float32)
colour[:, 167:167 + H_] = np.asarray(art, np.float32)
blur = lambda a, r: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)
morph = lambda m, f: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(f), np.float32) / 255.0


def quilt(src, boxes, w, h, size=96, step=64):
    """A clean texture as large as needed, from soft overlapping random pieces of the given source boxes."""
    out = np.zeros((h + size, w + size, 3), np.float32)
    weight = np.zeros((h + size, w + size, 1), np.float32)
    ramp = np.minimum(np.arange(size) + 1, np.arange(size)[::-1] + 1).astype(np.float32)
    ramp = np.minimum(1.0, ramp / (size - step))
    soft = np.outer(ramp, ramp)[..., None]
    for y in range(0, h, step):
        for x in range(0, w, step):
            x0, y0, x1, y1 = boxes[rng.integers(len(boxes))]
            px, py = rng.integers(x0, x1 - size), rng.integers(y0, y1 - size)
            piece = src[py:py + size, px:px + size]
            if rng.random() < .5:
                piece = piece[:, ::-1]
            out[y:y + size, x:x + size] += piece * soft
            weight[y:y + size, x:x + size] += soft
    return (out / np.maximum(weight, 1e-6))[:h, :w]


# ---------------- where land is: the terrain mask, sharpened with the colours of the art
S = pickle.load(open(J(FW, 'zephras_height.pkl'), 'rb'))
T = 1600.0 / 3
coarse = Image.new('L', (W_, H_), 0)
dc = ImageDraw.Draw(coarse)
for (i, j), z in S['cells'].items():
    if z <= 300:
        continue
    X, Y = 32 * T - j * S['step'], 32 * T - i * S['step']
    px = (4231.25 - Y) / 5562.5 * W_
    py = (4956.25 - X) / 3708.33 * H_
    dc.rectangle([px - 1, py - 1, px + 2, py + 2], fill=255)
terr = np.asarray(coarse.filter(ImageFilter.MaxFilter(3)), np.float32) / 255.0
terr = (terr > .5).astype(np.float32)


def pieces(mask, least):
    """Only the connected pieces of at least `least` pixels."""
    seen = np.zeros(mask.shape, bool)
    out = np.zeros(mask.shape, np.float32)
    for sy, sx in zip(*np.nonzero(mask > .5)):
        if seen[sy, sx]:
            continue
        stack, comp = [(sy, sx)], []
        seen[sy, sx] = True
        while stack:
            y, x = stack.pop()
            comp.append((y, x))
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and not seen[ny, nx] and mask[ny, nx] > .5:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if len(comp) >= least:
            for y, x in comp:
                out[y, x] = 1
    return out


terr = pieces(terr, 4000)          # the thin streaks far out at sea are not part of the isle
c = blur(colour, 1.0)
mx, mn = c.max(axis=2), c.min(axis=2)
sat = (mx - mn) / np.maximum(mx, 1)
r, g, b = c[..., 0], c[..., 1], c[..., 2]
waterish = (sat < .30) & (b > r * .80) & (mx > 80)
inner = morph(terr, ImageFilter.MinFilter(5))
outer = morph(terr, ImageFilter.MaxFilter(9))
land = ((outer > .5) & ~waterish & ((sat > .38) | (mx < 90))).astype(np.float32)
land = morph(morph(land, ImageFilter.MedianFilter(5)), ImageFilter.MedianFilter(5))
land = pieces(land, 400)
# pale ground inside the isle: fill the enclosed gaps that are not water
gaps = 1 - land
outside = pieces(gaps, 60000)
holes = gaps * (1 - outside)
fill = holes * (1 - waterish.astype(np.float32))
land = np.clip(land + fill, 0, 1)
land = morph(land, ImageFilter.MedianFilter(5))
# two slivers of the art's background above the north-west coast are not land
land = pieces(land, 400)
seen_ = np.zeros(land.shape, bool)
for sy, sx in zip(*np.nonzero(land[:104] > .5)):
    if seen_[sy, sx]:
        continue
    stack, comp = [(sy, sx)], []
    seen_[sy, sx] = True
    while stack:
        y, x = stack.pop()
        comp.append((y, x))
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < H_ and 0 <= nx < W_ and not seen_[ny, nx] and land[ny, nx] > .5:
                seen_[ny, nx] = True
                stack.append((ny, nx))
    if max(y for y, _ in comp) < 104:
        for y, x in comp:
            land[y, x] = 0
# the last sliver of background hanging on the north-west tip, cut along a natural-looking coast
for x in range(0, 452):
    edge = int(101 + 4 * np.sin(x / 11.0) + 3 * np.sin(x / 4.3) - max(0, x - 405) * .55)
    land[:max(0, edge), x] = 0
print('land pixels', int(land.sum()))
# ---------------- layers
# sea: the colour of the stock sea, softly mottled, with paper grain (no pasted pieces, so no lettering)
samples = np.concatenate([frame_src[y0:y1, x0:x1].reshape(-1, 3) for x0, y0, x1, y1 in ((40, 520, 300, 640), (760, 330, 960, 560), (40, 220, 190, 420))])
tone = np.median(samples, axis=0) * .55 + np.array([112, 128, 136], np.float32) * .45      # a little bluer, as the stock seas


def cloud(cells, amp):
    small = Image.fromarray((rng.random((cells * 2 // 3 + 1, cells)) * 255).astype(np.uint8))
    return ((np.asarray(small.resize((W_, H_), Image.BICUBIC), np.float32) - 128) / 128 * amp)[..., None]


sea = tone + cloud(7, 16) * np.array([1.0, .8, .45], np.float32) + cloud(19, 7) + cloud(70, 4) + ((rng.random((H_, W_)) - .5) * 9)[..., None]
yy = np.arange(H_, dtype=np.float32)[:, None]
sea = sea + (np.sin(yy * 2 * np.pi / 5.0) * 2.6)[..., None]
# parchment frame: the torn border of the stock map, everything inside becomes our sea
inside = Image.new('L', (W_, H_), 0)
ImageDraw.Draw(inside).rounded_rectangle([36, 30, W_ - 36, H_ - 30], radius=36, fill=255)
inside = np.asarray(inside.filter(ImageFilter.GaussianBlur(15)), np.float32)[..., None] / 255.0
back = frame_src * (1 - inside) + sea * inside
ground = quilt(land_src, [(330, 140, 620, 520)], W_, H_, 120, 72)
ground = ground * .75 + blur(ground, 10) * .25
ground = ground * np.array([1.04, 1.03, .98], np.float32)
# mountain drawings of the isle's art, as ink on the parchment: darker and lighter strokes where the art is busy
lum = colour @ np.array([.30, .59, .11], np.float32)
detail = lum - blur(np.dstack([lum] * 3), 5)[..., 0]
busy = blur(np.dstack([np.abs(detail)] * 3), 7)[..., 0]
mount = np.clip((busy - 9.0) / 9.0, 0, 1) * ((r > g * 1.12).astype(np.float32) * .75 + .25)
mount = blur(np.dstack([mount * 255] * 3), 3)[..., 0] / 255.0
ink = ground + (detail * 1.45)[..., None] * np.array([1.0, .86, .55], np.float32)
faint = ground + (detail * .30)[..., None]
ground = faint * (1 - mount[..., None]) + ink * mount[..., None]
soft_land = np.asarray(Image.fromarray((land * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255.0
glow = morph(land, ImageFilter.MaxFilter(11))
glow = np.asarray(Image.fromarray((glow * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255.0
wide = np.asarray(Image.fromarray((morph(land, ImageFilter.MaxFilter(15)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32)[..., None] / 255.0
back = back + (np.sin(yy * 2 * np.pi / 5.0) * 7.0)[..., None] * wide * inside      # hatched water along the coast, as stock maps draw it
unexplored = back * (1 - glow * .55) + np.array([176, 178, 158], np.float32) * (glow * .55)
rim = np.clip(morph(land, ImageFilter.MaxFilter(5)) - land, 0, 1)
rim = np.asarray(Image.fromarray((rim * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)), np.float32)[..., None] / 255.0
unexplored = unexplored * (1 - soft_land) + ground * soft_land
unexplored = unexplored * (1 - rim * .85) + np.array([92, 62, 30], np.float32) * (rim * .85)
save = lambda a, n: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(J(P, n))
save(unexplored, 'unexplored.png')
# the explored picture: the original colours on the land and its rivers and shore
shore = morph(land, ImageFilter.MaxFilter(9))
cover = np.asarray(Image.fromarray((shore * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)), np.float32)[..., None] / 255.0
explored = unexplored * (1 - cover) + colour * cover
save(explored, 'explored.png')
pickle.dump(dict(land=land, cover=cover[..., 0]), open(J(P, 'parch.pkl'), 'wb'))
print('done')
