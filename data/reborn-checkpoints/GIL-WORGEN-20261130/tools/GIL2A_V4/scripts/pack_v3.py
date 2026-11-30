# -*- coding: utf-8 -*-
"""GIL2A V3 = V2 with the retail dressing of the creatures (mounts, lying/kneeling, cosmetic auras). Files unchanged."""
import io, os, sys, shutil, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b1'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261128')
V2 = J(DAY, u'claudefix_20261128_阶段GIL2A_V2_吉尔尼斯第一批_修正任务分类区域SQL_含V1全部内容_Claude')
NAME = u'claudefix_20261128_阶段GIL2A_V3_吉尔尼斯第一批_王子骑马与倒地惊恐状态_含V2全部内容_Claude'
V3 = J(DAY, NAME)
assert os.path.isdir(V2) and not os.path.exists(V3)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
old = dict(l.split('  ', 1)[::-1] for l in open(J(V2, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines())
for rel, h in old.items():
    assert sha(J(V2, rel)) == h, 'V2 changed: ' + rel
OLD_SQL, NEW_SQL = u'07_服务端_SQL/02_world_gil2a_v2.sql', u'07_服务端_SQL/02_world_gil2a_v3.sql'
skip = {u'README_覆盖与测试说明.md', 'SHA256SUMS.txt', 'memory.md', OLD_SQL}
shutil.copytree(V2, V3, ignore=lambda d, names: [n for n in names if os.path.relpath(J(d, n), V2).replace('\\', '/') in skip])
sql = open(J(W, 'sql', '02_world_gil2a_v1.sql'), encoding='utf-8').read()
assert sql.startswith(u'-- GIL2A V1') and '34755' not in sql and u'2410' in sql
open(J(V3, NEW_SQL), 'w', encoding='utf-8', newline='\n').write(u'-- GIL2A V3' + sql[len(u'-- GIL2A V1'):])
assert open(J(W, 'sql', 'undo_gil2a.sql'), encoding='utf-8').read() == open(J(V3, u'08_撤销', 'undo_gil2a.sql'), encoding='utf-8').read()
for f in ('build_sql.py', 'mounts.py', 'addoncheck.py', 'pack_v3.py'):
    shutil.copyfile(J(W, f), J(V3, 'scripts', f))
readme = open(J(V2, u'README_覆盖与测试说明.md'), encoding='utf-8').read()
body = readme[readme.index(u'# 完整说明'):].replace(u'`07/02_world_gil2a_v2.sql`', u'`07/02_world_gil2a_v3.sql`').replace(u'读回应依次为 18、164、19、34、6、6、6、3、9', u'读回应依次为 18、164、19、34、6、6、6、3、9、8、34')
assert u'02_world_gil2a_v3.sql' in body and u'9、8、34' in body
head = u'''# GIL2A V3：吉尔尼斯第一批 —— 商人广场开场任务、NPC 和怪物

## 版本
| 版本 | 变化 |
|---|---|
| V1 | 首版(安装 SQL 报错 1264) |
| V2 | 修正任务分类区域 |
| V3 | 补上原版数据里的外观状态：王子骑马等。只改安装 SQL，其他文件同 V2 |

**已经装过 V2 的：停 worldserver，执行 `07/02_world_gil2a_v3.sql`，再启动。** 不用撤销，不用重装文件。读回应为 18、164、19、34、6、6、6、3、9、8、34。已经接下或完成的任务进度保留。

## V3 补了什么(都取自零售数据)
| NPC | 状态 |
|---|---|
| 利亚姆王子(开场和狼人入侵两个场景) | 骑马 |
| 商人广场南侧一名卫兵(开场场景) | 骑马 |
| 沃登中尉、阵亡的卫兵 | 倒地(尸体)；沃登仍可交接任务 |
| 惊慌的市民 | 惊恐瑟缩动作 |
| 希恩·德姆西 / 文森特·赫尔肖 | 倒地 / 跪地 |

客户端坐骑外观和法术已核对存在。实机未测。
仍未做：老鼠沿路线跑动、乌鸦飞起等动态演出。

---

'''
open(J(V3, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(head + body)
open(J(V3, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(
    open(J(V2, 'memory.md'), encoding='utf-8').read() + u'- V3：用户反馈利亚姆应骑马。零售 creature_template_addon / creature_addon 的 mount、StandState、auras 之前没带；已补。移植生物时这两张表要整行搬(核对法术存在)。\n')
lines = []
for base, _, fs in os.walk(V3):
    for f in fs:
        full = J(base, f)
        rel = os.path.relpath(full, V3).replace('\\', '/')
        if rel != 'SHA256SUMS.txt':
            lines.append('%s  %s' % (sha(full), rel))
open(J(V3, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, text):
    b = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in b else b'\n'
    extra = (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert open(path, 'rb').read() == b + extra


append(J(WS, u'协作说明_并行开发.md'), u'| 2026-11-28 | Claude | GIL2A V3：王子骑马、倒地与惊恐状态 | 候选(实机未测) | 仅 world 安装 SQL(creature_template_addon / creature_addon) | 用户截图反馈 | 000Ascendupdate20261128/%s | 文件同 V2 |\n' % NAME)
s = open(J(WS, 'beascendskills', 'port-retail-quest-chain-to-wotlk', 'SKILL.md'), 'rb').read()
if u'GIL2A V3'.encode() not in s:
    append(J(WS, 'beascendskills', 'port-retail-quest-chain-to-wotlk', 'SKILL.md'), u'''
## 坑：NPC 少了坐骑和姿势(GIL2A V3，2026-11-28，用户反馈王子应骑马；V3 实机未测)
- 零售 `creature_template_addon` 与 `creature_addon` 里有坐骑、倒地/跪地、装饰光环(永久假死 29266、瑟缩 52385 等)，首批只搬了表情，王子没马、尸体站着。
- 做法：两张表整行搬(坐骑、站姿、表情、光环)，光环先核对客户端和服务端法术存在；刷新点行会整行覆盖模板行。
''')
print(V3)
