-- 撤销副本故事线和流放者之岛两条，回到 STORY1A 的 98 条。
DELETE FROM `mod_smq_story` WHERE `story_key` LIKE 'dungeon\_m%' OR `story_key` IN ('exiles_reach_horde', 'exiles_reach_alliance');
SELECT (SELECT COUNT(*) FROM `mod_smq_story`) AS stories, (SELECT COUNT(*) FROM `mod_smq_chapter`) AS chapters, (SELECT COUNT(*) FROM `mod_smq_task`) AS tasks;
-- 应得到 98 | 406 | 5143。
