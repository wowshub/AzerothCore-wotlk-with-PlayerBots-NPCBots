-- GILFORMS1A：记录初代狼人选择的外貌。在 acore_characters 执行(不是 world)。可重复执行。
SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS `reborn_worgen_forms` (
  `guid` int unsigned NOT NULL COMMENT '角色编号',
  `human` tinyint unsigned NOT NULL DEFAULT 0 COMMENT '1=当前选择人类外貌',
  PRIMARY KEY (`guid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='GILFORMS1A 初代狼人双形态';
SELECT COUNT(*) AS table_must_be_1 FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = 'reborn_worgen_forms';
