# SIRUS-PORT-20261223 验收记录

日期：2026-12-23。成员：Claude。来源包：`000Ascendupdate20261222`（SIRUSDUMP1A V6、EZSET1A V1、EFX1A V1）、`000Ascendupdate20261223`（EFX1A V2/V3、EFX2A、EFX3A V1/V2）。

## 用户已确认通过（原话）
- 套装页：“sets page working”，截图 475/475 套，职业/阶级/PvP 标签正常（EZSET1A V1）。
- 效果画面：“效果都测了，画面没问题”（EFX1A V1 的 32 项）；蝎子 199211、虚灵之门 75136：“这个特效都对了”（EFX1A V2）。
- 收藏页特效分类、价格条、GM设价：截图显示三个分类与价格条；预览按钮：“测试通过”（EFX3A V2）。
- Sirus 商城导出插件 V6：819 个商品、0 错误。

## 候选 / 未验收（不外推）
- EFX1A V3 音效：25 个音效编号比对相同，未听测。
- EFX3A 普通账号购买全流程；炉石预览在冷却中的表现。
- PETFOLLOW1A、SHIPISLE1A：候选，不在本次提交内。

## 不入库的资源
Sirus 来源的模型/贴图/DBC/图标只在本机，见 HASHES.txt 与包路径；仓库只含自写代码、插件、SQL、Skill 和工具脚本。

## 内容
client_addons（RebornLooks 修改、SirusStoreDump）、server（RebornShop.lua 类型6、mod-reborn-effects 模块源码、ezCollections 套装数据与补丁）、sql、tools、skill（3个 Skill/Tutor）。
