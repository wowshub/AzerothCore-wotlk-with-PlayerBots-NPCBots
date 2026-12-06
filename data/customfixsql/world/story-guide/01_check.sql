-- 只读。第一次安装应得到 0。
SELECT COUNT(*) AS smq_tables FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME LIKE 'mod\_smq\_%';
