# TWCG2B V1：新月林地副本内出口漩涡放大，盖住洞口

状态：候选。表读回、盒子判定和临时数据库(装两次 + 撤销)通过，**实机未测**。
前提：TWCG2A V1 已装。

## 改了什么
- 副本里的出口触发范围：原来是直径 6 码的圆，改成顺着通道摆放的长方形，宽 18 码、厚 4 码、高 14 码(出口处通道可走宽度约 9.5 码)。
- 出口漩涡模型放大到 1.8 倍。
- 进本落点离出口约 8.8 码，在触发范围外，不会刚进来就被传出去。

## 覆盖前核对(不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
|客户端 X AreaTrigger.dbc|3da9a166de381d73792df4288dc9b4f29768f2e28a1e08531f4003e32bfdb419|94feae6798764a468446228ea2ac6d366d139207826ad9b5b0518f1ef5d559dc|

## 安装
1. 关闭客户端、MPQ 编辑器和 worldserver。
2. 把 `01_导入Patch-X.mpq_1个表` 里的 `DBFilesClient` 文件夹拖进 `Data/Patch-X.mpq` 根目录，保存后关闭编辑器。
3. world 库执行 `02_服务端_SQL/01_world_twcg2b_v1.sql`。结果应为 `exit_trigger_must_be_1 = 1`、`exit_swirl_size = 1.8`。
4. 删除客户端根目录的 `Cache` 文件夹(漩涡大小是缓存过的)。
5. 启动 worldserver 和客户端。

## 测试
1. `.tele CrescentGroveGate` 向南进本。进来后应停在副本里，不会立刻被传出去。
2. 回头走向出口：贴左边、走中间、贴右边都应传出副本。
3. 再从外面进来一次。

## 撤销
1. 关闭客户端、MPQ 编辑器和 worldserver。
2. 把 `03_撤销/导入Patch-X.mpq` 里的表导回 `Data/Patch-X.mpq`。
3. world 库执行 `03_撤销/02_undo_world_twcg2b_v1.sql`。
4. 删除客户端 `Cache` 文件夹后启动。
