-- BGCAT1A data. bg = BattlemasterList id (clickable when the server offers it), nil = not ported (grey).
-- src: "wiki" = warcraft.wiki.gg List_of_battlegrounds (read 2026-12-06); "memo" = from memory, patch number not verified.
-- Turtle WoW / Ascension (CoA): NO verified list yet -> only a "to verify" placeholder, never invented names.
local _, ns = ...
ns = ns or {}
RebornBGCatalogData = {
  { key = "custom", title = "本服自定义", items = {
      { name = "辛特兰战场", bg = 20, src = "本服移植(HLBG V27)" },
  }},
  { key = "x1", title = "1.x 经典旧世", items = {
      { name = "战歌峡谷", bg = 2, src = "wiki" },
      { name = "阿拉希盆地", bg = 3, src = "wiki" },
      { name = "奥特兰克山谷", bg = 1, src = "wiki" },
  }},
  { key = "x2", title = "2.x 燃烧的远征", items = {
      { name = "风暴之眼", bg = 7, src = "wiki" },
  }},
  { key = "x3", title = "3.x 巫妖王之怒", items = {
      { name = "远古海滩", bg = 9, src = "wiki" },
      { name = "征服之岛", bg = 30, src = "wiki" },
  }},
  { key = "x4", title = "4.x 大地的裂变", items = {
      { name = "双子峰", src = "wiki" },
      { name = "吉尔尼斯之战", src = "wiki" },
  }},
  { key = "x5", title = "5.x 熊猫人之谜", items = {
      { name = "科特姆之珠神庙", src = "wiki" },
      { name = "银色矿脉", src = "wiki" },
      { name = "深风峡谷", src = "wiki" },
  }},
  { key = "x6", title = "6.x 德拉诺之王", items = {
      { name = "阿什兰", src = "memo" },
  }},
  { key = "x7", title = "7.x 军团再临", items = {
      { name = "沸腾海岸", src = "wiki" },
  }},
  { key = "x8", title = "8.x 争霸艾泽拉斯", items = {} },
  { key = "x9", title = "9.x 暗影国度", items = {} },
  { key = "x10", title = "10.x 巨龙时代", items = {} },
  { key = "x11", title = "11.x 地心之战", items = {
      { name = "深壑峡谷", src = "wiki" },
  }},
  { key = "x12", title = "12.x 至暗之夜", items = {} },
  { key = "coa", title = "飞升 (CoA)", items = {
      { name = "待核对：尚未查到可靠的新增战场清单", src = "待核对", placeholder = true },
  }},
  { key = "turtle", title = "乌龟服", items = {
      { name = "待核对：尚未查到可靠的新增战场清单", src = "待核对", placeholder = true },
  }},
}

-- BGCAT2A arena list. ok = true when the server has this arena installed (white); otherwise grey.
-- src "wiki" = warcraft.wiki.gg/wiki/Arena (read 2026-12-06, expansion only; patch numbers not on the page).
RebornArenaCatalogData = {
  { key = "x2", title = "2.x 燃烧的远征", items = {
      { name = "纳格兰竞技场", arena = 4, src = "wiki" },
      { name = "刀锋山竞技场", arena = 5, src = "wiki" },
      { name = "洛丹伦废墟", arena = 8, src = "wiki" },
  }},
  { key = "x3", title = "3.x 巫妖王之怒", items = {
      { name = "达拉然竞技场", arena = 10, src = "wiki" },
      { name = "勇气之环", arena = 11, src = "wiki" },
  }},
  { key = "x5", title = "5.x 熊猫人之谜", items = {
      { name = "托维恩竞技场 (Tol'viron)", src = "wiki", note = "服务端模块已整理，尚未装入" },
      { name = "虎峰 (Tiger's Peak)", src = "wiki", note = "服务端模块已整理，尚未装入" },
  }},
  { key = "x7", title = "7.x 军团再临", items = {
      { name = "阿莎曼之陨", src = "wiki" },
      { name = "黑鸦堡垒竞技场", src = "wiki" },
  }},
  { key = "x8", title = "8.x 争霸艾泽拉斯", items = {
      { name = "钩点", src = "wiki" },
      { name = "穆甘巴拉", src = "wiki" },
      { name = "机械竞技场", src = "wiki" },
  }},
  { key = "x9", title = "9.x 暗影国度", items = {
      { name = "晋升之路领域", src = "wiki" },
      { name = "玛卓克萨斯斗兽场", src = "wiki" },
      { name = "谜题熔炉", src = "wiki" },
  }},
  { key = "x10", title = "10.x 巨龙时代", items = {
      { name = "诺库德试炼场", src = "wiki" },
  }},
  { key = "x11", title = "11.x 地心之战", items = {
      { name = "屠杀之笼", src = "wiki" },
  }},
  { key = "x12", title = "12.x 至暗之夜", items = {} },
  { key = "coa", title = "飞升 (CoA)", items = {
      { name = "待核对：尚未查到可靠的新增竞技场清单", src = "待核对", placeholder = true },
  }},
  { key = "turtle", title = "乌龟服", items = {
      { name = "待核对：尚未查到可靠的新增竞技场清单", src = "待核对", placeholder = true },
  }},
}

-- ARENAPICK1A: first row of the arena panel = "random among all arenas" (default).
table.insert(RebornArenaCatalogData, 1, { key = "pick", title = "选择竞技场", items = {
    { name = "随机（全部竞技场）", arenaRandom = true, src = "default" },
}})
