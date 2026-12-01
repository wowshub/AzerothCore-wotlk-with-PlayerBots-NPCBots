# -*- coding: utf-8 -*-
"""FADE1D V1: flatten the four live occluder groups around Hardluck; an optional second set marks the town's indoor rooms as also outdoor."""
import sys, struct, pickle, collections, math
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
exec(open(r'D:\_zsdc\fading\fmtlib.py', encoding='utf-8').read())
live = pickle.load(open(J(W, 'occ', 'live.pkl'), 'rb'))
T = pickle.load(open(J(W, 'occ', 'town.pkl'), 'rb'))
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
NAME = u'claudefix_20261201_阶段FADE1D_V1_消逝群岛霉运港建筑转视角消失修复_导入Patch-ZC_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261201', NAME)
assert not os.path.exists(PKG)
main, extra, rows = [], [], []
for name, g, label, gname, gflags, nv, a, ga in live:
    path = name[:-4] + '_%03d.wmo' % g
    src, old = get(ours, path)
    b = bytearray(old)
    at = b.find(b'TVOM')
    assert at > 0
    size = struct.unpack_from('<I', b, at + 4)[0]
    assert size == nv * 12
    b[at + 8:at + 8 + size] = bytes(size)
    new = bytes(b)
    assert len(new) == len(old) and new[:at + 8] == old[:at + 8] and new[at + 8 + size:] == old[at + 8 + size:] and new != old
    main.append((path, old, new, src))
for name, (src, indoor, placed, near, height) in T['town'].items():
    if src != 'Patch-ZC.mpq':
        continue                                         # shared files and the real mines stay as they are
    rsrc, root = get(ours, name)
    r = bytearray(root)
    at = r.find(b'IGOM')
    assert at > 0
    for g in indoor:
        o = at + 8 + g * 32
        f = struct.unpack_from('<I', r, o)[0]
        assert f & 0x2000 and not f & 0x8, (name, g, hex(f))
        struct.pack_into('<I', r, o, f | 0x8)
        path = name[:-4] + '_%03d.wmo' % g
        gsrc, old = get(ours, path)
        b = bytearray(old)
        assert b[12:16] == b'PGOM'
        gf = struct.unpack_from('<I', b, 28)[0]
        struct.pack_into('<I', b, 28, gf | 0x8)
        new = bytes(b)
        assert new[:28] == old[:28] and new[32:] == old[32:]
        extra.append((path, old, new, gsrc))
    extra.append((name, root, bytes(r), rsrc))
assert not {m[0].lower() for m in main} & {e[0].lower() for e in extra}
for folder, undo, items_ in ((u'01_必装_导入Patch-ZC.mpq', u'撤销_01', main), (u'02_备用_01装完仍缺块再导入Patch-ZC.mpq', u'撤销_02', extra)):
    for path, old, new, src in items_:
        save(J(PKG, folder, *path.split(B)), new)
        save(J(PKG, u'03_撤销', undo, *path.split(B)), old)
        rows.append(u'|%s|%s|%s|%s|%s|' % (folder[:2], path, src, sha(old)[:16], sha(new)[:16]))
os.makedirs(J(PKG, 'scripts'))
for f in ('where.py', 'scan.py', 'area.py', 'pack.py'):
    shutil.copyfile(J(W, 'occ', f), J(PKG, 'scripts', f))
n_extra = len({e[0] for e in extra if not e[0][-8:-4].lstrip('_').isdigit()})
save(J(PKG, u'文件清单_SHA256前16位.md'), (u'|部分|文件|原来所在补丁|原来|现在|\n|---|---|---|---|---|\n' + '\n'.join(rows) + '\n').encode('utf-8'))
save(J(PKG, u'README_覆盖与测试说明.md'), u'''# FADE1D V1：霉运港一带建筑转视角消失

状态：离线核对，**实机未测**。只改客户端 `Patch-ZC.mpq`。前提：FADE1A V1、FADE1B V1 已装。

## 查到的原因
- 岛上还有 4 个库尔提拉斯建筑带着没处理的**遮挡体块**(客户端把它当地平线墙，挡住后面的景物)。它们在霉运港周围摆了 13 处，最近的 30 码左右。这 4 个建筑用的是客户端 `Patch-R` 里现成的文件，做地图时我只处理了新导入的建筑，漏了它们。这类问题的修法在以前的地图上实机确认过。
- 另一种可能：人站在建筑"室内分组"里时，客户端只画从门洞看得见的东西。小地图全黑说明你当时被判定在室内。这一项没法离线确认，所以单独放在 `02` 备用。

## 内容
|目录|内容|
|---|---|
|01 必装|4 个遮挡分组文件，顶点归零(%d 个文件)|
|02 备用|霉运港一带 %d 个地精建筑的室内分组加上"同时按室外绘制"标志(%d 个文件)。矿洞和多个地图共用的文件没动|

## 安装
1. 关闭客户端和 MPQ 编辑器。
2. 把 `01_必装` 里的 `World` 文件夹导入 `Data/Patch-ZC.mpq`(保持路径)。保存关闭，删客户端 `Cache`，启动测试。
3. 如果在建筑里或平台上转视角还会缺一块，再把 `02_备用` 里的 `World` 导入同一个补丁。

## 测试
- `.tele FadingIsland` 在霉运港里转视角、绕房子走，看远处和身后的建筑还会不会消失。
- 你截图那处木平台上再看一次。
- 装了 02 的话：进屋看室内光线、门洞外景是否正常，小地图是否不再全黑。
- 仍有缺块：站在缺块处发 `.gps` 结果和截图。

## 撤销
把 `03_撤销` 里对应的 `World` 导回 `Patch-ZC.mpq`。这些原始文件放进 ZC 后效果和原来一样。

## 影响范围
4 个库尔提拉斯建筑是共用文件，别的地图用到它们时也不再有遮挡体块(只影响显示性能，不影响碰撞)。
''' .replace('%d', '{}').format(len(main), n_extra, len(extra)).encode('utf-8'))
save(J(PKG, 'memory.md'), u'''# FADE1D V1
- 2026-12-01 用户实机：霉运港木平台一带转视角建筑空掉。
- 查到 4 个 Patch-R 库尔提拉斯建筑 antiportal 未归零(镇周围 13 处摆放)；FADE1A 只处理导入件。01 归零；02(备用)给 ZC 地精建筑室内分组加 0x8。实机未测。
- 经验：遮挡体块要按客户端实际生效版本全岛扫描，不能只扫新导入文件。
'''.encode('utf-8'))
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (sha(open(full_, 'rb').read()), os.path.relpath(full_, PKG).replace('\\', '/')))
save(J(PKG, 'SHA256SUMS.txt'), ('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n').encode('utf-8'))
row = u'| 2026-12-01 | Claude | FADE1D V1：消逝群岛霉运港建筑转视角消失(4 个遮挡体块归零；备用：室内分组加室外标志) | 候选(实机未测) | 客户端 Patch-ZC World/wmo：01 共 %d 个、02 备用 %d 个文件 | 现场文件=撤销副本；仅改顶点或标志字节 | 000Ascendupdate/000Ascendupdate20261201/%s | 4 个 Kul Tiras 文件原在 Patch-R(共用) |\n' % (len(main), len(extra), NAME)
p = J(WS, u'协作说明_并行开发.md')
b = open(p, 'rb').read()
assert b.endswith(b'\n') and u'FADE1D V1'.encode('utf-8') not in b
open(p, 'ab').write(row.replace(u'\n', u'\r\n').encode('utf-8'))
print(PKG)
print('main', len(main), [m[0].split(B)[-1] for m in main])
print('extra', len(extra), 'buildings', n_extra)
