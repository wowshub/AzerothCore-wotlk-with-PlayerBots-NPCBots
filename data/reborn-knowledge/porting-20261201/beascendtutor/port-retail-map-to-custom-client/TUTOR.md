# Tutor：导入零售新地图并排错(port-retail-map-to-custom-client)

教学顺序(每步先让对方看现象，再说原因)：
1. 传送没反应 → 看 Map.dbc 的资料片字段，客户端和服务端都要新增 map 行。
2. 世界地图箭头不对/传送到海里 → 轴方向，用转换后的地块核对，不要照抄上一张图。
3. 没地名 → AreaTable 缺行。
4. 靠近水崩溃 → 读 Crash.txt，算出 RVA，反汇编，寄存器里的 1177 就是水类型编号。
5. 龙希尔变方块 → RetailCasc.ini 的 local 模式；用 packbuild+overlay。
6. 地面随视角时有时无 → 先用 /console 排除光照；再查 WMO 组件的室内标志和门户数；用 wmoindoor=both 做 A/B。

室内小地图(2026-12-01 泽风岛实测通过)：先让对方进洞看到“黑圆盘”，再打开 md5translate.trs 说明客户端按模型名查室内条目，补 `\<FDID>_组_x_y.blp` 条目和原版图片即可；只追加，不改室外条目。

关键习惯：一次只改一个变量；用户说“没变化”要认真当证据(它让我放弃了光照理论)；未实测不写成已修复；新图的结论不继承旧图。

脚本在 beascendskills/port-retail-map-to-custom-client/references。
