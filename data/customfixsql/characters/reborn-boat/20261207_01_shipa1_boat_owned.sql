-- SHIPA1 V1: characters database. Safe to run again; keeps purchases.
CREATE TABLE IF NOT EXISTS `reborn_boat_account` (
  `account` INT UNSIGNED NOT NULL,
  `tier` TINYINT UNSIGNED NOT NULL,
  PRIMARY KEY (`account`)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `reborn_boat_choice` (
  `guid` INT UNSIGNED NOT NULL,
  `entry` INT UNSIGNED NOT NULL,
  PRIMARY KEY (`guid`)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `reborn_boat_owned` (
  `account` INT UNSIGNED NOT NULL,
  `boat` SMALLINT UNSIGNED NOT NULL,
  PRIMARY KEY (`account`, `boat`)
) ENGINE=InnoDB;

-- Accounts that bought a tier under the old system keep those boats.
INSERT IGNORE INTO `reborn_boat_owned` (`account`, `boat`)
SELECT a.`account`, b.`boat` FROM `reborn_boat_account` a
JOIN (SELECT 1 AS tier, 1 AS boat UNION ALL SELECT 1, 2 UNION ALL SELECT 1, 3
      UNION ALL SELECT 2, 4 UNION ALL SELECT 2, 5 UNION ALL SELECT 2, 6
      UNION ALL SELECT 3, 7 UNION ALL SELECT 3, 8) b ON b.tier <= a.`tier`;
