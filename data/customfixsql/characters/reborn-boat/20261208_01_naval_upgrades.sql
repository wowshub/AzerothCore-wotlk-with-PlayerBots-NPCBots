-- NAVAL1A (characters database): bought boat upgrades, per account and boat. Safe to run twice.
CREATE TABLE IF NOT EXISTS reborn_boat_upgrade (
    account INT UNSIGNED NOT NULL,
    boat INT UNSIGNED NOT NULL,
    cannon TINYINT UNSIGNED NOT NULL DEFAULT 0,
    hull TINYINT UNSIGNED NOT NULL DEFAULT 0,
    PRIMARY KEY (account, boat)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
