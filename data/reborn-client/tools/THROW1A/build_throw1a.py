# -*- coding: utf-8 -*-
"""THROW1A V1: SpellVisual 13222 missile -1 (the caster's weapon) -> fixed axe effect 3346."""
import hashlib, os, struct, sys
exec(open(r'D:\_zsdc\housefix\all.py', encoding='utf-8').read().split('stockm2 = set()')[0])
R = u'D:/000rebornWOW/000RebornWOWHighForkPRO'
PKG = R + u'/000Ascendupdate/000Ascendupdate20261204/claudefix_20261204_阶段THROW1A_V1_投掷技能飞行物改固定飞斧_修复方块_Claude'
assert not os.path.exists(PKG)
sha = lambda b: hashlib.sha256(b).hexdigest()
name = B.join(['DBFilesClient', 'SpellVisual.dbc'])
a, old = get(ours, name)
assert a == 'Patch-XA.mpq' and sha(old).startswith('2c26aec0c181c7f6')
magic, rc, nf, rs, sz = struct.unpack_from('<4s4I', old)
new = bytearray(old); hit = 0
for k in range(rc):
    o = 20 + k * rs
    if struct.unpack_from('<I', new, o)[0] == 13222:
        assert struct.unpack_from('<i', new, o + 32)[0] == -1
        struct.pack_into('<i', new, o + 32, 3346); hit += 1; at = o + 32
new = bytes(new)
assert hit == 1 and len(new) == len(old)
diff = [i for i in range(len(old)) if old[i] != new[i]]
assert diff and min(diff) >= at and max(diff) < at + 4
se = Dbc(get(ours, B.join(['DBFilesClient', 'SpellVisualEffectName.dbc']))[1])
path = se.text(se.get(3346)[2]); assert 'missile_axe_1houtlandraidd06' in path.lower(), path


def put(rel, data):
    q = os.path.join(PKG, rel); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'wb').write(data)


def text(rel, t):
    put(rel, t.replace('\n', '\r\n').encode('utf-8-sig'))


put(u'01_导入Patch-XA_1个表/DBFilesClient/SpellVisual.dbc', new)
put(u'02_撤销_导回原表/DBFilesClient/SpellVisual.dbc', old)
text(u'README_覆盖与测试说明.md', u'''# THROW1A V1：战士投掷技能飞出方块的修复（飞行物改为固定飞斧）

| 版本 | 内容 |
|---|---|
| V1 | 英勇投掷、碎裂投掷等 4 个投掷法术的飞行物，由“引用角色武器”改为固定的单手飞斧模型 |

## 现象与依据
- 战士(机器人和真人)放英勇投掷，飞出去的是方块；换主手、双手、装远程投掷武器都一样(用户实测)。
- 客户端里该技能的飞行物设为 -1(引用武器画飞行物)，上游 CoA 客户端和原版表这一行相同。为什么本客户端画不出来，原因没有查明；本包是绕开这条路径。

## 安装(只改客户端一张表)
1. 退出游戏。
2. 用 MPQ Editor 把 `01_导入Patch-XA_1个表` 里的 `DBFilesClient\\SpellVisual.dbc` 导入 `Data\\Patch-XA.mpq`。
3. 关掉 MPQ Editor 再进游戏。
无 SQL，无需编译，服务端不用改。

## 测试
1. 自己的战士放英勇投掷：应飞出一把斧头。
2. `.cooldown` 清冷却后多放几次；装与不装远程武器各试一次。
3. 机器人战士 Ballador 投掷时同样应是斧头。
4. 碎裂投掷(`.learn 64382`)放一次。
5. 投掷的声音、命中伤害应和以前一样。

## 影响范围
只有 4 个法术使用这条视觉记录：57755 英勇投掷、64382 碎裂投掷、65940 碎裂投掷、70309 撕裂投掷。装什么武器扔出去都是同一把斧头。

## 撤销
退出游戏，把 `02_撤销_导回原表` 里的表导回 Patch-XA。

## 已核对 / 未核对
- 已核对：新表与当前客户端表只差第 13222 行的一个字段(-1 改 3346)；飞斧模型、配套文件和贴图在客户端中存在。
- 未核对：没有进游戏测试。飞斧是否旋转、大小和出手位置是否合适，以游戏内为准。
''')
text('CHECKLIST.md', u'''# 移植检查表(THROW1A V1，视觉修复；自审)
- 阶段/作者：THROW1A V1 / Claude(自审)
- 输入：客户端 Patch-XA.mpq SpellVisual.dbc SHA256 %s (与台账最新一致)。输出 %s。工作目录 D:/_zsdc/housefix。
- 上游：未拉取社区仓库代码(本项为客户端表现)；比对对象是本机最新 CoA 客户端 coawowClinetOFFICIAL 的 SpellVisual 13222，与本地相同(2026-12-04)。社区 Issue/PR 未逐项检索；网页搜索未找到同类报告。
- 逐技能契约/联动：不改获得方式、数值、冷却、射程、装备要求；服务端不改。联动不适用。
- 视觉：飞行阶段 SpellVisual 13222 MissileModel -1 -> SpellVisualEffectName 3346 (%s)；模型 common-2.MPQ，贴图 Patch-W/patch-Z。施法/命中/音效沿用原记录。实机待测。
- 目标 DEBUFF：不适用。
- 生命周期/脚本：不适用(纯 DBC)。
- 旧数据不变量：除一个字段 4 字节外逐字节相同。
- 未解决：本客户端为何画不出 -1 飞行物未查明；此前两次推断(远程栏/主手)被实测否定。
- 结论：候选。
''' % (sha(old), sha(new), path))
text('memory.md', u'''# 阶段记录 THROW1A V1（2026-12-04，Claude）
- 需求：战士英勇投掷飞出方块；用户实测主手/双手/远程投掷武器任意组合都是方块。
- 做法：Patch-XA SpellVisual 13222 MissileModel -1 -> 3346(固定飞斧)。
- 状态：候选，未进游戏。
- 已读：audit-and-port-upstream-features SKILL/CHECKLIST、协作说明_并行开发.md 末尾、根目录最近交接(无新增)、台账_YB_XA、今日 Codex SEVENUI1B 说明(不涉 XA/SpellVisual)。
''')
out = []
for p, _, fs in os.walk(PKG):
    for f in fs:
        q = os.path.join(p, f); out.append((os.path.relpath(q, PKG).replace(B, '/'), sha(open(q, 'rb').read())))
text('SHA256.txt', ''.join('%s  %s\n' % (h, r) for r, h in sorted(out)))
rel = os.path.relpath(PKG, R).replace(B, '/')


def append(fname, body, mark):
    p = R + '/' + fname
    d = open(p, 'rb').read()
    assert len(d) > 1000 and mark.encode('utf-8') not in d
    nl = b'\r\n' if b'\r\n' in d else b'\n'
    b = nl.join(x.encode('utf-8') for x in body.split('\n'))
    open(p, 'ab').write((b'' if d.endswith(b'\n') else nl) + b + nl)
    assert b in open(p, 'rb').read()
    print('appended', fname)


row = u'| 2026-12-04 | Claude | THROW1A V1：战士投掷技能飞行物改固定飞斧(修复方块) | 候选(实机未测) | 客户端 XA SpellVisual.dbc 第 13222 行一个字段 | 与当前表仅差 4 字节；飞斧模型/贴图存在 | %s | Codex 改 XA SpellVisual 前以台账最新版为底 |' % rel
assert row.count(' | ') == 7
append(u'协作说明_并行开发.md', row, u'THROW1A V1：')
append(u'台账_YB_XA共享文件哈希.md', u'\n## 2026-12-04 THROW1A V1(Claude，待用户安装)\n|文件|旧 SHA256|新 SHA256|\n|---|---|---|\n|客户端 Patch-XA.mpq SpellVisual.dbc|%s|%s|\n只改 13222 行 MissileModel -1 -> 3346。' % (sha(old), sha(new)), u'THROW1A V1(')
print(PKG)
