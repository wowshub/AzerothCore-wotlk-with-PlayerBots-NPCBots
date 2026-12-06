SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS `mod_smq_character_settings` (
  `guid` int unsigned NOT NULL,
  `manual_tracked_story_id` int unsigned DEFAULT NULL,
  `ui_revision` int unsigned NOT NULL DEFAULT '0',
  `updated_at` timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`guid`),
  KEY `idx_smq_character_settings_story` (`manual_tracked_story_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_character_story_state` (
  `guid` int unsigned NOT NULL,
  `story_id` int unsigned NOT NULL,
  `last_catalog_version` bigint unsigned NOT NULL DEFAULT '0',
  `last_detail_revision` bigint unsigned NOT NULL DEFAULT '0',
  `last_summary_hash` binary(16) NOT NULL,
  `updated_at` timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`guid`, `story_id`),
  KEY `idx_smq_character_story_state_guid` (`guid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_character_virtual_progress` (
  `guid` int unsigned NOT NULL,
  `task_id` bigint unsigned NOT NULL,
  `occurrence_key` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `progress_count` int unsigned NOT NULL DEFAULT '0',
  `state` varchar(24) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'ACTIVE',
  `reward_mask` tinyint unsigned NOT NULL DEFAULT '0',
  `completed_at` timestamp(6) DEFAULT NULL,
  `updated_at` timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`guid`, `task_id`, `occurrence_key`),
  KEY `idx_smq_virtual_progress_task` (`task_id`, `occurrence_key`, `state`),
  KEY `idx_smq_virtual_progress_guid` (`guid`, `state`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_quest_completion` (
  `guid` int unsigned NOT NULL,
  `quest_id` int unsigned NOT NULL,
  `first_completed_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`guid`, `quest_id`),
  KEY `idx_smq_completion_quest_guid` (`quest_id`, `guid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
