# -*- coding: utf-8 -*-
"""FADE1A V1 package: client import folders, server files, SQL, undo, notes, checksums, ledger. Reads live files only."""
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
C = pickle.load(open(J(W, 'closure.pkl'), 'rb'))
AS = pickle.load(open(J(W, 'assets.pkl'), 'rb'))
RW = pickle.load(open(J(W, 'rows.pkl'), 'rb'))
AR = pickle.load(open(J(W, 'art.pkl'), 'rb'))
SP = pickle.load(open(J(W, 'spots.pkl'), 'rb'))
R = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DEST = J(R, u'000Ascendupdate', u'000Ascendupdate20261201', u'claudefix_20261201_阶段FADE1A_V1_消逝群岛地图和服务端地面数据_Claude')
assert not os.path.exists(DEST), 'never rewrite a delivered package'
V = r'D:\_vm\fade'
P1, P2, P3, P4, P5, P6 = u'01_导入Patch-ZC.mpq_地图素材', u'02_导入Patch-X.mpq_13个表', u'03_导入Patch-XA.mpq_1个表', u'04_覆盖到服务端根目录', u'05_服务端_SQL', u'06_撤销'
read_ = lambda p: open(p, 'rb').read()
ledger = []
# ---- every referenced file is available after the import
packaged = {}
for root in (J(OUT, 'assets'), J(OUT, 'extra'), J(OUT, 'art')):
    for d, _, fs in os.walk(root):
        for f in fs:
            rel = os.path.relpath(J(d, f), root)
            assert rel.lower() not in packaged, rel
            packaged[rel.lower()] = (rel, J(d, f))
lost = [v['name'] for k, v in C['res'].items() if v['kind'] not in ('anim', 'blp_spec') and k not in packaged and k not in AS['rewritten'] and not find(ours, v['name'])[0]]
assert not lost, lost[:10]
assert all(t.lower() in packaged for t in AS['rewritten'].values())
trs_key = ('textures' + B + 'minimap' + B + 'md5translate.trs')
dup = [rel for k, (rel, p) in packaged.items() if k != trs_key and find(ours, rel)[0]]
assert not dup, ('client already has', dup[:10])
assert sha(get(ours, 'textures' + B + 'Minimap' + B + 'md5translate.trs')[1]) == AR['trs_in'], 'minimap list changed since the art step'
print('client files', len(packaged), 'every referenced file present; nothing of ours is replaced except the minimap list')
for k, (rel, p) in packaged.items():
    save(J(DEST, P1, rel), read_(p))
ledger.append((u'客户端 ZC textures/Minimap/md5translate.trs', AR['trs_in'], AR['trs_out']))
save(J(DEST, P6, u'导入Patch-ZC.mpq', 'textures', 'Minimap', 'md5translate.trs'), read_(J(OUT, 'undo_art', 'textures', 'Minimap', 'md5translate.trs')))
# ---- tables
for f in sorted(os.listdir(J(OUT, 'client_dbc'))):
    old, new = read_(J(OUT, 'undo_client_dbc', f)), read_(J(OUT, 'client_dbc', f))
    home = RW['home'][f]
    live = get(ours, 'DBFilesClient' + B + f)
    assert live[1] == old and live[0] == home, ('live table changed', f)
    folder, patch = (P3, 'Patch-XA') if home.lower() == 'patch-xa.mpq' else (P2, 'Patch-X')
    assert home.lower() == patch.lower() + '.mpq', (f, home)
    save(J(DEST, folder, 'DBFilesClient', f), new)
    save(J(DEST, P6, u'导入%s.mpq' % patch, 'DBFilesClient', f), old)
    ledger.append((u'客户端 %s %s' % (patch[6:], f), sha(old), sha(new)))
n2 = len(os.listdir(J(DEST, P2, 'DBFilesClient')))
n3 = len(os.listdir(J(DEST, P3, 'DBFilesClient')))
assert (n2, n3) == (13, 1), (n2, n3)
for f in sorted(os.listdir(J(OUT, 'server_dbc'))):
    old, new = read_(J(OUT, 'undo_server_dbc', f)), read_(J(OUT, 'server_dbc', f))
    assert read_(J(DBC, f)) == old, ('live server table changed', f)
    save(J(DEST, P4, 'Data', 'dbc', f), new)
    save(J(DEST, P6, u'覆盖到服务端根目录', 'Data', 'dbc', f), old)
    ledger.append((u'服务端 Data/dbc/%s' % f, sha(old), sha(new)))
# ---- server ground data
added = []
counts = collections.Counter()


def server_file(group, name, data):
    rel = J('Data', group, name)
    assert not os.path.exists(J(SRV, rel)), rel
    save(J(DEST, P4, rel), data)
    added.append(rel.replace(os.sep, '/'))
    counts[group] += 1


for p in sorted(glob.glob(J(V, 'ext', 'maps', '907*.map'))):
    server_file('maps', os.path.basename(p), read_(p))
for p in sorted(glob.glob(J(V, 'mm', 'mmaps', '907*'))):
    server_file('mmaps', os.path.basename(p), read_(p))
vm = J(V, 'run', 'vmaps')
referenced = b''.join(read_(p) for p in glob.glob(J(vm, '907*'))).lower()
kept = []
same = unused = 0
for f in sorted(os.listdir(vm)):
    mine = f.startswith('907')
    if not mine and not f.lower().endswith('.vmo'):
        continue
    if not mine and f[:-4].lower().encode('latin1') not in referenced:
        unused += 1
        continue
    target = J(SRV, 'Data', 'vmaps', f)
    if os.path.exists(target):
        assert not mine, f
        if read_(target) == read_(J(vm, f)):
            same += 1
        else:
            kept.append(f)
        continue
    server_file('vmaps', f, read_(J(vm, f)))
print('server files', dict(counts), '| models already on the server: identical', same, 'different (server copy kept)', kept, '| unreferenced', unused)
assert counts['maps'] == 156 and counts['mmaps'] == 157
save(J(DEST, P6, u'服务端要删除的新文件.txt'), ('\n'.join(added) + '\n').encode('utf-8'))
zc_new = sorted(rel.replace(B, '/') for k, (rel, p) in packaged.items() if k != trs_key)
save(J(DEST, P6, u'Patch-ZC里要删除的新文件.txt'), ('\n'.join(zc_new) + '\n').encode('utf-8'))
for f, folder in (('01_world_fade1a_v1.sql', P5), ('02_undo_world_fade1a_v1.sql', P6)):
    save(J(DEST, folder, f), read_(J(OUT, 'sql', f)))
for f in ('common.py', 'survey.py', 'closure.py', 'assets.py', 'rows.py', 'art.py', 'server.py', 'stand.py', 'sql.py', 'pack.py'):
    save(J(DEST, 'scripts', f), read_(J(W, f)))
save(J(DEST, u'预览_世界地图.png'), read_(J(W, 'worldmap_preview.png')))
# ---- notes
size = sum(os.path.getsize(p) for rel, p in packaged.values())
points = [(u'FadingIsland', u'霉运港(地精港口，建议从这里开始)'), (u'FadingConcord', u'协和码头'), (u'FadingFastfuse', u'速燃公司'), (u'FadingFavorTown', u'恩惠镇'),
          (u'FadingDuskglen', u'暮谷森林'), (u'FadingBurrow', u'暗烛大地穴(狗头人)'), (u'FadingEyirhold', u'艾尔霍尔德(维库高地)'), (u'FadingPilgrims', u'朝圣者湾'),
          (u'FadingSalthillyen', u'旧萨尔提连(纳迦)'), (u'FadingPeak', u'雪山顶(和岛上其他地方走不通，用来俯瞰)')]
tp = u'\n'.join(u'|`.tele %s`|%s|' % p for p in points)
hashes = u'\n'.join(u'|%s|%s|%s|' % (a, b[:16], c[:16]) for a, b, c in ledger)
lack_m = sum(1 for k, n in AS['lacking'] if k == 'm2')
lack_t = len(AS['lacking']) - lack_m
readme = u'''# FADE1A V1：消逝群岛(地图 907)——地图阶段

状态：**候选**，只做过离线检查，**实机未测**。本阶段只有地图、世界地图、小地图、音乐和服务端地面数据，**岛上没有怪物、NPC、任务**(只放了 6 个灵魂医者)。

## 内容
| 部分 | 内容 |
|---|---|
| 地图 | 156 个地块，区域名 34 个(中文)，编号 16200–16233 |
| 素材 | %d 个客户端文件，约 %.1f GB |
| 世界地图 | CoA 没有这张原图，按原版羊皮纸风格自绘(见 `预览_世界地图.png`) |
| 画面处理 | %d 个建筑的遮挡体块已归零(避免转视角时场景消失) |
| 服务端 | 高度 %d、寻路 %d、碰撞 %d 个新文件；复活点和灵魂医者各 6 处 |

来源：本机 `coa新地图/fading-island` 社区补丁(地块和大部分素材)和 CoA 客户端(其余)。素材只在本机使用，不进公开仓库。

## 安装
1. 停 worldserver；关客户端和**所有 MPQ 编辑器**。
2. 把 `01` 里的**所有文件夹**导入 `Data/Patch-ZC.mpq`(根目录，覆盖同名)。文件多、体积大，等编辑器做完再保存关闭。
3. `02` 里的 `DBFilesClient` 导入 `Data/Patch-X.mpq`(13 个表)。
4. `03` 里的 `DBFilesClient` 导入 `Data/Patch-XA.mpq`(1 个表：声音)。
5. `04` 里的 `Data` 覆盖到服务端根目录。
6. world 库执行 `05_服务端_SQL/01_world_fade1a_v1.sql`。开头两项检查应为 OK；最后一行应为 **6、6、6、10**。
7. 删客户端 `Cache`，启动服务端和客户端。

导入前请核对下面哈希表的“输入”(SHA256 前 16 位)；不一致就先别导入，告诉我。

## 测试(GM 号)
|命令|地点|
|---|---|
%s

| 看什么 | 应看到 |
|---|---|
| 进图 | 出现消逝群岛加载图，不崩溃，地名显示正确 |
| M 地图 | 羊皮纸世界地图，人物箭头位置对得上 |
| 小地图 | 有地形图 |
| 到处走、飞(`.gm fly on`) | 地面不掉落；不出现整片场景消失 |
| `.die` 后释放灵魂 | 到最近的复活点，旁边有灵魂医者 |

请重点告诉我：**哪个地方有绿色/紫色方块、纯色贴图、悬空物件、看穿或掉下去**，发 `.gps` 的结果；再看光照天色和音乐是否正常。

## 已知情况
- 有 %d 个模型和 %d 张贴图哪里都没有：模型用看不见的占位(那些位置是空的)，贴图用土色或纯色代替。
- 客户端里原本就有的同名模型贴图保持我们的版本，个别景物可能和 CoA 里略有不同。
- 社区包的两艘船和电梯需要改核心，本包没做。
- 区域等级(探索经验)是我定的设计值；怪物、任务、出生点是下一阶段。新种族出生点归 Codex。

## 撤销
`06_撤销`：表和小地图清单导回原补丁，按清单删除 `Patch-ZC` 和服务端的新文件，服务端表覆盖回去，执行撤销 SQL。

## 本阶段占用的编号
地图 907；区域 16200–16233；探索位 %d–%d；WorldMapArea 2065/2066；WorldMapContinent 22；MapDifficulty 9345；加载图 1017；灯光 10148–10152、参数 10022–10025；区域音乐 2527–2545、开场 5001；声音 214490–214509；复活点 190700–190705。

## 哈希
|文件|输入|输出|
|---|---|---|
%s
''' % (len(packaged), size / 1e9, len(AS['flat']), counts['maps'], counts['mmaps'], counts['vmaps'], tp, lack_m, lack_t, min(RW['bits'].values()), max(RW['bits'].values()), hashes)
save(J(DEST, u'README_覆盖与测试说明.md'), readme.encode('utf-8'))
check = u'''# 高版本区域移植清单 FADE1A(消逝群岛，地图 907，2026-12-01；阵营、出口等级待定，建议 1–10)

## A. 客户端地图
| 项 | 状态 | 证据/包 |
|---|---|---|
| Map / AreaTable / WorldMapArea 行(双端)；液体类型沿用原版 | 候选 | FADE1A V1 |
| 传送、地形建筑显示、进洞转视角、靠近水 | 候选(实机未测)；遮挡体块已处理 | 同上 |
| 小地图、天空光照、音乐、世界地图 | 候选 | 同上 |

## B. 服务端基础
| 项 | 状态 | 证据/包 |
|---|---|---|
| .map / vmaps / mmaps | 候选 | 传送点逐个在寻路网格上核对 |
| 墓地、灵魂医者、复活点 | 候选(6 处) | SQL 临时库两次+撤销 |
| 出界缺口封堵 | 未做(海岛) | |

## C. 任务 / D. 形象 / E. 数值 / F. 角色相关
全部未做(下一阶段)。建角出生点和种族归 Codex。

## G. 验收与发布
| 项 | 状态 |
|---|---|
| 实机 | 未测 |
| 包：读回值、哈希、撤销、坐标表、未测项 | 有 |
| 提交 / 标签 / Release | 未做 |
'''
save(J(DEST, 'CHECKLIST.md'), check.encode('utf-8'))
memo = [u'# FADE1A V1', u'- 2026-12-01 消逝群岛地图阶段(候选)。区域 16200–16233，探索位 %d–%d；其余占用编号见 README。' % (min(RW['bits'].values()), max(RW['bits'].values())),
        u'- 本图海平面约 -8.55；社区补丁地块 119 个 + CoA 海面地块 37 个；缺失模型用隐形占位。', u'- 之后改 Patch-X 这 13 表、XA SoundEntries、ZC md5translate 以本包输出为底。', u'']
save(J(DEST, 'memory.md'), chr(10).join(memo).encode('utf-8'))
tutor = u'''# 把别的客户端里的成品地图搬过来(消逝群岛)
1. 先数清要什么：地块引用的模型、建筑、贴图逐层展开；客户端已有的不搬。
2. 编号先查冲突：地图号能沿用，区域号和探索位几乎一定要换，并同步改地块里的区域号。
3. 谁都没有的文件放占位，别让客户端去找不存在的文件。
4. 服务端的高度、碰撞、寻路必须用客户端实际加载的同一批文件生成。
5. 传送点用寻路网格核对是不是站在实地上。
'''
save(J(DEST, 'tutor.md'), tutor.encode('utf-8'))
lines = []
for d, _, fs in os.walk(DEST):
    for f in fs:
        p = J(d, f)
        lines.append(u'%s  %s' % (sha(read_(p)), os.path.relpath(p, DEST).replace(B, '/')))
save(J(DEST, 'SHA256SUMS.txt'), (u'\n'.join(sorted(lines, key=lambda s: s[66:])) + u'\n').encode('utf-8'))
bad = sum(sha(read_(J(DEST, ln[66:]))) != ln[:64] for ln in open(J(DEST, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines())
print('package files', len(lines), 'checksum mismatches', bad)
assert not bad
# ---- shared ledger and collaboration log (append only)
text = u'\r\n## 2026-12-01 FADE1A V1(Claude，待用户安装)\r\n|文件|输入|输出|\r\n|---|---|---|\r\n' + u''.join(u'|%s|%s|%s|\r\n' % x for x in ledger)
log = (u'| 2026-12-01 | Claude | FADE1A V1：消逝群岛(地图 907)地图阶段——地形素材、世界地图、小地图、音乐、服务端地面数据、6 处复活点 | 候选(实机未测) | 客户端 X 13 表、XA SoundEntries、ZC 素材与 md5translate；'
       u'服务端 5 表、maps/vmaps/mmaps 907、world SQL；编号：区域 16200–16233、探索位 %d–%d、灯光 10148–10152、声音 214490–214509、复活点 190700–190705 | 现场=TWCG3A/TWCG2B 之后的表；引用文件齐全、寻路核对、临时库两次+撤销 | '
       u'000Ascendupdate/000Ascendupdate20261201/claudefix_20261201_阶段FADE1A_V1_消逝群岛地图和服务端地面数据_Claude | 之后改这些表请以本包输出为底(含 XA SoundEntries)；素材不入公开仓库 |\r\n') % (min(RW['bits'].values()), max(RW['bits'].values()))
for name, add in ((u'台账_YB_XA共享文件哈希.md', text), (u'协作说明_并行开发.md', log)):
    p = J(R, name)
    prior = open(p, 'rb').read()
    assert b'FADE1A' not in prior and prior.endswith(b'\r\n')
    with open(p, 'ab') as f:
        f.write(add.encode('utf-8'))
    assert open(p, 'rb').read() == prior + add.encode('utf-8')
    print('appended', name)
print(DEST)
