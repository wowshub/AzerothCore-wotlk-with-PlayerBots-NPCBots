import struct, math, glob
S = 533.3333333
def height(X, Y):
    r = 32 - X / S; c = 32 - Y / S
    ty = int(math.floor(r)); tx = int(math.floor(c))
    p = r'D:\_zsdc\er_srv\ext\maps\12175%02d%02d.map' % (ty, tx)
    d = open(p, 'rb').read()
    h = struct.unpack('<11I', d[:44]); o = h[5]
    fl, gh, gm = struct.unpack('<Iff', d[o+4:o+16])
    n = 129 * 129
    if fl & 1:   # no height
        return None
    base = o + 16
    if fl & 2:
        v9 = struct.unpack('<%dH' % n, d[base:base + n * 2]); mul = (gm - gh) / 65535.0
    elif fl & 4:
        v9 = struct.unpack('<%dB' % n, d[base:base + n]); mul = (gm - gh) / 255.0
    else:
        v9 = struct.unpack('<%df' % n, d[base:base + n * 4]); mul = None
    xf = 128 * (r - ty); yf = 128 * (c - tx)
    xi, yi = int(xf), int(yf)
    def g(a, b):
        v = v9[min(a, 128) * 129 + min(b, 128)]
        return v if mul is None else gh + v * mul
    return g(xi, yi)
for name, X, Y, ref in (('murloc ref', -344.257, -2609.17, 8.098), ('murloc ref2', -375.409, -2585.21, 3.972), ('murloc ref3', -404.282, -2549.27, 6.498), ('beach landing', -432.0, -2608.0, None)):
    print(name, X, Y, 'ours', None if height(X, Y) is None else round(height(X, Y), 2), 'retail', ref)
