# -*- coding: utf-8 -*-
"""ZEPHFOG2A V1 package: new parchment base tiles and new sub-area overlay pictures (the overlay rows of ZEPHFOG1A are
rewritten in place for the new pictures)."""
import io, os, sys, struct, hashlib, shutil, pickle, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageStat

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
F = r'D:\_zsdc\forever'
FW = J(F, 'work')
PD = J(FW, 'parch')
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
from make_worldmap import blp
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
# the area ownership of every land chunk, as in fog_zeph.py
src = open(J(F, 'fog_zeph.py'), encoding='utf-8').read()
src = src[src.index('S = pickle.load'):src.index('# ---------------- the full-colour canvas')]
exec(src)
W_, H_ = 1002, 668
info = pickle.load(open(J(PD, 'parch.pkl'), 'rb'))
unexplored = Image.open(J(PD, 'unexplored.png')).convert('RGB')
explored = Image.open(J(PD, 'explored.png')).convert('RGB')
cover = Image.fromarray((np.clip(info['cover'], 0, 1) * 255).astype(np.uint8))
WMA, FIRST = 20440, 5200
# every pixel that belongs to the island goes to the nearest sub-area
claim = np.full((H_, W_), -1, np.int64)
cen = np.array([centre(k) for k in owner])
who = np.array([owner[k] for k in owner])
ys, xs = np.nonzero(np.asarray(cover) > 3)
for s0 in range(0, len(ys), 4000):
    yy, xx = ys[s0:s0 + 4000], xs[s0:s0 + 4000]
    d = (cen[None, :, 0] - xx[:, None]) ** 2 + (cen[None, :, 1] - yy[:, None]) ** 2
    claim[yy, xx] = who[d.argmin(axis=1)]
pieces = {}
for a in sorted(set(who.tolist())):
    m = Image.fromarray(((claim == a) * 255).astype(np.uint8))
    if not m.getbbox():
        continue
    m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(255, int(v * 1.6)))
    m = ImageChops.multiply(m, cover)
    box = m.point(lambda v: 255 if v > 4 else 0).getbbox()
    pic = explored.crop(box).convert('RGBA')
    pic.putalpha(m.crop(box))
    pieces[a] = (box, pic)
full = unexplored.convert('RGBA')
for a, (box, pic) in pieces.items():
    full.alpha_composite(pic, (box[0], box[1]))
inside = cover.point(lambda v: 255 if v > 240 else 0)
err = ImageStat.Stat(ImageChops.difference(full.convert('RGB'), explored).convert('L'), inside).mean[0]
print('sub-areas', len(pieces), 'all explored vs the explored picture on land: %.2f' % err)
assert err < 6
full.convert('RGB').save(J(PD, 'all.png'))
one = unexplored.convert('RGBA')
for a in (16635, 16622):
    if a in pieces:
        one.alpha_composite(pieces[a][1], (pieces[a][0][0], pieces[a][0][1]))
one.convert('RGB').save(J(PD, 'start.png'))
if len(sys.argv) < 2 or sys.argv[1] != 'pack':
    sys.exit()
# ---------------- package
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
NAME = u'claudefix_20261130_阶段ZEPHFOG2A_V1_泽风岛世界地图改为羊皮纸样式_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG)
sha = lambda b: hashlib.sha256(b).hexdigest()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


c = carriers('DBFilesClient' + B + 'WorldMapOverlay.dbc')
old = dict(c)['Patch-X.mpq']
assert not [a for a, _ in c if a.lower().startswith('patch-') and a.lower() > 'patch-x.mpq']
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', old)
rows = [list(struct.unpack_from('<%dI' % nf, old, 20 + i * rs)) for i in range(n)]
strs = bytearray(old[20 + n * rs:])
mine = [r for r in rows if r[1] == WMA]
assert len(mine) == len(pieces) and all(FIRST <= r[0] < FIRST + 100 for r in mine), (len(mine), len(pieces))


def pow2(v):
    p = 16
    while p < v:
        p *= 2
    return p


files, placed = {}, []
text = lambda o: bytes(strs[o:strs.index(0, o)]).decode()
for r in mine:
    a = r[2] - 40000
    (ox, oy, _r, _b), pic = pieces[a]
    w, h = pic.size
    tex = 'Zeph%d' % r[0]                       # new names, so the old pictures cannot be mixed in
    k_ = 0
    for j in range((h + 255) // 256):
        for k in range((w + 255) // 256):
            k_ += 1
            tw, th = min(256, w - k * 256), min(256, h - j * 256)
            canvas = Image.new('RGBA', (pow2(tw), pow2(th)), (0, 0, 0, 0))
            canvas.paste(pic.crop((k * 256, j * 256, k * 256 + tw, j * 256 + th)), (0, 0))
            files['%s%d.blp' % (tex, k_)] = blp(canvas)
    off = len(strs)
    strs += tex.encode() + b'\0'
    r[8:17] = [off, w, h, ox, oy, oy, ox, min(H_, oy + h), min(W_, ox + w)]
    placed.append((tex, w, h, ox, oy))
new = struct.pack('<4sIIII', b'WDBC', len(rows), nf, rs, len(strs)) + b''.join(struct.pack('<%dI' % nf, *r) for r in rows) + bytes(strs)
others = [i for i, r in enumerate(rows) if r[1] != WMA]
assert all(new[20 + i * rs:20 + (i + 1) * rs] == old[20 + i * rs:20 + (i + 1) * rs] for i in others)
base_files = {}
canvas = Image.new('RGBA', (1024, 768), (0, 0, 0, 0))
canvas.paste(unexplored.convert('RGBA'), (0, 0))
for i in range(1, 13):
    x, y = ((i - 1) % 4) * 256, ((i - 1) // 4) * 256
    base_files['ZephrasIsle%d.blp' % i] = blp(canvas.crop((x, y, x + 256, y + 256)))
# rebuild the way the client draws it, from the finished files
sim = Image.new('RGBA', (1024, 768))
for i in range(1, 13):
    sim.paste(Image.open(io.BytesIO(base_files['ZephrasIsle%d.blp' % i])).convert('RGBA'), (((i - 1) % 4) * 256, ((i - 1) // 4) * 256))
for tex, w, h, ox, oy in placed:
    idx = 0
    for j in range((h + 255) // 256):
        for k in range((w + 255) // 256):
            idx += 1
            im = Image.open(io.BytesIO(files['%s%d.blp' % (tex, idx)])).convert('RGBA')
            layer = Image.new('RGBA', sim.size)
            layer.paste(im.crop((0, 0, min(256, w - k * 256), min(256, h - j * 256))), (ox + k * 256, oy + j * 256))
            sim.alpha_composite(layer)
sim = sim.convert('RGB').crop((0, 0, W_, H_))
err2 = ImageStat.Stat(ImageChops.difference(sim, full.convert('RGB')).convert('L')).mean[0]
print('client-rule rebuild vs direct composite: %.2f' % err2)
assert err2 < 6
sim.save(J(PD, 'sim.png'))
X = J(PKG, u'01_导入Patch-X.mpq', 'DBFilesClient')
Z = J(PKG, u'02_导入Patch-ZC.mpq', 'Interface', 'WorldMap', 'ZephrasIsle')
U = J(PKG, u'03_撤销')
write(J(X, 'WorldMapOverlay.dbc'), new)
write(J(U, u'导入Patch-X.mpq', 'DBFilesClient', 'WorldMapOverlay.dbc'), old)
for name, data in base_files.items():
    cur = carriers(B.join(['Interface', 'WorldMap', 'ZephrasIsle', name]))
    assert [x for x, _ in cur] == ['Patch-ZC.mpq'], name
    write(J(U, u'导入Patch-ZC.mpq', 'Interface', 'WorldMap', 'ZephrasIsle', name), cur[0][1])
    write(J(Z, name), data)
for name, data in files.items():
    assert not carriers(B.join(['Interface', 'WorldMap', 'ZephrasIsle', name]))
    write(J(Z, name), data)
os.makedirs(J(PKG, u'预览'))
for s_, d_ in (('unexplored.png', u'未探索.png'), ('start.png', u'走过出生村和林地.png'), ('sim.png', u'全部探索.png')):
    shutil.copyfile(J(PD, s_), J(PKG, u'预览', d_))
os.makedirs(J(PKG, 'scripts'))
for f_ in ('parch.py', 'fog2.py', 'fog_zeph.py'):
    shutil.copyfile(J(F, f_), J(PKG, 'scripts', f_))
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# ZEPHFOG2A V1：泽风岛世界地图改为羊皮纸样式

状态：候选。按客户端绘制规则离线拼合核对通过，实机未测。前提：ZEPHFOG1A V1 已装。只改客户端。

预览在 `预览` 文件夹。

## 说明
- 无限服客户端里这张图只有一张彩色岛图(正方形)，我没有找到原版的"未探索"图层；之前灰色迷雾和两侧底色是我做的，效果差，本包替换掉。
- 现在的样子参照 3.3.5 自带地图：撕边羊皮纸边框、蓝灰色海面、土黄色陆地和手绘山脉；走过的子区域显出原版彩色。边框和陆地纸纹取自客户端自带的泰达希尔、莫高雷底图。
- 仍是自制效果，不是官方原图。

## 安装
1. 关闭客户端和 MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-X.mpq`。导入前该文件 SHA256 开头应为 `%(old)s`，导入后为 `%(new)s`。不一致先告诉我。
3. `02` 的 `Interface` 导入 `Data/Patch-ZC.mpq`(覆盖 12 张底图，新增 %(n)d 张图层)。保存并关闭编辑器。
4. 删客户端 `Cache`，启动。

## 测试
`.tele ZephrasIsle` 按 M：羊皮纸底图，走过的地方显出彩色；`.cheat explore 1` 检查接缝和缺块。

## 撤销
关客户端，把 `03_撤销` 里的文件按原位置导回。新增图层图片留着不影响。
''' % dict(old=sha(old)[:16], new=sha(new)[:16], n=len(files)))
put(J(PKG, 'memory.md'), u'# ZEPHFOG2A V1\n- 2026-11-30 用户嫌泽风岛地图丑、无羊皮纸效果：改为仿原版样式(底图重画 + %d 子区域图层，WorldMapOverlay 5200 起原行改写)。实机未测。\n' % len(pieces))
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (sha(open(full_, 'rb').read()), os.path.relpath(full_, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, text, tag):
    b = open(path, 'rb').read()
    assert b.strip() and tag.encode() not in b
    nl = b'\r\n' if b.count(b'\r\n') > b.count(b'\n') // 2 else b'\n'
    open(path, 'wb').write(b + (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl))


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-30 ZEPHFOG2A V1(Claude，待用户安装)\n|文件|输入|输出|\n|---|---|---|\n|客户端 X WorldMapOverlay.dbc|%s|%s|\n' % (sha(old), sha(new)), 'ZEPHFOG2A')
append(J(WS, u'协作说明_并行开发.md'), u'| 2026-11-30 | Claude | ZEPHFOG2A V1：泽风岛世界地图羊皮纸样式 | 候选(实机未测) | 客户端 Patch-X WorldMapOverlay.dbc(改写 5200 起 %d 行)、Patch-ZC Interface/WorldMap/ZephrasIsle | ZEPHFOG1A 之后现场版；按客户端绘制规则拼合核对 | 000Ascendupdate/000Ascendupdate20261130/%s | 仅客户端 |\n' % (len(pieces), NAME), 'ZEPHFOG2A')
print(PKG)
print('files', len(files), sha(old)[:16], '->', sha(new)[:16])
