# -*- coding: utf-8 -*-
"""GIL1A V2 = V1 unchanged + the decoded retail cache for a copied client without D:\\wow12."""
import io, os, sys, shutil, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261128')
V1 = J(DAY, u'claudefix_20261128_阶段GIL1A_V1_高版本狼人出生地吉尔尼斯_地图和服务端地面数据_Claude')
NAME = u'claudefix_20261128_阶段GIL1A_V2_高版本狼人出生地吉尔尼斯_含瘦身缓存_Claude'
V2 = J(DAY, NAME)
W = r'D:\_zsdc\gil'
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
REL = J('Data', 'Retail', 'CdnCache', 'wow-' + BUILD)
STAGE = J(W, 'stage', REL, '2', 'strict')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
C7 = u'07_瘦身缓存_覆盖到客户端根目录'
assert os.path.isdir(V1) and not os.path.exists(V2)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


for line in open(J(V1, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines():
    h, rel = line.split('  ', 1)
    assert sha(J(V1, rel)) == h, 'V1 changed: ' + rel
skip = {u'README_覆盖与测试说明.md', 'SHA256SUMS.txt', 'memory.md'}
shutil.copytree(V1, V2, ignore=lambda d, names: [n for n in names if d == V1 and n in skip])
files = sorted(f for f in os.listdir(STAGE) if f.startswith('id-') and f.endswith('.bin'))
dst = J(V2, C7, REL, '2', 'strict')
os.makedirs(dst)
size = 0
new = []
for f in files:
    shutil.copyfile(J(STAGE, f), J(dst, f))
    size += os.path.getsize(J(dst, f))
    if not os.path.exists(J(CLIENT, REL, '2', 'strict', f)):
        new.append(f)
open(J(V2, u'06_撤销', u'瘦身缓存新增文件清单.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join('Data/Retail/CdnCache/wow-%s/2/strict/%s' % (BUILD, f) for f in new) + '\n')
shutil.copyfile(J(W, 'verify_slim.py'), J(V2, 'scripts', 'verify_slim.py'))
shutil.copyfile(J(W, 'pack_gil_v2.py'), J(V2, 'scripts', 'pack_gil_v2.py'))
readme = open(J(V1, u'README_覆盖与测试说明.md'), encoding='utf-8').read()
title = u'# GIL1A V1：高版本狼人出生地(正式服吉尔尼斯) 新地图 12654'
assert title in readme
head = u'''# GIL1A V2：高版本狼人出生地(正式服吉尔尼斯) 新地图 12654 + 瘦身缓存

## 版本
| 版本 | 内容 |
|---|---|
| V1 | 地图、界面图、服务端地面数据、SQL |
| V2 | V1 原样(文件和哈希没变) + `07` 瘦身缓存 |

**已经装过 V1 的：只需要做下面的“装瘦身缓存”一步**，其他不用重装、SQL 不用重跑。

## 装瘦身缓存
1. 关闭客户端。
2. 把 `%(c7)s` 里的 `Data` 复制到客户端根目录，同名文件选覆盖。只往 `Data/Retail/CdnCache` 里加文件。

- %(n)d 个文件，约 %(mb)d MB(原版吉尔尼斯地图用到的地块、建筑、模型、贴图)。其中打包时你客户端里原来没有的 %(new)d 个。
- 作用：把客户端拷给没有 `D:\\wow12` 的电脑时，吉尔尼斯照样能显示。你本机装了 12.x，不装也能玩。
- 离线验证：让引擎找不到 `D:\\wow12`、只用这批文件，60 个地块、90 个建筑及分组、1244 个模型全部打开成功。游戏客户端实机未测。
- 发给朋友时：`Data/Retail` 整个带上(含本图的 `TwoFormsTables` 和 `aliases_maps.csv`)，以及导入过的 `Patch-X.mpq`、`Patch-ZC.mpq`。其他地图的缓存见 SLIM1A 等之前的包。
- 里面是游戏原版素材，只用于拷贝自己的客户端，不提交仓库、不放进 Release。
- 撤销：按 `06_撤销/瘦身缓存新增文件清单.txt` 删除。

---

''' % dict(c7=C7, n=len(files), mb=size // 1048576, new=len(new))
open(J(V2, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(head + readme.replace(title, u'# 地图本体(同 V1)'))
open(J(V2, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(
    open(J(V1, 'memory.md'), encoding='utf-8').read() + u'- V2 = V1 + 瘦身缓存 %d 个文件(%d MB)，离线引擎验证缺文件 0。\n' % (len(files), size // 1048576))
lines = []
for base, _, fs in os.walk(V2):
    for f in fs:
        full = J(base, f)
        rel = os.path.relpath(full, V2).replace('\\', '/')
        if rel != 'SHA256SUMS.txt':
            lines.append('%s  %s' % (sha(full), rel))
open(J(V2, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
# V1 payload identical in V2
old = dict(l.split('  ', 1)[::-1] for l in open(J(V1, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines())
now = dict(l.split('  ', 1)[::-1] for l in lines)
changed = [r for r, h in old.items() if r not in skip and now.get(r) != h]
assert not changed, changed
log = J(WS, u'协作说明_并行开发.md')
b = open(log, 'rb').read()
entry = u'| 2026-11-28 | Claude | GIL1A V2：V1 原样 + 吉尔尼斯瘦身缓存 | 候选(离线引擎验证通过，实机未测) | 仅客户端 Data/Retail/CdnCache 新增缓存文件；V1 其余内容不变 | V1 包 | 000Ascendupdate20261128/%s | 含零售原版素材，不提交仓库 |' % NAME
open(log, 'ab').write((b'' if b.endswith(b'\n') else b'\r\n') + entry.encode('utf-8') + b'\r\n')
assert open(log, 'rb').read().startswith(b)
print(V2)
print('cache files', len(files), 'MB', size // 1048576, 'new to the client', len(new), '| V1 payload files identical', len(old) - len(skip))
