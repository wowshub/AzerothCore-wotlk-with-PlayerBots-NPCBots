# -*- coding: utf-8 -*-
"""ZEPHFOG1A: exploration fog for the Zephras Isle world map. The Forever client has no overlay pictures for this
map, so they are made here from the map art and the area id of every terrain chunk: a faded island as the
unexplored base, and one soft-edged colour piece per sub-area (land without its own sub-area goes to the nearest one).
  python fog_zeph.py preview | pack"""
import io, os, sys, struct, hashlib, shutil, pickle, collections, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance, ImageStat

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
F = r'D:\_zsdc\forever'
FW = J(F, 'work')
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
from make_worldmap import blp
S = pickle.load(open(J(FW, 'zephras.survey.pkl'), 'rb'))
R = pickle.load(open(J(F, 'rows.pkl'), 'rb'))
H = pickle.load(open(J(FW, 'zephras_height.pkl'), 'rb'))
MAPDIR, WMA, OFFSET, FIRST = 'ZephrasIsle', 20440, 40000, 5200
ZONE_SRC, SKY = 16593, 17221
LEFT, RIGHT, TOP, BOTTOM = 4231.25, -1331.25, 4956.25, 1247.92
T = 1600.0 / 3
W_, H_ = 1002, 668
to_px = lambda X, Y: ((LEFT - Y) / (LEFT - RIGHT) * W_, (TOP - X) / (TOP - BOTTOM) * H_)

# ---------------- what area every land chunk belongs to
area = {}
for x, y, e in S['tiles']:
    b = open(J(FW, 'raw', '%d.bin' % e[0]), 'rb').read()
    o = 0
    while o + 8 <= len(b):
        tag = b[o:o + 4][::-1]
        n = struct.unpack_from('<I', b, o + 4)[0]
        if tag == b'MCNK':
            ix, iy = struct.unpack_from('<II', b, o + 8 + 4)
            area[(x * 16 + ix, y * 16 + iy)] = struct.unpack_from('<I', b, o + 8 + 0x34)[0]
        o += 8 + n
height = collections.defaultdict(list)
for (i, j), z in H['cells'].items():
    height[(i // 4, j // 4)].append(z)
land = {k for k, v in height.items() if sum(z > 300 for z in v) >= len(v) // 2}
named = {k: a for k, a in area.items() if a and a not in (ZONE_SRC, SKY)}
subs = sorted(set(named.values()))
owner = {}
for k in land | set(named):
    if k in named:
        owner[k] = named[k]
    else:
        owner[k] = min(((k[0] - p[0]) ** 2 + (k[1] - p[1]) ** 2, a) for p, a in named.items())[1]
centre = lambda k: to_px(32 * T - (k[1] + .5) * T / 16, 32 * T - (k[0] + .5) * T / 16)
cw, ch = (T / 16) / (LEFT - RIGHT) * W_, (T / 16) / (TOP - BOTTOM) * H_
print('land chunks', len(land), 'with own sub-area', len(named), 'sub-areas', len(subs))

# ---------------- the full-colour canvas (exactly what ZEPH1A installed) and the faded one
art = Image.open(J(FW, 'preview_worldmap.png')).convert('RGB')
assert art.size == (W_, H_)
coast = Image.new('L', (W_, H_), 0)
d = ImageDraw.Draw(coast)
for k in owner:
    px, py = centre(k)
    d.rectangle([px - cw * .8, py - ch * .8, px + cw * .8, py + ch * .8], fill=255)
coast = coast.filter(ImageFilter.GaussianBlur(4)).point(lambda v: min(255, int(v * 1.5)))
grey = art.convert('L').filter(ImageFilter.GaussianBlur(1.2))
sepia = Image.merge('RGB', (grey.point(lambda v: int(70 + v * .62)), grey.point(lambda v: int(58 + v * .55)), grey.point(lambda v: int(40 + v * .42))))
faded = ImageEnhance.Contrast(sepia).enhance(0.55)
unexplored = Image.composite(faded, art, coast)

# ---------------- one piece per sub-area
claim = Image.new('I', (W_, H_), 0)
dc = ImageDraw.Draw(claim)
for k, a in owner.items():
    px, py = centre(k)
    dc.rectangle([px - cw * .5, py - ch * .5, px + cw * .5 + 1, py + ch * .5 + 1], fill=a)
pieces = {}
for a in subs:
    m = claim.point(lambda v, a=a: 255 if v == a else 0, 'L') if False else Image.new('L', (W_, H_), 0)
    dm = ImageDraw.Draw(m)
    for k, q in owner.items():
        if q != a:
            continue
        px, py = centre(k)
        dm.rectangle([px - cw * .8, py - ch * .8, px + cw * .8 + 1, py + ch * .8 + 1], fill=255)
    m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(4)).point(lambda v: min(255, int(v * 1.6)))
    box = m.point(lambda v: 255 if v > 6 else 0).getbbox()
    pic = art.crop(box).convert('RGBA')
    pic.putalpha(m.crop(box))
    pieces[a] = (box, pic)
full = unexplored.convert('RGBA')
for a, (box, pic) in pieces.items():
    full.alpha_composite(pic, (box[0], box[1]))
# how close "everything explored" is to the installed art, on the island
diff = ImageChops.difference(full.convert('RGB'), art).convert('L')
inside = coast.point(lambda v: 255 if v > 200 else 0)
err = ImageStat.Stat(diff, inside).mean[0]
print('all explored vs original art, mean difference on the island: %.2f of 255' % err)
unexplored.save(J(FW, 'fog_unexplored.png'))
full.convert('RGB').save(J(FW, 'fog_explored.png'))
one = unexplored.convert('RGBA')
for a in (16635, 16622):
    if a in pieces:
        one.alpha_composite(pieces[a][1], (pieces[a][0][0], pieces[a][0][1]))
one.convert('RGB').save(J(FW, 'fog_start.png'))
if sys.argv[1] != 'pack':
    sys.exit()

# ---------------- package
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
NAME = u'claudefix_20261130_阶段ZEPHFOG1A_V1_泽风岛世界地图探索迷雾_Claude'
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
assert nf == 17 and not any(r[1] == WMA for r in rows) and not any(FIRST <= r[0] < FIRST + 100 for r in rows)
at = dict(carriers('DBFilesClient' + B + 'AreaTable.dbc'))['Patch-X.mpq']
an, ars = struct.unpack_from('<I', at, 4)[0], struct.unpack_from('<I', at, 12)[0]
on_map = {struct.unpack_from('<I', at, 20 + i * ars)[0] for i in range(an) if struct.unpack_from('<I', at, 24 + i * ars)[0] == 12991}
assert len(on_map) == len(R['areas']), 'ZEPH1A area rows are not installed: %d' % len(on_map)


def pow2(v):
    p = 16
    while p < v:
        p *= 2
    return p


files, new_rows, placed = {}, [], []
nid = FIRST
for a in sorted(pieces, key=lambda a: -pieces[a][1].width * pieces[a][1].height):
    (ox, oy, r_, b_), pic = pieces[a]
    w, h = pic.size
    tex = 'Area%d' % nid
    k_ = 0
    for j in range((h + 255) // 256):
        for k in range((w + 255) // 256):
            k_ += 1
            tw, th = min(256, w - k * 256), min(256, h - j * 256)
            canvas = Image.new('RGBA', (pow2(tw), pow2(th)), (0, 0, 0, 0))
            canvas.paste(pic.crop((k * 256, j * 256, k * 256 + tw, j * 256 + th)), (0, 0))
            files['%s%d.blp' % (tex, k_)] = blp(canvas)
    ours = a + OFFSET
    assert ours in on_map, a
    off = len(strs)
    strs += tex.encode() + b'\0'
    new_rows.append([nid, WMA, ours, 0, 0, 0, 0, 0, off, w, h, ox, oy, oy, ox, min(H_, oy + h), min(W_, ox + w)])
    placed.append((tex, w, h, ox, oy))
    print('row %d area %d %s %dx%d at %d,%d textures %d' % (nid, ours, R['names'][a], w, h, ox, oy, k_))
    nid += 1
rows += new_rows
new = struct.pack('<4sIIII', b'WDBC', len(rows), nf, rs, len(strs)) + b''.join(struct.pack('<%dI' % nf, *r) for r in rows) + bytes(strs)
assert new[20:20 + n * rs] == old[20:20 + n * rs] and new[20 + len(rows) * rs:].startswith(old[20 + n * rs:])
# base tiles
base_files = {}
canvas = Image.new('RGBA', (1024, 768), (0, 0, 0, 0))
canvas.paste(unexplored.convert('RGBA'), (0, 0))
for i in range(1, 13):
    x, y = ((i - 1) % 4) * 256, ((i - 1) // 4) * 256
    base_files['%s%d.blp' % (MAPDIR, i)] = blp(canvas.crop((x, y, x + 256, y + 256)))
# rebuild the way the client draws it, from the finished files
sim = Image.new('RGBA', (1024, 768))
for i in range(1, 13):
    sim.paste(Image.open(io.BytesIO(base_files['%s%d.blp' % (MAPDIR, i)])).convert('RGBA'), (((i - 1) % 4) * 256, ((i - 1) // 4) * 256))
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
err2 = ImageStat.Stat(ImageChops.difference(sim, full.convert('RGB')).convert('L'), inside).mean[0]
print('client-rule rebuild vs direct composite on the island: %.2f' % err2)
assert err2 < 5
X = J(PKG, u'01_导入Patch-X.mpq', 'DBFilesClient')
Z = J(PKG, u'02_导入Patch-ZC.mpq', 'Interface', 'WorldMap', MAPDIR)
U = J(PKG, u'03_撤销')
write(J(X, 'WorldMapOverlay.dbc'), new)
write(J(U, u'导入Patch-X.mpq', 'DBFilesClient', 'WorldMapOverlay.dbc'), old)
for name, data in base_files.items():
    cur = carriers(B.join(['Interface', 'WorldMap', MAPDIR, name]))
    assert [x for x, _ in cur] == ['Patch-ZC.mpq'], 'ZEPH1A art not installed as expected: ' + name
    write(J(U, u'导入Patch-ZC.mpq', 'Interface', 'WorldMap', MAPDIR, name), cur[0][1])
    write(J(Z, name), data)
for name, data in files.items():
    assert not carriers(B.join(['Interface', 'WorldMap', MAPDIR, name]))
    write(J(Z, name), data)
os.makedirs(J(PKG, u'预览'))
for src, dst in (('fog_unexplored.png', u'刚进岛前.png'), ('fog_start.png', u'走过出生村和林地.png'), ('fog_explored.png', u'全部探索.png')):
    shutil.copyfile(J(FW, src), J(PKG, u'预览', dst))
put(J(U, u'Patch-ZC里新增的图.txt'), '\n'.join('Interface/WorldMap/%s/%s' % (MAPDIR, k) for k in sorted(files)) + '\n')
os.makedirs(J(PKG, 'scripts'))
shutil.copyfile(J(F, 'fog_zeph.py'), J(PKG, 'scripts', 'fog_zeph.py'))
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# ZEPHFOG1A V1：泽风岛世界地图探索迷雾

状态：候选。按客户端绘制规则离线拼合核对通过，实机未测。前提：ZEPH1A V2 已装。**只改客户端**，不用改服务端和数据库。

## 效果
- 打开泽风岛地图，岛默认是褪色的旧纸样子；走进一个子区域，那一块变成彩色并显示地名，提示发现新区域。
- 子区域图层 %(pics)d 块。
- 无限服客户端里没有这张图的原版探索图层，**这些图层是我按地块的区域范围做的**：底图是原图褪色，彩色部分是原图按区域切块、边缘羽化。没有单独区域名的陆地并到最近的子区域里。
- 这是世界地图的探索迷雾，不是游戏画面里的天气雾气。

## 安装
1. 关闭客户端和 MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-X.mpq`。导入前该文件 SHA256 开头应为 `%(old)s`，导入后为 `%(new)s`。不一致先告诉我。
3. `02` 的 `Interface` 导入 `Data/Patch-ZC.mpq`(覆盖 12 张底图，新增 %(n)d 张图层；提示数量上限时先扩大)。保存并关闭编辑器。
4. 删客户端 `Cache`，启动。

## 测试
| 步骤 | 应看到 |
|---|---|
| 用没去过泽风岛的角色 `.tele ZephrasIsle`，按 M | 褪色地图，出生村一带已变彩色 |
| 走到别的子区域 | 提示发现新区域，对应一块变彩色，和道路河流对得上 |
| `.cheat explore 1` | 全部变彩色，检查接缝和缺块 |

已经走过的地方按已探索显示。`.cheat explore 0` 会清掉该角色全部大陆的探索记录，请用测试号。

## 撤销
关客户端，把 `03_撤销` 里的文件按原位置导回 Patch-X 和 Patch-ZC。新增图层图片留着不影响。
''' % dict(pics=len(placed), old=sha(old)[:16], new=sha(new)[:16], n=len(files)))
put(J(PKG, 'memory.md'), u'# ZEPHFOG1A V1\n- 2026-11-30 泽风岛探索迷雾：WorldMapOverlay +%d 行(%d 起，WMA %d)，图层按地块区域自制。实机未测。\n' % (len(new_rows), FIRST, WMA))
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full_ = J(base_, f)
        lines.append('%s  %s' % (sha(open(full_, 'rb').read()), os.path.relpath(full_, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, text, tag):
    b = open(path, 'rb').read()
    assert b.strip() and tag.encode() not in b
    nl = b'\r\n' if b.count(b'\r\n') > b.count(b'\n') // 2 else b'\n'
    extra = (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    open(path, 'wb').write(b + extra)


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-30 ZEPHFOG1A V1(Claude，待用户安装)\n|文件|输入|输出|\n|---|---|---|\n|客户端 X WorldMapOverlay.dbc|%s|%s|\n' % (sha(old), sha(new)), 'ZEPHFOG1A')
append(J(WS, u'协作说明_并行开发.md'), u'| 2026-11-30 | Claude | ZEPHFOG1A V1：泽风岛世界地图探索迷雾 | 候选(实机未测) | 客户端 Patch-X WorldMapOverlay.dbc(+%d 行 %d 起)、Patch-ZC Interface/WorldMap/ZephrasIsle | ZEPH1A V2 之后现场版；按客户端绘制规则拼合核对 | 000Ascendupdate/000Ascendupdate20261130/%s | 仅客户端 |\n' % (len(new_rows), FIRST, NAME), 'ZEPHFOG1A')
print(PKG)
print('rows', len(new_rows), 'files', len(files), sha(old)[:16], '->', sha(new)[:16])
