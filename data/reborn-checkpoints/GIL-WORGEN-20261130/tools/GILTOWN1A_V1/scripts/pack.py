# -*- coding: utf-8 -*-
"""GILTOWN1A V1 package: world SQL only."""
import io, os, sys, shutil, hashlib, pickle, subprocess

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\vendors'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
NAME = u'claudefix_20261129_阶段GILTOWN1A_V1_暮湾镇商人和职业训练师_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
t = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_giltown1a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t.stdout, t.stdout + t.stderr
n, v = len(S['chosen']), len(S['VENDORS'])


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_giltown1a.sql', '02_world_giltown1a_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'undo_giltown1a.sql'), u'02_撤销', 'undo_giltown1a.sql')
copy(J(W, 'layout.png'), u'预览', u'站位示意图.png')
for f in ('find.py', 'trainers.py', 'build.py', 'plot.py', 'pack.py'):
    copy(J(W, f), 'scripts', f)


def row(e, job):
    x, y, z, _ = S['chosen'][e]
    return u'| %s | %s | `.go xyz %.1f %.1f %.1f 12654` |' % (job, S['names'][e], x, y, z + 0.5)


vt = u'\n'.join(row(e, j) for e, j in S['VENDORS'].items())
tt = u'\n'.join(row(e, j[0]) for e, j in S['TRAINERS'].items())
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILTOWN1A V1：暮湾镇商人和职业训练师

在 `.go xyz -1866.53 2285.67 42.18 12654` 周围放 %d 个 NPC：两排面对面，商人在一侧(偏西)，训练师在另一侧(偏东)，见 `预览/站位示意图.png`。
全部用世界库自带的 NPC(原版名字、外观、货单和技能表)，只增加刷新点。**只改服务端 world 库**。状态：离线检查通过，**实机未测**。

## 商人(都能不能修理以实机为准)

| 卖什么 | 名字 | 传送 |
|---|---|---|
%s

猎人要点：低级弓和箭找拉里克·费恩，枪和子弹找苏尔曼·火崖，10 级换“锋利的箭 / 重弹丸”。

## 训练师和其他

| 职业 | 名字 | 传送 |
|---|---|---|
%s

武器技能要找对应的武器大师学。死亡骑士训练师设为不可攻击。自定义职业(原版 10 个职业以外)没有放训练师。

## 安装

1. 对 `acore_world` 执行 `01_服务端_SQL/01_check_giltown1a.sql`，应为 **%d、%d**。
2. 停 worldserver。
3. 执行 `01_服务端_SQL/02_world_giltown1a_v1.sql`，读回应为 **%d**。
4. 启动 worldserver。

不用换客户端文件。

## 撤销

停服执行 `02_撤销/undo_giltown1a.sql`。只删本包加的刷新点。

## 注意

- 这些 NPC 是联盟阵营(萨满训练师为通用阵营)，部落角色用不了大部分。
- 位置不合适的话，选中 NPC 站到想要的地方执行 `.npc move`，或告诉我坐标我改。
''' % (n, vt, tt, n, v, n))
put(J(PKG, 'CHECKLIST.md'), u'''# GILTOWN1A V1 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 范围 | 用户给定坐标周围：弹药、武器、衣服等商人 + 技能 NPC | build.py |
| 货单与技能 | 世界库自带：商人有货单；职业训练师职业匹配且技能 80 条以上 | build.py 断言 |
| 任务干扰 | 选的 NPC 不发任务、没有智能脚本(兽栏管理员用引擎脚本) | build.py 输出 |
| 站位 | 寻路网格上开阔处，从给定点直线可走到，彼此与现有刷新点留空 | build.py, plot.py |
| SQL | 类型检查 0 问题；装两次一致、撤销只删本包(sqlite) | typecheck.py, build.py |
| 生命周期 | 静态刷新点，无脚本、无定时器 | |
| 实机 | **未测**：能否打开商店/训练界面、站位是否穿模 | |
''')
put(J(PKG, 'memory.md'), u'''# GILTOWN1A V1

- 2026-11-29 用户给坐标 -1866.53 2285.67 42.18(12654)，要弹药/武器/衣服商人和技能 NPC。
- %d 个自带 NPC，Comment 'GILTOWN1A <entry>'。死亡骑士训练师刷新点 unit_flags 770。
- 状态：候选，实机未测。
''' % n)
put(J(PKG, 'tutor.md'), u'''# 快速布置服务 NPC

直接复用自带商人和训练师，只插 creature 行：先查货单、训练师职业与技能数、任务关系和脚本；在寻路网格上排两排面对面。
中立阵营的 NPC 用刷新点级 unit_flags 防误伤。
''')
lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, body):
    old = rd(path)
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    extra = (b'' if old.endswith(b'\n') else nl) + body.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert rd(path) == old + extra


append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GILTOWN1A V1：暮湾镇(12654)商人与职业训练师 %d 个自带 NPC | 候选(实机未测) | 仅 world creature 刷新点(Comment GILTOWN1A)；无客户端/DBC/Lua/模板改动 | 离线装两次与撤销、类型检查通过 | 000Ascendupdate20261129/%s | 自定义职业训练师未放；Codex 职业如需请告知坐标需求 |\n' % (n, NAME))
print(PKG)
print('files', len(lines), 'hashes ok')
for e, j in S['VENDORS'].items():
    print(j, S['names'][e])
