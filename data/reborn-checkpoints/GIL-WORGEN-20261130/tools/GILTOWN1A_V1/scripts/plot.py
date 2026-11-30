import pickle, struct, math
exec(open(r'D:\_zsdc\gil\b5\floor.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
from PIL import Image, ImageDraw, ImageFont
S_ = pickle.load(open(r'D:\_zsdc\gil\vendors\sql.pkl', 'rb'))
b = open(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc' + chr(92) + 'FactionTemplate.dbc', 'rb').read()
_, c, nf, rs, ss = struct.unpack_from('<4sIIII', b)
for i in range(c):
    r = struct.unpack_from('<%dI' % nf, b, 20 + i * rs)
    if r[0] in (1, 11, 12, 35, 55, 80, 2050):
        print('faction template', r[0], 'ours', r[3], 'friend', r[4], 'hostile', r[5])
C = (-1866.53, 2285.67, 42.18)
K, R = 16, 30
im = Image.new('RGB', (2 * R * K, 2 * R * K), (25, 25, 25))
d = ImageDraw.Draw(im)
pt = lambda x, y: ((C[1] - y + R) * K, (C[0] - x + R) * K)     # north up (+X), west left (+Y)
for p, _ in nav:
    if any(abs(v[0] - C[0]) < R and abs(v[1] - C[1]) < R and abs(v[2] - C[2]) < 6 for v in p):
        d.polygon([pt(v[0], v[1]) for v in p], fill=(70, 95, 70), outline=(90, 120, 90))
f = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 13)
for e, (x, y, z, o) in S_['chosen'].items():
    u, v = pt(x, y)
    col = (255, 200, 0) if e in S_['VENDORS'] else (90, 180, 255)
    d.ellipse([u - 6, v - 6, u + 6, v + 6], fill=col)
    d.line([(u, v), (u - math.sin(o) * 14, v - math.cos(o) * 14)], fill=col, width=2)
    d.text((u - 20, v + 6), S_['names'][e], font=f, fill=col)
for lab, (x, y), col in (('你给的位置', C[:2], (255, 60, 60)), ('格温', (-1862, 2263), (255, 255, 255))):
    u, v = pt(x, y)
    d.rectangle([u - 7, v - 7, u + 7, v + 7], fill=col)
    d.text((u + 9, v - 8), lab, font=f, fill=col)
d.text((6, 4), '上北下南，左西右东；黄=商人，蓝=训练师等', font=f, fill=(255, 255, 255))
im.save(r'D:\_zsdc\gil\vendors\layout.png')
