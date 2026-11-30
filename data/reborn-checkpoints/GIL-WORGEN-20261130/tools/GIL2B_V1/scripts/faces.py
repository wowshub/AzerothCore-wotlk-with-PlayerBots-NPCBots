# -*- coding: utf-8 -*-
"""Read only: face squares side by side - client looks the batch borrows heads from, the client's own stock female bakes, the retail sheets."""
import io, os, sys, struct
from PIL import Image, ImageDraw

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join


def table(name, a):
    b = dict(carriers('DBFilesClient' + B + name))[a]
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    r = {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(n)}
    st = b[20 + n * rs:]
    return r, (lambda o, st=st: st[o:st.find(b'\0', o)].decode('latin1') if 0 < o < len(st) else '')


cdi, s1 = table('CreatureDisplayInfo.dbc', 'Patch-YB.mpq')
cdx, s3 = table('CreatureDisplayInfoExtra.dbc', 'Patch-X.mpq')
cmd, s2 = table('CreatureModelData.dbc', 'Patch-YB.mpq')


def bake(display):
    r = cdi[display]
    name = s3(cdx[r[3]][20])
    path = name if B in name else 'Textures' + B + 'BakedNpcTextures' + B + name
    if not path.lower().endswith('.blp'):
        path += '.blp'
    c = carriers(path)
    return (Image.open(io.BytesIO(c[-1][1])).convert('RGB'), name, s2(cmd[r[1]][2])) if c else (None, name, '')


cells = []
for d in (400186, 400224, 400204):
    im, n, m = bake(d)
    cells.append(('client %d %s' % (d, m.split(B)[-1]), im))
    print(d, m, n, im and im.size, 'extra', cdx[cdi[d][3]][:8])
# stock female and male human city folk bakes of the client, for the classic layout
count = {0: 0, 1: 0}
for d, r in sorted(cdi.items()):
    x = cdx.get(r[3])
    if x and x[1] == 1 and 0 < d < 5000 and count[x[2]] < 3:
        im, n, m = bake(d)
        if im is not None:
            cells.append(('stock %d sex%d' % (d, x[2]), im))
            count[x[2]] += 1
for f in (314722, 314724, 314533):
    cells.append(('retail %d' % f, Image.open(r'D:\_zsdc\gil\b2\bake\%d.blp' % f).convert('RGB')))
sheet = Image.new('RGB', (5 * 260, ((len(cells) + 4) // 5) * 272), (40, 40, 40))
d_ = ImageDraw.Draw(sheet)
for i, (lab, im) in enumerate(cells):
    t = im.resize((512, 512)).crop((0, 320, 256, 512)) if im else Image.new('RGB', (256, 192))
    x, y = (i % 5) * 260, (i // 5) * 272
    sheet.paste(im.resize((256, 256)) if im else t, (x, y + 14))
    d_.text((x + 2, y + 1), lab, fill=(255, 255, 0))
sheet.save(r'D:\_zsdc\gil\b2\faces.png')
print(len(cells))
