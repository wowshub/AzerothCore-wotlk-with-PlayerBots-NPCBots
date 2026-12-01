# -*- coding: utf-8 -*-
"""FADE1C: take the other server's logo off the two Fading Island loading pictures and put the RebornWOW logo there."""
import io, os, sys, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
from make_worldmap import blp
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
J = os.path.join
W_ = r'D:\_zsdc\fading\load'
logo = Image.open(io.BytesIO(carriers('Interface' + B + 'Glues' + B + 'Common' + B + 'realm_logo.tga')[-1][1])).convert('RGBA')
logo = logo.crop(logo.getbbox())
print('logo', logo.size)


def pingpong(v, lo, hi):
    n = hi - lo
    k = np.mod(v - lo, 2 * n)
    return lo + np.where(k < n, k, 2 * n - 1 - k)


def clean(img, band_src, x0, x1, band_h, sky_poly, left, right):
    a = np.asarray(img, np.float32)
    out = a.copy()
    h, w = a.shape[:2]
    # the frame band: tile a clean piece of the same band across, blending into the picture at both ends
    sx0, sx1 = band_src
    xs = np.arange(x0, x1)
    first = a[:band_h, pingpong(xs - x0 + sx0, sx0, sx1)]
    t = np.clip(np.minimum(xs - x0, x1 - 1 - xs) / 18.0, 0, 1)[None, :, None]
    fade = np.clip((band_h - np.arange(band_h)) / 6.0, 0, 1)[:, None, None]
    out[:band_h, x0:x1] = a[:band_h, x0:x1] * (1 - t * fade) + first * (t * fade)
    # the sky under the band: continue the sky from both sides
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).polygon(sky_poly, fill=255)
    mask = np.asarray(mask.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255.0
    bx0, bx1 = min(p[0] for p in sky_poly), max(p[0] for p in sky_poly)
    by0, by1 = band_h - 4, max(p[1] for p in sky_poly) + 12
    xs = np.arange(bx0 - 8, bx1 + 8)
    xs = xs[(xs >= 0) & (xs < w)]
    rs = a[by0:by1, pingpong(bx1 + (bx1 - xs), *right)]
    if left:
        ls = a[by0:by1, pingpong(bx0 - (xs - bx0), *left)]
        u = np.clip((xs - bx0) / float(bx1 - bx0), 0, 1)
        u = (u * u * (3 - 2 * u))[None, :, None]
        fill = ls * (1 - u) + rs * u
    else:
        fill = rs
    fill = np.asarray(Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32)
    m = mask[by0:by1, xs][..., None]
    m[: 6] *= np.linspace(0, 1, 6)[:, None, None]
    out[by0:by1, xs] = out[by0:by1, xs] * (1 - m) + fill * m
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def place(img, cx, cy, width, height):
    mark = logo.resize((width, height), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=1))
    x, y = cx - width // 2, cy - height // 2
    shadow = Image.new('L', img.size, 0)
    shadow.paste(mark.getchannel('A'), (x + 5, y + 9))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .62))
    base_ = Image.composite(Image.new('RGB', img.size, (12, 8, 4)), img, shadow).convert('RGBA')
    base_.alpha_composite(mark, (x, y))
    return base_.convert('RGB')


NAMES = ('LoadScreenFadingIsland.blp', 'LoadScreenFadingIslandWide.blp')
for name in NAMES:
    path = B.join(['Interface', 'Glues', 'LoadingScreens', name])
    found = carriers(path)
    assert [a for a, _ in found] == ['Patch-ZC.mpq'], (name, [a for a, _ in found])
    old = found[0][1]
    img = Image.open(io.BytesIO(old)).convert('RGB')
    if 'Wide' in name:
        empty = clean(img, (952, 1188), 268, 950, 180, [(262, 180), (955, 180), (955, 214), (900, 262), (872, 318), (342, 318), (306, 268), (262, 214)], (0, 262), (956, 1190))
        new = place(empty, 610, 150, 660, 232)                   # the wide picture is squeezed to 16:10 on screen
    else:
        empty = clean(img, (484, 580), 20, 484, 184, [(16, 184), (490, 184), (490, 214), (450, 268), (430, 318), (82, 318), (46, 270), (16, 214)], None, (492, 584))
        new = place(empty, 256, 150, 440, 258)                   # the square picture is stretched to 4:3
    opaque = old[9] == 0                                          # same texture kind as before
    data = blp(new, opaque=opaque)
    assert Image.open(io.BytesIO(data)).size == img.size
    os.makedirs(J(W_, 'files'), exist_ok=True)
    os.makedirs(J(W_, 'undo'), exist_ok=True)
    open(J(W_, 'files', name), 'wb').write(data)
    open(J(W_, 'undo', name), 'wb').write(old)
    short = 'wide' if 'Wide' in name else 'square'
    Image.open(io.BytesIO(data)).convert('RGB').save(J(W_, 'new_%s.png' % short))
    empty.save(J(W_, 'empty_%s.png' % short))
    print(name, img.size, 'header', list(old[8:12]), '->', list(data[8:12]), len(old), len(data))
# how they look on the screen
wide = Image.open(J(W_, 'new_wide.png')).resize((1280, 800), Image.LANCZOS)
square = Image.open(J(W_, 'new_square.png')).resize((1067, 800), Image.LANCZOS)
side = Image.new('RGB', (1280 + 12 + 1067, 800), (255, 220, 0))
side.paste(wide, (0, 0))
side.paste(square, (1292, 0))
side.save(J(W_, 'screen_view.png'))
