-- 试装默认值：不自动接任务、不自动交任务，不启用作者的虚拟任务(带自定义奖励)。重跑 04 之后要再跑一次本文件。
UPDATE `mod_smq_task_type` SET `behavior_flags` = `behavior_flags` & ~96;
UPDATE `mod_smq_virtual_task` SET `enabled` = 0;
SELECT (SELECT COUNT(*) FROM `mod_smq_story`) AS stories, (SELECT COUNT(*) FROM `mod_smq_chapter`) AS chapters, (SELECT COUNT(*) FROM `mod_smq_task`) AS tasks,
       (SELECT COUNT(*) FROM `mod_smq_task_type` WHERE `behavior_flags` & 96) AS auto_types, (SELECT COUNT(*) FROM `mod_smq_virtual_task` WHERE `enabled` = 1) AS virtual_on;
