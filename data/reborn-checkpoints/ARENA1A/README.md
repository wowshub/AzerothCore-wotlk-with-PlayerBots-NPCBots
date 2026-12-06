# ARENA1A: arena catalog panel, low-level arena queue, arena bot fill (2026-12-06)

Accepted in game by the user on 2026-12-06:
- BGCAT2A: arena window side panel by expansion (ported = white, unported = grey).
- LOWARENA1A: 10-79 level arena skirmish queueing via an arena master NPC (700100); module from Ildourol/mod-low-level-arena (AGPL-3.0, see NOTICE_mod-low-level-arena.md). SQL in data/customfixsql/world/low-level-arena (install; undo in undo/).
- ARENAFILL1A: BgQueueFill also fills arena skirmish queues with pool bots (needs DungeonClear.BgQueueFill.Enable = 1 and, with it on, AiPlayerbot.RandomBotJoinBG = 0). User: "补位至少可以秒进，打竞技场了，也可以打战场了".

ARENAPICK1A (choose a specific arena, queue goes to that arena; core patch arenapick_core_patch.diff + modules/mod-reborn-arena-pick + client panel V2): accepted by the user 2026-12-06 ("点击指定也是可以的 测试通过"). Needs the core patch recompiled.

NOT accepted: Mid-match bot backfill is not built.
Not tested: rated arenas (never filled), 3v3/5v5 fill, levels 1-9, bots passing join checks in every case.
