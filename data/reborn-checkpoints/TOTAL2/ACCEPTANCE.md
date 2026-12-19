# TOTAL2 / WFORGE 验收记录 (2026-12-18)

用户原话：商队马车“这次可以了”(统一包V18)；世界锻造箱子“可以拾取了/这次拾取是完美了”。
范围：北郡11个世界锻造拾取点改为箱子+拾取窗口；3个新拾取点(WFORGE3A，未单独确认)；马车座位/路线/高度；.explore 目录命令(EXPLORE1A，未测)。
根因：客户端 gameobjectcache.wdb 缓存旧类型10，WFORGE2A 用新模板号(+100)绕开。
SQL 在 data/customfixsql/world/{pickups,caravan}/。客户端 DBC/M2/BLP 含原版素材，不入库。
