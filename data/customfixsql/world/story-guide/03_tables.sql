SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS=0;
CREATE TABLE IF NOT EXISTS `mod_smq_area_trigger` (
  `area_trigger_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `task_id` bigint unsigned NOT NULL,
  `map_id` int unsigned NOT NULL DEFAULT '0',
  `zone_id` int unsigned NOT NULL DEFAULT '0',
  `area_id` int unsigned NOT NULL DEFAULT '0',
  `match_mode` varchar(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'INCLUDE',
  `priority` int unsigned NOT NULL DEFAULT '0',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`area_trigger_id`),
  UNIQUE KEY `uq_smq_area_trigger_scope` (`task_id`, `map_id`, `zone_id`, `area_id`, `match_mode`),
  KEY `idx_smq_area_trigger_scope` (`map_id`, `zone_id`, `area_id`, `enabled`, `priority`),
  KEY `idx_smq_area_trigger_task` (`task_id`, `enabled`),
  CONSTRAINT `fk_smq_area_trigger_task` FOREIGN KEY (`task_id`) REFERENCES `mod_smq_task` (`task_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_catalog_meta` (
  `id` tinyint unsigned NOT NULL,
  `schema_version` int unsigned NOT NULL,
  `catalog_version` bigint unsigned NOT NULL,
  `catalog_checksum` char(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `updated_at` timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  CONSTRAINT `chk_smq_catalog_meta_singleton` CHECK (`id` = 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_chapter` (
  `chapter_id` int unsigned NOT NULL AUTO_INCREMENT,
  `story_id` int unsigned NOT NULL,
  `chapter_no` int unsigned NOT NULL,
  `title_key` varchar(128) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `title_fallback` varchar(255) NOT NULL DEFAULT '',
  `summary_key` varchar(128) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `summary_fallback` text NOT NULL,
  `sort_order` int unsigned NOT NULL DEFAULT '0',
  `start_quest_id` int unsigned DEFAULT NULL,
  `end_quest_id` int unsigned DEFAULT NULL,
  `completion_rule` varchar(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'ALL_TASKS',
  `team_mask` tinyint unsigned NOT NULL DEFAULT '3',
  `completion_operator` varchar(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'ALL',
  `completion_amount` int unsigned NOT NULL DEFAULT '0',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`chapter_id`),
  UNIQUE KEY `uq_smq_chapter_story_no` (`story_id`, `chapter_no`),
  KEY `idx_smq_chapter_story_order` (`story_id`, `enabled`, `sort_order`),
  CONSTRAINT `fk_smq_chapter_story` FOREIGN KEY (`story_id`) REFERENCES `mod_smq_story` (`story_id`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `chk_smq_chapter_completion_operator` CHECK (`completion_operator` in (_utf8mb4'ALL',_utf8mb4'ANY')),
  CONSTRAINT `chk_smq_chapter_team` CHECK (`team_mask` in (0,1,2,3))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_chapter_dependency` (
  `chapter_id` int unsigned NOT NULL,
  `required_chapter_id` int unsigned NOT NULL,
  `dependency_type` varchar(24) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'COMPLETE',
  PRIMARY KEY (`chapter_id`, `required_chapter_id`),
  KEY `idx_smq_chapter_dependency_required` (`required_chapter_id`),
  CONSTRAINT `fk_smq_chapter_dependency_chapter` FOREIGN KEY (`chapter_id`) REFERENCES `mod_smq_chapter` (`chapter_id`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_chapter_dependency_required` FOREIGN KEY (`required_chapter_id`) REFERENCES `mod_smq_chapter` (`chapter_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_completion_node` (
  `completion_node_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `story_id` int unsigned NOT NULL,
  `node_key` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `parent_node_key` varchar(96) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL,
  `chapter_no` int unsigned DEFAULT NULL,
  `node_kind` varchar(16) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `node_depth` int unsigned NOT NULL DEFAULT '0',
  `completion_operator` varchar(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'ALL',
  `completion_amount` int unsigned NOT NULL DEFAULT '0',
  `team_mask` tinyint unsigned NOT NULL DEFAULT '3',
  `quest_id` int unsigned DEFAULT NULL,
  `completion_source` varchar(32) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL,
  PRIMARY KEY (`completion_node_id`),
  UNIQUE KEY `uq_smq_completion_node_story_key` (`story_id`, `node_key`),
  KEY `idx_smq_completion_node_parent` (`story_id`, `parent_node_key`),
  KEY `idx_smq_completion_node_quest` (`quest_id`),
  KEY `fk_smq_completion_node_chapter` (`story_id`, `chapter_no`),
  CONSTRAINT `fk_smq_completion_node_chapter` FOREIGN KEY (`story_id`, `chapter_no`) REFERENCES `mod_smq_chapter` (`story_id`, `chapter_no`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_completion_node_parent` FOREIGN KEY (`story_id`, `parent_node_key`) REFERENCES `mod_smq_completion_node` (`story_id`, `node_key`) ON DELETE RESTRICT ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_completion_node_story` FOREIGN KEY (`story_id`) REFERENCES `mod_smq_story` (`story_id`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `chk_smq_completion_node_kind` CHECK (`node_kind` in (_utf8mb4'ROOT',_utf8mb4'GROUP',_utf8mb4'BRANCH',_utf8mb4'LEAF')),
  CONSTRAINT `chk_smq_completion_node_operator` CHECK (`completion_operator` in (_utf8mb4'ALL',_utf8mb4'ANY')),
  CONSTRAINT `chk_smq_completion_node_source` CHECK ((`completion_source` is null) or (`completion_source` in (_utf8mb4'QUEST_REWARDED',_utf8mb4'QUEST_COMPLETE',_utf8mb4'QUEST_COMPLETION_HISTORY'))),
  CONSTRAINT `chk_smq_completion_node_team` CHECK (`team_mask` in (1,2,3))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_epic_unlock` (
  `task_id` bigint unsigned NOT NULL,
  `action_key` varchar(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `target_parameter` varchar(255) NOT NULL DEFAULT '',
  `idempotency_key` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`task_id`),
  UNIQUE KEY `uq_smq_epic_unlock_idempotency` (`idempotency_key`),
  KEY `idx_smq_epic_unlock_action` (`action_key`, `enabled`),
  CONSTRAINT `fk_smq_epic_unlock_task` FOREIGN KEY (`task_id`) REFERENCES `mod_smq_task` (`task_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_event_runtime` (
  `event_id` int unsigned NOT NULL,
  `occurrence_id` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `scheduled_start` datetime(6) NOT NULL,
  `scheduled_end` datetime(6) NOT NULL,
  `grace_end` datetime(6) NOT NULL,
  `actual_state` varchar(16) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `catalog_version` bigint unsigned NOT NULL,
  `updated_at` timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`event_id`),
  KEY `idx_smq_event_runtime_state` (`actual_state`, `scheduled_end`),
  CONSTRAINT `fk_smq_event_runtime_event` FOREIGN KEY (`event_id`) REFERENCES `mod_smq_world_event` (`event_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_quest_identity` (
  `quest_id` int unsigned NOT NULL,
  `story_id` int unsigned NOT NULL,
  `source_quest_sort_id` int NOT NULL DEFAULT '0',
  `source_wma_id` int unsigned NOT NULL DEFAULT '0',
  `identity_state` varchar(24) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'PLAYABLE',
  `lifecycle_state` varchar(24) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'ACTIVE',
  `team_mask` tinyint unsigned NOT NULL DEFAULT '3',
  `alias_target_quest_id` int unsigned DEFAULT NULL,
  PRIMARY KEY (`quest_id`),
  KEY `idx_smq_quest_identity_story` (`story_id`, `identity_state`, `lifecycle_state`),
  KEY `idx_smq_quest_identity_alias` (`alias_target_quest_id`),
  CONSTRAINT `fk_smq_quest_identity_story` FOREIGN KEY (`story_id`) REFERENCES `mod_smq_story` (`story_id`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `chk_smq_quest_identity_state` CHECK (`identity_state` in (_utf8mb4'PLAYABLE',_utf8mb4'COMPLETION_ALIAS',_utf8mb4'AUDIT_ONLY',_utf8mb4'CONTENT_BLOCKED')),
  CONSTRAINT `chk_smq_quest_identity_team` CHECK (`team_mask` in (1,2,3)),
  CONSTRAINT `chk_smq_quest_lifecycle_state` CHECK (`lifecycle_state` in (_utf8mb4'ACTIVE',_utf8mb4'PERMANENT_HIDE',_utf8mb4'RECOVERABLE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_recruitment_task` (
  `task_id` bigint unsigned NOT NULL,
  `bot_entry` int unsigned NOT NULL,
  `prerequisite_quest_id` int unsigned DEFAULT NULL,
  `completion_quest_id` int unsigned NOT NULL,
  `gate_prompt_key` varchar(128) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`task_id`),
  UNIQUE KEY `uq_smq_recruitment_bot` (`bot_entry`),
  KEY `idx_smq_recruitment_gate` (`prerequisite_quest_id`, `enabled`),
  CONSTRAINT `fk_smq_recruitment_task_task` FOREIGN KEY (`task_id`) REFERENCES `mod_smq_task` (`task_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_route_task` (
  `task_id` bigint unsigned NOT NULL,
  `source_map_id` int unsigned NOT NULL DEFAULT '0',
  `source_zone_id` int unsigned NOT NULL DEFAULT '0',
  `source_area_id` int unsigned NOT NULL DEFAULT '0',
  `destination_map_id` int unsigned NOT NULL DEFAULT '0',
  `destination_zone_id` int unsigned NOT NULL DEFAULT '0',
  `destination_area_id` int unsigned NOT NULL DEFAULT '0',
  `destination_point_id` bigint unsigned DEFAULT NULL,
  `arrival_condition` varchar(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'QUEST_COMPLETE',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`task_id`),
  KEY `idx_smq_route_destination` (`destination_map_id`, `destination_zone_id`, `destination_area_id`, `enabled`),
  KEY `fk_smq_route_task_point` (`destination_point_id`),
  CONSTRAINT `fk_smq_route_task_point` FOREIGN KEY (`destination_point_id`) REFERENCES `mod_smq_task_point` (`task_point_id`) ON DELETE SET NULL ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_route_task_task` FOREIGN KEY (`task_id`) REFERENCES `mod_smq_task` (`task_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_schedule` (
  `schedule_id` int unsigned NOT NULL AUTO_INCREMENT,
  `schedule_key` varchar(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `schedule_type` varchar(16) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `anchor_time` datetime(6) NOT NULL,
  `duration_seconds` int unsigned NOT NULL,
  `interval_seconds` int unsigned DEFAULT NULL,
  `weekday` tinyint unsigned DEFAULT NULL,
  `reset_hour` tinyint unsigned NOT NULL DEFAULT '0',
  `grace_seconds` int unsigned NOT NULL DEFAULT '0',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`schedule_id`),
  UNIQUE KEY `uq_smq_schedule_key` (`schedule_key`),
  KEY `idx_smq_schedule_enabled_type` (`enabled`, `schedule_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_story` (
  `story_id` int unsigned NOT NULL AUTO_INCREMENT,
  `story_key` varchar(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `title_key` varchar(128) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `title_fallback` varchar(255) NOT NULL DEFAULT '',
  `default_map_id` int unsigned NOT NULL DEFAULT '0',
  `default_zone_id` int unsigned NOT NULL DEFAULT '0',
  `team_mask` tinyint unsigned NOT NULL DEFAULT '3',
  `race_mask` bigint unsigned NOT NULL DEFAULT '0',
  `class_mask` bigint unsigned NOT NULL DEFAULT '0',
  `min_level` tinyint unsigned NOT NULL DEFAULT '0',
  `max_level` tinyint unsigned NOT NULL DEFAULT '0',
  `sort_order` int unsigned NOT NULL DEFAULT '0',
  `content_version` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`story_id`),
  UNIQUE KEY `uq_smq_story_key` (`story_key`),
  KEY `idx_smq_story_visibility` (`enabled`, `team_mask`, `sort_order`),
  KEY `idx_smq_story_default_scope` (`default_map_id`, `default_zone_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_story_formal_root` (
  `story_id` int unsigned NOT NULL,
  `root_id` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `root_operator` varchar(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'ALL',
  `root_amount` int unsigned NOT NULL DEFAULT '0',
  `root_team_mask` tinyint unsigned NOT NULL DEFAULT '3',
  `root_faction` varchar(16) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `zone_story_id` int unsigned NOT NULL,
  `achievement_id` int unsigned NOT NULL,
  `criteria_tree_root_id` int unsigned NOT NULL,
  PRIMARY KEY (`story_id`, `root_id`),
  UNIQUE KEY `uq_smq_story_formal_root_faction` (`story_id`, `root_faction`),
  CONSTRAINT `fk_smq_story_formal_root_node` FOREIGN KEY (`story_id`, `root_id`) REFERENCES `mod_smq_completion_node` (`story_id`, `node_key`) ON DELETE RESTRICT ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_story_formal_root_story` FOREIGN KEY (`story_id`) REFERENCES `mod_smq_story` (`story_id`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `chk_smq_story_formal_root_faction` CHECK (`root_faction` in (_utf8mb4'ALLIANCE',_utf8mb4'HORDE',_utf8mb4'BOTH')),
  CONSTRAINT `chk_smq_story_formal_root_operator` CHECK (`root_operator` in (_utf8mb4'ALL',_utf8mb4'ANY')),
  CONSTRAINT `chk_smq_story_formal_root_team` CHECK (`root_team_mask` in (1,2,3))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_story_formal_source` (
  `story_id` int unsigned NOT NULL,
  `source_key` varchar(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `source_schema_version` int unsigned NOT NULL,
  `source_build` int unsigned NOT NULL,
  `source_sha256` char(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  PRIMARY KEY (`story_id`),
  CONSTRAINT `fk_smq_story_formal_source_story` FOREIGN KEY (`story_id`) REFERENCES `mod_smq_story` (`story_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_story_text` (
  `story_text_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `story_id` int unsigned NOT NULL,
  `chapter_id` int unsigned DEFAULT NULL,
  `text_key` varchar(128) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `locale` varchar(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'zhCN',
  `body_text` longtext NOT NULL,
  `content_hash` char(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `sort_order` int unsigned NOT NULL DEFAULT '0',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`story_text_id`),
  UNIQUE KEY `uq_smq_story_text_key` (`story_id`, `text_key`, `locale`),
  KEY `idx_smq_story_text_story` (`story_id`, `enabled`, `sort_order`),
  KEY `fk_smq_story_text_chapter` (`chapter_id`),
  CONSTRAINT `fk_smq_story_text_chapter` FOREIGN KEY (`chapter_id`) REFERENCES `mod_smq_chapter` (`chapter_id`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_story_text_story` FOREIGN KEY (`story_id`) REFERENCES `mod_smq_story` (`story_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_task` (
  `task_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `quest_id` int unsigned NOT NULL,
  `story_id` int unsigned NOT NULL,
  `chapter_id` int unsigned DEFAULT NULL,
  `type_key` varchar(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `variant_key` varchar(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'default',
  `display_order` int unsigned NOT NULL DEFAULT '0',
  `team_mask` tinyint unsigned NOT NULL DEFAULT '3',
  `race_mask` bigint unsigned NOT NULL DEFAULT '0',
  `class_mask` bigint unsigned NOT NULL DEFAULT '0',
  `task_flags` int unsigned NOT NULL DEFAULT '0',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`task_id`),
  UNIQUE KEY `uq_smq_task_story_quest` (`story_id`, `quest_id`),
  KEY `idx_smq_task_quest` (`quest_id`),
  KEY `idx_smq_task_story_order` (`story_id`, `enabled`, `display_order`),
  KEY `idx_smq_task_chapter` (`chapter_id`, `enabled`, `display_order`),
  KEY `idx_smq_task_type` (`type_key`, `enabled`),
  CONSTRAINT `fk_smq_task_chapter` FOREIGN KEY (`chapter_id`) REFERENCES `mod_smq_chapter` (`chapter_id`) ON DELETE SET NULL ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_task_story` FOREIGN KEY (`story_id`) REFERENCES `mod_smq_story` (`story_id`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_task_type` FOREIGN KEY (`type_key`) REFERENCES `mod_smq_task_type` (`type_key`) ON DELETE RESTRICT ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_task_object` (
  `task_object_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `task_id` bigint unsigned NOT NULL,
  `object_type` varchar(8) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `object_entry` int unsigned NOT NULL,
  `object_role` varchar(12) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `map_id` int unsigned NOT NULL DEFAULT '0',
  `zone_id` int unsigned NOT NULL DEFAULT '0',
  `area_id` int unsigned NOT NULL DEFAULT '0',
  `priority` int unsigned NOT NULL DEFAULT '0',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`task_object_id`),
  UNIQUE KEY `uq_smq_task_object_relation` (`task_id`, `object_type`, `object_entry`, `object_role`, `map_id`, `zone_id`, `area_id`),
  KEY `idx_smq_task_object_lookup` (`object_type`, `object_entry`, `enabled`, `priority`),
  KEY `idx_smq_task_object_task` (`task_id`, `enabled`),
  CONSTRAINT `fk_smq_task_object_task` FOREIGN KEY (`task_id`) REFERENCES `mod_smq_task` (`task_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_task_point` (
  `task_point_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `task_id` bigint unsigned NOT NULL,
  `point_key` varchar(96) CHARACTER SET ascii COLLATE ascii_bin DEFAULT NULL,
  `map_id` int unsigned NOT NULL,
  `zone_id` int unsigned NOT NULL DEFAULT '0',
  `area_id` int unsigned NOT NULL DEFAULT '0',
  `map_x` decimal(10,6) unsigned NOT NULL,
  `map_y` decimal(10,6) unsigned NOT NULL,
  `display_radius` decimal(10,3) unsigned NOT NULL DEFAULT '0.000',
  `icon_key` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `client_map_scope` varchar(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'WORLD_MAP',
  `client_map_file` varchar(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT '',
  `sort_order` int unsigned NOT NULL DEFAULT '0',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`task_point_id`),
  UNIQUE KEY `uq_smq_task_point_identity` (`task_id`, `map_id`, `zone_id`, `area_id`, `map_x`, `map_y`, `sort_order`),
  UNIQUE KEY `uq_smq_task_point_key` (`task_id`, `point_key`),
  KEY `idx_smq_task_point_task` (`task_id`, `enabled`, `sort_order`),
  KEY `idx_smq_task_point_scope` (`map_id`, `zone_id`, `area_id`, `enabled`),
  CONSTRAINT `fk_smq_task_point_task` FOREIGN KEY (`task_id`) REFERENCES `mod_smq_task` (`task_id`) ON DELETE CASCADE ON UPDATE NO ACTION,
  CONSTRAINT `chk_smq_task_point_client_scope` CHECK (`client_map_scope` in (_ascii'WORLD_MAP',_ascii'ZONE_MAP',_ascii'INSTANCE_MAP'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_task_type` (
  `type_key` varchar(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `display_order` int unsigned NOT NULL DEFAULT '0',
  `behavior_flags` int unsigned NOT NULL DEFAULT '0',
  `npc_priority` int unsigned NOT NULL DEFAULT '0',
  `adapter_key` varchar(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `icon_available` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `icon_active` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `icon_complete` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `map_icon` varchar(96) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`type_key`),
  KEY `idx_smq_task_type_enabled_order` (`enabled`, `display_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_virtual_task` (
  `task_id` bigint unsigned NOT NULL,
  `objective_type` varchar(24) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `title` varchar(255) NOT NULL DEFAULT '',
  `objective_text` varchar(255) NOT NULL DEFAULT '',
  `objective_entry` int unsigned NOT NULL,
  `required_count` int unsigned NOT NULL,
  `reward_xp` int unsigned NOT NULL DEFAULT '0',
  `reward_money` int unsigned NOT NULL DEFAULT '0',
  `reward_item_id` int unsigned NOT NULL DEFAULT '0',
  `reward_item_count` int unsigned NOT NULL DEFAULT '0',
  `repeat_policy` varchar(16) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'ONCE',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`task_id`),
  KEY `idx_smq_virtual_objective` (`objective_type`, `objective_entry`, `enabled`),
  KEY `idx_smq_virtual_repeat` (`repeat_policy`, `enabled`),
  CONSTRAINT `fk_smq_virtual_task_task` FOREIGN KEY (`task_id`) REFERENCES `mod_smq_task` (`task_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mod_smq_world_event` (
  `event_id` int unsigned NOT NULL AUTO_INCREMENT,
  `event_key` varchar(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `task_id` bigint unsigned NOT NULL,
  `schedule_id` int unsigned NOT NULL,
  `task_point_id` bigint unsigned DEFAULT NULL,
  `scope_map_id` int unsigned NOT NULL DEFAULT '0',
  `scope_zone_id` int unsigned NOT NULL DEFAULT '0',
  `scope_area_id` int unsigned NOT NULL DEFAULT '0',
  `expiry_policy` varchar(24) CHARACTER SET ascii COLLATE ascii_bin NOT NULL DEFAULT 'REMOVE_INCOMPLETE',
  `enabled` tinyint unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`event_id`),
  UNIQUE KEY `uq_smq_world_event_key` (`event_key`),
  UNIQUE KEY `uq_smq_world_event_task` (`task_id`),
  KEY `idx_smq_world_event_schedule` (`schedule_id`, `enabled`),
  KEY `idx_smq_world_event_scope` (`scope_map_id`, `scope_zone_id`, `scope_area_id`, `enabled`),
  KEY `fk_smq_world_event_point` (`task_point_id`),
  CONSTRAINT `fk_smq_world_event_point` FOREIGN KEY (`task_point_id`) REFERENCES `mod_smq_task_point` (`task_point_id`) ON DELETE SET NULL ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_world_event_schedule` FOREIGN KEY (`schedule_id`) REFERENCES `mod_smq_schedule` (`schedule_id`) ON DELETE RESTRICT ON UPDATE NO ACTION,
  CONSTRAINT `fk_smq_world_event_task` FOREIGN KEY (`task_id`) REFERENCES `mod_smq_task` (`task_id`) ON DELETE CASCADE ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS=1;
SET NAMES utf8mb4;
INSERT INTO mod_smq_task_type (type_key,display_order,behavior_flags,npc_priority,adapter_key,icon_available,icon_active,icon_complete,map_icon,enabled) VALUES ('chapter',100,15,600,'story','CampaignAvailable','CampaignActive','CampaignComplete','CampaignMap',1) ON DUPLICATE KEY UPDATE display_order=VALUES(display_order), behavior_flags=VALUES(behavior_flags), npc_priority=VALUES(npc_priority), adapter_key=VALUES(adapter_key), icon_available=VALUES(icon_available), icon_active=VALUES(icon_active), icon_complete=VALUES(icon_complete), map_icon=VALUES(map_icon), enabled=VALUES(enabled);
INSERT INTO mod_smq_task_type (type_key,display_order,behavior_flags,npc_priority,adapter_key,icon_available,icon_active,icon_complete,map_icon,enabled) VALUES ('route',200,15,200,'route','QuestlineAvailable','QuestlineActive','QuestlineComplete','QuestlineMap',1) ON DUPLICATE KEY UPDATE display_order=VALUES(display_order), behavior_flags=VALUES(behavior_flags), npc_priority=VALUES(npc_priority), adapter_key=VALUES(adapter_key), icon_available=VALUES(icon_available), icon_active=VALUES(icon_active), icon_complete=VALUES(icon_complete), map_icon=VALUES(map_icon), enabled=VALUES(enabled);
INSERT INTO mod_smq_task_type (type_key,display_order,behavior_flags,npc_priority,adapter_key,icon_available,icon_active,icon_complete,map_icon,enabled) VALUES ('area',300,116,100,'area','BonusObjectiveAvailable','BonusObjectiveActive','BonusObjectiveComplete','BonusObjectiveMap',1) ON DUPLICATE KEY UPDATE display_order=VALUES(display_order), behavior_flags=VALUES(behavior_flags), npc_priority=VALUES(npc_priority), adapter_key=VALUES(adapter_key), icon_available=VALUES(icon_available), icon_active=VALUES(icon_active), icon_complete=VALUES(icon_complete), map_icon=VALUES(map_icon), enabled=VALUES(enabled);
INSERT INTO mod_smq_task_type (type_key,display_order,behavior_flags,npc_priority,adapter_key,icon_available,icon_active,icon_complete,map_icon,enabled) VALUES ('challenge',400,15,400,'challenge','ImportantAvailable','ImportantActive','ImportantComplete','ImportantMap',1) ON DUPLICATE KEY UPDATE display_order=VALUES(display_order), behavior_flags=VALUES(behavior_flags), npc_priority=VALUES(npc_priority), adapter_key=VALUES(adapter_key), icon_available=VALUES(icon_available), icon_active=VALUES(icon_active), icon_complete=VALUES(icon_complete), map_icon=VALUES(map_icon), enabled=VALUES(enabled);
INSERT INTO mod_smq_task_type (type_key,display_order,behavior_flags,npc_priority,adapter_key,icon_available,icon_active,icon_complete,map_icon,enabled) VALUES ('epic',500,15,700,'epic','LegendaryAvailable','LegendaryActive','LegendaryComplete','LegendaryMap',1) ON DUPLICATE KEY UPDATE display_order=VALUES(display_order), behavior_flags=VALUES(behavior_flags), npc_priority=VALUES(npc_priority), adapter_key=VALUES(adapter_key), icon_available=VALUES(icon_available), icon_active=VALUES(icon_active), icon_complete=VALUES(icon_complete), map_icon=VALUES(map_icon), enabled=VALUES(enabled);
INSERT INTO mod_smq_task_type (type_key,display_order,behavior_flags,npc_priority,adapter_key,icon_available,icon_active,icon_complete,map_icon,enabled) VALUES ('recruitment',600,15,500,'recruitment','FollowerAvailable','FollowerActive','FollowerComplete','FollowerMap',1) ON DUPLICATE KEY UPDATE display_order=VALUES(display_order), behavior_flags=VALUES(behavior_flags), npc_priority=VALUES(npc_priority), adapter_key=VALUES(adapter_key), icon_available=VALUES(icon_available), icon_active=VALUES(icon_active), icon_complete=VALUES(icon_complete), map_icon=VALUES(map_icon), enabled=VALUES(enabled);
INSERT INTO mod_smq_task_type (type_key,display_order,behavior_flags,npc_priority,adapter_key,icon_available,icon_active,icon_complete,map_icon,enabled) VALUES ('world_event',700,244,300,'world_event','WorldQuestAvailable','WorldQuestActive','WorldQuestComplete','WorldQuestMap',1) ON DUPLICATE KEY UPDATE display_order=VALUES(display_order), behavior_flags=VALUES(behavior_flags), npc_priority=VALUES(npc_priority), adapter_key=VALUES(adapter_key), icon_available=VALUES(icon_available), icon_active=VALUES(icon_active), icon_complete=VALUES(icon_complete), map_icon=VALUES(map_icon), enabled=VALUES(enabled);
INSERT IGNORE INTO mod_smq_catalog_meta (id,schema_version,catalog_version,catalog_checksum) VALUES (1,1,0,'');
