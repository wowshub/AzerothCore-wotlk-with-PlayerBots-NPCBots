# -*- coding: utf-8 -*-
"""Put ZEPHQ2A V1 into today's folder; register hashes and the log row. Run after build.py and test_lua.py."""
import io, os, sys, shutil, hashlib, pickle, subprocess, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\forever\q2'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
NAME = u'claudefix_20261130_阶段ZEPHQ2A_V1_泽风岛第二批任务_申达尔高地到瓦拉纳尔32个_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG)
assert subprocess.run([sys.executable, J(W, 'test_lua.py')]).returncode == 0
B = pickle.load(open(J(W, 'built.pkl'), 'rb'))
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
assert not os.path.exists(J(SRV, 'lua_scripts', 'ZephrasBatch2.lua'))
# the live files are still the ones the package was built on
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
BS = chr(92)
B = pickle.load(open(J(W, 'built.pkl'), 'rb'))      # the scanner above reuses the name
for label, before, after in B['hashes']:
    if label.startswith(u'客户端 YB '):
        live = dict(carriers('DBFilesClient' + BS + label.split(' ')[-1]))['Patch-YB.mpq']
    elif label.startswith(u'服务端 '):
        live = rd(J(SRV, *label.split(' ', 1)[1].split('/')))
    else:
        live = rd(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'))
    assert live == before, ('live file changed since the build', label)
# ---------------- package
for src, dst in (('client/Patch-YB', u'01_导入Patch-YB.mpq'), ('client_root', u'02_覆盖到客户端根目录'), ('server', u'03_覆盖到服务端根目录'), ('lua', u'05_覆盖到服务端lua_scripts'),
                 ('slim', u'07_瘦身缓存_覆盖到客户端根目录')):
    shutil.copytree(J(OUT, *src.split('/')), J(PKG, dst))
os.makedirs(J(PKG, u'04_服务端_SQL'))
for n in ('01_check_zephq2a.sql', '02_world_zephq2a_v1.sql'):
    shutil.copyfile(J(OUT, 'sql', n), J(PKG, u'04_服务端_SQL', n))
U = J(PKG, u'06_撤销')
shutil.copytree(J(OUT, 'undo', 'client', 'Patch-YB'), J(U, u'导入Patch-YB.mpq'))
shutil.copytree(J(OUT, 'undo', 'client_root'), J(U, u'覆盖到客户端根目录'))
shutil.copytree(J(OUT, 'undo', 'server'), J(U, u'覆盖到服务端根目录'))
shutil.copyfile(J(OUT, 'sql', 'undo_zephq2a.sql'), J(U, 'undo_zephq2a.sql'))
ovl = sorted(os.listdir(J(OUT, 'client_root', 'Data', 'Retail', 'TwoFormsTables')))
open(J(U, u'客户端要删除的新文件.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join('Data/Retail/TwoFormsTables/' + x for x in ovl) + '\n')
os.makedirs(J(PKG, 'scripts'))
for f in ('extract.py', 'texts.py', 'events.py', 'survey.py', 'select.py', 'mk_models.py', 'models.py', 'names.py', 'stock.py', 'stock2.py', 'build.py', 'quests.py', 'offline.py',
          'ZephrasBatch2.lua', 'reach.py', 'review.py', 'test_lua.py', 'pack.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
names = dict(pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))['names'])
names.update(B['names'])
want = u'、'.join(str(v) for v in B['want'])
first = {}
for s in B['spawns']:
    first.setdefault(s['entry'], s)
go = lambda e: u'`.go xyz %.0f %.0f %.1f 12991`' % (first[e]['x'] + 2, first[e]['y'], first[e]['z'] + 1.0)
HOW = {92470: u'杀 8 只乌萨拉食腐者和乌萨娜', 92544: u'村子西南神殿废墟杀 6+4+1', 93461: u'走到两个人身边说话', 92515: u'杀 10 只傲爪', 92553: u'杀角鹰兽拿 3 蛋，杀陆行鸟拿 8 肉',
       92596: u'对话选“坐下来倾听”，听完', 94413: u'魔网处杀 6 个塑风者见习先知', 92516: u'村东南角鹰兽巢地', 92517: u'北边瀑布洞穴杀强盗和首领', 93319: u'同一批强盗，杀 10 个',
       93951: u'点地上的羽毛 8 次', 92528: u'走到法拉斯村北边旅店里两人身旁，听完对话', 92550: u'法拉斯村杀怪和指挥官', 93926: u'瞭望塔下找维和者(遗体)',
       93927: u'便笺、塔顶祭司、两具遗体', 93949: u'瓦拉纳尔周围杀 8 只跳虫', 93317: u'湖边螃蟹取 6 肉', 93318: u'村里点悬赏告示接，杀山丘上的乌尔加拉', 92551: u'法拉斯村点 10 个补给袋',
       92682: u'果园点 10 个苹果，杀 5 强盗', 92683: u'低地点 5 堆鳞粉', 92684: u'杀 7 只暴躁陆行鸟', 92685: u'北面山坡杀 7 个拦路强盗', 92693: u'和阿米莉亚对话开打，打败费劳'}
rows = []
for r in B['quests']:
    i = r['ID']
    p = B['plan'][i]
    giver = u'悬赏告示' if p[0] < 0 else names[p[0]][1]
    rows.append(u'| %d | %s | %s | %s | %s |' % (p[3], r['LogTitle'], giver, names[p[1]][1], HOW.get(i, u'对话送信')))
hashes = u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b)[:16]) for n, a, b in B['hashes'])
n_trainer, n_vendor = len(B['trainers']), len(B['vendors'])
text = u'''# ZEPHQ2A V1：泽风岛第二批——申达尔高地到瓦拉纳尔，联盟 %(nq)d 个任务

状态：离线检查通过，**实机未测**。前提：ZEPHQ1A V1 已装。模型表是在现场版本上追加的(现场已含 Codex 的 SNAGTOOTH1A，保留不动)。

## 内容
| 部分 | 内容 |
|---|---|
| 任务 | %(nq)d 个，5–9 级：申达尔村、法拉斯村、西部瞭望塔、风野果园、瓦拉纳尔 |
| NPC 和怪物 | %(nspawn)d 个刷新点；12 种新的无限服原版怪物模型(傲爪、疾风陆行鸟、追云兽、扑翼蝶、跳跃者、尖啸者、活体闪电、风之精魂、构造体、坐骑陆行鸟、漩涡) |
| 城镇服务 | %(ntrain)d 个职业和专业训练师，%(nvend)d 个商人，旅店、银行、拍卖师、公会管理员、邮箱、铁砧、熔炉、烹饪火 |
| 采集 | 铜矿和四种草药点 |
| 掉落 | 经验、金币、亚麻布、杂物，野兽可剥皮 |
| 装备奖励 | 6 个任务三选一：邪恶的族母、法外之徒、高地之劫、最后的请求、悬赏乌尔加拉、坚守阵地 |
| 场景 | 偷听密教、坐下听讲、果园决战(阿米莉亚出门，强盗首领带人上门) |

## 任务表
| 级 | 任务 | 接 | 交 | 怎么做 |
|---|---|---|---|---|
%(rows)s

起点：森达尔村的%(aetheen)s接《邪恶的族母》(第一批的《烈风之埃瑟恩》做完后出现)；申达尔村的支线可以直接去接。

主线顺序：邪恶的族母 → 下一步 → 欢迎来到申达尔村 → 法外之徒 → 潜入密教 → 法拉斯村 → 信徒之中 → 高地之劫、西部瞭望塔 → 最后的请求 → 前往瓦拉纳尔 → 窃听虫。果园线在瓦拉纳尔找阿尔瓦里昂·风野开头。

## 和无限服不一样的地方
- **人形 NPC 的长相是替身**：无限服的天裔外观本服客户端画不出来，村民、守卫、密教徒、强盗用血精灵外观(%(nstand)d 种)。
- 要收集任务物品的目标大多改成击杀或点击；蛋、陆行鸟肉、螃蟹肉用本服现成物品，真的要从怪身上拾取。
- 《信徒之中》原版有“阿基尔印记”让密教徒不打你，这里没做，密教徒照常敌对，打过去偷听即可。
- 《窃听虫》原版随机计数，这里杀一只算一只。《扑翼蝶鳞粉》不用蝶拍，直接点地上的鳞粉。
- 任务物体(苹果、羽毛、补给袋、便笺、遗体、告示)用本服现成外形。
- 数值按本服 5–10 级调整，首领血量约为普通怪的 1.5–2.6 倍。

## 这批没做
部落(塑风者)任务、露营和专业教学任务；东部密教要塞、尖啸者林地、德鲁伊营地、瓦拉纳尔西侧围城战场(下一批)。

## 覆盖前核对(哈希开头不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
%(hashes)s

## 安装
1. 关闭客户端、worldserver、MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-YB.mpq`。
3. `02` 的 `Data` 覆盖到客户端根目录(1 个 csv + %(nov)d 个文件)。
4. `03` 的 `Data` 覆盖到服务端根目录(4 个 dbc)。
5. 对 acore_world 执行 `04` 的检查 SQL(应为 0、0、0、25)，再执行安装 SQL，最后一行读回应为 %(want)s。
6. `05` 的 `ZephrasBatch2.lua` 放进服务端 `lua_scripts`。
7. 删客户端 `Cache`，启动服务端和客户端。
8. `07` 瘦身缓存：本机装了 12.x 可跳过。

## 测试(联盟号，不要开 GM 模式)
| 步骤 | 位置 | 应看到 |
|---|---|---|
| 申达尔村 | %(aonda)s | 村民、训练师、商人齐全，叹号正常 |
| 傲爪、陆行鸟、角鹰兽 | 村子周围 | 模型贴图正常，有走路和攻击动作 |
| 偷听 | 走到 `.go xyz %(ix).0f %(iy).0f %(iz).1f 12991` 附近 | 两人对话约 16 秒，之后任务完成 |
| 西部瞭望塔 | %(vaaniel)s | 维和者躺在地上能交任务；能走上塔顶打祭司 |
| 果园决战 | %(aamelia)s | 对话选开打；阿米莉亚走出去，费劳带 3 人过来；打死费劳后任务完成 |
| 瓦拉纳尔 | %(valennia)s | 能走到塔顶找到两位 NPC |

重点告诉我：怪物有没有显示成方块或绿色、大小离不离谱、哪个任务接不到或不计数、哪个 NPC 悬空或陷地、果园决战有没有卡住。

## 撤销
停服执行 `06/undo_zephq2a.sql`；把 `06` 里的原件按原位置放回；删除 `ZephrasBatch2.lua` 和清单里的客户端新文件。

## 离线检查
模型用客户端同款读取代码全部打开(含不装 12.x 的情况)；SQL 类型检查 0 问题、执行两次和撤销通过；任务链、接交人、击杀目标、掉落来源齐全；任务地点从出生村步行可达；三个场景脚本模拟测试 19 项通过。游戏里没跑过。
''' % dict(nq=len(B['quests']), nspawn=len(B['spawns']), ntrain=n_trainer, nvend=n_vendor, rows=u'\n'.join(rows), aetheen=u'风之埃瑟恩', nstand=len(B['standins']), hashes=hashes, nov=len(ovl), want=want,
           aonda=go(251523), ix=B['inn'][0] + 8, iy=B['inn'][1], iz=B['inn'][2] + 0.5, vaaniel=go(252155), aamelia=go(252800), valennia=go(252383))
open(J(PKG, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(text)
open(J(PKG, 'CHECKLIST.md'), 'w', encoding='utf-8', newline='\n').write(u'''# 高版本区域移植清单 ZEPHQ2A
区域：泽风岛 申达尔高地—瓦拉纳尔(12991)　阵营：联盟　目标出口等级：约 9–10　日期：2026-11-30
| 项 | 状态 | 证据/包 |
|---|---|---|
| 任务台账 | 候选 | claudework_20261130 台账(第二、三批) |
| 任务实现(32) | 候选 | 离线检查；实机未测 |
| 怪物原版模型(12 种新增) | 候选 | 离线读取通过 |
| 人形定制外观 | 替身 | README |
| 数值 | 本服 5–10 级基础值，首领加血 | |
| 经验、金币、掉落、剥皮、装备奖励 | 候选 | |
| 商人、职业和专业训练师、旅店、银行、拍卖 | 候选 | |
| 场景脚本(偷听、听讲、果园决战) | 候选 | test_lua.py 19 项 |
| 采集、邮箱、锻造/烹饪点 | 候选 | |
| 地图标记、双语文本 | 候选 | |
| 东部与西侧围城区域、第四批任务 | 未做 | 下一批 |
| 提交 / Release | 未做 | |
''')
d1, d2 = min(B['display'].values()), max(B['display'].values())
m1, m2 = min(B['model'].values()), max(B['model'].values())
open(J(PKG, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(u'# ZEPHQ2A V1\n- 2026-11-30 泽风岛第二批联盟 32 任务。模型行 %d–%d、外观号 %d–%d；人形用血精灵替身。三个场景脚本。实机未测。下一批：第四批(92699 起，东部与西侧围城)。\n' % (m1, m2, d1, d2))
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
open(J(PKG, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, lines_, tag):
    d = rd(path)
    assert d.strip() and tag.encode() not in d, path
    nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
    open(path, 'wb').write(d + (b'' if d.endswith(b'\n') else nl) + nl.join(x.encode('utf-8') for x in lines_) + nl)


row = (u'| 2026-11-30 | Claude | ZEPHQ2A V1：泽风岛第二批联盟 32 任务(92470 起)、模型行 %d–%d、外观号 %d–%d、计数生物 9251013–14、任务物体沿用无限服编号 578937/617839/578959/576179/617704/617674/617675/610954 '
       u'| 候选(实机未测) | 客户端 YB CreatureDisplayInfo/CreatureModelData、aliases_maps.csv、TwoFormsTables +%d；服务端同 DBC(双语)、world SQL、lua_scripts/ZephrasBatch2.lua '
       u'| 现场=ZEPHQ1A+Codex SNAGTOOTH1A 输出(其行保留)；模型离线读取、SQL 两次与撤销、类型检查、脚本 19 项通过 | 000Ascendupdate/000Ascendupdate20261130/%s | 下一个自定义模型/外观号从 %d 起；之后改这两张表请以本包输出为底 |') % (m1, m2, d1, d2, len(ovl), NAME, max(d2, m2) + 1)
assert row.count(u' | ') == 7, row.count(u' | ')
append(J(WS, u'协作说明_并行开发.md'), [row], 'ZEPHQ2A V1')
append(J(WS, u'台账_YB_XA共享文件哈希.md'), [u'', u'## 2026-11-30 ZEPHQ2A V1(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|'] + [u'|%s|%s|%s|' % (n, sha(a), sha(b)) for n, a, b in B['hashes']], 'ZEPHQ2A V1')
size = sum(os.path.getsize(J(a, f)) for a, _, fs in os.walk(PKG) for f in fs)
print(PKG)
print('files', len(lines), 'MB', round(size / 1e6, 1), 'models', m1, m2, 'displays', d1, d2, 'overlay', len(ovl), 'readback', want)
for n, a, b in B['hashes']:
    print(n, sha(a)[:16], '->', sha(b)[:16])
