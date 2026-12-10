-- NAVAL5B: expedition clear records per account and difficulty. Run once on the characters database; safe to run again.
CREATE TABLE IF NOT EXISTS `reborn_naval_record` (
  `account` INT UNSIGNED NOT NULL,
  `difficulty` TINYINT UNSIGNED NOT NULL COMMENT '0 easy, 1 normal, 2 hard',
  `clears` INT UNSIGNED NOT NULL DEFAULT 0,
  `best_seconds` INT UNSIGNED NOT NULL DEFAULT 0,
  `day` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'game day number of the last clear',
  `today` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'clears on that day',
  PRIMARY KEY (`account`, `difficulty`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
