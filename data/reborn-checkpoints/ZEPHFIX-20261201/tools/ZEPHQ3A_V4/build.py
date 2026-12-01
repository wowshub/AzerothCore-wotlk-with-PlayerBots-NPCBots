# -*- coding: utf-8 -*-
"""ZEPHQ3A V4: every travel conversation offers "go now" or "stay".  Scripts only; test, then package.

With a single option whose icon is not the chat bubble the 3.3.5 client picks it by itself, so right-clicking the
captain sailed at once.  A second option stops that."""
import io, os, sys, shutil, hashlib
from lupa.lua51 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
LIVE = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend', 'lua_scripts')
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261201')
NAME = u'claudefix_20261201_阶段ZEPHQ3A_V4_登船和传送先选走或留下_泽风岛和吉尔尼斯_只换脚本_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG)
W = r'D:\_zsdc\forever\q3\v4'


def edit(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def load(name):
    raw = open(J(LIVE, name), 'rb').read()
    crlf = b'\r\n' in raw
    return raw, crlf, raw.decode('utf-8').replace('\r\n', '\n')


def save(name, text, crlf):
    data = (text.replace('\n', '\r\n') if crlf else text).encode('utf-8')
    open(J(W, name), 'wb').write(data)
    return data


# ---------------------------------------------------------------- Zephras
zraw, zcrlf, z = load('ZephrasBatch3.lua')
z = edit(z, u'''-- Elaadrin: A Grand Adventure''', u'''-- a second choice for every journey: the client would take a lone travel option without asking
local function Stay(line)
    return function(_, npc)
        npc:SendUnitSay(line, 0)
    end
end

-- Elaadrin: A Grand Adventure''')
# the spires portal
z = edit(z, u'''    { "送我穿过传送门，去尖塔。", function(p) return p:GetQuestStatus(Q_CONFRONT) == INCOMPLETE end, 9 },
}, {''', u'''    { "现在送我穿过传送门，去尖塔。", function(p) return p:GetQuestStatus(Q_CONFRONT) == INCOMPLETE end, 9 },
    { "等一下，我再准备准备。", function(p) return p:GetQuestStatus(Q_CONFRONT) == INCOMPLETE end },
}, {''')
z = edit(z, u'''            Scene(who, ARRIVE, 2500, function() end)
        end, 4000, 1)
    end,
})''', u'''            Scene(who, ARRIVE, 2500, function() end)
        end, 4000, 1)
    end,
    Stay("好。准备好了再来找我。"),
})''')
z = edit(z, u'''    { "登船前往暴风城。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end, 2 },
}, {''', u'''    { "现在登船，前往暴风城。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end, 2 },
    { "我再待一会儿。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end },
}, {''')
z = edit(z, u'''        p:Teleport(0, STORMWIND[1], STORMWIND[2], STORMWIND[3], STORMWIND[4])
    end,
})''', u'''        p:Teleport(0, STORMWIND[1], STORMWIND[2], STORMWIND[3], STORMWIND[4])
    end,
    Stay("不急。想走的时候再来找我。"),
})''')
z = edit(z, u'''    { "送我回泽风岛。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end, 2 },
}, {
    function(p) p:Teleport(MAP, DOCK[1], DOCK[2], DOCK[3], DOCK[4]) end,
})''', u'''    { "现在送我回泽风岛。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end, 2 },
    { "我先在暴风城待一会儿。", function(p) return p:GetQuestStatus(Q_PASSAGE) ~= 0 end },
}, {
    function(p) p:Teleport(MAP, DOCK[1], DOCK[2], DOCK[3], DOCK[4]) end,
    Stay("好。想回去的时候再来找我。"),
})''')
zdata = save('ZephrasBatch3.lua', z, zcrlf)

# ---------------------------------------------------------------- Gilneas: the ship to Rut'theran
graw, gcrlf, g = load('RebornGilneasFinale.lua')
g = edit(g, u'''            player:GossipMenuAddItem(2, "登船前往鲁瑟兰村。", 0, 1)
''', u'''            player:GossipMenuAddItem(2, "现在登船，前往鲁瑟兰村。", 0, 1)
            player:GossipMenuAddItem(0, "我再待一会儿。", 0, 2)
''')
g = edit(g, u'''RegisterCreatureGossipEvent(NIGHTWIND, 2, function(_, player, _, _, choice)
    player:GossipComplete()
''', u'''RegisterCreatureGossipEvent(NIGHTWIND, 2, function(_, player, npc, _, choice)
    player:GossipComplete()
    if choice == 2 then
        npc:SendUnitSay("不急。想走的时候再来找我。", 0)
    end
''')
gdata = save('RebornGilneasFinale.lua', g, gcrlf)

# ---------------------------------------------------------------- the whole batch-three scene test on the new script
test = open(r'D:\_zsdc\forever\q3\v3\test_v3.py', encoding='utf-8').read()
test = test.replace(r"D:\_zsdc\forever\q3\v3\ZephrasBatch3.lua", J(W, 'ZephrasBatch3.lua'))
test = test.replace('sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding=\'utf-8\')', '')
test = test.replace('print("ALL V3 SCENES PASSED")', u'''-- both choices are offered, and staying moves nobody
for _, who in ipairs({9251025, 259084}) do
  local map, x = player.map, player.x
  gossip[who][1](1, player, npc[who]); assert(#player.menu == 2, who .. " offers " .. #player.menu)
  gossip[who][2](2, player, npc[who], 0, 2); assert(player.map == map and player.x == x, "stayed")
end
player.status[93835] = 3
local x = player.x
gossip[253590][1](1, player, npc[253590]); assert(#player.menu == 2); gossip[253590][2](2, player, npc[253590], 0, 2); assert(player.x == x)
print("ALL V4 SCENES PASSED")''')
exec(compile(test, 'test_v4', 'exec'), {'__name__': 'test_v4'})

# the Gilneas script: compile it, and play the captain's two choices
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute('''
menu, said, moved = {}, 0, 0
local function nothing() end
G = {}
function RegisterCreatureGossipEvent(e, ev, f) G[e] = G[e] or {}; G[e][ev] = f end
for _, n in ipairs({"RegisterCreatureEvent", "RegisterPlayerEvent", "RegisterGameObjectEvent", "RegisterGameObjectGossipEvent", "CreateLuaEvent", "RegisterServerEvent", "RegisterMapEvent"}) do _G[n] = nothing end
player = { GossipClearMenu = function() menu = {} end, GossipAddQuests = nothing, GossipSendMenu = nothing, GossipComplete = nothing,
  GossipMenuAddItem = function(_, icon, text, s, i) menu[#menu + 1] = { icon, i } end,
  GetQuestStatus = function() return 1 end, GetQuestRewardStatus = function() return false end, Teleport = function() moved = moved + 1 end }
ship = { IsQuestGiver = function() return true end, SendUnitSay = function() said = said + 1 end }
''')
lua.execute(g)
ship = lua.eval('(function() local e = %s; return e end)()' % g.split('local NIGHTWIND')[1].split('=')[1].split('\n')[0].split(',')[0].strip()) if 'local NIGHTWIND =' in g else None
lua.execute('''
local captain
for e, ev in pairs(G) do
  menu = {}
  ship.GetMapId = function() return 12654 end
  if ev[1] then
    local ok = pcall(ev[1], 1, player, ship)
    for _, m in ipairs(menu) do if ok and m[1] == 2 then captain = e end end
  end
end
assert(captain, "captain menu found")
menu = {}; G[captain][1](1, player, ship); assert(#menu == 2)
G[captain][2](2, player, ship, 0, 2); assert(moved == 0 and said == 1)
G[captain][2](2, player, ship, 0, 1); assert(moved == 1)
print("GILNEAS CAPTAIN PASSED")
''')

# ---------------------------------------------------------------- package


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data.encode('utf-8') if isinstance(data, str) else data)


write(J(PKG, u'01_覆盖到服务端lua_scripts', 'ZephrasBatch3.lua'), zdata)
write(J(PKG, u'01_覆盖到服务端lua_scripts', 'RebornGilneasFinale.lua'), gdata)
write(J(PKG, u'02_撤销_换回原脚本', 'ZephrasBatch3.lua'), zraw)
write(J(PKG, u'02_撤销_换回原脚本', 'RebornGilneasFinale.lua'), graw)
os.makedirs(J(PKG, 'scripts'))
shutil.copyfile(os.path.abspath(__file__), J(PKG, 'scripts', 'build.py'))
write(J(PKG, u'README_覆盖与测试说明.md'), u'''# ZEPHQ3A V4：登船和传送先让你选走不走

状态：离线脚本测试通过，**实机未测**。只换两个服务端脚本，不动数据库和客户端。前提：ZEPHQ3A V3、GIL8A V1 已装。

## 原因
对话里只有一个出行选项时，客户端会自动替你点掉，所以右键船长就直接传走了。

## 修改
现在都有两个选项，点哪个由你决定：

|人物|选项|
|---|---|
|泽风岛破天船船长|现在登船，前往暴风城 / 我再待一会儿|
|暴风城德纳里斯|现在送我回泽风岛 / 我先在暴风城待一会儿|
|神殿传送门的瓦伦妮亚部队|现在送我去尖塔 / 等一下，我再准备准备|
|吉尔尼斯去鲁瑟兰村的船长|现在登船 / 我再待一会儿|

## 安装
把 `01_覆盖到服务端lua_scripts` 的两个文件覆盖到服务端 `lua_scripts`，重启 worldserver(或 `.reload ale`)。

## 测试
- `.go xyz 2000.3 557.7 660 12991`，右键船长：应弹出对话，选“我再待一会儿”留在原地；再对话选登船才传走。
- 暴风城 `.go xyz -8828.5 625.5 95.5 0`，和德纳里斯对话同样有两个选项。

## 撤销
把 `02_撤销_换回原脚本` 的两个文件覆盖回去。
''')
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (hashlib.sha256(open(full_, 'rb').read()).hexdigest(), os.path.relpath(full_, PKG).replace('\\', '/')))
write(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
row = u'| 2026-12-01 | Claude | ZEPHQ3A V4：登船/传送对话加“留下”选项(单一出行选项会被客户端自动选中)，泽风岛船长、德纳里斯、尖塔传送、吉尔尼斯鲁瑟兰船长 | 候选(实机未测) | lua_scripts/ZephrasBatch3.lua、RebornGilneasFinale.lua | 第三批场景脚本测试和两个选项的测试通过 | 000Ascendupdate/000Ascendupdate20261201/%s | 仅服务端脚本 |\n' % NAME
p = J(WS, u'协作说明_并行开发.md')
b = open(p, 'rb').read()
assert b.endswith(b'\n') and u'ZEPHQ3A V4'.encode('utf-8') not in b
open(p, 'ab').write(row.replace(u'\n', u'\r\n').encode('utf-8'))
print(PKG)
