-- reset talents in game first
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=29988;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=6614;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7575;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=6610;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=29953;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7063;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=6613;
SELECT node_id,cap,min_level FROM reborn_wh_t2_node_def WHERE node_id IN (29988,6614,7575,6610,29953,7063,6613);
