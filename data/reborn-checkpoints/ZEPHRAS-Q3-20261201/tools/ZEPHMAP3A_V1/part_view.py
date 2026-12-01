# -*- coding: utf-8 -*-
"""Draw the new textures the way the client does with only the first two sub-areas explored."""
import io, struct, sys
from PIL import Image
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
F = r'D:\_zsdc\forever\q3\hdmap\files'
odbc = dict(carriers('DBFilesClient' + B + 'WorldMapOverlay.dbc'))['Patch-X.mpq']
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', odbc)
st = odbc[20 + n * rs:]
sim = Image.new('RGBA', (2048, 1536))
for i in range(1, 13):
    sim.paste(Image.open(F + '\ZephrasIsle%d.blp' % i).convert('RGBA'), (((i - 1) % 4) * 512, ((i - 1) // 4) * 512))
shown = []
for i in range(n):
    r = struct.unpack_from('<%dI' % nf, odbc, 20 + i * rs)
    if r[1] != 20440:
        continue
    name = st[r[8]:st.find(b'\0', r[8])].decode()
    if r[2] - 40000 not in (16635, 16622):
        continue
    shown.append((name, r[2]))
    w, h, ox, oy = r[9:13]
    k_ = 0
    for j in range((h + 255) // 256):
        for k in range((w + 255) // 256):
            k_ += 1
            im = Image.open(F + '\%s%d.blp' % (name, k_)).convert('RGBA')
            tw, th = min(256, w - k * 256), min(256, h - j * 256)
            layer = Image.new('RGBA', sim.size)
            layer.paste(im.crop((0, 0, tw * 2, th * 2)), ((ox + k * 256) * 2, (oy + j * 256) * 2))
            sim.alpha_composite(layer)
sim.convert('RGB').crop((0, 0, 2004, 1336)).save(r'D:\_zsdc\forever\q3\hdmap\part.png')
print(shown)
