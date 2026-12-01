# -*- coding: utf-8 -*-
"""FADE1B V1 package: the crash fix for entering Fading Island."""
import sys, struct, pickle, collections
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
FX = pickle.load(open(J(W, 'fix1b.pkl'), 'rb'))
new, changed = FX['new'], FX['changed']
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
NAME = u'claudefix_20261201_阶段FADE1B_V1_消逝群岛进图崩溃修复_导入Patch-ZC_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261201', NAME)
assert not os.path.exists(PKG)
old = {n.lower(): d for n, d in changed}
for name, d in changed:
    assert get(ours, name)[1] == d, ('live file moved on', name)
for key, (name, d) in new.items():
    if key not in old:
        assert get(ours, name)[1] is None, ('already there', name)
th = get(ours, next(v['name'] for v in pickle.load(open(J(W, 'closure.pkl'), 'rb'))['res'].values() if 'A01_GOBLINSHIP_TOWNHALL' in v['name'].upper() and v['kind'] == 'wmo'))
assert b'coses' not in th[1].lower(), 'the town hall still names the author drive'
rows = []
for key, (name, d) in new.items():
    save(J(PKG, u'01_导入Patch-ZC.mpq', *name.split(B)), d)
    if key in old:
        save(J(PKG, u'02_撤销_导回Patch-ZC.mpq', *name.split(B)), old[key])
    rows.append('|%s|%s|%s|' % (name, sha(old[key])[:16] if key in old else u'新增', sha(d)[:16]))
os.makedirs(J(PKG, 'scripts'))
for f in ('fix1b.py', 'fmtlib.py', 'fmtcheck.py', 'pack1b.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
save(J(PKG, u'文件清单_SHA256前16位.md'), (u'|文件|原来|现在|\n|---|---|---|\n' + '\n'.join(rows) + '\n').encode('utf-8'))
save(J(PKG, u'README_覆盖与测试说明.md'), (u'''# FADE1B V1：消逝群岛进图崩溃修复

状态：离线检查通过，**实机未测**。前提：FADE1A V1 已装。只改客户端 `Patch-ZC.mpq`，服务端和数据库不用动。

## 原因
传进消逝群岛时客户端在读建筑文件时崩溃(`ACCESS_VIOLATION`，WowClient64.exe+0x69422C)。
岛上有 3 个建筑沿用了客户端 `Patch-Q/R` 里现成的同名文件，那是高版本格式，3.3.5 读不了；做 FADE1A 时我只确认了"客户端里有这个文件"，没检查格式，是我的漏洞。另有 2 个特效模型也是高版本格式，一并处理。

## 修法
- 3 个建筑和 2 个模型换成 3.3.5 能读的版本，改用新文件名(首字母换成 F)，只让消逝群岛引用，不覆盖别的地图在用的同名文件。
- 改 4 个地块和 3 个建筑里的引用名(长度不变)。
- 补 4 个缺的特效文件。
- 修完按客户端实际读取结果把全岛 11112 个文件又查了一遍，格式和建筑内部引用都通过。

## 安装
1. 关闭客户端和 MPQ 编辑器。
2. 把 `01_导入Patch-ZC.mpq` 里的 `World`、`Spells` 等文件夹导入 `Data/Patch-ZC.mpq`(保持路径，覆盖同名)。保存并关闭编辑器。
3. 删客户端 `Cache`，启动。

## 测试
- 直接登录刚才崩溃的角色(它现在应该停在消逝群岛)，看能不能进去；再 `.tele FadingIsland` 走一遍，飞一圈看有没有新的崩溃。
- 如果角色一登录就又崩：在 worldserver 控制台输入 `.tele name 角色名 ZephrasIsle` 把它挪走，然后把 `Errors` 里最新的崩溃报告告诉我。

## 撤销
把 `02_撤销_导回Patch-ZC.mpq` 里的文件导回 `Patch-ZC.mpq`；新增文件没有别处引用，留着不影响。撤销后进岛仍会崩溃。
''').encode('utf-8'))
save(J(PKG, 'memory.md'), u'''# FADE1B V1
- 2026-12-01 用户传送进消逝群岛崩溃(RVA 0x69422C，WMO 根文件解析)。根因：闭包检查把"客户端里已有同名文件"当可用，Patch-Q/R 的 3 个建筑根是高版本格式(MODI/无 MOTX)；另有 MD21 与 272 版模型各 1 个。
- 修法：岛专用新名(首字母 F)+ 改引用，Patch-ZC 25 个文件。全岛 11112 文件格式与建筑引用复查通过。实机未测。
- 经验：复用客户端已有素材前必须按客户端实际生效版本校验格式。服务端 vmaps 由旧文件生成，两艘沉船的服务端碰撞可能与新外形略有出入(只影响视线/寻路)。
'''.encode('utf-8'))
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (sha(open(full_, 'rb').read()), os.path.relpath(full_, PKG).replace('\\', '/')))
save(J(PKG, 'SHA256SUMS.txt'), ('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n').encode('utf-8'))


def append(path, text, tag):
    b = open(path, 'rb').read()
    assert b.strip() and tag.encode() not in b
    nl = b'\r\n' if b.count(b'\r\n') > b.count(b'\n') // 2 else b'\n'
    open(path, 'wb').write(b + (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl))


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-12-01 FADE1B V1(Claude，待用户安装)\n只改客户端 Patch-ZC：消逝群岛 4 个地块、3 个建筑根引用名与 18 个新增文件；不改 YB/XA 及任何表。逐文件哈希见包内 `文件清单_SHA256前16位.md`。\n', 'FADE1B')
append(J(WS, u'协作说明_并行开发.md'), u'| 2026-12-01 | Claude | FADE1B V1：消逝群岛进图崩溃修复(3 个高版本格式建筑+2 个模型换岛专用副本) | 候选(实机未测) | 客户端 Patch-ZC 25 个文件(4 ADT、3 WMO 根改引用，18 新增)；无表、无服务端改动 | 现场被改文件与撤销副本一致；全岛 11112 文件复查通过 | 000Ascendupdate/000Ascendupdate20261201/%s | Patch-Q/R 里的高版本格式同名文件未改动 |\n' % NAME, 'FADE1B')
print(PKG)
print(len(new), 'files, undo', len(old), '| sources of changed files', collections.Counter(get(ours, n)[0] for n, _ in changed))
