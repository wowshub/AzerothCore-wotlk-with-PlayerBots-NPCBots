# -*- coding: utf-8 -*-
"""GIL2A V2 = V1 with the install SQL corrected (quest sort id fits its smallint column). Everything else unchanged."""
import io, os, sys, shutil, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b1'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261128')
V1 = J(DAY, u'claudefix_20261128_阶段GIL2A_V1_吉尔尼斯第一批_商人广场任务NPC原版外观_Claude')
NAME = u'claudefix_20261128_阶段GIL2A_V2_吉尔尼斯第一批_修正任务分类区域SQL_含V1全部内容_Claude'
V2 = J(DAY, NAME)
assert os.path.isdir(V1) and not os.path.exists(V2)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


old_sums = dict(l.split('  ', 1)[::-1] for l in open(J(V1, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines())
for rel, h in old_sums.items():
    assert sha(J(V1, rel)) == h, 'V1 changed: ' + rel
OLD_SQL = u'07_服务端_SQL/02_world_gil2a_v1.sql'
NEW_SQL = u'07_服务端_SQL/02_world_gil2a_v2.sql'
skip = {u'README_覆盖与测试说明.md', 'SHA256SUMS.txt', 'memory.md', OLD_SQL}
shutil.copytree(V1, V2, ignore=lambda d, names: [n for n in names if os.path.relpath(J(d, n), V1).replace('\\', '/') in skip])
sql = open(J(W, 'sql', '02_world_gil2a_v1.sql'), encoding='utf-8').read()
assert '34755' not in sql and sql.startswith(u'-- GIL2A V1')
sql = u'-- GIL2A V2' + sql[len(u'-- GIL2A V1'):]
open(J(V2, NEW_SQL), 'w', encoding='utf-8', newline='\n').write(sql)
for f in ('build_sql.py', 'typecheck.py', 'pack_v2.py'):
    shutil.copyfile(J(W, f), J(V2, 'scripts', f))
readme = open(J(V1, u'README_覆盖与测试说明.md'), encoding='utf-8').read()
title = u'# GIL2A V1：吉尔尼斯第一批 —— 商人广场开场任务、NPC 和怪物'
assert title in readme and u'`07/02_world_gil2a_v1.sql`' in readme
head = u'''# GIL2A V2：吉尔尼斯第一批 —— 商人广场开场任务、NPC 和怪物

## 版本
| 版本 | 变化 |
|---|---|
| V1 | 首版。安装 SQL 在写任务表时报错 1264：`QuestSortID` 超出短整数范围 |
| V2 | 任务分类区域改为原版区域号 4755(客户端里同名“吉尔尼斯城”)；其他文件与 V1 完全相同 |

**已经按 V1 装过客户端和服务端文件的：只需要停 worldserver，执行 `07/02_world_gil2a_v2.sql`，再启动。** 不用先撤销，V1 执行到一半写入的内容会被这个文件覆盖。读回应为 18、164、19、34、6、6、6、3、9。

V2 的 SQL 按当前核心的列类型逐值核对过(4585 个值，超范围 0，重复主键 0，缺必填列 0)。实机仍未测。

---

'''
body = readme.replace(title, u'# 完整说明').replace(u'`07/02_world_gil2a_v1.sql`', u'`07/02_world_gil2a_v2.sql`')
open(J(V2, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(head + body)
open(J(V2, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(
    open(J(V1, 'memory.md'), encoding='utf-8').read() + u'- V2：QuestSortID 34755 超 smallint，改 4755。发包前用 scripts/typecheck.py 按列类型核对 SQL。\n')
lines = []
for base, _, fs in os.walk(V2):
    for f in fs:
        full = J(base, f)
        rel = os.path.relpath(full, V2).replace('\\', '/')
        if rel != 'SHA256SUMS.txt':
            lines.append('%s  %s' % (sha(full), rel))
open(J(V2, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
now = dict(l.split('  ', 1)[::-1] for l in lines)
same = [r for r, h in old_sums.items() if r not in skip and now.get(r) == h]
changed = [r for r, h in old_sums.items() if r not in skip and r.startswith(('0', u'预')) and now.get(r) != h]
assert not changed, changed
print('files identical to V1:', len(same), '| new sql', NEW_SQL in now, '| old sql absent', OLD_SQL not in now)


def append(path, text):
    b = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in b else b'\n'
    extra = (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert open(path, 'rb').read() == b + extra


append(J(WS, u'协作说明_并行开发.md'), u'| 2026-11-28 | Claude | GIL2A V2：修正任务分类区域超范围导致的安装 SQL 报错 | 候选(实机未测) | 仅 world 安装 SQL；文件与 V1 相同 | 用户贴出的 1264 错误 | 000Ascendupdate20261128/%s | 注意：自定义区域号 34714+ 超过 smallint，任务分类列不能用 |\n' % NAME)
# the lesson for the next batch
SK = J(WS, 'beascendskills', 'port-retail-quest-chain-to-wotlk')
shutil.copyfile(J(W, 'typecheck.py'), J(SK, 'references', 'scripts', 'typecheck.py'))
s = open(J(SK, 'SKILL.md'), 'rb').read()
assert b'GIL2A' not in s
append(J(SK, 'SKILL.md'), u'''
## 坑：SQL 列类型超范围(GIL2A，2026-11-28，用户安装时报错)
- 现象：`Error 1264 Out of range value for column 'QuestSortID'`，任务表一行都没写进去。
- 原因：本服自定义区域号(零售号+30000)超过 `quest_template.QuestSortID` 的 smallint；离线只用 sqlite 核对列名，sqlite 不查类型。
- 做法：发包前对安装 SQL 跑 `references/scripts/typecheck.py <sql>`(按核心 base+updates 查数值范围、文本长度、重复主键、缺必填列)，问题数为 0 才出包。任务分类用原版区域号。
''')
print(V2)
