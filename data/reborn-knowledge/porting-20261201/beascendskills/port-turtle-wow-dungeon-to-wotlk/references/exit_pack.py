# -*- coding: utf-8 -*-
"""TWCG2B: bigger exit swirl and doorway-wide exit trigger inside Crescent Grove (map 802). Builds, tests, packages."""
import io, os, sys, math, struct, hashlib, shutil, subprocess, time

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
DEST = (r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate20261201'
        u'\\claudefix_20261201_阶段TWCG2B_V1_新月林地出口漩涡放大盖住洞口_导入Patch-X_Claude')
PREV_OUT = '3da9a166de381d73'
EXIT = (585.62, 96.658, 275.854)
ARRIVE = (579.13, 90.7)
AXIS = round(math.atan2(EXIT[1] - ARRIVE[1], EXIT[0] - ARRIVE[0]), 3)
LENGTH, WIDTH, HEIGHT, Z, SIZE = 4.0, 18.0, 14.0, 279.0, 1.8
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\mysql-8.0.31-winx64\bin'
CORE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world'


def sha(d):
    return hashlib.sha256(d).hexdigest()


found = dict(carriers('DBFilesClient' + B + 'AreaTrigger.dbc'))
old = found['Patch-X.mpq']
assert sha(old).startswith(PREV_OUT), 'live AreaTrigger.dbc is not the TWCG2A output: ' + sha(old)[:16]
assert not [a for a in found if a.lower().startswith('patch-') and a.lower() > 'patch-x.mpq']
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', old)
assert (nf, rs) == (10, 40)
new = bytearray(old)
hit = [20 + i * rs for i in range(n) if struct.unpack_from('<I', old, 20 + i * rs)[0] == 9403]
assert len(hit) == 1
o = hit[0]
before = struct.unpack_from('<II8f', old, o)
assert before[1] == 802 and abs(before[2] - EXIT[0]) < 0.01 and before[5] > 0, before
struct.pack_into('<8f', new, o + 8, EXIT[0], EXIT[1], Z, 0.0, LENGTH, WIDTH, HEIGHT, AXIS)
new = bytes(new)
assert [i for i in range(len(old)) if old[i] != new[i]] and all(o + 8 <= i < o + rs for i in range(len(old)) if old[i] != new[i])
print('row before', [round(v, 3) for v in before])
print('row after ', [round(v, 3) for v in struct.unpack_from('<II8f', new, o)])


def inside(x, y, z):
    """the box test the server core uses"""
    rot = 2 * math.pi - AXIS
    dx, dy = x - EXIT[0], y - EXIT[1]
    rx = dx * math.cos(rot) - dy * math.sin(rot)
    ry = dy * math.cos(rot) + dx * math.sin(rot)
    return abs(rx) <= LENGTH / 2 and abs(ry) <= WIDTH / 2 and abs(z - Z) <= HEIGHT / 2


side = (-math.sin(AXIS), math.cos(AXIS))
for s in (-5.5, -4.75, -3, 0, 3, 4.75, 5.5):
    assert inside(EXIT[0] + side[0] * s, EXIT[1] + side[1] * s, 275.5), s
    assert inside(EXIT[0] + side[0] * s, EXIT[1] + side[1] * s, 277.5), s
assert not inside(ARRIVE[0], ARRIVE[1], 276.8), 'arrival point must stay outside'
print('doorway covered; arrival point is', round(math.hypot(ARRIVE[0] - EXIT[0], ARRIVE[1] - EXIT[1]), 1), 'yards away, outside the box')

head = u'-- TWCG2B V1 (2026-12-01, Claude) - candidate. Crescent Grove: exit swirl inside the instance bigger, exit trigger as wide as the passage.\n'
check = (u"SELECT (SELECT COUNT(*) FROM `areatrigger` WHERE `entry` = 9403 AND `map` = 802 AND `width` = %g) AS exit_trigger_must_be_%d,\n"
         u"       (SELECT `size` FROM `gameobject_template` WHERE `entry` = 9128611) AS exit_swirl_size;\n")
sql = (head + u"UPDATE `areatrigger` SET `z` = %g, `radius` = 0, `length` = %g, `width` = %g, `height` = %g, `orientation` = %g WHERE `entry` = 9403 AND `map` = 802;\n"
       % (Z, LENGTH, WIDTH, HEIGHT, AXIS) + u"UPDATE `gameobject_template` SET `size` = %g WHERE `entry` = 9128611;\n" % SIZE + check % (WIDTH, 1))
undo = (u"-- undo TWCG2B V1\nUPDATE `areatrigger` SET `z` = 275.854, `radius` = 3, `length` = 0, `width` = 0, `height` = 0, `orientation` = 0 WHERE `entry` = 9403 AND `map` = 802;\n"
        u"UPDATE `gameobject_template` SET `size` = 1 WHERE `entry` = 9128611;\n")

# private throw-away MySQL: never the game database
ROOT = r'D:\_vm\sqltest2'
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(ROOT)
data = J(ROOT, 'data')
base = ['--no-defaults', '--datadir=' + data, '--basedir=' + os.path.dirname(SRV)]
r = subprocess.run([J(SRV, 'mysqld.exe')] + base + ['--initialize-insecure'], capture_output=True, timeout=300)
assert r.returncode == 0, r.stderr[-2000:]
server = subprocess.Popen([J(SRV, 'mysqld.exe')] + base + ['--port=3398', '--bind-address=127.0.0.1', '--mysqlx=OFF', '--console'],
                          stdout=open(J(ROOT, 'mysqld.log'), 'wb'), stderr=subprocess.STDOUT)
cli = [J(SRV, 'mysql.exe'), '--no-defaults', '-h127.0.0.1', '-P3398', '-uroot', '--default-character-set=utf8mb4']


def run(text, db='w'):
    p = subprocess.run(cli + ([db] if db else []), input=text.encode('utf-8'), capture_output=True, timeout=120)
    assert p.returncode == 0, p.stderr.decode('utf-8', 'replace')[:1500]
    return p.stdout.decode('utf-8', 'replace')


try:
    for _ in range(120):
        if subprocess.run(cli, input=b'SELECT 1;', capture_output=True).returncode == 0:
            break
        time.sleep(1)
    run('CREATE DATABASE w CHARACTER SET utf8mb4;', None)
    for t in ('areatrigger', 'gameobject_template'):
        text = open(J(CORE, t + '.sql'), encoding='utf-8', errors='replace').read()
        a = text.index('CREATE TABLE `%s`' % t)
        b = text.index(';', text.index('\n)', a))
        run(text[a:b + 1])
    run("INSERT INTO areatrigger (entry,map,x,y,z,radius,length,width,height,orientation) VALUES (9403,802,585.62,96.658,275.854,3,0,0,0,0);"
        "INSERT INTO gameobject_template (entry,type,displayId,name,size) VALUES (9128611,5,672,'exit',1);")
    state = 'SELECT * FROM areatrigger; SELECT entry,size FROM gameobject_template;'
    original = run(state)
    for k in (1, 2):
        print('apply', k, run(sql).split())
    run(undo)
    assert run(state) == original, 'undo does not restore the rows'
    print('undo restores the original rows; apply again', run(sql).split())
    print(run(state))
finally:
    subprocess.run([J(SRV, 'mysqladmin.exe'), '--no-defaults', '-h127.0.0.1', '-P3398', '-uroot', 'shutdown'], capture_output=True, timeout=120)
    try:
        server.wait(60)
    except Exception:
        server.kill()
    shutil.rmtree(ROOT, ignore_errors=True)

assert not os.path.exists(DEST), 'never rewrite a delivered package: ' + DEST


def save(rel, blob):
    q = J(DEST, rel)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    open(q, 'wb').write(blob)


save(J(u'01_导入Patch-X.mpq_1个表', 'DBFilesClient', 'AreaTrigger.dbc'), new)
save(J(u'02_服务端_SQL', '01_world_twcg2b_v1.sql'), sql.encode('utf-8'))
save(J(u'03_撤销', u'导入Patch-X.mpq', 'DBFilesClient', 'AreaTrigger.dbc'), old)
save(J(u'03_撤销', '02_undo_world_twcg2b_v1.sql'), undo.encode('utf-8'))
readme = u'''# TWCG2B V1：新月林地副本内出口漩涡放大，盖住洞口

状态：候选。表读回、盒子判定和临时数据库(装两次 + 撤销)通过，**实机未测**。
前提：TWCG2A V1 已装。

## 改了什么
- 副本里的出口触发范围：原来是直径 6 码的圆，改成顺着通道摆放的长方形，宽 %g 码、厚 %g 码、高 %g 码(出口处通道可走宽度约 9.5 码)。
- 出口漩涡模型放大到 %g 倍。
- 进本落点离出口约 8.8 码，在触发范围外，不会刚进来就被传出去。

## 覆盖前核对(不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
|客户端 X AreaTrigger.dbc|%s|%s|

## 安装
1. 关闭客户端、MPQ 编辑器和 worldserver。
2. 把 `01_导入Patch-X.mpq_1个表` 里的 `DBFilesClient` 文件夹拖进 `Data/Patch-X.mpq` 根目录，保存后关闭编辑器。
3. world 库执行 `02_服务端_SQL/01_world_twcg2b_v1.sql`。结果应为 `exit_trigger_must_be_1 = 1`、`exit_swirl_size = %g`。
4. 删除客户端根目录的 `Cache` 文件夹(漩涡大小是缓存过的)。
5. 启动 worldserver 和客户端。

## 测试
1. `.tele CrescentGroveGate` 向南进本。进来后应停在副本里，不会立刻被传出去。
2. 回头走向出口：贴左边、走中间、贴右边都应传出副本。
3. 再从外面进来一次。

## 撤销
1. 关闭客户端、MPQ 编辑器和 worldserver。
2. 把 `03_撤销/导入Patch-X.mpq` 里的表导回 `Data/Patch-X.mpq`。
3. world 库执行 `03_撤销/02_undo_world_twcg2b_v1.sql`。
4. 删除客户端 `Cache` 文件夹后启动。
''' % (WIDTH, LENGTH, HEIGHT, SIZE, sha(old), sha(new), SIZE)
save(u'README_覆盖与测试说明.md', readme.encode('utf-8'))
memo = [u'# TWCG2B V1',
        u'- 2026-12-01 触发区 9403(地图 802)改盒子 %g×%g×%g，朝向 %g，中心高 %g；出口物体 9128611 大小 %g。实机未测。' % (LENGTH, WIDTH, HEIGHT, AXIS, Z, SIZE),
        u'- 副本门口的触发区：按寻路网格量通道宽度，盒子比通道宽，进本落点必须在盒子外。', u'']
save('memory.md', chr(10).join(memo).encode('utf-8'))
for f in ('exit_pack.py', 'exitw.py'):
    save(J('scripts', f), open(J(r'D:\_zsdc\tw', f), 'rb').read())
lines = []
for root, _, names in os.walk(DEST):
    for nm in names:
        p = J(root, nm)
        lines.append(u'%s  %s' % (sha(open(p, 'rb').read()), os.path.relpath(p, DEST).replace(B, '/')))
save('SHA256SUMS.txt', (u'\n'.join(sorted(lines, key=lambda s: s[66:])) + u'\n').encode('utf-8'))
bad = sum(sha(open(J(DEST, ln[66:]), 'rb').read()) != ln[:64] for ln in open(J(DEST, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines())
print('package files', len(lines), 'checksum mismatches', bad, sha(old)[:16], '->', sha(new)[:16])

# shared ledger and collaboration log (append only, CRLF)
R = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
ledger = u'\r\n## 2026-12-01 TWCG2B V1(Claude，待用户安装)\r\n|文件|输入|输出|\r\n|---|---|---|\r\n|客户端 X AreaTrigger.dbc|%s|%s|\r\n' % (sha(old), sha(new))
log = (u'| 2026-12-01 | Claude | TWCG2B V1：新月林地副本内出口漩涡放大、出口触发区改为盖住洞口的长方形 | 候选(实机未测) | 客户端 X AreaTrigger.dbc(只改 9403 行)；'
       u'world SQL(areatrigger 9403、物体 9128611 大小) | 现场=TWCG2A V1 输出；盒子判定与临时库两次+撤销通过 | '
       u'000Ascendupdate/000Ascendupdate20261201/claudefix_20261201_阶段TWCG2B_V1_新月林地出口漩涡放大盖住洞口_导入Patch-X_Claude | 之后改 AreaTrigger.dbc 以本包输出为底 |\r\n')
for name, text in ((u'台账_YB_XA共享文件哈希.md', ledger), (u'协作说明_并行开发.md', log)):
    p = J(R, name)
    prior = open(p, 'rb').read()
    assert b'TWCG2B' not in prior and prior.endswith(b'\r\n')
    with open(p, 'ab') as f:
        f.write(text.encode('utf-8'))
    after = open(p, 'rb').read()
    assert after == prior + text.encode('utf-8')
    print(name, 'appended')
    print(text.strip())
