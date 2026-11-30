# -*- coding: utf-8 -*-
"""Draw the gates from the converted files: front view (width x height) with their own textures, plus the texture sheet."""
import io, os, sys, struct, pickle
from PIL import Image, ImageDraw

W = r'D:\_zsdc\gil\gate'
CACHE = os.path.join(W, 'stage', 'Data', 'Retail', 'CdnCache', 'wow-c9fa1a64b0170829cc5c5c98c71025c3', '2', 'strict')
seen = pickle.load(open(os.path.join(W, 'assets.pkl'), 'rb'))
tex = {}
for f in seen:
    b = open(os.path.join(CACHE, 'id-%d.bin' % f), 'rb').read()[16:]
    if b[:4] == b'BLP2':
        tex[f] = Image.open(io.BytesIO(b)).convert('RGBA')
print('textures', {f: t.size for f, t in tex.items()})


def render(model, txid_of):
    m = open(os.path.join(W, 'converted', 'retail', 'GilGate', model + '.m2') if os.path.isdir(os.path.join(W, 'converted', 'retail')) else next(os.path.join(d, model + '.m2') for d, _, fs in os.walk(os.path.join(W, 'converted')) if model + '.m2' in fs), 'rb').read()
    folder = next(d for d, _, fs in os.walk(os.path.join(W, 'converted')) if model + '00.skin' in fs)
    sk = open(os.path.join(folder, model + '00.skin'), 'rb').read()
    nv, vo = struct.unpack_from('<II', m, 0x3c)
    V = [struct.unpack_from('<3f', m, vo + 48 * i) for i in range(nv)]
    UV = [struct.unpack_from('<2f', m, vo + 48 * i + 32) for i in range(nv)]
    ni, oi = struct.unpack_from('<II', sk, 4)
    idx = struct.unpack_from('<%dH' % ni, sk, oi)
    nt, ot = struct.unpack_from('<II', sk, 12)
    tris = struct.unpack_from('<%dH' % nt, sk, ot)
    nsub, osub = struct.unpack_from('<II', sk, 28)
    nbat, obat = struct.unpack_from('<II', sk, 36)
    ntl, otl = struct.unpack_from('<II', m, 0x80)
    lookup = struct.unpack_from('<%dH' % ntl, m, otl)
    scale = 18.0
    ys = [v[1] for v in V]
    zs = [v[2] for v in V]
    size = (int((max(ys) - min(ys)) * scale) + 8, int((max(zs) - min(zs)) * scale) + 8)
    img = Image.new('RGBA', size, (120, 130, 150, 255))
    px = img.load()
    depth = {}
    done = set()
    for b in range(nbat):
        q = obat + 24 * b
        sub = struct.unpack_from('<H', sk, q + 4)[0]
        combo = struct.unpack_from('<H', sk, q + 16)[0]
        if sub in done:
            continue
        done.add(sub)
        t = txid_of[lookup[combo]] if lookup[combo] < len(txid_of) else None
        T = tex.get(t)
        _, _, _, _, start, count = struct.unpack_from('<6H', sk, osub + 48 * sub)
        for k in range(start, start + count, 3):
            p = [idx[tris[k + j]] for j in range(3)]
            P = [((V[i][1] - min(ys)) * scale + 4, (max(zs) - V[i][2]) * scale + 4, V[i][0], UV[i]) for i in p]
            (x0, y0, d0, a), (x1, y1, d1, bb), (x2, y2, d2, c) = P
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-6:
                continue
            for yy in range(max(0, int(min(y0, y1, y2))), min(size[1], int(max(y0, y1, y2)) + 1)):
                for xx in range(max(0, int(min(x0, x1, x2))), min(size[0], int(max(x0, x1, x2)) + 1)):
                    l0 = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
                    l1 = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
                    l2 = 1 - l0 - l1
                    if min(l0, l1, l2) < -0.001:
                        continue
                    d = l0 * d0 + l1 * d1 + l2 * d2
                    if (xx, yy) in depth and depth[xx, yy] >= d:
                        continue
                    if T:
                        u = l0 * a[0] + l1 * bb[0] + l2 * c[0]
                        v = l0 * a[1] + l1 * bb[1] + l2 * c[1]
                        col = T.getpixel((int(u % 1 * T.width) % T.width, int(v % 1 * T.height) % T.height))
                        if col[3] < 100:
                            continue
                    else:
                        col = (80, 80, 80, 255)
                    depth[xx, yy] = d
                    px[xx, yy] = col[:3] + (255,)
    return img


m = None
for f in (310495, 310496):
    b = open(os.path.join(CACHE, 'id-%d.bin' % f), 'rb').read()[16:]
    o = 0
    txid = ()
    while o + 8 <= len(b):
        n = struct.unpack_from('<I', b, o + 4)[0]
        if b[o:o + 4] == b'TXID':
            txid = struct.unpack_from('<%dI' % (n // 4), b, o + 8)
        o += 8 + n
    img = render('GilGateA' if f == 310495 else 'GilGateB', txid)
    img.save(os.path.join(W, 'gate_%d.png' % f))
    print(f, img.size, 'textures', txid)
a, b = Image.open(os.path.join(W, 'gate_310496.png')), Image.open(os.path.join(W, 'gate_310495.png'))
s = Image.new('RGB', (a.width + b.width + 20, max(a.height, b.height)), (20, 20, 20))
s.paste(a, (0, 0))
s.paste(b, (a.width + 20, 0))
s.save(os.path.join(W, 'gates.png'))
