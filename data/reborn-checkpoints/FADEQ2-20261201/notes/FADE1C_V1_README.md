# FADE1C V1：消逝群岛加载图换成 RebornWOW 标志

状态：离线核对预览，**实机未测**。只改客户端两张图。前提：FADE1A V1 已装。

加载图左上角原来的 "Project Descension / Sargeras' Embrace" 标志换成客户端选角界面用的 RebornWOW 标志(`Interface/Glues/Common/realm_logo.tga`)。原标志后面的边框花纹和天空是用两侧画面补的。普通和宽屏两张都换了。

## 安装
1. 关闭客户端和 MPQ 编辑器。
2. 把 `01_导入Patch-ZC.mpq` 里的 `Interface` 文件夹导入 `Data/Patch-ZC.mpq`(覆盖同名 2 个文件)，保存并关闭编辑器。
3. 启动客户端(不用删缓存，服务端不用动)。

## 测试
从别的地图 `.tele FadingConcord` 进岛，看加载图。

## 撤销
把 `02_撤销_导回Patch-ZC.mpq` 里的 `Interface` 导回。

|文件|原来 SHA256 前16位|现在|
|---|---|---|
|LoadScreenFadingIsland.blp|9653498be45c3c4d|5b23a1044f604c5f|
|LoadScreenFadingIslandWide.blp|2a4cb2d8bbd5569c|bb45e14f6d6dc70e|
