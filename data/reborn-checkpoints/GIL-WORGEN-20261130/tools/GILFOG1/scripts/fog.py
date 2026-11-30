# -*- coding: utf-8 -*-
"""GILFOG1 V1: exploration fog for the new Gilneas zone map: unexplored retail base art + retail overlay pictures."""
import io, os, sys, csv, struct, hashlib, shutil, subprocess, collections
from PIL import Image, ImageChops, ImageStat

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
W = r'D:\_zsdc\gil'
RAW = J(W, 'blpraw')
A = r'D:\_zsdc\wago_ach\data'
NAME = u'claudefix_20261128_阶段GILFOG1_V1_吉尔尼斯世界地图探索迷雾_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261128', NAME)
assert not os.path.exists(PKG)
WMA, FIRST, OFFSET, MAPDIR = 20430, 5100, 30000, 'RetailGilneas'
sha = lambda b: hashlib.sha256(b).hexdigest()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def dbc(b):
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    return [list(struct.unpack_from('<%dI' % nf, b, 20 + i * rs)) for i in range(n)], bytearray(b[20 + n * rs:]), nf, rs


c = carriers('DBFilesClient' + B + 'WorldMapOverlay.dbc')
old_dbc = dict(c)['Patch-X.mpq']
assert not [a for a, _ in c if a.lower().startswith('patch-') and a.lower() > 'patch-x.mpq']
rows, strs, nf, rs = dbc(old_dbc)
assert nf == 17 and not any(r[1] == WMA for r in rows) and not any(FIRST <= r[0] < FIRST + 100 for r in rows)
areas_rows, _, _, _ = dbc(dict(carriers('DBFilesClient' + B + 'AreaTable.dbc'))['Patch-X.mpq'])
on_map = {r[0] for r in areas_rows if r[1] == 12654}
ov = [r for r in csv.DictReader(open(J(A, 'WorldMapOverlay.csv'), encoding='utf-8-sig')) if r['UiMapArtID'] == '184']
tiles = collections.defaultdict(list)
for r in csv.DictReader(open(J(A, 'WorldMapOverlayTile.csv'), encoding='utf-8-sig')):
    if r['LayerIndex'] == '0':
        tiles[r['WorldMapOverlayID']].append((int(r['RowIndex']), int(r['ColIndex']), int(r['FileDataID'])))
art = {int(r['RowIndex']) * 4 + int(r['ColIndex']) + 1: int(r['FileDataID']) for r in csv.DictReader(open(r'D:\_zsdc\wago69587\UiMapArtTile.csv', encoding='utf-8-sig'))
       if r['UiMapArtID'] == '184' and r['LayerIndex'] == '0'}
# which areas on our maps reveal each picture; retail names some areas its tiles no longer use
REVEAL = {2778: [6546, 4734], 2779: [6545, 4786], 2785: [4790, 4789], 3028: [4756, 4757, 4758, 4759]}
EXTRA = [(3028, [4755, 4761])]          # a second row for the same city picture: more areas than one row holds
base = Image.new('RGBA', (1024, 768))
for i, f in art.items():
    base.paste(Image.open(J(RAW, '%d.blp' % f)).convert('RGBA'), (((i - 1) % 4) * 256, ((i - 1) // 4) * 256))
preview = base.copy()


def pow2(v):
    p = 16
    while p < v:
        p *= 2
    return p


files, new_rows, boxes, revealed = {}, [], [], set()
nid = FIRST
made = {}
for o in sorted(ov, key=lambda o: int(o['ID'])):
    oid, w, h, ox, oy = (int(o[k]) for k in ('ID', 'TextureWidth', 'TextureHeight', 'OffsetX', 'OffsetY'))
    mine = tiles.get(o['ID'], [])
    if not mine:
        continue
    assert len(mine) == ((w + 255) // 256) * ((h + 255) // 256), (oid, len(mine))
    todo = [f for _, _, f in mine if not os.path.exists(J(RAW, '%d.blp' % f))]
    assert not todo, ('extract first', todo)
    pic = Image.new('RGBA', (w, h))
    for row, col, f in mine:
        im = Image.open(J(RAW, '%d.blp' % f)).convert('RGBA')
        pic.paste(im.crop((0, 0, min(im.width, w - col * 256), min(im.height, h - row * 256))), (col * 256, row * 256))
    layer = Image.new('RGBA', base.size)
    layer.paste(pic, (ox, oy))
    preview.alpha_composite(layer)
    tex = 'Area%d' % nid
    n = 0
    for j in range((h + 255) // 256):
        for k in range((w + 255) // 256):
            n += 1
            tw, th = min(256, w - k * 256), min(256, h - j * 256)
            canvas = Image.new('RGBA', (pow2(tw), pow2(th)), (0, 0, 0, 0))
            canvas.paste(pic.crop((k * 256, j * 256, k * 256 + tw, j * 256 + th)), (0, 0))
            files['%s%d.blp' % (tex, n)] = blp(canvas)
    retail_ids = REVEAL.get(oid) or [int(o['AreaID_%d' % i]) for i in range(4) if int(o['AreaID_%d' % i])]
    top, bottom, left, right = (int(o['HitRect' + s]) for s in ('Top', 'Bottom', 'Left', 'Right'))
    if not (left < right and top < bottom):
        top, bottom, left, right = oy, min(668, oy + h), ox, min(1002, ox + w)
    off = len(strs)
    strs += tex.encode() + b'\0'
    for retail in [retail_ids] + [e for i, e in EXTRA if i == oid]:
        ids = [a + OFFSET for a in retail if a + OFFSET in on_map][:4]
        assert ids, (oid, retail)
        revealed |= set(ids)
        new_rows.append([nid, WMA] + ids + [0] * (4 - len(ids)) + [0, 0, off, w, h, ox, oy, top, left, bottom, right])
        print('overlay %d -> row %d texture %s %dx%d at %d,%d pieces %d areas %s' % (oid, nid, tex, w, h, ox, oy, n, ids))
        nid += 1
    boxes.append((tex, w, h, ox, oy))
rows += new_rows
assert all(len(r) == nf for r in new_rows)
new_dbc = struct.pack('<4sIIII', b'WDBC', len(rows), nf, rs, len(strs)) + b''.join(struct.pack('<%dI' % nf, *r) for r in rows) + bytes(strs)
n_old = struct.unpack_from('<I', old_dbc, 4)[0]
assert new_dbc[20:20 + n_old * rs] == old_dbc[20:20 + n_old * rs] and new_dbc[20 + len(rows) * rs:].startswith(old_dbc[20 + n_old * rs:])

# rebuild the way the client draws it (WorldMapFrame_Update) from the files just made, compare with the direct composite
sim = base.copy()
for tex, w, h, ox, oy in boxes:
    idx = 0
    for j in range((h + 255) // 256):
        for k in range((w + 255) // 256):
            idx += 1
            im = Image.open(io.BytesIO(files['%s%d.blp' % (tex, idx)])).convert('RGBA')
            tw, th = min(256, w - k * 256), min(256, h - j * 256)
            cut = im.crop((0, 0, tw, th))
            layer = Image.new('RGBA', base.size)
            layer.paste(cut, (ox + k * 256, oy + j * 256))
            sim.alpha_composite(layer)
a = sim.convert('RGB').crop((0, 0, 1002, 668))
b = preview.convert('RGB').crop((0, 0, 1002, 668))
err = sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3
print('client-rule rebuild vs direct composite: mean difference %.2f of 255' % err)
assert err < 4

# ---------------- package
X = J(PKG, u'01_导入Patch-X.mpq', 'DBFilesClient')
Z = J(PKG, u'02_导入Patch-ZC.mpq', 'Interface', 'WorldMap', MAPDIR)
U = J(PKG, u'03_撤销')
write(J(X, 'WorldMapOverlay.dbc'), new_dbc)
write(J(U, u'导入Patch-X.mpq', 'DBFilesClient', 'WorldMapOverlay.dbc'), old_dbc)
for i, f in art.items():
    name = '%s%d.blp' % (MAPDIR, i)
    cur = carriers(B.join(['Interface', 'WorldMap', MAPDIR, name]))
    assert [x for x, _ in cur] == ['Patch-ZC.mpq'], 'GIL1A art not installed as expected: ' + name
    write(J(U, u'导入Patch-ZC.mpq', 'Interface', 'WorldMap', MAPDIR, name), cur[0][1])
    data = open(J(RAW, '%d.blp' % f), 'rb').read()          # the retail unexplored tile, byte for byte
    write(J(Z, name), data)
for name, data in files.items():
    assert not carriers(B.join(['Interface', 'WorldMap', MAPDIR, name]))
    write(J(Z, name), data)
os.makedirs(J(PKG, u'预览'))
base.convert('RGB').crop((0, 0, 1002, 668)).save(J(PKG, u'预览', u'未探索.png'))
a.save(J(PKG, u'预览', u'全部探索.png'))
open(J(U, u'Patch-ZC里新增的图.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join('Interface/WorldMap/%s/%s' % (MAPDIR, n) for n in sorted(files)) + '\n')
os.makedirs(J(PKG, 'scripts'))
shutil.copyfile(J(W, 'fog.py'), J(PKG, 'scripts', 'fog.py'))
open(J(PKG, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(u'''# GILFOG1 V1：吉尔尼斯世界地图探索迷雾

状态：候选。按客户端绘制规则离线拼合核对通过，实机未测。前提：GIL1A 已装。只改客户端，不用改服务端和数据库。

## 效果
- 吉尔尼斯全图默认是零售原版的“未探索”底图。
- 走进一个子区域，那一块显出彩色地图和地名，并提示发现新区域。零售原版图层 %(pics)d 块。
- 吉尔尼斯城的城区图保持完整显示(零售城区图本来没有迷雾图层)。
- 零售有几个图层指向地块里已经不用的旧区域号，改成由同位置的现用区域触发：烬石矿脉、格雷迈恩庄园、北门树林。

## 安装
1. 关闭客户端和 MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-X.mpq`。导入前该文件 SHA256 开头应为 `%(old)s`，导入后为 `%(new)s`。不一致先告诉我。
3. `02` 的 `Interface` 导入 `Data/Patch-ZC.mpq`(覆盖 12 张底图，新增 %(n)d 张图层)。保存并关闭编辑器。
4. 删客户端 `Cache` 里的 `WDB`，启动。

## 测试
| 步骤 | 应看到 |
|---|---|
| 用没去过吉尔尼斯的角色 `.tele RetailGilneas`，按 M，缩小到全图 | 底图；吉尔尼斯城一带应已变彩色 |
| 走到别的子区域 | 提示发现新区域，对应一块变彩色，和道路河流对得上 |
| `.cheat explore 1` | 全部显出，检查有没有错位、接缝、缺块 |
| `.cheat explore 0` 后重登 | 恢复迷雾(会清掉该角色全部大陆的探索记录，请用测试号) |

已经用某个角色在吉尔尼斯走过的地方，再走进去时按已探索显示。

## 撤销
关客户端，把 `03_撤销` 里的文件按原位置导回 Patch-X 和 Patch-ZC。新增图层图片留着不影响。
''' % dict(pics=len(boxes), old=sha(old_dbc)[:16], new=sha(new_dbc)[:16], n=len(files)))
open(J(PKG, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(u'# GILFOG1 V1\n- 2026-11-28 吉尔尼斯探索迷雾：WorldMapOverlay +%d 行(ID %d 起，WMA %d)，底图换零售未探索原图。实机未测。\n' % (len(new_rows), FIRST, WMA))
open(J(PKG, 'tutor.md'), 'w', encoding='utf-8', newline='\n').write(u'# 零售地图加探索迷雾\n1. 底图用零售 UiMapArt 原图(未探索)。\n2. WorldMapOverlay 行：区域号换成本图实际使用的编号，零售指向旧区域的改用同位置现用区域。\n3. 两端 AreaTable 的探索位必须一致。\n4. 按客户端绘制规则拼回去和直接叠加比对。\n')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(open(full, 'rb').read()), os.path.relpath(full, PKG).replace('\\', '/')))
open(J(PKG, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, text):
    b_ = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in b_ else b'\n'
    extra = (b'' if b_.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    assert b'GILFOG1' not in b_
    open(path, 'ab').write(extra)
    assert open(path, 'rb').read() == b_ + extra


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-28 GILFOG1 V1(Claude，待用户安装)\n|文件|输入|输出|\n|---|---|---|\n|客户端 X WorldMapOverlay.dbc|%s|%s|\n' % (sha(old_dbc), sha(new_dbc)))
append(J(WS, u'协作说明_并行开发.md'), u'| 2026-11-28 | Claude | GILFOG1 V1：吉尔尼斯世界地图探索迷雾 | 候选(实机未测) | 客户端 Patch-X WorldMapOverlay.dbc(+%d 行)、Patch-ZC Interface/WorldMap/RetailGilneas | GIL1A 之后现场版 | 000Ascendupdate20261128/%s | 仅客户端 |\n' % (len(new_rows), NAME))
print(PKG)
print('rows', len(new_rows), 'pictures', len(boxes), 'files', len(files), 'areas that reveal', len(revealed))
