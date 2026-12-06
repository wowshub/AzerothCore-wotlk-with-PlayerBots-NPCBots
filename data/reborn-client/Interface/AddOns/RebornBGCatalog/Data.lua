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
