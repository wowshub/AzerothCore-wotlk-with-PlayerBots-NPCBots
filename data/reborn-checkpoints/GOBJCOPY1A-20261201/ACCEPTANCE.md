# GOBJCOPY1A-20261201：物件编辑器复制按钮

2026-12-01 用户原话：“这几次的更新都可以了 测试都通过 帮我commit 并提交吧”——总体实测通过；现场插件与包一致。

客户端插件 `GObjectEditorUI` 增加 "Copy 复制" 按钮，复用服务端模块 `mod-gobject-editor` 已有的放置指令；服务端不改、不编译。

插件是第三方作者的作品，完整文件不入库：`tools/GOBJCOPY1A_V1/patch.py` 对本机原插件打补丁生成新版。安装与注意事项见 `notes/`。
