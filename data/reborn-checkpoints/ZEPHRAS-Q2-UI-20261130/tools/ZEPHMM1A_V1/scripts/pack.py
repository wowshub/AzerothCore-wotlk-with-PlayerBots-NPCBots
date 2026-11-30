# -*- coding: utf-8 -*-
"""ZEPHMM1A V1: indoor minimap pictures for the buildings and caves of Zephras Isle (client data only)."""
import io, os, sys, struct, pickle, hashlib, shutil, collections, math
from PIL import Image, ImageDraw

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
M = r'D:\_zsdc\forever\mm'
J = os.path.join
FW = r'D:\_zsdc\forever\work'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
OVL = u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\TwoFormsTables'
want = pickle.load(open(J(M, 'want.pkl'), 'rb'))
T = pickle.load(open(J(M, 'tiles.pkl'), 'rb'))
placed = pickle.load(open(J(M, 'wmos.pkl'), 'rb'))
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
BS = chr(92)
NAME = u'claudefix_20261130_阶段ZEPHMM1A_V1_泽风岛洞穴和建筑室内小地图_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG)
sha = lambda d: hashlib.sha256(d).hexdigest()
body = lambda i: open(next(p for p in (J(OVL, '%d.bin' % i), J(FW, 'raw', '%d.bin' % i)) if os.path.exists(p)), 'rb').read()
trsname = BS.join(['textures', 'Minimap', 'md5translate.trs'])
found = carriers(trsname)
zc = dict(found)['Patch-ZC.mpq']
later = [a for a, _ in found if a.lower().startswith('patch-') and a.lower() > 'patch-zc.mpq']
assert not later, later
assert b'dir: ZephrasIsle' in zc


def parse(data):
    """The client's own reading of the list: one 'name<TAB>file' per line, a final line without a line end is lost."""
    text = data.decode('latin-1')
    lines = text.split('\r\n')[:-1] if text.endswith('\n') else text.split('\r\n')[:-1]
    return {l.split('\t')[0].lower(): l.split('\t')[1] for l in lines if '\t' in l}


before = parse(zc)
add, files = ['dir: ZephrasWMO'], {}
for (m, g, x, y), fid in sorted(want.items()):
    key = BS + '%d_%03d_%02d_%02d.blp' % (m, g, x, y)           # the client drops six characters of "retail\<id>"
    assert key.lower() not in before, key
    d = body(fid)
    assert d[:4] == b'BLP2'
    out = hashlib.md5(('zephras-wmo/%d' % fid).encode()).hexdigest() + '.blp'
    files[out] = d
    add.append('%s\t%s' % (key, out))
for n in files:
    assert not carriers(BS.join(['textures', 'Minimap', n])), n
new = zc + (b'' if zc.endswith(b'\n') else b'\r\n') + ('\r\n'.join(add) + '\r\n').encode('latin-1')
after = parse(new)
assert all(after[k] == v for k, v in before.items()) and len(after) == len(before) + len(want), (len(before), len(after), len(want))
# every block the client asks for inside these groups has a picture
asked = 0
for m, v in T.items():
    for g in sorted({r[0] for r in v['rows']}):
        r = v['groups'][g]
        for y in range(math.ceil((r[5] - r[2]) / 128.0)):
            for x in range(math.ceil((r[4] - r[1]) / 128.0)):
                key = (BS + '%d_%03d_%02d_%02d.blp' % (m, g, x, y)).lower()
                asked += key in after
print('entries', len(want), 'pictures', len(files), 'blocks with a picture', asked)
Z = J(PKG, u'01_导入Patch-ZC.mpq', 'textures', 'Minimap')
os.makedirs(Z)
for n, d in files.items():
    open(J(Z, n), 'wb').write(d)
open(J(Z, 'md5translate.trs'), 'wb').write(new)
U = J(PKG, u'02_撤销_导入Patch-ZC.mpq', 'textures', 'Minimap')
os.makedirs(U)
open(J(U, 'md5translate.trs'), 'wb').write(zc)
os.makedirs(J(PKG, 'scripts'))
for f in ('wmos.py', 'tiles.py', 'check.py', 'pack.py'):
    shutil.copyfile(J(M, f), J(PKG, 'scripts', f))
# preview of the two caves: pictures laid out by group boxes
os.makedirs(J(PKG, u'预览'))
for m, title in ((111221, u'乌萨拉洞穴_111221'), (111137, u'强盗洞穴_111137')):
    v = T[m]
    got = [(g, x, y, fid) for (mm, g, x, y), fid in want.items() if mm == m]
    boxes = [v['groups'][g] for g, x, y, fid in got]
    x0, y0 = min(b[1] for b in boxes), min(b[2] for b in boxes)
    x1, y1 = max(b[4] for b in boxes) + 140, max(b[5] for b in boxes) + 140
    im = Image.new('RGBA', (int((x1 - x0) * 2), int((y1 - y0) * 2)), (25, 25, 25, 255))
    for g, x, y, fid in sorted(got, key=lambda t: v['groups'][t[0]][3]):
        b = v['groups'][g]
        t = Image.open(io.BytesIO(body(fid))).convert('RGBA')
        # model x runs to the right, model y upward in the minimap's own frame
        px = int((b[1] - x0) * 2) + x * 256
        py = im.height - int((b[2] - y0) * 2) - y * 256 - t.height
        im.alpha_composite(t, (px, max(0, py)))
    bbox = im.point(lambda p: p).convert('RGB')
    bbox.save(J(PKG, u'预览', title + '.png'))
models = sorted({m for m, g, x, y in want})
count = collections.Counter(v['fdid'] for v in placed.values())
rows = u'\n'.join(u'|%d|%d|%d|%d|' % (m, count[m], len({g for mm, g, x, y in want if mm == m}), sum(1 for mm, g, x, y in want if mm == m)) for m in models)
text = u'''# ZEPHMM1A V1：泽风岛洞穴和建筑的室内小地图

状态：离线检查通过，**实机未测**。只改客户端资源，不动服务端和数据库，和任务包互不影响。

## 原因
在建筑模型内部时，客户端按模型名去 `md5translate.trs` 里找室内小地图图片。泽风岛地图移植时只做了室外地面小地图，这些模型没有条目，所以小地图是黑的。

## 内容
从无限服客户端取暴雪原版的室内小地图，%(n)d 张，覆盖岛上 %(nm)d 种有室内图的模型(含乌萨拉洞穴 111221、高地强盗洞穴 111137)。

|模型编号|岛上摆放数|分组数|图片数|
|---|---|---|---|
%(rows)s

其余模型是只有一两个分组的小建筑或室外结构，原版没有室内图，在里面仍显示地面小地图。

## 覆盖前核对
`Patch-ZC.mpq` 里的 `textures\\Minimap\\md5translate.trs` 导入前 SHA256 应以 `%(a)s` 开头，导入后 `%(b)s`。不一致先别导入，告诉我。

## 安装
1. 关闭客户端和 MPQ 编辑器里打开的补丁。
2. 把 `01` 里的 `textures` 目录导入 `Data/Patch-ZC.mpq`(同名文件覆盖)。
3. 启动客户端即可，不用重启服务端。

## 测试
| 位置 | 应看到 |
|---|---|
| 乌萨拉洞穴 `.go xyz 3986 2105 1002 12991` 附近，走进洞里 | 圆形小地图显示洞穴轮廓，随走动移动 |
| 高地强盗洞穴(瀑布后面) `.go xyz 3685 1412 828 12991` | 同上 |
| 走出洞口 | 恢复室外小地图 |

重点看：图和实际通道对不对得上(有没有旋转或错位)。

## 撤销
把 `02` 里的 `md5translate.trs` 导回 `Patch-ZC.mpq`。多出的图片没有条目指向，不影响游戏。
''' % dict(n=len(files), nm=len(models), rows=rows, a=sha(zc)[:16], b=sha(new)[:16])
open(J(PKG, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(text)
open(J(PKG, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(u'# ZEPHMM1A V1\n- 2026-11-30 零售/无限服模型的室内小地图：清单键为 "\\<FDID>_<组3位>_<x2位>_<y2位>.blp"(客户端从 retail\\<FDID>.wmo 去掉 6 个字符)；图来自 WMOMinimapTexture.db2(FDID 1323241，行=组、x、256+y、文件)，原样可用。实机未测。\n')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(open(full, 'rb').read()), os.path.relpath(full, PKG).replace('\\', '/')))
open(J(PKG, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, lines_, tag):
    d = open(path, 'rb').read()
    assert d.strip() and tag.encode() not in d, path
    nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
    open(path, 'wb').write(d + (b'' if d.endswith(b'\n') else nl) + nl.join(x.encode('utf-8') for x in lines_) + nl)


row = (u'| 2026-11-30 | Claude | ZEPHMM1A V1：泽风岛洞穴和建筑室内小地图(%d 种模型 %d 张) | 候选(实机未测) | 客户端 Patch-ZC textures/Minimap/md5translate.trs(只追加)与 %d 张图；无服务端改动 '
       u'| 现场=ZEPH1A 追加后的清单；原条目逐条一致、每个键有图 | 000Ascendupdate/000Ascendupdate20261130/%s | 之后改 md5translate.trs 请以本包输出为底 |') % (len(models), len(files), len(files), NAME)
assert row.count(u' | ') == 7
append(J(WS, u'协作说明_并行开发.md'), [row], 'ZEPHMM1A V1')
append(J(WS, u'台账_YB_XA共享文件哈希.md'), [u'', u'## 2026-11-30 ZEPHMM1A V1(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|', u'|客户端 ZC md5translate.trs|%s|%s|' % (sha(zc), sha(new))], 'ZEPHMM1A V1')
print(PKG)
print(sha(zc)[:16], '->', sha(new)[:16], 'models', models)
