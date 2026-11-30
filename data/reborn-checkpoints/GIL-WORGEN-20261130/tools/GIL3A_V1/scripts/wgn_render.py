# -*- coding: utf-8 -*-
"""Textured front and three-quarter view of the new worgen looks, from the built files and the client's creature model."""
import io, os, sys, struct, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
W = r'D:\_zsdc\gil\b3'
F = 'Creature' + B + 'worgen' + B + 'male' + B
m = carriers(F + 'worgenmale2.M2')[-1][1]
s = carriers(F + 'worgenmale200.skin')[-1][1]
nv, ov = struct.unpack_from('<II', m, 0x3C)
ni, oi, ntr, otr, np_, op, nsm, osm, nb, ob = struct.unpack_from('<10I', s, 4)
look = struct.unpack_from('<%dH' % ni, s, oi)
tri = struct.unpack_from('<%dH' % ntr, s, otr)
nl, ol = struct.unpack_from('<II', m, 0x80)
lookup = struct.unpack_from('<%dH' % nl, m, ol)
nt, ot = struct.unpack_from('<II', m, 0x50)
tx = []
for i in range(nt):
    t, fl, ln, of = struct.unpack_from('<4I', m, ot + 16 * i)
    tx.append((t, m[of:of + ln].split(b'\0')[0].decode('latin1')))


def table(b):
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    sb = b[20 + n * rs:]
    st = lambda o: sb[o:sb.index(b'\0', o)].decode('latin1')
    return {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(n)}, st


cdi, st = table(open(J(W, 'out', 'client_Patch-YB', 'DBFilesClient', 'CreatureDisplayInfo.dbc'), 'rb').read())
V = np.array([struct.unpack_from('<3f', m, ov + 48 * i) for i in range(nv)])
UV = np.array([struct.unpack_from('<2f', m, ov + 48 * i + 32) for i in range(nv)])


def image(name):
    new = J(W, 'out', 'zc', 'Creature', 'worgen', 'male', name + '.blp')
    data = open(new, 'rb').read() if os.path.exists(new) else (carriers(F + name + '.blp') or carriers(name))[-1][1]
    return np.array(Image.open(io.BytesIO(data)).convert('RGBA'))


def draw(disp, angle, size=460, head=True):
    row = cdi[disp]
    geo = row[14]
    show = {0} | {(k + 1) * 100 + ((geo >> (4 * k)) & 15) for k in range(8) if (geo >> (4 * k)) & 15}
    tex = {}
    for i, (t, name) in enumerate(tx):
        try:
            if t in (11, 12, 13):
                tex[i] = image(st(row[6 + t - 11]))
            elif t == 0 and name:
                tex[i] = image(name.rsplit('.', 1)[0])
        except Exception:
            pass
    c, sn = math.cos(angle), math.sin(angle)
    P = np.stack([V[:, 1] * c - V[:, 0] * sn, V[:, 2], V[:, 0] * c + V[:, 1] * sn], 1)      # screen x, up, depth (towards the viewer)
    heady = V[:, 2].max()
    k = size / (1.25 if head else 3.4)
    cx = (P[:, 0][V[:, 2] > heady - 0.9].mean() if head else 0)
    top = heady + 0.1 if head else 3.0
    X = size / 2 - (P[:, 0] - cx) * k
    Y = (top - P[:, 1]) * k
    out = np.full((size, size, 3), (150, 160, 175), np.uint8)
    zb = np.full((size, size), -1e9)
    for j in range(nsm):
        sm = struct.unpack_from('<10H', s, osm + 48 * j)
        if sm[0] not in show:
            continue
        batch = next((b for b in (struct.unpack_from('<BbHHHhHHHH', s, ob + 24 * q) for q in range(nb)) if b[3] == j), None)
        if batch is None or lookup[batch[9]] not in tex:
            continue
        im = tex[lookup[batch[9]]]
        th, tw = im.shape[:2]
        for a in range(sm[4], sm[4] + sm[5], 3):
            ids = [look[tri[a + q]] for q in range(3)]
            x, y, z = X[ids], Y[ids], P[ids, 2]
            x0, x1 = max(int(x.min()), 0), min(int(x.max()) + 1, size - 1)
            y0, y1 = max(int(y.min()), 0), min(int(y.max()) + 1, size - 1)
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if x1 < x0 or y1 < y0 or abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            u = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
            v = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
            w = 1 - u - v
            inside = (u >= -1e-3) & (v >= -1e-3) & (w >= -1e-3)
            if not inside.any():
                continue
            depth = u * z[0] + v * z[1] + w * z[2]
            tu = (u * UV[ids[0], 0] + v * UV[ids[1], 0] + w * UV[ids[2], 0]) % 1.0
            tv = (u * UV[ids[0], 1] + v * UV[ids[1], 1] + w * UV[ids[2], 1]) % 1.0
            px = im[np.minimum((tv * th).astype(int), th - 1), np.minimum((tu * tw).astype(int), tw - 1)]
            sub_z = zb[y0:y1 + 1, x0:x1 + 1]
            ok = inside & (depth > sub_z) & (px[..., 3] > 100)
            sub_z[ok] = depth[ok]
            out[y0:y1 + 1, x0:x1 + 1][ok] = px[..., :3][ok]
    return Image.fromarray(out), sorted(show)


font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 18)
picks = ((712011, u'深灰'), (712012, u'棕色'), (712013, u'浅灰'), (712033, u'盔甲型'))
sheet = Image.new('RGB', (460 * 4, 920), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for i, (disp, label) in enumerate(picks):
    a, shown = draw(disp, 0.35, head=True)
    b, _ = draw(disp, 0.55, head=False)
    sheet.paste(a, (i * 460, 0))
    sheet.paste(b, (i * 460, 460))
    d.text((i * 460 + 8, 6), u'%s %d' % (label, disp), font=font, fill=(0, 0, 0))
sheet.save(J(W, 'preview_worgen.png'))
print('geosets', shown, 'textures', tx)
