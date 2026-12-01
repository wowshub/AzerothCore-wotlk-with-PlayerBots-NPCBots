# -*- coding: utf-8 -*-
"""TWCG3A: custom achievement 64000 "新月林地" (kill Master Raxxieth) + the banner addon. Appends rows to the live tables."""
import io, os, sys, struct, hashlib, shutil

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
S = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
PREV = (r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate20261128'
        u'\\claudefix_20261128_阶段ACHV1A_V1_夺目谷通关成就和首领击杀横幅_Claude\\04_覆盖到客户端根目录')
DEST = (r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate20261201'
        u'\\claudefix_20261201_阶段TWCG3A_V1_新月林地首领击杀横幅和通关成就_Claude')
ACH, CRIT, CAT, ICON = 64000, 64000, 16101, 3543
MAP, BOSS = 802, 9280110
NAMES = ('Achievement.dbc', 'Achievement_Category.dbc', 'Achievement_Criteria.dbc')


def sha(d):
    return hashlib.sha256(d).hexdigest()


class Dbc:
    def __init__(self, d):
        self.src = d
        _, n, self.nf, self.rs, ss = struct.unpack_from('<4sIIII', d)
        assert self.rs == self.nf * 4
        self.recs = [list(struct.unpack_from('<%dI' % self.nf, d, 20 + i * self.rs)) for i in range(n)]
        self.strs = bytearray(d[20 + n * self.rs:])
        self.added = 0

    def get(self, k):
        return next((r for r in self.recs if r[0] == k), None)

    def text(self, off):
        return bytes(self.strs[off:self.strs.find(b'\0', off)]).decode('utf-8')

    def add_str(self, text):
        off = len(self.strs)
        self.strs += text.encode('utf-8') + b'\0'
        return off

    def append(self, r):
        assert len(r) == self.nf and not self.get(r[0]), r[0]
        self.recs.append(r)
        self.added += 1

    def blob(self):
        out = struct.pack('<4sIIII', b'WDBC', len(self.recs), self.nf, self.rs, len(self.strs)) + b''.join(
            struct.pack('<%dI' % self.nf, *r) for r in self.recs) + bytes(self.strs)
        old_n = len(self.recs) - self.added
        assert out[20:20 + old_n * self.rs] == self.src[20:20 + old_n * self.rs]
        assert out[20 + len(self.recs) * self.rs:].startswith(self.src[20 + old_n * self.rs:])
        return out


files = {}
for name in NAMES:
    found = dict(carriers('DBFilesClient' + B + name))
    client = found['Patch-X.mpq']
    server = open(J(S, name), 'rb').read()
    assert client == server, name + ': client and server differ'
    assert not [a for a in found if a.lower().startswith('patch-') and a.lower() > 'patch-x.mpq'], 'a later patch carries ' + name
    files[name] = Dbc(client)
assert carriers('Interface' + B + 'Icons' + B + 'Achievement_Zone_Ashenvale_01.blp')
assert next(r for r in files['Achievement.dbc'].recs if r[42] == ICON), 'no stock achievement uses this icon id'

cat = files['Achievement_Category.dbc']
assert not cat.get(CAT)
r = list(cat.get(16100))
assert r[1] == 168
r[0] = CAT
name_off = cat.add_str(u'乌龟服 - 地下城')
for k in range(2, 18):
    if r[k]:
        r[k] = name_off
r[2] = name_off
r[19] = 21
cat.append(r)

ach = files['Achievement.dbc']
r = list(ach.get(61641))
r[0], r[2], r[3] = ACH, MAP, 0
title, desc = ach.add_str(u'新月林地'), ach.add_str(u'击败新月林地的拉克西斯大师。')
for first, off in ((4, title), (21, desc)):
    for k in range(first, first + 16):
        if r[k]:
            r[k] = off
    r[first] = off
r[38], r[39], r[40], r[42] = CAT, 10, 1, ICON
ach.append(r)

cr = files['Achievement_Criteria.dbc']
r = list(cr.get(61641))
assert r[1] == 61641 and r[2] == 0 and r[3] == 247676
r[0], r[1], r[3] = CRIT, ACH, BOSS
boss = cr.add_str(u'拉克西斯大师')
for k in range(9, 25):
    if r[k]:
        r[k] = boss
r[9] = boss
cr.append(r)

assert not os.path.exists(DEST), 'never rewrite a delivered package: ' + DEST


def save(rel, data):
    q = J(DEST, rel)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    open(q, 'wb').write(data)


P1 = u'01_导入Patch-X.mpq_3个表'
P2 = u'02_覆盖到客户端根目录'
P3 = u'03_覆盖到服务端根目录'
P4 = u'04_撤销'
hashes = []
for name, t in files.items():
    new = t.blob()
    save(J(P1, 'DBFilesClient', name), new)
    save(J(P3, 'Data', 'dbc', name), new)
    save(J(P4, u'导入Patch-X.mpq', 'DBFilesClient', name), t.src)
    save(J(P4, u'覆盖到服务端根目录', 'Data', 'dbc', name), t.src)
    hashes.append((name, sha(t.src), sha(new)))
    print(name, 'rows +%d' % t.added, sha(t.src)[:16], '->', sha(new)[:16])
for f in ('RebornBossBanner.lua', 'RebornBossBanner.toc'):
    rel = J('Interface', 'AddOns', 'RebornBossBanner', f)
    new = open(J(r'D:\_zsdc\tw\banner\RebornBossBanner', f), 'rb').read().replace(b'\r\n', b'\n')
    old = open(J(PREV, rel), 'rb').read()
    for root in (r'C:\000ref\WarcraftXL试装_client', r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendclient\newrebornWOWli20261130beAscend'):
        assert open(J(root, rel), 'rb').read() == old, 'installed addon differs from ACHV1A: ' + root
    save(J(P2, rel), new)
    save(J(P4, u'覆盖到客户端根目录', rel), old)
    hashes.append((f, sha(old), sha(new)))
    print(f, sha(old)[:16], '->', sha(new)[:16])
for f in ('achv_cg.py', r'banner\test_banner2.py'):
    save(J('scripts', os.path.basename(f)), open(J(r'D:\_zsdc\tw', f), 'rb').read())
# read back
a = Dbc(open(J(DEST, P1, 'DBFilesClient', 'Achievement.dbc'), 'rb').read())
r = a.get(ACH)
print('achievement', r[0], 'map', r[2], a.text(r[4]), '|', a.text(r[21]), '| category', r[38], 'points', r[39], 'icon', r[42])
c = Dbc(open(J(DEST, P1, 'DBFilesClient', 'Achievement_Criteria.dbc'), 'rb').read())
r = c.get(CRIT)
print('criteria', r[:5], c.text(r[9]))
k = Dbc(open(J(DEST, P1, 'DBFilesClient', 'Achievement_Category.dbc'), 'rb').read())
r = k.get(CAT)
print('category', r[:2], k.text(r[2]), r[19])

table = u'\n'.join(u'|%s|%s|%s|' % h for h in hashes)
readme = u'''# TWCG3A V1：新月林地首领击杀横幅 + 通关成就

状态：候选。表读回和插件模拟测试通过，**实机未测**。不用 SQL，不用编译。
前提：TWCG2A V1(怪物和首领)已装；ACHV1A V1(夺目谷横幅)已装(本包在它之上追加)。

## 内容
| 效果 | 什么时候出现 |
|---|---|
| 屏幕上方“首领已击杀”横幅(骷髅图标 + 首领名) | 9 个首领任一死亡 |
| 第二条金色框“副本完成 · 新月林地 · 已击败首领 N / 9”(灰谷图标 + 升级音效 + 聊天提示) | 尾王拉克西斯大师死亡；每次通关都有 |
| 成就“新月林地”(10 点)弹窗，成就面板“地下城和团队 → 乌龟服 - 地下城” | 每个角色第一次击败尾王 |

夺目谷的横幅保留，尾王死亡时同样多出“副本完成”框。

## 覆盖前核对(哈希不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
%s

三个 DBC 客户端和服务端是同一份内容。

## 安装
1. 关闭客户端、MPQ 编辑器和 worldserver。
2. 用 MPQ 编辑器把 `01_导入Patch-X.mpq_3个表` 里的 `DBFilesClient` 文件夹拖进 `Data/Patch-X.mpq` 根目录，保存后关闭编辑器。
3. 把 `02_覆盖到客户端根目录` 里的 `Interface` 覆盖到客户端根目录。
4. 把 `03_覆盖到服务端根目录` 里的 `Data` 覆盖到服务端根目录。
5. 启动 worldserver 和客户端。

## 测试
1. 游戏里输入 `/rbb`：应同时出现首领横幅和“副本完成”预览(`/rbb 1` 看夺目谷版)。
2. 成就面板 → 地下城和团队 → “乌龟服 - 地下城”里有“新月林地”，图标正常。
3. **`.gm off`**(GM 模式下服务端不给任何成就)。
4. `.tele CrescentGroveGate` 向南进本，每打死一个首领看横幅。
5. 打死拉克西斯大师：横幅 + “副本完成”框 + 成就弹窗(第一次)。
6. 机器人或雇佣兵补最后一击时，成就是否照样弹出。
7. 只想看成就弹窗：GM 对自己用 `.achievement add 64000`(会真的记到角色上)。

## 已知限制
- 横幅靠战斗记录，离首领太远(超出战斗记录范围)看不到。
- “已击败首领 N / 9”只算本客户端看到过的击杀；中途掉线重登后重新计数。
- 成就只要求尾王，和原版地下城成就一样；想改成“9 个首领全部击杀才算”告诉我。

## 撤销
1. 关闭客户端、MPQ 编辑器和 worldserver。
2. 把 `04_撤销/导入Patch-X.mpq` 里的表导回 `Data/Patch-X.mpq`。
3. 用 `04_撤销/覆盖到客户端根目录` 覆盖客户端根目录(恢复 1.0 版插件)。
4. 用 `04_撤销/覆盖到服务端根目录` 覆盖服务端根目录。
5. 已拿到成就的角色，数据库里会留有 64000 记录；如需清除(停服时在 acore_characters 执行)：
   `DELETE FROM character_achievement WHERE achievement = 64000;`
''' % table
save(u'README_覆盖与测试说明.md', readme.encode('utf-8'))
save('memory.md', u'''# TWCG3A V1
- 2026-12-01 自定义成就 64000“新月林地”(击杀 9280110，地图 802)，分类 16101，原版图标号 3543；条件号 64000。
- RebornBossBanner 1.1：加乌龟服 9 首领与“副本完成”框。实机未测。自定义成就号从 64001 起。
'''.encode('utf-8'))
save('tutor.md', u'''# 给移植副本加首领横幅、完成提示和通关成就
1. 成就三张表客户端(Patch-X)与服务端同一份追加行；编号不超过 65535。自制副本用 64000 段。
2. 图标直接用原版已有成就的图标号，就不用动 SpellIcon 和图标文件。
3. 插件 RebornBossBanner：DUNGEONS 加副本名和图标，BOSSES 加首领编号(尾王第三项 true)。
4. 先用 Lua 5.1 模拟测试，再让用户 .gm off 实测。
'''.encode('utf-8'))
lines = []
for root, _, names in os.walk(DEST):
    for n in names:
        p = J(root, n)
        lines.append(u'%s  %s' % (sha(open(p, 'rb').read()), os.path.relpath(p, DEST).replace(B, '/')))
save('SHA256SUMS.txt', (u'\n'.join(sorted(lines, key=lambda s: s[66:])) + u'\n').encode('utf-8'))
bad = 0
for ln in open(J(DEST, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines():
    bad += sha(open(J(DEST, ln[66:]), 'rb').read()) != ln[:64]
print('files', len(lines), 'checksum mismatches', bad)
