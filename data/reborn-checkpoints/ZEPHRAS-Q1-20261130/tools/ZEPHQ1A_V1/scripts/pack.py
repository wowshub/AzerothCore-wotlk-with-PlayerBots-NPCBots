# -*- coding: utf-8 -*-
"""Test the ZEPHQ1 script and put ZEPHQ1A V1 into today's folder; register hashes and the log row."""
import io, os, sys, shutil, hashlib, pickle
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\forever\q1'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
NAME = u'claudefix_20261130_阶段ZEPHQ1A_V1_泽风岛第一批任务_森达尔林地联盟25个_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG)
B = pickle.load(open(J(W, 'built.pkl'), 'rb'))
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
# ---------------- script test
L = LuaRuntime(unpack_returned_tuples=True)
L.execute('''
TIMERS, GOSSIP, WORLD = {}, {}, {}
function CreateLuaEvent(f, ms, n) TIMERS[#TIMERS+1] = f end
function GetPlayersInWorld() return WORLD end
function RegisterCreatureGossipEvent(e, ev, f) GOSSIP[e] = GOSSIP[e] or {} GOSSIP[e][ev] = f end
function Player()
  local p = {status = {}, x = 0, y = 0, z = 0, aura = false, credit = {}, menu = {}, quests = 0, said = 0}
  function p:GetMapId() return 12991 end function p:IsAlive() return true end function p:GetGUIDLow() return 1 end
  function p:GetQuestStatus(q) return self.status[q] or 0 end
  function p:GetX() return self.x end function p:GetY() return self.y end function p:GetZ() return self.z end
  function p:HasAura() return self.aura end function p:AddAura(s) assert(s == 130) self.aura = true end
  function p:SendAreaTriggerMessage() self.said = self.said + 1 end
  function p:KilledMonsterCredit(e) self.credit[#self.credit+1] = e self.status[e == 9251011 and 92474 or 94414] = 1 end
  function p:GossipClearMenu() self.menu = {} end function p:GossipAddQuests() self.quests = self.quests + 1 end
  function p:GossipMenuAddItem(a, t, s, id) self.menu[#self.menu+1] = id end function p:GossipSendMenu() end function p:GossipComplete() end
  return p
end
function Tick() for _, f in ipairs(TIMERS) do f() end end
''')
L.execute(open(J(OUT, 'lua', 'ZephrasStart.lua'), encoding='utf-8').read())
g = L.globals()
g.TX, g.TY, g.TZ = B['top']['x'], B['top']['y'], B['top']['z']
L.execute('''
p = Player() WORLD = {p}
p.status[92474] = 3
p.x, p.y, p.z = TX, TY, TZ - 40
Tick() A = {#p.credit, p.aura}
p.z = TZ Tick() Tick() B = {p.aura, p.said}
p.x, p.z = TX + 20, TZ - 10 Tick() C = #p.credit
p.x, p.z = TX + 40, TZ - 38 Tick() Tick() D = {#p.credit, p.credit[1]}
h = Player() npc = {} function npc:SendUnitSay() end
GOSSIP[257554][1](1, h, npc) E = {#h.menu, h.quests}
h.status[94414] = 3
GOSSIP[257554][1](1, h, npc) F = #h.menu
GOSSIP[257554][2](2, h, npc, 0, 1) G = {#h.credit, h.credit[1]}
''')
assert list(g.A.values()) == [0, False], 'no credit from the ground'
assert list(g.B.values()) == [True, 1] and g.C == 0, 'primed on the tower once, no early credit'
assert list(g.D.values()) == [1, 9251011], 'one credit on landing'
assert list(g.E.values()) == [0, 1] and g.F == 1 and list(g.G.values()) == [1, 9251012], 'view the pylon'
print('script checks passed')
assert not os.path.exists(J(SRV, 'lua_scripts', 'ZephrasStart.lua'))
# ---------------- package
DIRS = [('client/Patch-YB', u'01_导入Patch-YB.mpq'), ('client/Patch-X', u'02_导入Patch-X.mpq'), ('client_root', u'03_覆盖到客户端根目录'), ('server', u'04_覆盖到服务端根目录'),
        ('sql', u'05_服务端_SQL'), ('lua', u'06_覆盖到服务端lua_scripts'), ('slim', u'08_瘦身缓存_覆盖到客户端根目录')]
for src, dst in DIRS:
    s = J(OUT, *src.split('/'))
    if src == 'sql':
        for n in ('01_check_zephq1a.sql', '02_world_zephq1a_v1.sql'):
            os.makedirs(J(PKG, dst), exist_ok=True)
            shutil.copyfile(J(s, n), J(PKG, dst, n))
        continue
    shutil.copytree(s, J(PKG, dst))
U = J(PKG, u'07_撤销')
shutil.copytree(J(OUT, 'undo', 'client', 'Patch-YB'), J(U, u'导入Patch-YB.mpq'))
shutil.copytree(J(OUT, 'undo', 'client', 'Patch-X'), J(U, u'导入Patch-X.mpq'))
shutil.copytree(J(OUT, 'undo', 'client_root'), J(U, u'覆盖到客户端根目录'))
shutil.copytree(J(OUT, 'undo', 'server'), J(U, u'覆盖到服务端根目录'))
shutil.copyfile(J(OUT, 'sql', 'undo_zephq1a.sql'), J(U, 'undo_zephq1a.sql'))
ovl = sorted(os.listdir(J(OUT, 'client_root', 'Data', 'Retail', 'TwoFormsTables')))
open(J(U, u'客户端要删除的新文件.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join('Data/Retail/TwoFormsTables/' + x for x in ovl) + '\n')
os.makedirs(J(PKG, 'scripts'))
for f in ('extract.py', 'looks.py', 'models.py', 'stock.py', 'build.py', 'quests.py', 'offline.py', 'ZephrasStart.lua', 'reach.py', 'pack.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
names = B['names']
want = u'、'.join(str(v) for v in B['want'])
first = {}
for s in B['spawns']:
    first.setdefault(s['entry'], s)
go = lambda e: u'`.go xyz %.0f %.0f %.1f 12991`' % (first[e]['x'], first[e]['y'], first[e]['z'] + 1.5)
OBJWORD = {92461: u'杀 8 只幼年瓦尔德伦', 92462: u'杀 8 只卷云蝇', 92463: u'杀卷云蝇女王', 92474: u'塔顶跳下', 92465: u'杀 7 信徒 + 6 狂风', 92473: u'杀 6 只乌萨拉',
           92597: u'点魔网节点', 94414: u'和哈兰对话选观察', 93552: u'点 8 处风之石', 92466: u'杀 1 名信徒', 92467: u'走到众灵高地', 92468: u'回去交石英'}
CLS = {1: u'战士', 2: u'圣骑士', 4: u'猎人', 8: u'盗贼', 16: u'牧师', 64: u'萨满', 128: u'法师', 256: u'术士', 1024: u'德鲁伊', 0: u''}
rows = []
for r in B['quests']:
    i = r['ID']
    p = B['plan'][i]
    rows.append(u'| %d | %s | %s | %s | %s | %s |' % (p[3], r['LogTitle'].split(' ', 1)[-1] if False else r['LogTitle'], names[p[0]][1], names[p[1]][1], CLS[p[4]], OBJWORD.get(i, u'对话')))
standin = u'、'.join(names[e][1] for e in B['standins'])
hashes = u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b)[:16]) for n, a, b in B['hashes'])
text = u'''# ZEPHQ1A V1：泽风岛第一批——森达尔林地，联盟 %(nq)d 个任务

状态：离线检查通过，**实机未测**。前提：ZEPH1A V2 已装。

任务和 NPC 按联盟做(部落角色接不了)。天裔和其他联盟种族都能做。

## 内容
| 部分 | 内容 |
|---|---|
| 任务 | %(nq)d 个，1–4 级，含 9 个职业各自的引导任务 |
| NPC 和怪物 | %(spawns)d 个刷新点；10 种无限服原版怪物模型(瓦尔德伦、乌萨拉、卷云蝇、狂风、囤积兽、小精灵、萤火虫等) |
| 商人和训练师 | 4 个商人(食品杂货、武器、护甲)，9 个职业训练师 |
| 物体 | 风之石、魔网节点、草药和铜矿点 |
| 奖励 | 经验和钱；《卷云蝇女王》《步步紧逼》各有装备三选一/二选一 |

## 任务表
| 级 | 任务 | 接 | 交 | 职业 | 怎么做 |
|---|---|---|---|---|---|
%(rows)s

起点：`.tele ZephrasIsle`，出生点旁的%(ailee)s接《成年礼》。

## 和无限服不一样的地方
- **人形 NPC 的长相是替身**：无限服的天裔 NPC 是定制外观，本服客户端画不出来，暂时用血精灵外观(奥拉凯斯信徒用夜之子残民外观)。涉及：%(standin)s。
- 要收集任务物品的目标改成直接击杀或点击(不用新增物品)。
- 《优雅坠落》原版要用天裔的踏空而行，改成跳塔自动缓落。
- 阅读便笺类的职业引导改成直接去见导师；圣骑士、牧师、术士原版没有引导任务，我补了 3 个，导师是新增的。
- 《天穹视界的天赋》是部落塑风者的任务，没做。营地、专业类任务没做。

## 覆盖前核对(哈希开头不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
%(hashes)s

## 安装
1. 关闭客户端、worldserver、MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-YB.mpq`；`02` 的导入 `Data/Patch-X.mpq`。
3. `03` 的 `Data` 覆盖到客户端根目录(1 个 csv + %(nov)d 个文件)。
4. `04` 的 `Data` 覆盖到服务端根目录(5 个 dbc)。
5. 对 acore_world 执行 `05` 的检查 SQL(应为 0、0、0、1)，再执行安装 SQL，最后一行读回应为 %(want)s。
6. `06` 的 `ZephrasStart.lua` 放进服务端 `lua_scripts`。
7. 删客户端 `Cache`，启动服务端和客户端。
8. `08` 瘦身缓存：本机装了 12.x 可跳过。

## 测试(联盟号，不要开 GM 模式)
| 步骤 | 应看到 |
|---|---|
| `.tele ZephrasIsle` | 村子里有 NPC，头上有叹号；怪物在周围 |
| 怪物外形 | 瓦尔德伦、乌萨拉、卷云蝇、狂风贴图正常，有走路和攻击动作 |
| 按任务线做 | 能接、能计数、能交，地图上有任务标记 |
| 职业引导 | 本职业接得到自己的那一个，训练师能学技能 |
| 瞭望塔 %(tower)s | 能走楼梯上去；跳下去缓落，落地完成 |
| 魔网 `.go xyz 4294 1656 942 12991` | 点击后计数 |
| 众灵高地 `.go xyz 4066 1472 1028 12991` | 大地的微型化身在那里，能交能接 |

重点告诉我：**怪物模型有没有显示成方块或绿色**、大小是否离谱、哪个任务接不到或不计数、哪个 NPC 悬空或陷地。

## 撤销
停服执行 `07/undo_zephq1a.sql`；把 `07` 里的原件按原位置放回；删除 `ZephrasStart.lua` 和清单里的客户端新文件。

## 离线检查
模型用客户端同款读取代码全部打开(含不装 12.x 的情况)；SQL 类型检查 0 问题、执行两次和撤销通过；9 个职业的任务链都走得通；任务 NPC、魔网、高地、塔顶从出生点步行可达；小脚本模拟测试通过。游戏里没跑过。
''' % dict(nq=len(B['quests']), spawns=len(B['spawns']), rows=u'\n'.join(rows), ailee=names[251362][1], standin=standin, hashes=hashes, nov=len(ovl), want=want, tower=go(263113))
open(J(PKG, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(text)
open(J(PKG, 'CHECKLIST.md'), 'w', encoding='utf-8', newline='\n').write(u'''# 高版本区域移植清单 ZEPHQ1A
区域：泽风岛 森达尔林地(12991)　阵营：联盟　目标出口等级：约 5　日期：2026-11-30
| 项 | 状态 | 证据/包 |
|---|---|---|
| 任务台账 | 候选 | claudework_20261130 台账 |
| 任务实现(25) | 候选 | 离线检查；实机未测 |
| 怪物原版模型(10 种) | 候选 | 离线读取通过 |
| 人形定制外观 | 替身 | README 清单 |
| 数值 | 1–4 级怪物用本服基础数值，女王略高 | |
| 经验、金币、掉落、装备奖励 | 候选 | |
| 商人、职业训练师 | 候选 | |
| 地图标记、双语文本 | 候选 | |
| 天裔种族、出生点 | 归 Codex(已写交接) | |
| 提交 / Release | 未做 | |
''')
open(J(PKG, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(u'# ZEPHQ1A V1\n- 2026-11-30 森达尔林地联盟 25 任务。零售模型 10 种 → 模型行/外观号 712046 起；人形用血精灵替身。任务分类区域行 16593。实机未测。下一批：埃瑟恩到申达尔村(92470 起)。\n')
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


d1, d2 = min(B['display'].values()), max(B['display'].values())
row = (u'| 2026-11-30 | Claude | ZEPHQ1A V1：泽风岛第一批联盟 25 任务(92460 起)、模型行与外观号 %d–%d、区域行 16593、自定义编号 9250001–3 任务、9251001–3 训练师、9251010–12 计数、物体 613286/9251101 '
       u'| 候选(实机未测) | 客户端 YB CreatureDisplayInfo/CreatureModelData、X AreaTable、aliases_maps.csv、TwoFormsTables +%d；服务端同 DBC(外观表双语)、world SQL、lua_scripts/ZephrasStart.lua '
       u'| 现场=ZEPH1A V2+GILKOROTH1A 输出；模型离线读取、SQL 两次与撤销、类型检查通过 | 000Ascendupdate/000Ascendupdate20261130/%s | 下一个自定义外观号 %d；天裔出生点见交接_Claude给Codex_泽风岛联盟出生点_20261130 |') % (d1, d2, len(ovl), NAME, d2 + 1)
assert row.count(u' | ') == 7
append(J(WS, u'协作说明_并行开发.md'), [row], 'ZEPHQ1A V1')
append(J(WS, u'台账_YB_XA共享文件哈希.md'), [u'', u'## 2026-11-30 ZEPHQ1A V1(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|'] + [u'|%s|%s|%s|' % (n, sha(a), sha(b)) for n, a, b in B['hashes']], 'ZEPHQ1A V1')
print(PKG)
print('files', len(lines), 'displays', d1, d2, 'overlay', len(ovl), 'readback', want)
print(u'替身:', standin)
for n, a, b in B['hashes']:
    print(n, sha(a)[:16], '->', sha(b)[:16])
