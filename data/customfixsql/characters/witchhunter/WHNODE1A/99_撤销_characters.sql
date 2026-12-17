-- WHNODE1A undo (characters). Reset talents (10 gold) first if any of the 4 nodes is saved,
-- then run this and restore the two source files from backup_原文件.
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7097;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=29950;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7569;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7584;
SELECT node_id,cap,ae,te,min_level FROM reborn_wh_t2_node_def WHERE node_id IN (7097,29950,7569,7584);
