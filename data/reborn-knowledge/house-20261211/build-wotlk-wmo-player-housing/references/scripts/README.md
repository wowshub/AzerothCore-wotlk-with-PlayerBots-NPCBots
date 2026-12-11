本机实战脚本，含本机路径，使用前改路径；按阶段写成，部分脚本用 exec 读取同目录旧文件名(H.pkl、build2.py 等)，当作做法参考而不是可直接运行的工具。不含任何游戏资源。

| 脚本 | 原名 | 作用 |
|---|---|---|
| foundation_base.py | base.py | 往 WMO 追加墙脚/台阶分组 |
| render_wmo.py | thumbs.py | 离线渲染建筑缩略图 |
| door_probe.py | doors.py | 墙体射线、地板高度、门口探测 |
| stairs_decks.py | build2.py | 逐栋门向表、平台、石地面、墙脚让路 |
| porch_boards.py | fill.py | 门廊铺板 |
| floor_plan.py | rtplan.py | 按高度着色的平面图 |
| retail_foundation.py | rtbuild.py | 高版本房屋按实际落点接台阶 |
| retail_candidates.py | cand.py | 从已移植地图挑高版本房屋并转换 |
| retail_slim_pack.py | slim.py | 瘦身包与离线验证 |
