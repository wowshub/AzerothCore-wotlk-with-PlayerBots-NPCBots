# -*- coding: utf-8 -*-
"""Carry the retail model scales: hounds 0.7, crow 0.25 (0.5 x 0.5), north gate 0.6, east gate 0.89. Rebuild the SQL and refresh V4."""
import io, os, sys, glob, shutil, subprocess, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\gate'
B1 = r'D:\_zsdc\gil\b1'
V4 = glob.glob(r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate20261128\claudefix_*GIL2A_V4_*')[0]
p = J(B1, 'build_sql.py')
shutil.copyfile(p, J(W, 'build_sql_before_scale.py'))
s = open(p, encoding='utf-8').read()


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


sub("DisplayScale=float(m.get('DisplayScale') or 1), Probability=1.0))",
    "DisplayScale=RETAIL_SCALE.get(disp, float(m.get('DisplayScale') or 1)), Probability=1.0))")
sub("# looks\n", "# looks\n# retail scales the model in its client tables; our display rows are 1.0, so the server applies it (hounds 0.7, crow 0.5 x 0.5)\n"
    "RETAIL_SCALE = {712015: 0.7, 712016: 0.7, 712017: 0.7, 712018: 0.7, 712019: 0.25}\n")
sub("GATES = {195581: ('Gilneas City Gate 吉尔尼斯城门(北)', 712003, (-1403.0, 1450.0)), 195578: ('Gilneas City Gate 吉尔尼斯城门(东)', 712002, (-1429.6, 1342.8))}\nfor e, (n, disp, _) in GATES.items():",
    "GATES = {195581: ('Gilneas City Gate 吉尔尼斯城门(北)', 712003, (-1403.0, 1450.0)), 195578: ('Gilneas City Gate 吉尔尼斯城门(东)', 712002, (-1429.6, 1342.8))}\n"
    "GATE_SIZE = {195581: 0.6, 195578: 0.89}          # retail gameobject_template.size\nfor e, (n, disp, _) in GATES.items():")
sub("('castBarCaption', ''), ('size', 1.0)]", "('castBarCaption', ''), ('size', GATE_SIZE.get(e, 1.0))]")
sub("repair of a V3 database checked')", "repair of a V3 database checked')") if "repair of a V3 database checked')" in s else None
sub("db = keep_db\n", """assert sorted(set(db.execute('select CreatureDisplayID, DisplayScale from creature_template_model where CreatureDisplayID between 712015 and 712019').fetchall())) == [(712015, 0.7), (712016, 0.7), (712017, 0.7), (712018, 0.7), (712019, 0.25)]
assert db.execute('select entry, size from gameobject_template where entry in (195578, 195581) order by entry').fetchall() == [(195578, 0.89), (195581, 0.6)]
db = keep_db
""")
open(p, 'w', encoding='utf-8', newline='\n').write(s)
r = subprocess.run([sys.executable, p], cwd=B1, capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'), timeout=500)
out = (r.stdout + r.stderr).decode('utf-8', 'replace')
print('\n'.join(out.splitlines()[-8:]))
assert r.returncode == 0
before = open(J(V4, u'07_服务端_SQL', '02_world_gil2a_v4.sql'), encoding='utf-8').read().splitlines()
install = open(J(B1, 'sql', '02_world_gil2a_v1.sql'), encoding='utf-8').read()
assert install.startswith(u'-- GIL2A V1')
install = u'-- GIL2A V4' + install[len(u'-- GIL2A V1'):]
after = install.splitlines()
assert len(before) == len(after)
changed = [(a, b) for a, b in zip(before, after) if a != b]
for a, b in changed:
    print(' -', a[:110], '\n +', b[:110])
for q in (J(V4, u'07_服务端_SQL', '02_world_gil2a_v4.sql'), J(V4, u'00_已经装过V3的只用这个文件夹', u'4_服务端_SQL', '02_world_gil2a_v4.sql')):
    open(q, 'w', encoding='utf-8', newline='\n').write(install)
check = open(J(B1, 'sql', '01_check_gil2a.sql'), encoding='utf-8').read()
open(J(V4, u'07_服务端_SQL', '01_check_gil2a.sql'), 'w', encoding='utf-8', newline='\n').write(u'-- GIL2A V4' + check[len(u'-- GIL2A V1'):])
shutil.copyfile(J(B1, 'sql', 'undo_gil2a.sql'), J(V4, u'08_撤销', 'undo_gil2a.sql'))
rp = J(V4, u'README_覆盖与测试说明.md')
t = open(rp, encoding='utf-8').read()
for old, new in ((u'| V4 | 加两道原版城门；', u'| V4 | 加两道原版城门；猎犬和乌鸦改回原版大小；'),
                 (u'## 测试\n| 步骤 | 应看到 |\n|---|---|\n', u'## 测试\n| 步骤 | 应看到 |\n|---|---|\n| 广场上的乌鸦和猎犬 | 乌鸦是小鸟大小，猎犬比之前小三成 |\n'),
                 (u'- 门有实体碰撞，不能点开。寻路核对：加门后第一批所有任务目标和军事区仍可步行到达。',
                  u'- 大小按原版(北门 0.6、东门 0.89)。门有实体碰撞，不能点开。寻路核对：加门后第一批所有任务目标和军事区仍可步行到达。\n- 两道门封住各自的门洞；沿广场东侧街道绕行(约 220-260 码)仍能走到门的另一侧(按导航网格推算，实机未走)。如果那条路也要封，到现场截图发我。'),
                 (u'## 城门\n', u'## 大小修正\n零售版在客户端数据里给猎犬缩放 0.7、乌鸦缩放 0.25，之前版本漏了，乌鸦因此大了 4 倍。本版 SQL 修正。\n\n## 城门\n')):
    assert t.count(old) == 1, old
    t = t.replace(old, new)
open(rp, 'w', encoding='utf-8', newline='\n').write(t)
m = J(V4, 'memory.md')
open(m, 'a', encoding='utf-8', newline='\n').write(u'- V4：补零售缩放(猎犬 0.7、乌鸦 0.25、北门 0.6、东门 0.89)。零售缩放分散在 CreatureModelData.ModelScale × CreatureDisplayInfo.CreatureModelScale 和 gameobject_template.size。\n')
for f in (p, J(W, 'fit.py'), J(W, 'leak.py'), J(W, 'scales.py'), J(W, 'apply_scale.py')):
    shutil.copyfile(f, J(V4, 'scripts', os.path.basename(f)))
rd = lambda q: open(q, 'rb').read()
lines = []
for base, _, fs in os.walk(V4):
    for f in fs:
        full = J(base, f)
        rel = os.path.relpath(full, V4).replace('\\', '/')
        if rel != 'SHA256SUMS.txt':
            lines.append('%s  %s' % (hashlib.sha256(rd(full)).hexdigest(), rel))
open(J(V4, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
SK = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendskills\port-retail-quest-chain-to-wotlk\SKILL.md'
open(SK, 'a', encoding='utf-8', newline='\n').write(u'''
## 坑：零售缩放漏搬(GIL2A，2026-11-28；V4 修复，实机未测)
- 现象：乌鸦比玩家还大，猎犬偏大。
- 原因：零售缩放写在 CreatureModelData.ModelScale × CreatureDisplayInfo.CreatureModelScale(客户端表)和 gameobject_template.size；移植时自建行填 1、模板 size 写死 1.0。
- 做法：每个新显示都对比两层缩放，每个物体取零售 size；离线测试断言这些值。
''')
print('V4 refreshed, changed SQL lines', len(changed))
