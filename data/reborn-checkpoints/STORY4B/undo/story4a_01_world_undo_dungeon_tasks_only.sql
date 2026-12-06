-- 只撤销“副本任务”的 57 条副本故事线(dungeon_m*)，流放者之岛和作者原有的 98 条不动。
DELETE FROM `mod_smq_story` WHERE `story_key` LIKE 'dungeon\_m%';
SELECT (SELECT COUNT(*) FROM `mod_smq_story`) AS stories, (SELECT COUNT(*) FROM `mod_smq_chapter`) AS chapters, (SELECT COUNT(*) FROM `mod_smq_task`) AS tasks;
-- 应得到 100 | 418 | 5200。
