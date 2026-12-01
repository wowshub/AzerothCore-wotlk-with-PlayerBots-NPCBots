# -*- coding: utf-8 -*-
"""Put ZEPHQ3A V1 into today's folder; register hashes and the log row. Run after build.py and test_lua.py."""
import io, os, sys, shutil, hashlib, pickle, subprocess, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\forever\q3'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
NAME = u'claudefix_20261201_阶段ZEPHQ3A_V1_泽风岛第三批任务_神殿决战到去暴风城27个_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261201', NAME)
assert not os.path.exists(PKG)
assert subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True).returncode == 0
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
assert not os.path.exists(J(SRV, 'lua_scripts', 'ZephrasBatch3.lua')) and os.path.exists(J(SRV, 'lua_scripts', 'ZephrasBatch2.lua'))
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
BS = chr(92)
B = pickle.load(open(J(W, 'built.pkl'), 'rb'))
for label, before, after in B['hashes']:
    if label.startswith(u'客户端 YB '):
        live = dict(carriers('DBFilesClient' + BS + label.split(' ')[-1]))['Patch-YB.mpq']
    elif label.startswith(u'服务端 '):
        live = rd(J(SRV, *label.split(' ', 1)[1].split('/')))
    else:
        live = rd(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'))
    assert live == before, ('live file changed since the build', label)
ovl = sorted(os.listdir(J(OUT, 'client_root', 'Data', 'Retail', 'TwoFormsTables')))
assert ovl and not [x for x in ovl if os.path.exists(J(CLIENT, 'Data', 'Retail', 'TwoFormsTables', x))]
for src, dst in (('client/Patch-YB', u'01_导入Patch-YB.mpq'), ('client_root', u'02_覆盖到客户端根目录'), ('server', u'03_覆盖到服务端根目录'), ('lua', u'05_覆盖到服务端lua_scripts'),
                 ('slim', u'07_瘦身缓存_覆盖到客户端根目录')):
    shutil.copytree(J(OUT, *src.split('/')), J(PKG, dst))
os.makedirs(J(PKG, u'04_服务端_SQL'))
for n in ('01_check_zephq3a.sql', '02_world_zephq3a_v1.sql'):
    shutil.copyfile(J(OUT, 'sql', n), J(PKG, u'04_服务端_SQL', n))
U = J(PKG, u'06_撤销')
shutil.copytree(J(OUT, 'undo', 'client', 'Patch-YB'), J(U, u'导入Patch-YB.mpq'))
shutil.copytree(J(OUT, 'undo', 'client_root'), J(U, u'覆盖到客户端根目录'))
shutil.copytree(J(OUT, 'undo', 'server'), J(U, u'覆盖到服务端根目录'))
shutil.copyfile(J(OUT, 'sql', 'undo_zephq3a.sql'), J(U, 'undo_zephq3a.sql'))
open(J(U, u'客户端要删除的新文件.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join('Data/Retail/TwoFormsTables/' + x for x in ovl) + '\n')
os.makedirs(J(PKG, 'scripts'))
for f in ('region.py', 'select.py', 'mk_models.py', 'models.py', 'extract.py', 'build.py', 'quests.py', 'scenes.py', 'offline.py', 'ZephrasBatch3.lua', 'test_lua.py', 'pack.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
names = dict(pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))['names'])
names.update(pickle.load(open(r'D:\_zsdc\forever\q2\built.pkl', 'rb'))['names'])
names.update(B['names'])
first = {}
for s in pickle.load(open(r'D:\_zsdc\forever\q2\built.pkl', 'rb'))['spawns'] + B['spawns']:
    first.setdefault(s['entry'], s)
go = lambda e: u'`.go xyz %.0f %.0f %.1f %d`' % (first[e]['x'] + 2, first[e]['y'], first[e]['z'] + 1.0, first[e].get('map', 12991))
HOW = {92699: u'去旅屋找伊拉德林', 92709: u'对话选“听讲”，听完', 92741: u'暗风森林杀 8 只尖啸幼兽', 92727: u'西路上点地上染血的背包', 92849: u'洞口和菲里昂对话，护送他走到安全处(路上有 2 只幼兽)，到了再和他交任务',
       92850: u'杀尖啸女族长，回瓦拉纳尔找菲里昂', 99260: u'向伊拉德林复命', 92840: u'瞰台立石点 6 个蓝水晶', 92834: u'低地杀 10 个掠夺者', 92860: u'找瓦伦妮亚', 93320: u'东部瞭望塔找尤拉娜',
       98512: u'高地屋子周围杀 8 个刺客', 92642: u'瞭望塔下杀治疗者 4、打手 8', 92645: u'别墅杀贝尔吉洛斯', 92880: u'回瓦拉纳尔', 92881: u'找大长者', 92643: u'靠近高地小屋(出现 2 个刺客)，再走到尸体旁',
       92644: u'把水晶交给大长者', 94568: u'对话选“查看水晶”，听完', 92640: u'分别找阿耶莎、伊拉德林对话，再找瓦伦妮亚', 93065: u'城北东路上找瓦伦妮亚', 92947: u'神殿杀三种敌人各 7，台阶旁交给休萨',
       93958: u'进内殿找瓦伦妮亚', 93835: u'找内殿瓦伦妮亚选“穿过传送门”，尖塔上打洛苏娜；再找维和者传送回城，向伊拉德林交', 94369: u'找大长者', 93089: u'找伊拉德林',
       94946: u'旅屋外找破天船船长选“登船前往暴风城”，在暴风城交给德纳里斯'}
rows = []
for r in B['quests']:
    i = r['ID']
    p = B['plan'][i]
    giver = u'背包' if p[0] < 0 else names[p[0]][1]
    ender = u'背包' if p[1] < 0 else names[p[1]][1]
    rows.append(u'| %d | %s | %s | %s | %s |' % (p[3], r['LogTitle'], giver, ender, HOW[i]))
hashes = u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b)[:16]) for n, a, b in B['hashes'])
want = u'、'.join(str(v) for v in B['want'])
text = u'''# ZEPHQ3A V1：泽风岛第三批——神殿决战，坐船去暴风城(联盟 %(nq)d 个任务)

状态：离线检查通过，**实机未测**。前提：ZEPHQ2A V1 已装。模型表是在现场版本上追加的。

## 内容
| 部分 | 内容 |
|---|---|
| 任务 | %(nq)d 个，9–13 级，从《至高法师》到离岛 |
| NPC 和怪物 | %(nspawn)d 个刷新点；6 种新的无限服原版模型(尖啸者、风洞、三种德鲁伊形态、乌萨拉之灵) |
| 场景 | 听讲、护送菲里昂、叛徒小屋遇刺客、水晶密谈、招募两派、尖塔决战大祭司洛苏娜、坐船去暴风城(可坐回来) |
| 掉落 | 经验、金币、布料、杂物；4 个任务装备三选一 |

## 任务表
| 级 | 任务 | 接 | 交 | 怎么做 |
|---|---|---|---|---|
%(rows)s

起点：瓦拉纳尔的瓦伦妮亚 %(valennia)s 接《至高法师》(第二批《前往瓦拉纳尔》做完后出现)。《奥拉凯斯刺客》在 %(fendaal)s 单独接。

## 和无限服不一样的地方
- 结尾：原版坐船去达拉然，按你的要求改为**直接传送到暴风城**。
- 人形 NPC 长相是替身(%(nstand)d 种，血精灵外观)。
- 要收集任务物品的目标改成击杀或点击。
- 护送、传送门、密谈、决战是服务端脚本做的简化版。洛苏娜只用闪电箭和连环闪电。
- 暗风森林的德鲁伊已经站在那里，但他们的任务是下一批。

## 覆盖前核对(哈希开头不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
%(hashes)s

## 安装
1. 关闭客户端、worldserver、MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-YB.mpq`。
3. `02` 的 `Data` 覆盖到客户端根目录(1 个 csv + %(nov)d 个文件)。
4. `03` 的 `Data` 覆盖到服务端根目录(4 个 dbc)。
5. 对 acore_world 执行 `04` 的检查 SQL(应为 0、0、0、32)，再执行安装 SQL，开头 guid 检查应为 OK，最后一行读回应为 %(want)s。
6. `05` 的 `ZephrasBatch3.lua` 放进服务端 `lua_scripts`。
7. 删客户端 `Cache`，启动服务端和客户端。
8. `07` 瘦身缓存：本机装了 12.x 可跳过。

## 测试(联盟号，不要开 GM 模式；想跳过前置可用 `.quest add 编号`)
| 重点 | 位置 |
|---|---|
| 护送菲里昂 | %(fillion)s |
| 叛徒小屋 | %(turncoat)s |
| 神殿内殿(上尖塔) | %(sanctum)s |
| 尖塔上 | `.go xyz 3073 291 1206 12991` |
| 船长 | %(captain)s |

请重点告诉我：护送时菲里昂会不会卡住或不动、尖塔上能否站稳和打洛苏娜、传送回来是否正常、暴风城接应人位置高度、哪个任务接不到或不计数、模型方块或悬空。

## 撤销
停服执行 `06/undo_zephq3a.sql`；把 `06` 里的原件按原位置放回；删除 `ZephrasBatch3.lua` 和清单里的客户端新文件。

## 离线检查
新模型用客户端同款读取代码打开(含不装 12.x 的情况)；SQL 类型检查 0 问题、执行两次和撤销通过；任务链、接交人、击杀目标齐全；脚本在 Lua 5.1 里把每个场景走通一遍(接口名对照过服务端模块)。游戏里没跑过。
''' % dict(nq=len(B['quests']), nspawn=len(B['spawns']), rows=u'\n'.join(rows), nstand=len(B['standins']), hashes=hashes, nov=len(ovl), want=want,
           valennia=go(252383), fendaal=go(273017), fillion=go(253284), turncoat=go(253372), sanctum=go(253590), captain=go(9251025))
open(J(PKG, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(text)
open(J(PKG, 'CHECKLIST.md'), 'w', encoding='utf-8', newline='\n').write(u'''# 高版本区域移植清单 ZEPHQ3A
区域：泽风岛 瓦拉纳尔东部与阿基尔神殿(12991)　阵营：联盟　目标出口等级：约 12–13　日期：2026-12-01
| 项 | 状态 | 证据/包 |
|---|---|---|
| 任务台账 | 候选 | 无限服台账；本批 27 个主线 |
| 任务实现 | 候选 | 离线检查；实机未测 |
| 怪物原版模型(6 种新增) | 候选 | 离线读取通过 |
| 人形定制外观 | 替身 | README |
| 数值 | 本服 10–13 级基础值，首领加血 | |
| 经验、金币、掉落、装备奖励 | 候选 | |
| 场景脚本(护送、小屋、水晶、招募、尖塔、坐船) | 候选 | test_lua.py |
| 离岛衔接(暴风城) | 候选(用户 12-01 指定) | |
| 暗风森林支线、部落任务 | 未做 | 下一批 |
| 提交 / Release | 未做 | |
''')
d1, d2 = min(B['display'].values()), max(B['display'].values())
m1, m2 = min(B['model'].values()), max(B['model'].values())
open(J(PKG, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(u'# ZEPHQ3A V1\n- 2026-12-01 泽风岛第三批联盟 %d 任务(主线到离岛去暴风城)。模型行 %d–%d、外观号 %d–%d；计数生物 9251015–24、船长 9251025。实机未测。下一批：暗风森林支线。\n- Creature 没有 IsMoving(本服 ALE 里注释掉了)，护送脚本用位置是否变化判断。\n' % (len(B['quests']), m1, m2, d1, d2))
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
open(J(PKG, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
bad = sum(sha(rd(J(PKG, s[66:]))) != s[:64] for s in open(J(PKG, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines())
assert not bad


def append(path, lines_, tag):
    d = rd(path)
    assert d.strip() and tag.encode() not in d, path
    nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
    open(path, 'wb').write(d + (b'' if d.endswith(b'\n') else nl) + nl.join(x.encode('utf-8') for x in lines_) + nl)


row = (u'| 2026-12-01 | Claude | ZEPHQ3A V1：泽风岛第三批联盟 %d 任务(主线到离岛去暴风城)、模型行 %d–%d、外观号 %d–%d、计数生物 9251015–24、船长 9251025 '
       u'| 候选(实机未测) | 客户端 YB CreatureDisplayInfo/CreatureModelData、aliases_maps.csv、TwoFormsTables +%d；服务端同 DBC(双语)、world SQL、lua_scripts/ZephrasBatch3.lua '
       u'| 现场=ZEPHQ2A 输出；模型离线读取、SQL 两次与撤销、类型检查、脚本场景通过 | 000Ascendupdate/000Ascendupdate20261201/%s | 下一个自定义模型/外观号从 %d 起；之后改这两张表请以本包输出为底 |') % (len(B['quests']), m1, m2, d1, d2, len(ovl), NAME, max(d2, m2) + 1)
assert row.count(u' | ') == 7, row.count(u' | ')
append(J(WS, u'协作说明_并行开发.md'), [row], 'ZEPHQ3A V1')
append(J(WS, u'台账_YB_XA共享文件哈希.md'), [u'', u'## 2026-12-01 ZEPHQ3A V1(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|'] + [u'|%s|%s|%s|' % (n, sha(a), sha(b)) for n, a, b in B['hashes']], 'ZEPHQ3A V1')
size = sum(os.path.getsize(J(a, f)) for a, _, fs in os.walk(PKG) for f in fs)
print(PKG)
print('files', len(lines), 'MB', round(size / 1e6, 1), 'models', m1, m2, 'displays', d1, d2, 'overlay', len(ovl), 'readback', want)
